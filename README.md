# itemized

Your agent's work, itemized. No line item, no done.

itemized makes a coding agent list every requirement from your prompt and attach proof to each one. Until every item has proof, the agent cannot say "done".

## Example receipt

This is a real receipt from an install test on 2026-12-07: Claude Code 2.1.334, model `claude-haiku-5-5`, itemized installed with `npx skills`. The prompt asked for `greet.py` and a short README. Then it said "Then you are done." That sentence asks for nothing, so no item quotes it. The receipt lists it.

```text
ITEMIZED RECEIPT                     2026-12-07 17:00 UTC
Task: (no title)
---------------------------------------------------------
R1  greet.py with greet(name) returning 'hell... VERIFIED
    greet.py
    $ python3 -c "import sys; sys.path.insert(0,'.'); import greet; assert
      greet.greet('Ana') == 'hello Ana'"
    exit 0 (run by the gate)
    note: greet.py defines greet(name) returning 'hello ' + name; check
      passes
R2  Short README.md saying what greet does       VERIFIED
    README.md
    $ grep -q 'greet' README.md && test $(wc -w < README.md) -lt 60
    exit 0 (run by the gate)
    note: README mentions greet and is under 60 words
---------------------------------------------------------
2 items   2 verified   0 files-only   0 dropped   0 open
Protected files changed: none
Prompt text with no item:
    "Then you are done."
```

## Install

Claude Code plugin, with the hooks:

```
claude plugin marketplace add mishrakushal/itemized
claude plugin install itemized@itemized
```

Any agent that `npx skills` supports, as a skill:

```
npx skills add mishrakushal/itemized
```

The skill alone runs in soft mode, which means that nothing blocks the agent. [docs/install.md](docs/install.md) shows how to add the hooks for Claude Code and Codex. It also shows a git pre-push check for other agents, and how to uninstall. itemized needs Python 3.9 or later and git, on macOS, Linux, or WSL.

## How it works

The ledger is a list of items in `.itemized/ledger.json`. An item is one requirement, with an ID (R1, R2, ...) and a quote of your exact words. A proof is a command that shows the item works, plus the files that changed. The agent writes the ledger only through the itemized CLI.

Three hooks keep the agent to it:

1. The recorder saves each prompt and each changed file. A quote must come from a saved prompt.
2. The guard runs before each edit and shell command. It asks you before the agent changes an existing test or CI file. It denies direct writes to the ledger.
3. When the agent tries to stop, the gate runs every proof command again. While an item is open or a proof fails, it blocks the stop and names the item. After 3 blocks in a row, it lets the agent stop and marks the receipt `UNVERIFIED`.

At the end, the receipt shows each item with its status: `VERIFIED`, `FILES-ONLY` (files and a note, no command), `DROPPED` (given up in the open, with a reason), `OPEN`, or `FAILED`.

## Modes

Set the mode in `.itemized.json` in the repository root. The file is optional.

- `gate` (default): the guard asks, and the gate blocks.
- `soft`: the skill only. Nothing blocks.
- `strict`: like `gate`, and each proof command must start with one of the `verify_commands` in `.itemized.json`.

To turn itemized off, type `/itemized:itemized off` (plugin) or `/itemized off` (skill), or set `ITEMIZED_OFF=1`.

## Use cases

itemized 0.1 handles these situations. Each one also says where itemized stops.

### A ticket with many small asks

A ticket asks for a flag, a warning message, a log line, and a README update. The agent adds one item for each request, with your words as the quote. Each item needs its own proof, so a passing test for the flag does not cover the README. If a sentence in your prompt has no item, the receipt lists it under "Prompt text with no item".

Limit: the agent writes the items. The check matches text and does not read meaning. If item quotes match half of a sentence or more, the sentence counts as covered. The gate does not block on prompt text with no item. It only lists it.

### A refactor that must leave the tests alone

