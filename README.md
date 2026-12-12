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

Benchmark in progress. This README shows no numbers about itemized until the benchmark in [docs/brief/BENCHMARK.md](docs/brief/BENCHMARK.md) runs.

## Related projects

itemized works next to these projects. It does not replace them.

- [TDD Guard](https://github.com/nizos/tdd-guard): blocks implementation without a failing test.
- [ponytail](https://github.com/DietrichGebert/ponytail): makes agents write less code. itemized proves what was written.
- [caveman](https://github.com/JuliusBrussee/caveman): makes agents use fewer tokens.
- [Impeccable](https://impeccable.style/): design rules for agents.

## License

MIT. See [LICENSE](LICENSE).
