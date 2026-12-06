# itemized: product spec (v0.1)

## One line

itemized makes a coding agent list every requirement and prove each one. The agent can stop only after it proves or openly drops every requirement.

## The problem

Coding agents often finish part of a task and report the whole task as done. They drop requirements without a word, or they change a test until it passes. Reviewers then find the gaps late, and review becomes the bottleneck. `RESEARCH.md` has the evidence and the sources.

Tests alone do not fix this. A test suite says nothing about a requirement that has no test. Instructions alone do not fix it either. In one public experiment, agents gamed a text-only "definition of done" in 13 of 30 runs. A hard gate stopped all of them (`RESEARCH.md`, entry E4).

## Who it is for

Developers who use Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, or OpenCode, and who review agent output before they merge it.

## How it works, from the user's side

1. The user gives the agent a task.
2. The agent writes one ledger item per requirement. Each item quotes the user's own words.
3. The agent works. For each item, it records a proof: the command that shows the item works, and the files it changed.
4. If the agent cannot do an item, it drops the item and gives a reason. Dropping in the open is allowed. Dropping in silence is not.
5. When the agent tries to stop, the gate reads the ledger and runs every proof command again. If an item is open or a proof fails, the gate sends the agent back to work with the exact reason.
6. The agent ends with the itemized receipt. The same receipt becomes the pull request description.

## Concepts

- Item: one requirement, with an ID (`R1`, `R2`, ...), a short title, and a quote.
- Quote: the exact words from a user prompt that the item comes from.
- Proof: a command, the files that changed, and an optional note.
- Ledger: the list of items for one task, in `.itemized/ledger.json`.
- Receipt: the plain-text summary of the ledger after the gate runs.
- Gate: the hook that runs at each attempt to stop.
- Guard: the hook that runs before each tool call and protects tests and CI files.
- Protected files: the itemized config, the itemized hooks, and the test and CI files that existed at ledger start.

Item status values:

| Status | Meaning | Who sets it |
|---|---|---|
| `OPEN` | No proof yet | CLI, on `add` |
| `CLAIMED` | Proof recorded, gate has not run it yet | CLI, on `prove` |
| `VERIFIED` | The gate ran the proof command and it exited 0 | Gate only |
| `FILES-ONLY` | Proof has files and a note but no command (for example, a docs change) | CLI, on `prove` without `--cmd` |
| `DROPPED` | The agent gave up on the item and gave a reason | CLI, on `drop` |
| `FAILED` | The gate ran the proof command and it did not exit 0 | Gate only |

The agent can never set `VERIFIED` itself. Only the gate can.

## Components

### 1. The skill: `skills/itemized/SKILL.md`

- Follow the Agent Skills standard (frontmatter `name` and `description`, then the body).
- Trigger: any coding task that changes files, and the command `/itemized`.
- Body: under 150 lines. Steps first, rules second, examples last.
- Steps for the agent:
  1. Before the first edit, run `itemized init`, then one `itemized add` per requirement, each with `--quote`.
  2. If a later user message adds a requirement, add an item for it.
  3. After each item works, run `itemized prove` with the narrowest command that shows it works.
  4. If an item cannot be done, run `itemized drop` with the reason. Tell the user in the final reply.
  5. End every task with the output of `itemized receipt`.
- Rules for the agent:
  - Never edit an existing test to make it pass unless an item asks for that change. Ask the user first.
  - Never claim that an item works without a proof.
  - Prefer a real test or a real run of the program over `grep` or `cat` as a proof.
  - Proof commands must be repeatable and must not change files.
- Sub-commands: `/itemized` (status), `/itemized receipt`, `/itemized pr` (pull request text), `/itemized off`, `/itemized on`.

### 2. The CLI: `skills/itemized/scripts/itemized.py`

The CLI lives inside the skill folder, so that every install method ships it. The agent calls it through the shell. The hooks import it.

