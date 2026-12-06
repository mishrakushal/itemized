# itemized

itemized is an open-source agent skill with enforcement hooks. It makes a coding agent list every requirement and attach proof to each one. It also stops the agent from saying "done" while any requirement has no proof.

- Tagline: Your agent's work, itemized.
- Second line: No line item, no done.
- Owner: GitHub user `mishrakushal`
- Repository: https://github.com/mishrakushal/itemized
- Site (GitHub Pages): https://mishrakushal.github.io/itemized/

## Read these first

Read all four briefs before you write code. They are the source of truth.

- `docs/brief/SPEC.md`: what to build, and the acceptance criteria.
- `docs/brief/RESEARCH.md`: the evidence. Every public claim must trace to an entry here.
- `docs/brief/BRAND.md`: the locked palette, type, voice, and site plan.
- `docs/brief/BENCHMARK.md`: how to measure the skill, and the honesty rules.

If two briefs disagree, stop and ask the user. Do not pick one silently.

## Git and GitHub

- Use the GitHub account `mishrakushal` for every git and gh operation.
- Before each push, run `gh auth status`. Make sure that the active account for github.com is `mishrakushal`. If it is not, run `gh auth switch --hostname github.com --user mishrakushal`. If that account is not logged in, stop and ask the user to run `gh auth login`.
- Never ask for, read, print, or store a token, password, or SSH key.
- Commit with the repository-local identity that `scripts/bootstrap.sh` set. Make sure that `git config user.email` ends in `@users.noreply.github.com` before the first commit.
- Phase 0 work goes straight to `main`. After Phase 0, use one branch per phase and open a pull request with `gh pr create`. Merge only after the user approves.
- Never force-push to `main`. Never rewrite published history.
- Never commit `.claude/settings.local.json`, `.env` files, or the `.itemized/` scratch folder.
- Write commit messages in the imperative mood, with a subject under 72 characters.

## Target repository layout

```
.claude-plugin/          plugin.json and marketplace.json (Claude Code plugin)
skills/itemized/         the skill: SKILL.md, reference/, scripts/itemized.py
hooks/                   hook entry points and hooks.json
AGENTS.md                compact rules for agents that read a rules file
bench/                   benchmark harness, tasks, hidden checks, results
site/                    GitHub Pages site (static, no build step)
design/                  diagram sources and the diagram-design profile
docs/                    user docs (install, modes, FAQ) and docs/brief/
tests/                   unittest suites and recorded hook payload fixtures
scripts/                 maintenance scripts (bootstrap.sh)
```

## Engineering rules

- Hooks and the CLI use Python 3.9 or later and the standard library only. No runtime dependencies.
- Hooks are deterministic. No model calls, no network calls, no telemetry, ever.
- Tests use `python3 -m unittest`. Run the full suite before each commit.
- Each hook behavior has a test that feeds a recorded payload fixture from `tests/fixtures/`.
- Read the current Claude Code hooks reference (https://code.claude.com/docs) before you write a hook. Do not guess field names, exit codes, or output formats. Record one real payload per event into `tests/fixtures/` and cite the doc page in a comment.
- A hook must never trap the user. If a hook hits an internal error, it prints a one-line warning, writes the details to `.itemized/errors.log`, and lets the session continue. The receipt then says that the gate had an error.
- The user can always turn itemized off with `/itemized off` or the environment variable `ITEMIZED_OFF=1`.
- Keep `SKILL.md` under 150 lines. Skill text costs tokens on every task, so every line must earn its place.

## Design rules (site)

- Use the Impeccable skill (`/impeccable`) for all design work in `site/`.
- The color palette in `docs/brief/BRAND.md` is locked. Do not add, remove, or change a color. If Impeccable proposes other colors, keep the locked palette and apply the rest of its advice.
- The page background is `--paper` (`#F4EDE0`, light beige) on every page.
- Before each deploy, run `/impeccable critique` and `/impeccable audit` on the changed pages. Fix every high-severity finding.
- The site makes no third-party requests: self-host fonts, no analytics, no CDNs, no embeds.
- The site is static HTML and CSS in `site/`. JavaScript is optional and the content must be readable without it.
- Use relative URLs. The site is served under `/itemized/`.

## Diagram rules

- Draw every diagram with the diagram-design skill. Do not hand-write SVG diagrams and do not use Mermaid on the site.
- The project marker `.diagram-design` selects the profile `itemized`. The profile lives at `~/.diagram-design/profiles/itemized.md`. Its source copy is `design/diagram-profile-itemized.md`. If you change one, copy it over the other.
- Keep diagram sources in `design/diagrams/*.html`.
- Export with `/diagram-design:export-diagram design/diagrams/<name>.html --svg-only` and put the SVG in `site/assets/diagrams/`.
- Run the diagram-design self check on each diagram before you commit it.

## Writing rules (README, docs, site copy, release notes)

- Write plain English for a reader who is smart but busy and maybe not a native speaker.
- Use short sentences, active voice, and simple tenses. Put a condition before the instruction: "If the gate blocks, read the reason."
- Define each concept term at its first use, in a few words.
- State facts, not importance. Do not use hype words. The banned list is in `docs/brief/BRAND.md` under "Voice".
- No emoji. No exclamation marks in docs.
- Every number has a source link. The source must be in `docs/brief/RESEARCH.md` or in `bench/results/`.

## Honesty rules

- Never publish a number that this repository did not measure with the benchmark in `docs/brief/BENCHMARK.md`. Until real results exist, the site and README say "Benchmark in progress" and show no numbers about itemized.
- Never invent testimonials, quotes, user counts, or star counts.
- Report results that are bad for itemized as clearly as results that are good.
- Name related projects fairly. itemized works next to ponytail, caveman, Impeccable, and TDD Guard. It does not replace them.

## Working style

- Keep a task list for each phase and tick items off as they finish.
- Stop at each checkpoint in `KICKOFF.md` and wait for the user where it says so.
- Use itemized on its own development as soon as the CLI works.
