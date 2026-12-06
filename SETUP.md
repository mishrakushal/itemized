# Set up the itemized project

This pack starts the itemized project in an empty folder. Claude Code builds the rest.

## What is in the pack

| File | Purpose |
|---|---|
| `KICKOFF.md` | The first message to paste into Claude Code |
| `CLAUDE.md` | Project rules that Claude Code reads in every session |
| `docs/brief/SPEC.md` | What to build, and the acceptance criteria |
| `docs/brief/RESEARCH.md` | The evidence and the sources |
| `docs/brief/BRAND.md` | The locked palette, type, voice, and site plan |
| `docs/brief/BENCHMARK.md` | How to measure the skill, and the honesty rules |
| `design/diagram-profile-itemized.md` | The Diagram Design profile with the locked palette |
| `.diagram-design` | Tells Diagram Design to use the `itemized` profile in this folder |
| `scripts/bootstrap.sh` | Checks your tools and GitHub login, then installs Impeccable and Diagram Design |
| `.github/workflows/pages.yml` | Deploys `site/` to GitHub Pages |
| `.gitignore` | Keeps local agent settings and secrets out of git |

## Before you start

You need git, the GitHub CLI (`gh`), Python 3.9 or later, Node.js with `npx`, and Claude Code.

The GitHub CLI must have the account `mishrakushal` logged in. If you are not sure, run `gh auth status`.

## Steps

1. Unzip the pack. You get a folder named `itemized`.
2. Open a terminal in that folder.
3. Run the bootstrap script:

   ```
   bash scripts/bootstrap.sh
   ```

4. Start Claude Code in the same folder:

   ```
   claude
   ```

5. If the script printed "ACTION NEEDED", run the two `/plugin` commands that it printed. Then exit Claude Code and start it again, so that it loads the plugin.
6. Paste the full text of `KICKOFF.md` as your first message.

## What happens next

Claude Code works in phases and stops at four checkpoints:

- A: it reports the repository URL and the GitHub Pages URL, then continues.
- B: it stops after the core skill and hooks work, and shows you a demo.
- C: it stops after the site is live, and sends screenshots.
- D: it stops after a small pilot benchmark, before the full run costs money.

At checkpoints B, C, and D, reply with your feedback or "go ahead".