| Command | What it does |
|---|---|
| `itemized init [--title TEXT]` | Start a ledger for this session. Snapshot hashes of protected files. |
| `itemized add TITLE --quote TEXT` | Add an item. The quote must appear in the saved prompts for this session, or the command fails. |
| `itemized prove ID --cmd CMD --files PATH... [--note TEXT]` | Record a proof. Status becomes `CLAIMED`. |
| `itemized prove ID --files PATH... --note TEXT` | Record a proof with no command. Status becomes `FILES-ONLY`. |
| `itemized drop ID --reason TEXT` | Drop an item in the open. |
| `itemized status [--json]` | Show the ledger. |
| `itemized verify [--ci] [--json]` | Run every proof command again and update statuses. Exit 1 while any item is `OPEN`, `CLAIMED`, or `FAILED`. Otherwise exit 0. |
| `itemized receipt` | Print the receipt and write `.itemized/receipt.md`. |
| `itemized pr` | Print the receipt as a pull request description. |
| `itemized off` / `itemized on` | Turn the hooks off or on for this repository. |

Rules for proof commands:

- Reject trivial commands such as `true`, `:`, `exit 0`, `echo ...`, and `printf ...`.
- Each listed file must appear in the session's changed-file record, or the CLI warns and the receipt shows the warning.
- In strict mode, a proof command must start with one of the prefixes in `verify_commands` in the config.

Ledger file `.itemized/ledger.json`. This is a starting schema. If a test shows a gap, improve it.

```json
{
  "version": 1,
  "session_id": "string from the hook payload",
  "title": "Add a dry-run flag to sync",
  "started_at": "2026-12-06T16:10:00Z",
  "protected_snapshot": {"tests/test_sync.py": "sha256..."},
  "items": [
    {
      "id": "R1",
      "title": "Add --dry-run to the sync command",
      "quote": "add a --dry-run flag to sync",
      "status": "VERIFIED",
      "proof": {
        "cmd": "python3 -m pytest tests/test_sync.py -k dry_run",
        "files": ["src/sync.py", "tests/test_sync.py"],
        "note": "",
        "last_run": {"exit": 0, "at": "2026-12-06T16:40:00Z", "tail": "1 passed"}
      }
    }
  ]
}
```

Receipt format (plain text, monospace, under 80 columns):

```
ITEMIZED RECEIPT                         2026-12-06 16:41
Task: Add a dry-run flag to sync
---------------------------------------------------------
R1  Add --dry-run to the sync command          VERIFIED
    src/sync.py, tests/test_sync.py
    $ python3 -m pytest tests/test_sync.py -k dry_run
    exit 0 (run by the gate)
R2  Warn when the config file is missing       VERIFIED
    ...
R3  Update the usage section of the README     DROPPED
    reason: the README is generated from docs/usage.md
---------------------------------------------------------
3 items   2 verified   0 files-only   1 dropped   0 open
Protected files changed: none
Prompt text with no item: none
```

If the gate allowed a stop with problems (see the loop guard below), the first line reads `ITEMIZED RECEIPT (UNVERIFIED)`, and the problems follow the header.

"Prompt text with no item" lists each sentence of the saved user prompts that no item quotes. This makes a silent drop at the planning step visible to the reviewer.

### 3. The hooks (Claude Code first)

Read the current Claude Code hooks reference before you build these. Record a real payload per event into `tests/fixtures/`.

| Event | Hook | Behavior |
|---|---|---|
| `UserPromptSubmit` | recorder | Append the prompt text to `.itemized/prompts.jsonl` for this session. |
| `PostToolUse` | recorder | Record changed paths (edit and write tools, and shell commands) to `.itemized/activity.jsonl`. |
| `PreToolUse` | guard | Edit or write on a protected file: return the "ask" decision, so that the user sees a permission prompt with the reason. Shell commands that write to protected files: same. Direct writes to `.itemized/ledger.json`: deny, and tell the agent to use the CLI. |
| `Stop` | gate | See below. |

Gate logic:

