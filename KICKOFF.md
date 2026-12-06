You are starting the itemized project in this folder. Read CLAUDE.md, then every file in docs/brief/. Then do the work below in order. Keep a task list.

Phase 0: set up (on main, no product code yet)
1. Check what scripts/bootstrap.sh set up:
   - The active gh account is mishrakushal.
   - The local git email ends in @users.noreply.github.com.
   - The Impeccable skill is in .claude/skills/impeccable.
   - The diagram-design plugin is available.
   - The file ~/.diagram-design/profiles/itemized.md exists.
   If something is missing, fix it, or tell me the exact command to run.
2. Create a placeholder site/index.html: the beige page (#F4EDE0) with the name and the two taglines. Nothing more yet.
3. Create the public repository mishrakushal/itemized with gh. Description: "Your agent's work, itemized. No line item, no done." Add it as origin, commit the starter files, and push main.
4. Turn on GitHub Pages with GitHub Actions as the source: gh api -X POST repos/mishrakushal/itemized/pages -f build_type=workflow. Look at the action versions in .github/workflows/pages.yml. If newer major versions exist, update them. Wait for the deploy, and make sure that https://mishrakushal.github.io/itemized/ returns 200.
Checkpoint A: tell me the repository URL and the Pages URL, then continue.

Phase 1: the core (branch phase-1-core)
Build the CLI, the ledger, the recorder, guard, and gate hooks, and the skill, as docs/brief/SPEC.md describes. First read the current Claude Code hooks and plugin docs, and record real payload fixtures. Write the tests for the gate's block and allow cases before the gate code. Add a GitHub Actions test workflow (Python 3.9 and 3.13, Ubuntu and macOS). Use itemized on its own development as soon as the CLI works.
Checkpoint B: stop and wait for me. Show me these:
   - a short demo transcript: the gate blocks a fake "done", then allows a real one
   - the test results
   - the status of each acceptance criterion (SPEC.md, 1 to 13)
   - your open questions

Phase 2: packaging (branch phase-2-packaging)
Build these:
   - the Claude Code plugin and marketplace files
   - support for npx skills add
   - AGENTS.md
   - docs/install.md
If Codex has hooks that match the Claude Code events, add Codex support too.
Test each install path in a clean temporary folder. Record the results in the pull request.

Phase 3: the site (branch phase-3-site)
1. Run /impeccable init. Answer its questions from docs/brief/BRAND.md and docs/brief/SPEC.md. Keep the locked palette.
2. Draw diagrams D1 and D2 with diagram-design, using the itemized profile. Export them as SVG into site/assets/diagrams/.
3. Build site/index.html and site/docs/index.html to the site plan in BRAND.md. Use Impeccable's commands to plan, build, and refine (run /impeccable to see them). Use a real receipt from your Phase 1 dogfooding for the example section.
4. Run /impeccable critique, /impeccable audit, and /impeccable polish. Fix every high-severity finding.
5. Take screenshots at 375 px and 1440 px wide and look at them. Fix what looks wrong.
6. Merge after my approval, and make sure that the deploy succeeds.
Checkpoint C: stop and wait for me. Send the live URL and the screenshots.

Phase 4: the benchmark (branch phase-4-bench)
Build the benchmark runner from docs/brief/BENCHMARK.md. Propose the two target repositories. Run the pilot only (6 runs).
Checkpoint D: stop and wait for me. Report the cost and time per run, the projected cost of the full run, and any problems with the tasks or the hidden checks.

Rules for the whole project: follow CLAUDE.md. Never invent a number, a quote, or a testimonial. If a brief is unclear or two briefs disagree, ask me before you build.
