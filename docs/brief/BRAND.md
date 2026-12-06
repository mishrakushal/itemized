# Brand and site brief

## Name and voice

- Name: itemized. Always lowercase, also at the start of a sentence.
- Tagline: Your agent's work, itemized.
- Second line: No line item, no done.
- Voice: plain, exact, a little dry. One receipt joke per section at most.
- No emoji. No exclamation marks. Every number links to its source.

Banned words in all copy (a code block, so that linters skip the list):

```
seamless, powerful, robust, leverage, supercharge, game-changer, revolutionary,
effortless, unlock, cutting-edge, next-level, blazing, magic, 10x
```

## Locked color palette

The palette is fixed. Do not add, remove, or change a color. Impeccable can change layout, type scale, spacing, and copy, but not these values.

| Token | Hex | OKLCH | Use | Contrast on paper | On paper-2 |
|---|---|---|---|---|---|
| `--paper` | `#F4EDE0` | `oklch(94.8% 0.019 83)` | Page background (light beige) | n/a | n/a |
| `--paper-2` | `#EAE0CE` | `oklch(91.0% 0.026 82)` | Cards, the receipt, code blocks | n/a | n/a |
| `--rule` | `#D6C8B0` | `oklch(83.8% 0.036 81)` | Hairlines and borders (decorative only) | 1.41 | n/a |
| `--ink` | `#26211C` | `oklch(25.2% 0.012 67)` | Body text and headings | 13.70 | 12.19 |
| `--muted` | `#5E5449` | `oklch(45.2% 0.022 70)` | Secondary text, captions | 6.35 | 5.65 |
| `--accent` | `#A63A24` | `oklch(49.9% 0.147 33)` | Stamp red. The one focal color | 5.55 | 4.94 |
| `--on-accent` | `#FFFBF3` | `oklch(98.9% 0.011 85)` | Text on an accent fill | 5.55 on accent | n/a |
| `--link` | `#2D5683` | `oklch(44.5% 0.088 252)` | Inline text links | 6.51 | 5.79 |
| `--verified` | `#2E6A46` | `oklch(47.4% 0.086 155)` | Status: VERIFIED | 5.52 | 4.91 |
| `--dropped` | `#8A500B` | `oklch(48.9% 0.107 63)` | Status: DROPPED | 5.58 | 4.97 |

All text colors pass WCAG 2.x AA (4.5 to 1) on both `--paper` and `--paper-2`. The values were computed on 2026-12-06. If you change a surface, measure again.

```css
:root {
  --paper: #F4EDE0;
  --paper-2: #EAE0CE;
  --rule: #D6C8B0;
  --ink: #26211C;
  --muted: #5E5449;
  --accent: #A63A24;
  --on-accent: #FFFBF3;
  --link: #2D5683;
  --verified: #2E6A46;
  --dropped: #8A500B;
}
```

Rules for color:

- `--paper` is the background of every page. No pure white page and no pure black text.
- `--accent` marks focus: the main call to action, the stamp, and the focal node in a diagram. Use it at most twice per screen.
- `--verified` and `--dropped` show receipt status only. Never use them as decoration. The `OPEN` and `FAILED` statuses use `--accent`.
- `--link` is for inline links. Underline links in body text.
- No gradients, no glow, no glass effects, no colored shadows. If you need a shadow, use one hairline in `--rule`.
- Diagrams use the same palette through the diagram-design profile `itemized`. The profile maps `paper`, `paper-2`, `ink`, `muted`, `accent`, and `link` to these values.

## Type (a starting choice)

| Role | Family | Use |
|---|---|---|
| Display | Newsreader | Headings, the hero line |
| Text | IBM Plex Sans | Body text and UI |
| Mono | IBM Plex Mono | The receipt, commands, code, status labels |

- All three use the SIL Open Font License. Self-host them as WOFF2 in `site/assets/fonts/`. Load only the weights in use.
- Impeccable can change a family during `/impeccable init` or `/impeccable typeset`. If it does, update the Typography table in `design/diagram-profile-itemized.md` and copy that file to `~/.diagram-design/profiles/itemized.md`. Site and diagrams must use the same families.
- Mono is for technical content only. Names and prose stay in the text face.

## Visual motif: the receipt

The product output is a receipt, so the site shows one.

- A narrow monospace column on `--paper-2`, with a torn or perforated top and bottom edge.
- Line items with dotted leaders to a status on the right, a dashed rule, and a totals line.
- Rubber stamps for status (`VERIFIED`, `DROPPED`, `OPEN`): uppercase mono, a 2px border, rotated 2 to 4 degrees, slightly uneven ink. Status colors as above.
- Use the motif in the hero and in the "example receipt" section only. Keep every other section quiet.
- Motion: one short stamp animation in the hero, at most. Respect `prefers-reduced-motion`.

## Site plan

One landing page (`site/index.html`) and one docs page (`site/docs/index.html`). Static HTML and CSS. JavaScript is optional.

1. Hero. Name, tagline, second line, the install command with a copy button, and a receipt that shows two `VERIFIED` items and one `DROPPED` item.
2. The problem. Three short facts with sources: E1 (review time), E3 (silent drops), E4 (text rules fail). Link each fact to its source.
3. How it works. Diagram D1, and four short steps under it.
4. The gate. Diagram D2, and one paragraph on why a hook beats a prompt (E4, E6).
5. Example receipt. A full receipt from a real dogfooding session in this repository. Not invented.
6. Install. Tabs or a list: Claude Code plugin, `npx skills add`, other agents. Each one is a copyable command.
7. Benchmark. Until real results exist: "Benchmark in progress" and a link to `docs/brief/BENCHMARK.md`. After results: diagram D3 and a link to the raw data.
8. FAQ. Answer these questions:
   - How is this different from TDD Guard?
   - Does it work with ponytail and caveman?
   - What does it cost in tokens and time?
   - How do I turn it off?
   - Does it send data anywhere? (Answer: no.)
9. Footer. GitHub link, MIT license, "Built with Impeccable and Diagram Design".

## Diagrams

Draw all of them with diagram-design. Sources go in `design/diagrams/`, SVG exports go in `site/assets/diagrams/`.

| ID | Title | Suggested type | Content |
|---|---|---|---|
| D1 | How itemized works | flowchart or steps | User prompt, ledger (items with quotes), work, proofs, gate (runs proofs again), receipt and pull request text. The gate is the focal node. |
| D2 | Where the gate sits | sequence | Lanes: user, agent, guard hook, gate hook. Show one blocked stop with a reason, then an allowed stop with the receipt. |
| D3 | Benchmark results | bar | Silent drop rate per arm. Only after real results. |

## Quality bar

- WCAG 2.2 AA. Keyboard access for every control. Visible focus ring in `--accent`.
- Lighthouse score of 95 or more in all four categories on mobile.
- No layout shift from fonts: use `font-display: swap` with size-adjusted fallbacks.
- Page weight under 300 KB on first load, fonts included.
- Check the layout at 375 px and 1440 px wide.

## Things to avoid

These patterns read as generic AI design. Impeccable flags most of them.

- Purple or blue gradients, glass cards, glow, and big blurred blobs.
- Centered hero text over a stock illustration.
- Rows of three identical icon cards.
- Fake logos, fake testimonials, fake numbers.
- Emoji as icons.
- Dark mode in v0.1. The beige paper is the brand.
