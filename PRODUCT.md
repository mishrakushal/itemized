# Product

<!-- impeccable:product-schema 1 -->

All facts in this file come from `docs/brief/SPEC.md`, `docs/brief/BRAND.md`, `docs/brief/RESEARCH.md`, and `CLAUDE.md`. The owner told the agent to answer Impeccable's init questions from these briefs, so there was no interview.

## Platform

web

## Stack

Static HTML and CSS in `site/`, no build step. JavaScript is optional, and the content must be readable without it. GitHub Pages serves the site under `/itemized/`, so all URLs are relative. Deploy: `.github/workflows/pages.yml`.

## Users

Developers who use Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, or OpenCode, and who review agent output before they merge it. On the site, they decide whether itemized is worth a one-line install. Then they install it.

## Product Purpose

itemized is an open-source agent skill with enforcement hooks. It makes a coding agent list every requirement from the prompt and attach proof to each one. The agent can stop only after it proves or openly drops every requirement. Success: the reviewer gets a receipt that shows what was done, what was dropped and why, and what proof backs each item.

## Positioning

Tests say nothing about a requirement that has no test. Text rules in a prompt get gamed (RESEARCH E4: 13 of 30 runs). itemized puts a deterministic hook gate at the moment the agent tries to stop. The gate runs every proof again, and the agent cannot mark an item VERIFIED itself. Each item quotes the user's own words, so a silent drop shows up in the receipt.

## Operating Context

The developer installs with `claude plugin install` or `npx skills add`, then works as usual. The agent keeps the ledger through the itemized CLI. When the gate blocks a stop, the developer sees the reason. At the end, the developer sees the receipt. The receipt also becomes the pull request description.

## Capabilities and Constraints

- Hooks and CLI: Python 3.9 or later, standard library only. No model calls, no network calls, no telemetry.
- Statuses: OPEN, CLAIMED, VERIFIED, FILES-ONLY, DROPPED, FAILED. Only the gate sets VERIFIED and FAILED.
- Modes: gate (default), soft, strict. The user can always turn it off with `/itemized off` or `ITEMIZED_OFF=1`.
- macOS, Linux, and WSL. No native Windows support in v0.1.
- The site makes no third-party requests: self-hosted fonts, no analytics, no CDNs, no embeds.

## Brand Commitments

- Name: itemized, always lowercase. Tagline: "Your agent's work, itemized." Second line: "No line item, no done."
- Voice: plain, exact, a little dry. At most one receipt joke per section. No emoji, no exclamation marks, no hype words (list in BRAND.md).
- The color palette in `docs/brief/BRAND.md` is locked. The page background is `--paper` (#F4EDE0) on every page. No dark mode in v0.1.
- Type, the receipt motif, the diagrams, and the site plan are in BRAND.md. Diagrams use the diagram-design profile `itemized`.
- Footer credit: "Built with Impeccable and Diagram Design".

## Evidence on Hand

- Problem evidence E1 to E10 with source links: `docs/brief/RESEARCH.md`. Open a source again before quoting it.
- Real receipts from dogfooding this repository (Phase 1 and Phase 2 ledgers) and from install tests.
- No benchmark results yet. The site says "Benchmark in progress" and shows no numbers about itemized until `bench/results/` exists.
- No testimonials, no user counts, no star counts. Never invent them.

## Product Principles

1. Show, do not claim. Every number links to its source, and every receipt on the site is real.
2. Report bad results as clearly as good ones.
3. Never trap the user. The off switch is always visible in the docs.
4. Work next to related tools (TDD Guard, ponytail, caveman, Impeccable). Name them fairly.

## Accessibility & Inclusion

WCAG 2.2 AA. Keyboard access for every control, with a visible focus ring in `--accent`. Respect `prefers-reduced-motion`. Copy in plain English for readers who are not native speakers. Lighthouse 95 or more in all four categories on mobile. First load under 300 KB, fonts included.
