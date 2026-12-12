---
target: the site landing and docs pages
total_score: 27
max_score: 36
na_heuristics: 7
p0_count: 0
p1_count: 2
target_identity: "file:/Users/kushal/Code/itemized/itemized/site/docs/index.html"
target_fingerprint: "sha256:79ac8f4b21a52903ef9b52bdfd389015bb547f62509cc1c8274d0f0055536203"
target_path: /Users/kushal/Code/itemized/itemized/site/docs/index.html
timestamp: 2026-12-12T07-34-56Z
slug: site-docs-index-html
---
# Critique: site/index.html (Persuade) and site/docs/index.html (Read)

Method: dual-agent (A: isolated design review from source and 1440/375 screenshots · B: `impeccable detect --json` plus the browser overlay at 570 px, cramped-padding findings measured at 375 and 1440 px)

## Design-specificity verdict

Authored for this product. The hero is the product's own output: a real receipt with a DROPPED stamp, hung from the top edge like printer tape. The example section shows the full Phase 1 receipt with its warnings and explains them. Drift toward category default: sections 2 to 4 follow the usual editorial dev-tool rhythm, the install section is a 2x2 grid of near-equal cards, and the docs page is a clean generic docs template with no receipt motif.

## Nielsen heuristics (combined, 7 n/a on a Persuade surface)

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | Visibility of system status | 3 | Copy button confirms. No active-section cue in the docs TOC. |
| 2 | Match with the real world | 3 | Receipt, proof, gate metaphors hold. "hook" used in the lede before a definition. "Task: (no title)" reads as an error. |
| 3 | User control and freedom | 3 | Off switch stated in the gate section, FAQ, and docs. |
| 4 | Consistency and standards | 3 | Consistent masthead, buttons, code. Hero Copy is solid accent, install Copy is outline: deliberate. |
| 5 | Error prevention | 3 | The pre-push snippet overwrites an existing hook with no warning. |
| 6 | Recognition rather than recall | 3 | Statuses explained next to the receipt. Stamps and the docs status table use different forms. |
| 7 | Flexibility and efficiency | n/a | Persuade surface. |
| 8 | Aesthetic and minimalist design | 3 | Strong palette discipline. The Phase 1 receipt is a 50-line block. |
| 9 | Error recovery | 3 | Docs has "If the gate blocks" and "Known limits". |
| 10 | Help and documentation | 3 | Docs complete. Codex marked as not tested live. |
| | Total | 27/36 | Good, polish needed. |

## Cognitive load

2 of 8 checklist items fail: the Phase 1 receipt is one unchunked block, and the long hook JSON blocks are always expanded. The docs TOC has 9 links (navigation, low penalty).

## Emotional journey

Peak at the hero receipt with the DROPPED stamp. Flat run through the sourced facts. Small diagram text in the gate section. Valley at the Phase 1 receipt, where warnings dominate right before Install. Quiet end: FAQ and footer, no closing peak.

## Strengths

- The hero receipt is a real run with a real drop reason and an honest caption.
- Honesty is a design feature: sources on each fact, "Benchmark in progress", warnings left in the example receipt.
- Type and palette discipline: Newsreader display, Plex Mono only for technical content, one accent.

## Detector (Assessment B)

- 12 cramped-padding warnings on index.html: false positives. Bands have 72 to 120 px padding, and the border-top lines are section rules. The receipt has 24 px or more of padding on each side. The browser overlay did not reproduce them.
- 1 cream-palette warning on each page: the locked brand background `#F4EDE0`. Expected.
- 6 tiny-text hits: real. Diagram labels authored at 8 and 9 px rendered at 8.2 to 9.8 px.
- 3 stragglers (one word alone on a last line): real, minor.
- B also reported install commands overflowing their boxes. Re-measured: every `.cmd pre` has scrollWidth equal to clientWidth at 375 and 1440. The text rects came from the visually hidden button label. False positive.

## Priority issues

- [P1] Hero receipt titles cut with an ellipsis. The reader cannot read R1 and R2, the requirements the gate verified. "Task: (no title)" is not explained.
- [P1] Diagram labels render at 8.2 px (D2) and 9.8 px (D1). D2, the gate, sits in a 7/12 column at scale 1.02. BRAND puts the four steps under D1, but the layout put them beside it.
- [P2] The Phase 1 receipt is a 50-line block right before Install. The notes that explain it scroll away.
- [P2] Install repeats the hero in four near-equal cards.
- [P3] Docs: no receipt motif in the status table; long JSON blocks scroll with no visible cue; the pre-push snippet overwrites an existing hook without a warning. Footer links are 20 px tall. Single-word last lines.

## Persona red flags

- First-timer: meets "hook", "ledger", "FILES-ONLY" before definitions. Only "hook" comes before its definition in the reading order; the others are defined near first use or explained in the notes.
- Keyboard and screen reader user: all scroll regions are focusable and labelled, stamps are real text, the copy button is progressive enhancement. Diagram text size was the main problem.
- Mobile visitor: diagrams need sideways scrolling, with a hint.
- Sceptical PR reviewer: wants to see the PR text and what is installed before installing. Both are in the docs, not on the landing page.

## Minor observations

Empty space under the hero caption at 1440. Inline code chips are small. The "Benchmark in progress" band is two sentences. The page is long (8337 px at 1440).

## Questions to consider

- Should the page end with a second receipt, for example the receipt for this site's own build?
- Should the status stamp be the one repeated motif, from the facts to the gate to the docs status table?
- Would a receipt with a BLOCKED then ALLOWED gate convince a sceptical reviewer more than one with a clean drop?