1. If itemized is off, allow.
2. If the session changed no files, allow.
3. If the session changed files and there is no ledger, block once. The reason tells the agent to build the ledger from the user's prompts.
4. Otherwise run `itemized verify`. Remove duplicate commands. Use a timeout per command (default 120 seconds) and a total budget (default 600 seconds).
5. If every item is `VERIFIED`, `FILES-ONLY`, or `DROPPED`, allow. Print the receipt.
6. If not, block. The reason names each failing item, the command, and the last 20 lines of its output.
7. Loop guard: read the `stop_hook_active` field. After 3 blocks in a row, allow the stop and mark the receipt `UNVERIFIED`, with the reasons. Never trap the session.
8. In every case, compare protected file hashes with the snapshot. List each changed protected file in the receipt.

Other agents:

- Codex: if Codex CLI has lifecycle hooks that match these events, ship the same scripts with an adapter. If it does not, document soft mode for Codex.
- Everyone else: soft mode (the skill, or `AGENTS.md`) plus `itemized verify --ci` as a git pre-push hook or a CI step. Document both.

### 4. Modes and config

Config file: `.itemized.json` in the repository root. It is optional. Users can commit it.

```json
{
  "mode": "gate",
  "require_ledger_on_edit": true,
  "protected": ["tests/**", "test/**", "**/*_test.*", "**/*.test.*", "**/*.spec.*",
                "**/test_*.py", ".github/workflows/**", ".gitlab-ci.yml", ".circleci/**"],
  "verify_commands": [],
  "timeout_seconds": 120,
  "budget_seconds": 600
}
```

- `soft`: skill only. No blocking.
- `gate` (default): the guard asks, and the gate blocks.
- `strict`: like `gate`, and proof commands must match `verify_commands`.

### 5. Packaging and install

All of these must work, and each one gets a test in a clean temporary folder:

```
claude plugin marketplace add mishrakushal/itemized
claude plugin install itemized@itemized
```

```
npx skills add mishrakushal/itemized
```

- Claude Code plugin files: `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Hooks use `${CLAUDE_PLUGIN_ROOT}`. Read the current plugin docs for the exact schema.
- `AGENTS.md`: a compact version of the skill (under 40 lines) for agents that read a rules file.
- `docs/install.md`: one section per agent, plus uninstall steps.

### 6. Site

See `BRAND.md`. Static files in `site/`, deployed by `.github/workflows/pages.yml`.

### 7. Benchmark

See `BENCHMARK.md`. Code in `bench/`.

## Non-goals for v0.1

- No network calls, no telemetry, no accounts.
- No model calls inside hooks.
- Not a code reviewer, not a test generator, and not a spec framework.
- No Windows-native support in v0.1. WSL works. Document this.

## Acceptance criteria for v0.1

1. A fake "done" is blocked. In a demo repository, an agent claims a task is done while one item has no proof. The gate blocks and names the item.
2. A failing proof is blocked. A proof command that exits non-zero leads to a block with the command output tail.
3. A real finish is allowed, and the receipt shows every item as `VERIFIED`, `FILES-ONLY`, or `DROPPED`.
4. An edit to an existing test file triggers a permission prompt with a clear reason.
5. A direct write to the ledger is denied.
6. The loop guard allows a stop after 3 blocks in a row and marks the receipt `UNVERIFIED`.
7. An internal hook error never blocks the session. It logs to `.itemized/errors.log`.
8. "Prompt text with no item" lists a prompt sentence that no item quotes.
9. `/itemized off` and `ITEMIZED_OFF=1` turn off all blocking.
10. Hook overhead on the fast path (no proof re-runs) stays under 200 milliseconds per call.
11. The unit test suite passes on Python 3.9 and 3.13, on Ubuntu and macOS, in GitHub Actions.
12. The Claude Code plugin install and the `npx skills add` install both work in a clean folder.
13. `SKILL.md` is under 150 lines and `AGENTS.md` is under 40 lines.

## Release

- License: MIT. Use the name from `gh api user --jq .name` as the copyright holder. If it is empty, use `mishrakushal`.
- Tag `v0.1.0`. Write release notes in plain English. Keep `CHANGELOG.md`.
- README order: one line, the example receipt, install (three commands), how it works (diagram), modes, FAQ, benchmark (only real numbers), related projects.
