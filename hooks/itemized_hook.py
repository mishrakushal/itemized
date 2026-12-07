#!/usr/bin/env python3
"""itemized hook entry for every event: UserPromptSubmit, PreToolUse, PostToolUse, Stop.

Reads one payload on stdin and prints one JSON object or nothing. Exit code is always 0.
A hook must never trap the user: on any internal error it prints a one-line warning,
writes the traceback to .itemized/errors.log, and lets the session continue.
Formats: https://code.claude.com/docs/en/hooks
"""
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "skills", "itemized", "scripts"))


def log_error(payload):
    try:
        import itemized
        root = itemized.find_root(payload.get("cwd") or os.getcwd())
        itemized.ensure_state(root)
        with open(itemized.sp(root, "errors.log"), "a", encoding="utf-8") as f:
            f.write("== %s %s\n%s\n" % (itemized.now(), payload.get("hook_event_name", "?"),
                                        traceback.format_exc()))
    except Exception:
        pass


def main():
    payload = {}
    try:
        payload = json.loads(sys.stdin.read())
        import itemized
        out = itemized.handle_hook(payload)
    except Exception as e:
        log_error(payload)
        msg = "itemized: hook error (%s). The session continues. Details: .itemized/errors.log" % type(e).__name__
        print(msg, file=sys.stderr)
        out = {"systemMessage": msg}
    if out:
        sys.stdout.write(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