You ask for a refactor, and the existing tests must pass unchanged. The guard protects each test or CI file that was in the repository at the start of the ledger. Before the agent changes one, the guard asks you. New test files stay writable, so the agent can still add tests. The receipt lists every protected file that changed, so a reviewer can read those changes first. The `protected` patterns in `.itemized.json` set which files count.

Limit: the guard reads shell commands with simple rules. A write through a script, such as `python3 -c`, can get past it, but the receipt still lists the file. Codex hooks cannot ask, so in Codex the change goes through with a warning. In `claude -p` runs, the question becomes a denial.

### A receipt for the reviewer

Before you open a pull request, type `/itemized:itemized pr` (plugin) or `/itemized pr` (skill). The agent prints the receipt as a pull request description: a heading and the receipt in a text block. The reviewer sees each item with its proof command and exit code, each dropped item with its reason, and the protected files that changed. The reviewer can copy any proof command and run it again.

Limit: `itemized pr` prints the ledger as it is and does not run the proofs again. Use it after the gate allows the stop, or after `itemized receipt`. The ledger stays in `.itemized/` on your machine, so the reviewer gets the text, not the gate.

### Codex or Cursor, with a pre-push check

In Codex, the itemized hooks run from `.codex/hooks.json` after you trust them. In Cursor and other agents, itemized runs in soft mode: the agent follows the rules, and nothing blocks it. In both cases, a git pre-push hook can run `itemized.py verify --ci`. It runs every proof command again, and git stops the push while an item is not done. [docs/install.md](docs/install.md) shows the hook.

Limit: the Codex hooks follow the Codex documentation, but this repository did not test them in a live Codex session. This repository also has no record of a live Cursor test. If the agent never started a ledger, the pre-push check finds none and lets the push through. A CI job sees no ledger either, because git ignores `.itemized/`.

### Follow-up prompts

You send a second message, for example "Also add a --verbose flag." The recorder saves it, and the receipt checks it together with the first prompt. If the agent adds an item for it, that item needs a proof like the others. If the agent does not, the receipt lists the sentence under "Prompt text with no item". If the new message starts a new task, the agent must prove or drop each open item before it can start a new ledger.

Limit: the same text match applies. The receipt also lists text that asks for nothing, such as "Then you are done." in the example receipt above. In Claude Code, the recorder can save a background-task notice like a prompt, and the receipt then lists it.

### A question only you can answer

The agent reaches a choice that only you can make, for example which file is the source of a generated README. It drops the item, with the question as the reason. A dropped item does not block the stop, so the agent can end its turn and ask you. The receipt shows the item as `DROPPED`, with the question. When the gate blocks a stop, its message tells the agent about this option.

Limit: the gate cannot tell a real question from an excuse. A drop always needs a reason, and the receipt shows it, so you judge it.

## FAQ

How is this different from TDD Guard?
TDD Guard blocks implementation without a failing test. itemized checks every requirement in the prompt, including ones that have no test, such as docs or messages.

Does it work with ponytail and caveman?
Yes. They change how the agent writes code and text. itemized checks what the agent claims to have done.

What does it cost in tokens and time?
Not measured yet. The benchmark below will measure it.

How do I turn it off?
Type `/itemized:itemized off`, or set `ITEMIZED_OFF=1` before you start the agent. See [docs/install.md](docs/install.md).

Does it send data anywhere?
No. The hooks and the CLI make no network calls and no model calls, and they collect no telemetry. All state stays in `.itemized/` in your repository.

## Benchmark

Benchmark in progress. This README shows no numbers about itemized until the benchmark runs. The method will be published with the results.

## Related projects

itemized works next to these projects. It does not replace them.

- [TDD Guard](https://github.com/nizos/tdd-guard): blocks implementation without a failing test.
- [ponytail](https://github.com/DietrichGebert/ponytail): makes agents write less code. itemized proves what was written.
- [caveman](https://github.com/JuliusBrussee/caveman): makes agents use fewer tokens.
- [Impeccable](https://impeccable.style/): design rules for agents.

## License

MIT. See [LICENSE](LICENSE).
