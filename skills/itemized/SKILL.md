---
name: itemized
description: Keep a ledger for a coding task. List every requirement as an item that quotes the user, prove each item with a command, and end with a receipt. Use for any task that changes files, and for /itemized (status, receipt, pr, off, on).
argument-hint: "[receipt | pr | off | on]"
---

# itemized

itemized keeps a ledger of the task. An item is one requirement, with an ID (R1, R2, ...),
a short title, and a quote. A quote is the user's exact words. A proof is a command that
shows the item works, plus the files that changed. When you stop, a gate (a hook) runs every
proof command again. If an item is open or a proof fails, the gate sends you back with the
reason.

In this file, `itemized` means this command:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/itemized.py"
```

If `${CLAUDE_SKILL_DIR}` is not filled in, use the `scripts/itemized.py` file next to this file.

## If the user typed /itemized

Do only this, then stop. Arguments: $ARGUMENTS

- No argument: run `itemized status` and show the output.
- `receipt`: run `itemized receipt` and show the output.
- `pr`: run `itemized pr` and show the output, ready to paste into a pull request.
- `off`: run `itemized off`. The hooks stop blocking in this repository.
- `on`: run `itemized on`.

## Steps for every task that changes files

1. Before your first edit, start the ledger: `itemized init --title "short task name"`.
2. Add one item per requirement, with the user's words as the quote:
   `itemized add "Warn on a missing config" --quote "if the config file is missing, print a warning"`.
   Copy the quote from the user's prompt. A prompt with three requests gets three items.
   Include the small ones: docs, messages, edge cases, "keep X working".
3. If a later user message adds a requirement, add an item for it. If it starts a new task,
   run `itemized init` again.
4. After each item works, prove it with the narrowest command that shows it works:
   `itemized prove R1 --cmd "python3 -m pytest tests/test_sync.py -k dry_run" --files src/sync.py`.
   The status becomes CLAIMED. Only the gate can set VERIFIED.
5. If a change has no command to run (for example, docs), give files and a note:
   `itemized prove R3 --files README.md --note "usage section shows --dry-run"`.
   The status becomes FILES-ONLY.
6. If you cannot do an item, drop it in the open: `itemized drop R2 --reason "..."`.
   Say so in your final reply. To ask the user a question, drop the item with the question
   as the reason.
7. End the task with `itemized receipt`. Put its output in your final reply as a text block.

If the gate blocks your stop, read the reason. It names each item that is not done, and it
shows the last 20 lines of each failing command. Fix the item and prove it again, or drop it.
Then stop again. After 3 blocks in a row the gate lets you stop, and the receipt says
UNVERIFIED.

If no hooks run in this agent, `itemized receipt` still runs every proof command, and
`itemized verify` exits 1 while an item is not done.

## Rules

- Never edit an existing test to make it pass, unless an item asks for that change. If you
  must change one, ask the user first. When you can, put a new test in a new test file.
- Never claim that an item works without a proof.
- Prefer a real test or a real run of the program over `grep` or `cat` as a proof. The CLI
  rejects `true`, `:`, `exit 0`, `echo ...` and `printf ...`.
- Proof commands must be repeatable and must not change files. The gate runs each one
  again, with a time limit (120 seconds by default).
- List only files that you changed in this task. The CLI warns about other files, and the
  receipt shows the warning.
- Do not write files in `.itemized/`. Use the CLI. The guard hook denies direct writes.
- Do not turn itemized off unless the user asks for it.

Status values:

- OPEN: no proof yet.
- CLAIMED: a proof is recorded, and the gate did not run it yet.
- VERIFIED: the gate ran the command, and it exited 0.
- FAILED: the gate ran the command, and it did not exit 0.
- FILES-ONLY: files and a note, with no command.
- DROPPED: given up in the open, with a reason.

## Example

The user writes: "Add a --dry-run flag to sync. If the config file is missing, print a
warning. Update the README usage section."

```
itemized init --title "sync dry run"
itemized add "Add --dry-run to sync" --quote "Add a --dry-run flag to sync"
itemized add "Warn on a missing config" --quote "If the config file is missing, print a warning"
itemized add "Update the README usage section" --quote "Update the README usage section"
```

Work on R1. Add a test in a new function, then:

```
itemized prove R1 --cmd "python3 -m pytest tests/test_sync.py -k dry_run" --files src/sync.py tests/test_sync.py
```

Work on R2 and prove it the same way. R3: the README is generated from `docs/usage.md`:

```
itemized drop R3 --reason "README is generated from docs/usage.md. Should I edit that file?"
itemized receipt
```

Final reply: say what changed, say that R3 was dropped and why, then paste the receipt.
