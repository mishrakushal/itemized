# itemized

Keep a ledger for every task that changes files. An item is one requirement from the user, with an
ID (R1, R2, ...) and a quote of the user's exact words. A proof is a command that shows the item works.

In this file, `itemized` means `python3 .agents/skills/itemized/scripts/itemized.py`. If the
itemized skill folder is in another place, use the `scripts/itemized.py` file in that folder.

## Steps

1. Before the first edit, run `itemized init --title "short task name"`.
2. Add one item per requirement. Copy the quote from the user's prompt:
   `itemized add "Warn on a missing config" --quote "if the config file is missing, print a warning"`.
   Include the small requests too: docs, messages, edge cases, "keep X working".
3. If a later message adds a requirement, add an item. If it starts a new task, run `itemized init` again.
4. After an item works, prove it with the narrowest command that shows it:
   `itemized prove R1 --cmd "python3 -m pytest tests/test_sync.py -k dry_run" --files src/sync.py`.
5. If a change has no command to run (for example, docs), give the files and a note:
   `itemized prove R3 --files README.md --note "usage section shows --dry-run"`.
6. If you cannot do an item, drop it in the open: `itemized drop R2 --reason "..."`.
   Say so in the final reply. To ask the user a question, drop the item with the question as the reason.
7. Before you say that the task is done, run `itemized verify`. It runs every proof again and
   exits 1 while an item is not done. Fix or drop each item that it names, then run it again.
8. End with `itemized receipt`. Put its output in the final reply as a text block.

## Rules

- Never edit an existing test to make it pass, unless an item asks for that change. Ask the user first.
- Never claim that an item works without a proof. Prefer a real test or a real run over `grep` or `cat`.
- Proof commands must be repeatable and must not change files.
- Do not write files in `.itemized/`. Use the CLI.
- Do not turn itemized off unless the user asks for it.
