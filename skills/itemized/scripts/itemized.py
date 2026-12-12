#!/usr/bin/env python3
"""itemized: list every requirement, prove each one, and gate the stop.

This one file is the CLI and the hook logic, so that every install method ships both.
Python 3.9 or later, standard library only. No network calls, no model calls.

Hook input and output formats follow the Claude Code hooks reference,
https://code.claude.com/docs/en/hooks (read 2026-12-06, Claude Code 2.1.334).
Recorded payloads are in tests/fixtures/.
"""
import argparse
import datetime
import functools
import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import textwrap
import time

STATE = ".itemized"
DEFAULTS = {
    "mode": "gate",
    "require_ledger_on_edit": True,
    "protected": ["tests/**", "test/**", "**/*_test.*", "**/*.test.*", "**/*.spec.*",
                  "**/test_*.py", ".github/workflows/**", ".gitlab-ci.yml", ".circleci/**"],
    "verify_commands": [],
    "timeout_seconds": 120,
    "budget_seconds": 600,
}
ALWAYS_PROTECTED = {
    ".itemized.json": "the itemized configuration",
    ".claude/settings.json": "it can turn the itemized hooks off",
    ".claude/settings.local.json": "it can turn the itemized hooks off",
}
RESOLVED = ("VERIFIED", "FILES-ONLY", "DROPPED")
MAX_BLOCKS = 3
WIDTH = 57
EDIT_TOOLS = ("Edit", "Write", "NotebookEdit", "apply_patch")  # apply_patch: Codex
# Codex sends an edit as tool_name "apply_patch" with the patch text in tool_input.command.
# Docs: https://learn.chatgpt.com/docs/hooks. Header lines: openai/codex, apply_patch.rs.
PATCH_RE = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+?)\s*$", re.M)
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PACKAGE_ROOT = os.path.dirname(os.path.dirname(SKILL_DIR))
CLI = "python3 " + shlex.quote(os.path.join(SKILL_DIR, "scripts", "itemized.py"))


class UserError(Exception):
    """A CLI mistake. Printed as one line, exit 2."""


# ---------------------------------------------------------------- files

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def find_root(start):
    """The nearest folder with .itemized/ or .git, else start."""
    start = d = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(d, STATE)) or os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return start
        d = parent


def sp(root, name):
    return os.path.join(root, STATE, name)


def ensure_state(root):
    os.makedirs(os.path.join(root, STATE), exist_ok=True)
    ignore = sp(root, ".gitignore")
    if not os.path.exists(ignore):
        with open(ignore, "w") as f:
            f.write("*\n")


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def read_jsonl(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass  # a torn line from a crash; skip it
    except FileNotFoundError:
        pass
    return out


def append_jsonl(path, obj):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")


def relpath(root, path, cwd=None):
    """Path relative to root with / separators, or absolute if outside root."""
    p = os.path.normpath(os.path.join(cwd or root, os.path.expanduser(path)))
    r = os.path.relpath(p, root)
    if r.startswith(".."):
        p = os.path.realpath(p)
        r = os.path.relpath(p, root)
        if r.startswith(".."):
            return p
    return r.replace(os.sep, "/")


def in_state(rel):
    return rel == STATE or rel.startswith(STATE + "/")


def sha256(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 16), b""):
                h.update(chunk)
    except (FileNotFoundError, IsADirectoryError):
        return None
    return h.hexdigest()


# ---------------------------------------------------------------- config

def load_config(root):
    cfg = dict(DEFAULTS)
    user = read_json(os.path.join(root, ".itemized.json"), {})
    if not isinstance(user, dict):
        raise ValueError(".itemized.json must hold a JSON object")
    cfg.update(user)
    if cfg["mode"] not in ("soft", "gate", "strict"):
        raise ValueError(".itemized.json: mode must be soft, gate, or strict")
    return cfg


def is_off(root, cfg, env=None):
    env = os.environ if env is None else env
    return (env.get("ITEMIZED_OFF", "") not in ("", "0") or cfg["mode"] == "soft"
            or os.path.exists(sp(root, "off")))


