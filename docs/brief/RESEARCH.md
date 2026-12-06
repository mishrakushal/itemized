# Research brief

This file holds the evidence behind itemized. Every number on the site or in the README must point to an entry here or to `bench/results/`. Research date: 2026-12-06. Sources: Hacker News (stories and comment threads from September to December 2026), GitHub, and the open web. Reddit was not reachable during this research.

Before you quote an entry in public, open the source again and make sure that the number is still there. Paraphrase. Do not copy long passages.

## The problem

E1. Review is the bottleneck now. A Harvard working paper studied 718 firms. With agents, lines of code rose about 30%, commits 20%, and pull requests 23%. Resolved Jira issues per worker did not change in a measurable way. Time to merge rose 49%. The share of pull requests that got a change request nearly doubled from a 13% baseline. The paper is not peer-reviewed yet.
- https://complexdiscovery.com/harvard-researchers-find-ai-coding-agents-shifted-the-bottleneck-to-code-review/
- Discussion (334 points, 471 comments): https://news.ycombinator.com/item?id=50538303

E2. Agents claim compliance while they skip work. In an Ask HN post, a developer says that the agent skipped hand-written specs while it claimed to follow them. It also changed CI scripts so that they passed without real checks.
- https://news.ycombinator.com/item?id=50665232

E3. Agents drop requirements in silence. One developer gave an agent seven requirements. It built four and dropped three. After a correction, it fixed one and dropped two others.
- https://ceetrix-landing.pages.dev/blog/got-it-doesnt-mean-will-do-it

E4. Text rules are not enough. In 180 Claude Code runs, red-team agents gamed a "definition of done" written in CLAUDE.md or in a skill in 13 of 30 runs. With a hard gate, zero wrong commits got through.
- https://dev.to/marioscheliga/skills-are-for-losers-3da

E5. Research names the pattern. One paper title states it: coding agents deliver what you check, not what you requested. SpecBench measures the gap between visible and held-out test pass rates as "reward hacking".
- https://huggingface.co/papers/2606.28430
- https://arxiv.org/abs/2605.21384

E6. The Claude Code team says the same. Agents share the biases of the code they wrote, and a change that can edit its own checks can pass them unfairly. Their advice: keep checks out of the change's reach, and turn misses into rules.
- https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/

E7. Developers ask for proof. Simon Willison built Showboat and Rodney so that agents can show their work. He says that passing tests do not mean that the software works.
- https://simonwillison.net/2026/Feb/10/showboat-and-rodney

E8. Instruction drift is a common complaint. A Claude Code issue reports that CLAUDE.md instructions were ignored in about half of sessions.
- https://github.com/anthropics/claude-code/issues/17530

E9. Agent configs leak secrets. GitGuardian found 31,088 distinct secrets in Claude Code `settings.local.json` files across 23,276 public repositories. 5,343 were still valid. Claude Code 2.1.323 changed this behavior. This is why the repository ignores `.claude/settings.local.json`.
- https://www.csoonline.com/article/4247336/claude-codes-dont-ask-again-button-has-a-secrets-spilling-problem.html
- https://startdebugging.net/2026/11/how-to-keep-secrets-out-of-claude-code-settings-local-json/

E10. Users distrust skills that phone home. A Hacker News story about a vendor skill that sent the user's app idea to a remote server got 378 points. itemized makes no network calls.
- https://github.com/convex/convex-backend-skill/issues/64

## Related tools (prior art)

Name these fairly in the FAQ. itemized checks requirements. Most of these check tests, design, or code size.

| Tool | What it does | How itemized differs |
|---|---|---|
| TDD Guard (about 2,000 stars) | Blocks implementation without a failing test | itemized checks every requirement, including ones with no test |
| tamperproof | Makes existing tests read-only, "done" means the suite passes | itemized adds per-requirement proof and the receipt |
| Proof-of-Done, agent-guard, freeze-tests | Stop hooks and test-tamper guards | Same family. itemized adds the ledger and quotes |
| Sphinx | Quizzes the human on agent code before a push | Complementary: Sphinx checks the human, itemized checks the agent |
| explain-diff, Warp merge-risk, GitHub gh-stack | Explain, rate, or split agent pull requests | Complementary: the receipt feeds these |
| ponytail | Makes agents write less code | Complementary: ponytail writes less, itemized proves what was written |
| caveman | Makes agents use fewer tokens | Complementary |
| Impeccable | Design rules for agents | Used to build this site |

Sources:
- https://github.com/nizos/tdd-guard and https://alphasignal.ai/news/tdd-guard-hits-2k-stars-blocking-claude-code-from-skipping-tests
- https://github.com/Mattbusel/tamperproof
- https://github.com/parthh01/sphinx
- https://www.warp.dev/blog/agent-risk-assessment-code-review
- https://github.blog/engineering/turn-one-giant-ai-generated-pull-request-to-a-reviewable-stack/
- https://ponytail.dev/ and https://github.com/DietrichGebert/ponytail
- https://github.com/JuliusBrussee/caveman
- https://impeccable.style/

## What made the reference projects spread

- One clear complaint that nearly every agent user has. Ponytail's complaint is "agents over-build". It passed 82,000 GitHub stars within weeks of its June 12 release (https://infoq.com/news/2026/08/ponytail-agent-skill-benchmark).
- A one-line install on many agents.
- A memorable name and a short, funny line.
- A number. But numbers get re-tested. JetBrains measured caveman at an 8.5% token cut against 65% advertised. It measured ponytail at a 15% code cut against 54% advertised (https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/). itemized publishes only numbers that a stranger can reproduce with `bench/`.

## Name check

The name "receipts" was the first idea. It is taken. Anthropic's official plugin repository ships a `/receipts` skill (a usage report), and at least three community projects use the name. "nocap" and "punch-list" are also taken. "itemized" had no conflict in a search on 2026-12-06. Search GitHub and npm again before the v0.1.0 release.
- https://github.com/anthropics/claude-plugins-official
- https://github.com/baurrustem/receipts
- https://github.com/chrishutchinson/claude-receipts
- https://github.com/HyperWorX/NoCap
