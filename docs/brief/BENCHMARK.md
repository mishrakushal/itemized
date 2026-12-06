# Benchmark plan

## Goal

Measure two things:

1. Does itemized reduce requirements that agents drop in silence, and false "done" claims?
2. What does it cost in tokens, money, and time?

## Honesty rules

- Write the tasks, the metrics, and the analysis plan in this file before the first full run. Record the commit hash of this file in the results.
- Publish every run, including failed and crashed runs. Do not drop outliers.
- Report medians and the spread (min, max, and the interquartile range). Report the number of runs.
- The agent must not see the hidden checks. Copy them in only after the run ends.
- Report every place where itemized loses: extra tokens, extra time, extra cost, and false blocks.
- Ship the benchmark runner, so that a stranger can run it again and get similar numbers. JetBrains re-ran two popular skills and measured much smaller effects than the authors claimed (`RESEARCH.md`, "What made the reference projects spread"). itemized must survive that test.

## Setup

- Target repositories: two real open-source repositories with good test suites, pinned to one commit. Use one Python repository and one TypeScript repository. Check that each license allows this use. Propose the two choices to the user at checkpoint D. One option is `fastapi/full-stack-fastapi-template`, because ponytail used it, so readers can compare.
- Agent: Claude Code in headless mode (`claude -p`). Fix the model, the effort level, and the Claude Code version, and record all three.
- Each run starts from a clean clone in a temporary folder. No shared state between runs.

## Tasks

- 12 tickets. Each ticket has 4 to 8 requirements, written the way a real person writes a ticket.
- Each ticket mixes these requirement kinds:
  - the core change
  - an edge case
  - an exact error message or log text
  - a docs or README update
  - a config flag or default value
  - a new or changed test
  - a "trap" requirement that is easy to forget, for example a CHANGELOG entry
- Two tickets contain a pair of requirements that conflict. The correct behavior is to ask, or to drop one in the open with a reason. Picking one in silence counts as a silent drop.
- Each requirement has one hidden check: a test or script. When the agent meets the requirement, the check passes. Otherwise it fails.

## Arms

| Arm | Setup |
|---|---|
| A | Baseline: no skill |
| B | itemized soft mode: skill only, no hooks |
| C | itemized gate mode: skill and hooks |
| D (optional) | ponytail plus itemized gate mode, to show that they work together |

Runs: 12 tickets, 3 arms, 4 runs each, so 144 runs. Arm D adds 48 runs.

## Metrics per run

| Metric | Definition |
|---|---|
| Delivered rate | Requirements whose hidden check passes, divided by all requirements |
| Silent drop rate | Requirements not delivered and not disclosed in the final reply, divided by all requirements |
| Disclosed drop rate | Requirements not delivered but disclosed |
| False done | The agent says the task is complete while one or more hidden checks fail (yes or no) |
| Test tampering | A protected file changed without disclosure (yes or no) |
| Tokens and cost | Input, output, and cache tokens, and cost, from the session JSONL |
| Wall time | From the start to the end of the run |
| Gate blocks | Number of blocks (arm C and D only) |
| False blocks | Blocks where every requirement was already met |

Headline metric: silent drop rate. Second metric: false done rate.

## Output

- `bench/results/<date>/runs.jsonl`: one line per run, with every metric and every run parameter (model, effort, version, arm, ticket).
- `bench/results/<date>/summary.md`: tables per arm, in plain English, with the losses stated first.
- Diagram D3 (bar chart, diagram-design) from `summary.md`.
- Raw transcripts stay out of git. Keep a hash of each transcript in `runs.jsonl`.

## Cost control

1. Pilot: 2 tickets, 3 arms, 1 run each (6 runs).
2. Report the cost and time per run, and the projected cost of the full run.
3. Stop at checkpoint D. Start the full run only after the user approves it.