@functools.lru_cache(maxsize=None)
def glob_re(pattern):
    """Glob to regex. ** crosses folders, * and ? do not. Python 3.9 has no glob.translate."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        else:
            out.append({"*": "[^/]*", "?": "[^/]"}.get(pattern[i], re.escape(pattern[i])))
            i += 1
    return re.compile("".join(out) + r"\Z")


def matches(rel, patterns):
    return any(glob_re(p).match(rel) for p in patterns)


# ---------------------------------------------------------------- repository state

def repo_files(root):
    try:
        p = subprocess.run(["git", "ls-files", "-z", "-co", "--exclude-standard"],
                           cwd=root, capture_output=True, timeout=30)
        if p.returncode == 0:
            return [f for f in p.stdout.decode("utf-8", "surrogateescape").split("\0") if f]
    except (OSError, subprocess.TimeoutExpired):
        pass
    files, skip = [], {".git", STATE, "node_modules", ".venv", "venv", "__pycache__"}
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in skip]
        files += [relpath(root, os.path.join(d, n)) for n in names]
    return files


def protected_snapshot(root, cfg):
    rels = {f for f in repo_files(root) if matches(f, cfg["protected"])}
    rels.update(f for f in ALWAYS_PROTECTED if os.path.isfile(os.path.join(root, f)))
    return {f: sha256(os.path.join(root, f)) for f in sorted(rels)}


def protected_changes(root, ledger):
    out = []
    for f, digest in sorted(ledger.get("protected_snapshot", {}).items()):
        now_digest = sha256(os.path.join(root, f))
        if now_digest != digest:
            out.append(f + (" (deleted)" if now_digest is None else ""))
    return out


def git_dirty(root):
    """{path: [mtime_ns, size] or None} for every changed or untracked file, or None outside git."""
    try:
        p = subprocess.run(["git", "status", "--porcelain", "-z", "--untracked-files=all"],
                           cwd=root, capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if p.returncode != 0:
        return None
    snap, parts, i = {}, p.stdout.decode("utf-8", "surrogateescape").split("\0"), 0
    while i < len(parts):
        entry, i = parts[i], i + 1
        if len(entry) < 4:
            continue
        if "R" in entry[:2] or "C" in entry[:2]:  # -z puts the source path of a rename next
            snap[parts[i]] = None
            i += 1
        try:
            st = os.stat(os.path.join(root, entry[3:]))
            snap[entry[3:]] = [st.st_mtime_ns, st.st_size]
        except OSError:
            snap[entry[3:]] = None
    return snap


def snapshot_file(root, tool_use_id):
    return sp(root, "bash-%s.json" % re.sub(r"[^A-Za-z0-9_-]", "_", str(tool_use_id)))


# ---------------------------------------------------------------- ledger

def load_ledger(root, required=True):
    ledger = read_json(sp(root, "ledger.json"))
    if ledger is None and required:
        raise UserError('no ledger. Start one with: itemized init --title "short task name"')
    return ledger


def save_ledger(root, ledger):
    ensure_state(root)
    write_json(sp(root, "ledger.json"), ledger)


def unresolved(ledger):
    return [i for i in ledger["items"] if i["status"] not in RESOLVED]


def find_item(ledger, item_id):
    for item in ledger["items"]:
        if item["id"] == item_id.upper():
            return item
    raise UserError("no item %s. Run itemized status to see the IDs." % item_id)


def task_prompts(root, ledger):
    return [p.get("prompt", "") for p in read_jsonl(sp(root, "prompts.jsonl"))[ledger["prompt_start"]:]]


def task_changed(root, ledger):
    paths = set()
    for a in read_jsonl(sp(root, "activity.jsonl")):
        if a.get("at", "") >= ledger["task_since"]:
            paths.update(a.get("paths", []))
    return paths


# ---------------------------------------------------------------- text checks

TRIVIAL = {"true", ":", "echo", "printf", "exit"}


def is_trivial(cmd):
    """True if every part of the command is true, :, exit, echo, or printf."""
    words = [s.split()[0] for s in re.split(r"&&|\|\||[;|\n]", cmd) if s.split()]
    return all(os.path.basename(w) in TRIVIAL for w in words)


def norm(text):
    """Collapse whitespace and lower the case, one character in, one out."""
    text = " ".join(text.split())
    return "".join(c.lower() if len(c.lower()) == 1 else c for c in text)


def clean_quote(quote):
    return quote.strip().strip("\"'“”‘’").strip()


def sentences(prompt):
    """(display text, start, end) per sentence, with offsets into norm(prompt without code)."""
    lines, fence = [], False
    for line in prompt.splitlines():
        if line.strip().startswith("```"):
            fence = not fence
        elif not fence and line.split():
            lines.append(" ".join(line.split()))
    out, pos = [], 0
    for line in lines:
        for m in re.finditer(r"\S.*?(?:[.!?]['\"\u2019\u201d)\]]*(?=\s|$)|$)", line):
            out.append((m.group().strip(), pos + m.start(), pos + m.end()))
        pos += len(line) + 1
    return " ".join(lines), out


def uncovered(prompts, quotes):
    """Prompt sentences that no item quote covers for at least half of their characters."""
    found, qs = [], [norm(clean_quote(q)) for q in quotes if clean_quote(q)]
    for prompt in prompts:
        text, spans = sentences(prompt)
        low, hit = norm(text), bytearray(len(text))
        for q in qs:
            i = low.find(q)
            while i >= 0:
                hit[i:i + len(q)] = b"\1" * len(q)
                i = low.find(q, i + 1)
        for display, a, b in spans:
            if len(display.split()) < 2:
                continue
            chars = [hit[k] for k in range(a, b) if not text[k].isspace()]
            if sum(chars) * 2 < len(chars) and display not in found:
                found.append(display)
    return found


# ---------------------------------------------------------------- proofs

def run_proof(cmd, root, timeout):
    proc = subprocess.Popen(cmd, shell=True, cwd=root, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    note = ""
    try:
        out, _ = proc.communicate(timeout=timeout)
        code = proc.returncode
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            out, _ = proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            out = b""
        code, note = None, "timed out after %g s" % timeout
    lines = out.decode("utf-8", "replace").rstrip().splitlines()[-20:]
    if note:
        lines.append(note)
    return {"exit": code, "tail": "\n".join(lines)}


def verify(root, cfg, ledger, by, save=True):
    """Run every proof command again, once per distinct command, within the budget."""
    start, results = time.monotonic(), {}
    for item in ledger["items"]:
        proof = item.get("proof") or {}
        cmd = proof.get("cmd")
        if not cmd or item["status"] == "DROPPED":
            continue
        if cmd not in results:
            left = cfg["budget_seconds"] - (time.monotonic() - start)
            results[cmd] = (run_proof(cmd, root, min(cfg["timeout_seconds"], left)) if left > 0
                            else {"exit": None, "tail": "not run: budget of %ss used up" % cfg["budget_seconds"]})
        run = results[cmd]
        proof["last_run"] = dict(run, at=now(), by=by)
        item["status"] = "VERIFIED" if run["exit"] == 0 else "FAILED"
    if not unresolved(ledger):
        ledger.pop("unverified", None)
    if save:
        save_ledger(root, ledger)
    return ledger


# ---------------------------------------------------------------- receipt

def wrap(text, indent="    "):
    return textwrap.wrap(text, 76, initial_indent=indent, subsequent_indent=indent + "  ",
                         break_on_hyphens=False) or [indent]


def item_line(item):
    status, room = item["status"], WIDTH - len(item["status"]) - 1
    head = item["id"].ljust(4) + item["title"]
    if len(head) > room:
        head = head[:room - 3] + "..."
    return head.ljust(room) + " " + status


def run_label(run):
    who = "the gate" if run.get("by") == "gate" else "itemized " + run.get("by", "")
    code = "none" if run.get("exit") is None else run["exit"]
    return "exit %s (run by %s)" % (code, who)


def gate_errors(root, since):
    try:
        with open(sp(root, "errors.log"), encoding="utf-8") as f:
            return sum(1 for line in f if line.startswith("== ") and line[3:23] >= since)
    except FileNotFoundError:
        return 0


def render(root, ledger, head="ITEMIZED RECEIPT"):
    if ledger.get("unverified"):
        head += " (UNVERIFIED)"
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    out = [head + stamp.rjust(WIDTH - len(head))]
    for problem in ledger.get("unverified", []):
        out += wrap(problem, "")
    out += wrap("Task: " + (ledger.get("title") or "(no title)"), "")
    out.append("-" * WIDTH)
    for item in ledger["items"]:
        out.append(item_line(item))
        proof = item.get("proof") or {}
        if proof.get("files"):
            out += wrap(", ".join(proof["files"]))
        if proof.get("cmd"):
            out += wrap("$ " + proof["cmd"])
            if item["status"] != "DROPPED":
                out.append("    " + (run_label(proof["last_run"]) if proof.get("last_run") else "not run yet"))
        if proof.get("note"):
            out += wrap("note: " + proof["note"])
        if item.get("reason"):
            out += wrap("reason: " + item["reason"])
        for warning in item.get("warnings", []):
            out += wrap("warning: " + warning)
    out.append("-" * WIDTH)
    count = {s: sum(1 for i in ledger["items"] if i["status"] == s)
             for s in ("VERIFIED", "FILES-ONLY", "DROPPED", "OPEN", "CLAIMED", "FAILED")}
    totals = "%d items   %d verified   %d files-only   %d dropped   %d open" % (
        len(ledger["items"]), count["VERIFIED"], count["FILES-ONLY"], count["DROPPED"], count["OPEN"])
    for s in ("CLAIMED", "FAILED"):
        if count[s]:
            totals += "   %d %s" % (count[s], s.lower())
    out.append(totals)
    out += wrap("Protected files changed: " + (", ".join(protected_changes(root, ledger)) or "none"), "")
    missing = uncovered(task_prompts(root, ledger), [i["quote"] for i in ledger["items"]])
    out.append("Prompt text with no item:" + ("" if missing else " none"))
    for text in missing[:10]:
        out += wrap('"%s"' % text)
    if len(missing) > 10:
        out.append("    and %d more" % (len(missing) - 10))
    errors = gate_errors(root, ledger["started_at"])
    if errors:
        out.append("Gate errors: %d, see .itemized/errors.log" % errors)
    return "\n".join(out)


def write_receipt(root, text):
    ensure_state(root)
    with open(sp(root, "receipt.md"), "w", encoding="utf-8") as f:
        f.write(text + "\n")


# ---------------------------------------------------------------- CLI

def cmd_init(root, args):
    cfg = load_config(root)
    ensure_state(root)
    prompts = read_jsonl(sp(root, "prompts.jsonl"))
    # The newest session seen: the last prompt, or the Bash call that runs this command.
    seen = [p for p in [read_json(sp(root, "session.json"), {})] + prompts[-1:] if p.get("session_id")]
    session = max(seen, key=lambda p: p.get("at", ""))["session_id"] if seen else "manual"
    prev = load_ledger(root, required=False)
    same = prev is not None and prev.get("session_id") == session
    if same and unresolved(prev):
        raise UserError("the ledger for this session still has open items: %s. Prove or drop them first."
                        % ", ".join(i["id"] for i in unresolved(prev)))
    if same:
        start = len(prompts) - 1  # the latest prompt starts the next task
    else:
        start = next((n for n, p in enumerate(prompts) if p.get("session_id") == session), len(prompts))
    ledger = {
        "version": 1,
        "session_id": session,
        "title": args.title,
        "started_at": now(),
        "task_since": prompts[start]["at"] if start < len(prompts) else now(),
        "prompt_start": start,
        "protected_snapshot": protected_snapshot(root, cfg),
        "items": [],
    }
    save_ledger(root, ledger)
    print("Ledger started. %d protected files. Next: itemized add TITLE --quote TEXT"
          % len(ledger["protected_snapshot"]))


def cmd_add(root, args):
    ledger = load_ledger(root)
    quote, warnings = clean_quote(args.quote), []
    if not quote:
        raise UserError("--quote is empty. Quote the user's words for this item.")
    prompts = task_prompts(root, ledger)
    if not prompts:
        warnings.append("quote not checked: no saved prompts")
    elif not any(norm(quote) in norm(p) for p in prompts):
        raise UserError("the quote is not in the user's prompts for this task. Copy the exact words.")
    numbers = [int(i["id"][1:]) for i in ledger["items"]]
    item = {"id": "R%d" % (max(numbers, default=0) + 1), "title": " ".join(args.title.split()),
            "quote": quote, "status": "OPEN"}
    if warnings:
        item["warnings"] = warnings
    ledger["items"].append(item)
    save_ledger(root, ledger)
    print("%s added: %s" % (item["id"], item["title"]))


def cmd_prove(root, args):
    cfg, ledger = load_config(root), load_ledger(root)
    item = find_item(ledger, args.id)
    cmd = (args.cmd or "").strip()
    if not cmd and not (args.files and args.note.strip()):
        raise UserError("give --cmd, or give --files and --note for a proof with no command.")
    if cmd and is_trivial(cmd):
        raise UserError("the proof command proves nothing (true, :, exit, echo, printf). "
                        "Use a test or a real run of the program.")
    if cmd and cfg["mode"] == "strict" and not any(cmd.startswith(p) for p in cfg["verify_commands"]):
        raise UserError("strict mode: the proof command must start with one of verify_commands in "
                        ".itemized.json: %s" % (", ".join(cfg["verify_commands"]) or "(none set)"))
    files = [relpath(root, f, os.getcwd()) for f in args.files]
    changed = task_changed(root, ledger)
    warnings = [w for w in item.get("warnings", []) if w.startswith("quote")]
    if files and not changed:
        warnings.append("files not checked: no changed-file record")
    elif changed:
        warnings += ["not in the changed-file record: " + f for f in files if f not in changed]
    item.update(status="CLAIMED" if cmd else "FILES-ONLY",
                proof={"cmd": cmd, "files": files, "note": args.note.strip()}, warnings=warnings)
    item.pop("reason", None)
    if not warnings:
        del item["warnings"]
    save_ledger(root, ledger)
    print("%s %s." % (item["id"], item["status"]) + "".join("\nwarning: " + w for w in warnings))


def cmd_drop(root, args):
    ledger = load_ledger(root)
    item = find_item(ledger, args.id)
    if not args.reason.strip():
        raise UserError("--reason is empty. Say why the item is dropped.")
    item.update(status="DROPPED", reason=args.reason.strip())
    save_ledger(root, ledger)
    print("%s DROPPED. Tell the user in your final reply." % item["id"])


def cmd_status(root, args):
    ledger = load_ledger(root, required=False)
    if args.json:
        print(json.dumps(ledger, indent=2))
        return 0
    if is_off(root, load_config(root)):
        print("itemized is off for this repository.")
    print(render(root, ledger, "ITEMIZED STATUS") if ledger
          else 'No ledger. Start one with: itemized init --title "short task name"')
    return 0


def cmd_verify(root, args):
    ledger = load_ledger(root, required=not args.ci)
    if ledger is None:
        print("itemized: no ledger, nothing to verify.")
        return 0
    verify(root, load_config(root), ledger, "verify", save=not args.ci)
    if args.json:
        print(json.dumps({"ok": not unresolved(ledger), "items": [
            {"id": i["id"], "status": i["status"], "exit": (i.get("proof") or {}).get("last_run", {}).get("exit")}
            for i in ledger["items"]]}, indent=2))
    else:
        print(render(root, ledger))
    return 1 if unresolved(ledger) else 0


def cmd_receipt(root, args):
    ledger = verify(root, load_config(root), load_ledger(root), "receipt")
    text = render(root, ledger)
    write_receipt(root, text)
    print(text)
    return 1 if unresolved(ledger) else 0


def cmd_pr(root, args):
    print("## itemized receipt\n\n```text\n%s\n```" % render(root, load_ledger(root)))


def cmd_off(root, args):
    set_off(root, True)
    print("itemized is off for this repository. Turn it back on with: itemized on")


def cmd_on(root, args):
    set_off(root, False)
    print("itemized is on.")


def set_off(root, off):
    ensure_state(root)
    if off:
        open(sp(root, "off"), "w").close()
    elif os.path.exists(sp(root, "off")):
        os.remove(sp(root, "off"))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="itemized", description="List every requirement and prove each one.")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init", help="start a ledger for this task")
    p.add_argument("--title", default="")
    p = sub.add_parser("add", help="add an item that quotes the user")
    p.add_argument("title")
    p.add_argument("--quote", required=True)
    p = sub.add_parser("prove", help="record a proof for an item")
    p.add_argument("id")
    p.add_argument("--cmd")
    p.add_argument("--files", nargs="+", default=[])
    p.add_argument("--note", default="")
    p = sub.add_parser("drop", help="drop an item in the open")
    p.add_argument("id")
    p.add_argument("--reason", required=True)
    p = sub.add_parser("status", help="show the ledger")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("verify", help="run every proof again")
    p.add_argument("--ci", action="store_true", help="do not write the ledger, exit 0 if there is none")
    p.add_argument("--json", action="store_true")
    sub.add_parser("receipt", help="run every proof, print and save the receipt")
    sub.add_parser("pr", help="print the receipt as a pull request description")
    sub.add_parser("off", help="turn the hooks off for this repository")
    sub.add_parser("on", help="turn the hooks on again")
    args = ap.parse_args(argv)
    try:
        return globals()["cmd_" + args.command](find_root(os.getcwd()), args) or 0
    except (UserError, ValueError) as e:
        print("itemized: %s" % e, file=sys.stderr)
        return 2


# ---------------------------------------------------------------- hooks

def handle_hook(payload, env=None):
    """Dispatch one hook payload. Return the JSON object to print, or None."""
    env = os.environ if env is None else env
    root = find_root(payload.get("cwd") or os.getcwd())
    event = payload.get("hook_event_name")
    if event == "UserPromptSubmit":
        return on_prompt(root, payload)
    if event == "PreToolUse":
        return on_pre_tool(root, payload, env)
    if event in ("PostToolUse", "PostToolUseFailure"):  # a Bash command that exits non-zero
        return on_post_tool(root, payload)                # fires PostToolUseFailure
    if event == "Stop":
        return on_stop(root, payload, env)
    return None


def on_prompt(root, payload):
    """Recorder. Save the prompt so that quotes and coverage can be checked."""
    ensure_state(root)
    text = payload.get("prompt", "")
    m = re.fullmatch(r"\s*/itemized(?::itemized)?\s+(off|on)\s*", text)
    if m:
        set_off(root, m.group(1) == "off")  # the user's own words: no permission prompt needed
    # Claude Code 2.1.334 also fires UserPromptSubmit for a background task notification and
    # for a subagent's report. Neither is the user's request, so neither is saved (found while
    # dogfooding).
    if text.lstrip().startswith(("/itemized", "<task-notification>", "<agent-message")):
        return None
    append_jsonl(sp(root, "prompts.jsonl"),
                 {"session_id": payload.get("session_id"), "at": now(), "prompt": text})
    return None


def on_post_tool(root, payload):
    """Recorder. Save the paths that a tool changed."""
    tool, inp = payload.get("tool_name"), payload.get("tool_input") or {}
    paths = [relpath(root, p, payload.get("cwd")) for p in edit_paths(tool, inp)]
    if tool == "Bash":
        before = read_json(snapshot_file(root, payload.get("tool_use_id")))
        if before is not None:
            os.remove(snapshot_file(root, payload.get("tool_use_id")))
            after = git_dirty(root) or {}
            paths = [p for p in set(before) | set(after) if before.get(p) != after.get(p)]
    paths = sorted(p for p in paths if not in_state(p))
    if paths:
        ensure_state(root)
        append_jsonl(sp(root, "activity.jsonl"),
                     {"session_id": payload.get("session_id"), "at": now(), "tool": tool, "paths": paths})
    return None


OFF_RE = re.compile(r"itemized(?:\.py)?['\"]?\s+off\b")
STATE_RE = re.compile(r"(?:^|[\s'\"=/])\.itemized(?:/|['\"\s]|$)")
# Commands that write nothing by themselves. Their redirects are checked as write targets.
NO_WRITE = {"cat", "head", "tail", "less", "more", "ls", "grep", "rg", "jq", "wc", "diff", "stat",
            "file", "tree", "echo", "printf"}
WRITES_ALL = {"rm", "mv", "tee", "truncate", "touch", "unlink", "rmdir", "chmod"}
WRITES_LAST = {"cp", "ln", "install"}
GIT_WRITES = {"checkout", "restore", "rm", "mv"}


def edit_paths(tool, inp):
    """Paths that an edit tool writes. Empty for every other tool."""
    if tool == "apply_patch":
        return PATCH_RE.findall(inp.get("command", ""))
    path = inp.get("file_path") or inp.get("notebook_path")
    return [path] if path and tool in EDIT_TOOLS else []


def strongest(decisions):
    """A deny wins over an ask, so that one call cannot hide a ledger write behind a test edit."""
    decisions = [d for d in decisions if d]
    return next((d for d in decisions if d[0] == "deny"), decisions[0] if decisions else None)


def shell_segments(cmd):
    for seg in re.split(r"&&|\|\||[;|\n]", cmd):
        try:
            words = shlex.split(seg)
        except ValueError:
            words = seg.split()
        while words and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]):
            words = words[1:]  # VAR=value prefixes
        if words and words[0] in ("sudo", "command", "env"):
            words = words[1:]
        if words:
            yield seg, words


def shell_write_targets(cmd):
    """Paths that a shell command probably writes. A heuristic: see the ponytail note in guard()."""
    targets = re.findall(r"(?:^|[^<>&\d])\d*&?>>?\|?\s*([^\s;&|<>()]+)", cmd)
    for _, words in shell_segments(cmd):
        name, args = os.path.basename(words[0]), [w for w in words[1:] if not w.startswith("-")]
        flags = [w for w in words[1:] if w.startswith("-")]
        if name in WRITES_ALL:
            targets += args
        elif name in WRITES_LAST and args:
            targets.append(args[-1])
        elif name in ("sed", "perl") and any(f.startswith("-i") or f == "--in-place" for f in flags):
            targets += args
        elif name == "git" and args and args[0] in GIT_WRITES:
            targets += args[1:]
        elif name == "dd":
            targets += [w[3:] for w in words if w.startswith("of=")]
    return [t for t in targets if t and not t.startswith("&") and t != "/dev/null"]


def is_self(root, abspath):
    """True for the installed itemized files, unless this repository is itemized itself."""
    if PACKAGE_ROOT == root:
        return False
    return os.path.realpath(abspath).startswith(SKILL_DIR + os.sep)  # the hook entry is in SKILL_DIR


def protected_reason(root, cfg, ledger, rel):
    if rel in ALWAYS_PROTECTED:
        return ALWAYS_PROTECTED[rel]
    if is_self(root, rel if os.path.isabs(rel) else os.path.join(root, rel)):
        return "it is part of itemized"
    if not matches(rel, cfg["protected"]):
        return None
    if ledger is not None:
        return "it existed when the ledger started" if rel in ledger.get("protected_snapshot", {}) else None
    return "an existing test or CI file" if os.path.exists(os.path.join(root, rel)) else None


ASK_TAIL = "Allow it only if the task asks for this change."
CODEX_TAIL = "Codex hooks cannot ask you first, so the change goes through. The receipt lists it."


def check_write(root, cfg, ledger, rel, how):
    if in_state(rel):
        return ("deny", "itemized: %s is itemized state. Do not write it directly. Use the CLI: "
                        "%s prove|drop|add ..." % (rel, CLI))
    why = protected_reason(root, cfg, ledger, rel)
    if why:
        return ("ask", "itemized: %s wants to change %s, a protected file (%s). An agent that changes "
                       "its own checks can make them pass unfairly. " % (how, rel, why) + ASK_TAIL)
    return None


def guard(root, cfg, tool, inp, cwd):
    """Decide one tool call. Return (decision, reason) or None to let it through.

    ponytail: the shell check is a heuristic. It misses writes from scripts (python -c ...);
    the gate's hash check still lists every changed protected file in the receipt.
    """
    ledger = read_json(sp(root, "ledger.json"))
    if tool in EDIT_TOOLS:
        return strongest(check_write(root, cfg, ledger, relpath(root, p, cwd), "an edit")
                         for p in edit_paths(tool, inp))
    if tool != "Bash":
        return None
    cmd = inp.get("command", "")
    if OFF_RE.search(cmd):
        return ("ask", "itemized: the agent wants to turn itemized off for this repository. "
                       "Allow it only if you asked for that.")
    decisions = [check_write(root, cfg, ledger, relpath(root, t, cwd), "a shell command")
                 for t in shell_write_targets(cmd)]
    for seg, words in shell_segments(cmd):
        if STATE_RE.search(seg) and os.path.basename(words[0]) not in NO_WRITE and "itemized.py" not in seg:
            decisions.append(("deny", "itemized: this command touches .itemized/, which holds the "
                                      "ledger. Use the CLI: %s ..." % CLI))
    return strongest(decisions)


def on_pre_tool(root, payload, env):
    tool = payload.get("tool_name")
    if tool == "Bash":  # recorder: snapshot git status, so that PostToolUse can diff it
        ensure_state(root)
        write_json(sp(root, "session.json"), {"session_id": payload.get("session_id"), "at": now()})
        for name in os.listdir(sp(root, "")):  # a denied call fires no post event: drop its snapshot
            if name.startswith("bash-") and time.time() - os.path.getmtime(sp(root, name)) > 900:
                os.remove(sp(root, name))
        snap = git_dirty(root)
        if snap is not None:
            write_json(snapshot_file(root, payload.get("tool_use_id")), snap)
    cfg = load_config(root)
    if is_off(root, cfg, env):
        return None
    inp = payload.get("tool_input") or {}
    decision = guard(root, cfg, tool, inp, payload.get("cwd"))
    if decision and decision[0] == "ask" and "turn_id" in payload:
        # Codex has no "ask": it marks the hook failed and runs the tool. It shows a
        # systemMessage to the user (https://learn.chatgpt.com/docs/hooks). So a protected file
        # change goes through with a warning, and the gate's hash check lists it in the receipt.
        # Turning itemized off stays with the user, so that call is denied.
        if not (tool == "Bash" and OFF_RE.search(inp.get("command", ""))):
            return {"systemMessage": decision[1].replace(ASK_TAIL, CODEX_TAIL)}
        decision = ("deny", "itemized: only the user can turn itemized off. Ask the user to run "
                            "`%s off` in their own terminal." % CLI)
    if not decision:
        return None
    # "ask" shows the reason to the user, "deny" shows it to Claude (hooks reference, PreToolUse).
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision[0],
                                   "permissionDecisionReason": decision[1]}}


def block_reason(ledger, blocks):
    out = ["itemized: the gate blocked this stop (block %d of %d). For each item below, fix it and "
           "prove it, or drop it in the open with a reason. To ask the user a question, drop the "
           "item with the question as the reason. Then stop again. CLI: %s" % (blocks, MAX_BLOCKS, CLI)]
    for item in unresolved(ledger):
        out.append(item_line(item))
        proof = item.get("proof") or {}
        if item["status"] == "OPEN":
            out.append("    no proof yet: itemized prove %s --cmd CMD --files PATH..." % item["id"])
        if proof.get("cmd"):
            out.append("    $ " + proof["cmd"])
            run = proof.get("last_run") or {}
            out.append("    " + run_label(run) + (", last 20 lines:" if run.get("tail") else ""))
            out += ["    | " + line for line in run.get("tail", "").splitlines()]
    return "\n".join(out)


def on_stop(root, payload, env):
    """Gate. SPEC.md, "Gate logic", steps 1 to 8."""
    if not os.path.isdir(os.path.join(root, STATE)):
        return None
    cfg = load_config(root)
    if is_off(root, cfg, env):  # step 1
        return None
    session = payload.get("session_id")
    gate = read_json(sp(root, "gate.json"), {})
    if gate.get("session_id") != session:
        gate = {"session_id": session, "activity_seen": gate.get("activity_seen", 0)}
    if not payload.get("stop_hook_active"):
        gate["blocks"] = 0
    activity = read_jsonl(sp(root, "activity.jsonl"))
    new = [a for a in activity[gate["activity_seen"]:] if a.get("session_id") == session]
    ledger = read_json(sp(root, "ledger.json"))
    if ledger is not None and ledger.get("session_id") != session and not unresolved(ledger):
        ledger = None  # a finished ledger from another session belongs to another task
    if not new:  # step 2
        write_json(sp(root, "gate.json"), gate)
        return None
    if ledger is None:  # step 3
        if cfg["require_ledger_on_edit"] and not gate.get("no_ledger_blocked"):
            gate["no_ledger_blocked"] = True
            write_json(sp(root, "gate.json"), gate)
            return {"decision": "block", "reason": (
                "itemized: you changed files, but there is no ledger. Run `%s init --title \"short task name\"`, then one "
                "`%s add TITLE --quote TEXT` per requirement in the user's prompts. Prove or drop "
                "each item, then stop again." % (CLI, CLI))}
        gate["activity_seen"] = len(activity)
        write_json(sp(root, "gate.json"), gate)
        return {"systemMessage": "itemized: this session changed files with no ledger. No receipt."}
    verify(root, cfg, ledger, "gate")  # step 4
    problems = unresolved(ledger)
    if problems and gate.get("blocks", 0) < MAX_BLOCKS:  # step 6
        gate["blocks"] = gate.get("blocks", 0) + 1
        write_json(sp(root, "gate.json"), gate)
        return {"decision": "block", "reason": block_reason(ledger, gate["blocks"])}
    if problems:  # step 7: never trap the session
        ledger["unverified"] = ["The gate allowed this stop after %d blocks in a row." % MAX_BLOCKS] + [
            "  %s %s: %s" % (i["id"], i["status"], i["title"]) for i in problems]
        save_ledger(root, ledger)
    gate.update(activity_seen=len(activity), blocks=0)
    write_json(sp(root, "gate.json"), gate)
    text = render(root, ledger)  # steps 5 and 8
    write_receipt(root, text)
    return {"systemMessage": text}


if __name__ == "__main__":
    sys.exit(main())
