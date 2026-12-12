---
name: itemized
description: Your agent's work, itemized. No line item, no done.
colors:
  paper: "#F4EDE0"
  paper-2: "#EAE0CE"
  rule: "#D6C8B0"
  ink: "#26211C"
  muted: "#5E5449"
  accent: "#A63A24"
  on-accent: "#FFFBF3"
  link: "#2D5683"
  verified: "#2E6A46"
  dropped: "#8A500B"
typography:
  display:
    fontFamily: "Newsreader, Newsreader Fallback, Georgia, serif"
    fontSize: "clamp(2.875rem, 1.4rem + 5.6vw, 5.75rem)"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Newsreader, Newsreader Fallback, Georgia, serif"
    fontSize: "clamp(2.125rem, 1.5rem + 2.4vw, 3.25rem)"
    fontWeight: 400
    lineHeight: 1.06
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Newsreader, Newsreader Fallback, Georgia, serif"
    fontSize: "1.5rem"
    fontWeight: 400
    lineHeight: 1.2
  body:
    fontFamily: "IBM Plex Sans, IBM Plex Sans Fallback, Arial, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "IBM Plex Sans, IBM Plex Sans Fallback, Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 600
    lineHeight: 1.4
  mono:
    fontFamily: "IBM Plex Mono, IBM Plex Mono Fallback, Courier New, monospace"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.6
    fontFeature: "tnum"
  stamp:
    fontFamily: "IBM Plex Mono, IBM Plex Mono Fallback, Courier New, monospace"
    fontSize: "0.6875rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.08em"
rounded:
  hair: "1px"
  sm: "2px"
  md: "3px"
spacing:
  gutter: "clamp(1.25rem, 4vw, 2.5rem)"
  band: "clamp(4.5rem, 9vw, 7.5rem)"
  wrap: "74rem"
  section-gap: "3rem"
components:
  button-copy-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.sm}"
    padding: "0.5rem 0.875rem"
    height: "2.25rem"
  button-copy-primary-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.on-accent}"
  button-copy:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0.5rem 0.875rem"
    height: "2.25rem"
  button-copy-hover:
    backgroundColor: "{colors.paper}"
  button-copy-done:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  cmd-box:
    backgroundColor: "{colors.paper-2}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    typography: "{typography.mono}"
  receipt:
    backgroundColor: "{colors.paper-2}"
    textColor: "{colors.ink}"
    typography: "{typography.mono}"
    padding: "calc(7px + 1.5rem) clamp(1rem, 4vw, 1.5rem) calc(7px + 1.75rem)"
  stamp-verified:
    textColor: "{colors.verified}"
    typography: "{typography.stamp}"
    rounded: "{rounded.md}"
    padding: "0.3em 0.5em 0.25em"
  stamp-dropped:
    textColor: "{colors.dropped}"
    typography: "{typography.stamp}"
    rounded: "{rounded.md}"
    padding: "0.3em 0.5em 0.25em"
  code-block:
    backgroundColor: "{colors.paper-2}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "1rem"
  code-inline:
    backgroundColor: "{colors.paper-2}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0.1em 0.35em"
---

# Design System: itemized

## Overview

**Creative North Star: "The Printed Receipt"**

The site is a sheet of beige paper with one printed receipt on it. The product's real output is the hero. Everything else is quiet editorial print: serif headlines, sans prose, hairline rules, and no cards or shadows. The receipt is the only object with a physical edge, and the rubber stamps on it are the only marks that look handmade.

Density is low on the landing page (Persuade mode) and higher on the docs page (Read mode). The landing page moves in wide bands separated by hairlines. The docs page is a contents list beside one column of text. Both pages share one stylesheet, `site/assets/site.css`, and one token set.

The palette is locked by `docs/brief/BRAND.md`. There is no dark mode. The beige paper is the brand.

**Key Characteristics:**
- `--paper` is the background of every page.
- One focal color, stamp red, used on very few elements per screen.
- Flat surfaces. Depth comes from tone (`--paper-2` on `--paper`) and hairlines, never from shadows.
- Monospace only for technical content: receipts, commands, code, and status labels.
- Every receipt and number on the page is real and sourced.

## Colors

A warm paper palette with near-black ink, one stamp red, and two status colors that live only on receipts. These ten values are the whole palette. Do not add, remove, or change a color.

### Primary
- **Stamp Red** (`accent`): The one focal color. It fills the main copy button and draws the focus ring. It colors the OPEN and FAILED status labels in the docs. In the diagrams, it marks the focal gate node and the loop-back arrows.
- **Receipt White** (`on-accent`): Text on a Stamp Red fill. Also the fill of the final node in the diagrams.

### Secondary
- **Ledger Blue** (`link`): Inline text links only. Links are underlined at 1px, 2px on hover.

### Tertiary
- **Proof Green** (`verified`): The VERIFIED stamp and VERIFIED status labels. Nothing else.
- **Ochre Drop** (`dropped`): The DROPPED stamp and DROPPED status labels. Nothing else.

### Neutral
- **Paper** (`paper`): Page background on every page. Also the hover fill of the secondary copy button and the selection text color.
- **Receipt Paper** (`paper-2`): The receipt tape, command boxes, code blocks, and inline code chips. It is the only raised surface.
- **Hairline** (`rule`): Section dividers, fact and FAQ separators, table rows, and borders around command boxes and code blocks. It is decorative only and never carries text.
- **Ink** (`ink`): Body text and headings. Also the selection background, the hover fill of the main copy button, and the done state of every copy button.
- **Faded Ink** (`muted`): Captions, sources, the second line, step numbers, the `$ ` prompt, dashed receipt rules, dotted leaders, and scrollbar thumbs.

### Named Rules
**The One Red Rule.** Stamp red marks focus only: the main call to action, the focus ring, OPEN and FAILED states, and the gate in a diagram. Use it at most twice per screen, not counting the focus ring.

**The Status Is Not Decoration Rule.** Proof Green and Ochre Drop appear only on a status: a stamp, a receipt status word, or a status label. Never use them for accents, icons, or backgrounds.

**The No Pure Values Rule.** No pure white surfaces and no pure black text. Paper is the lightest page surface. Ink is the darkest text.

## Typography

**Display Font:** Newsreader 400, with a size-adjusted Georgia fallback.
**Body Font:** IBM Plex Sans 400 and 600, with a size-adjusted Arial fallback.
**Label/Mono Font:** IBM Plex Mono 400 and 600, with a size-adjusted Courier New fallback.

**Character:** A book serif carries the voice. A plain technical sans carries the facts. A mono face carries anything a machine printed. All three are self-hosted latin-subset WOFF2 files in `site/assets/fonts/`, with `font-display: swap` and metric-matched fallbacks so the swap does not move the layout.

### Hierarchy
- **Display** (400, `clamp(2.875rem, 1.4rem + 5.6vw, 5.75rem)`, line-height 1, tracking -0.025em): The landing h1 only. The docs h1 is a smaller step (`clamp(2.5rem, 1.75rem + 3vw, 4rem)`, line-height 1.04).
- **Headline** (400, `clamp(2.125rem, 1.5rem + 2.4vw, 3.25rem)`, line-height 1.06, max 22ch): Landing section h2. Docs section h2 uses `clamp(1.875rem, 1.5rem + 1.2vw, 2.375rem)` with a hairline above it.
- **Second line and fact titles** (Newsreader 400): The hero second line is `clamp(1.5rem, 1.15rem + 1.3vw, 2.25rem)` in Faded Ink. Fact titles are `clamp(1.5rem, 1.25rem + 1vw, 2rem)`. FAQ questions and the blockquote are 1.375rem.
- **Title** (Newsreader 400, 1.5rem, line-height 1.2): Step titles and docs h3.
- **Body** (Plex Sans 400, 1.0625rem, line-height 1.6): All prose. Measure is 60 to 68ch. Lede text is 1.125 to 1.25rem. Intros are 1.125rem.
- **Small** (Plex Sans, 0.875 to 0.9375rem): Navigation, captions, sources, tables, footer.
- **Label** (Plex Sans 600, 0.875rem): Command box labels and the docs contents heading.
- **Mono** (Plex Mono 400, 0.8125rem, line-height 1.6, tabular numbers): Receipts and code blocks. Commands in a command box use 0.875rem at line-height 1.65.
- **Stamp** (Plex Mono 600, 0.6875rem, tracking 0.08em, uppercase): Rubber stamps. Status labels in tables use Plex Mono 600 at 0.8125rem with 0.04em tracking.

### Named Rules
**The Serif Speaks Rule.** Headings, the wordmark, fact titles, FAQ questions, and quotes use Newsreader at weight 400. Never bold the serif.

**The Machine Prints Mono Rule.** Mono is for text a machine wrote or reads: receipts, commands, code, status words, and step numbers. Names and prose stay in the sans.

## Layout

One centered column: `.wrap` is `min(100% - 2 * gutter, 74rem)`. The gutter is fluid (`clamp(1.25rem, 4vw, 2.5rem)`). Landing sections are bands with `band` padding above and below (`clamp(4.5rem, 9vw, 7.5rem)`) and a hairline on top. Inside a band, the main blocks start 3rem below the heading.

All grids start as one column and add columns at these widths:

- **46rem**: Steps go to two columns.
- **48rem**: Code inside table cells stops wrapping.
- **52rem**: Each fact becomes a 5 to 7 split of title and text.
- **62rem**: The hero becomes a 7 to 5 grid with the receipt on the right. The FAQ goes to two columns. The docs page gets a 14rem sticky contents list beside the text.
- **66rem and below**: The diagram scroll hint shows.
- **70rem**: Steps go to four columns. The example receipt sits in a 46rem column beside sticky notes. Install commands go to two columns.

The hero receipt is capped at 27rem wide and sits at the right edge. On the docs page, sections are 3.5rem apart, and each h2 has 2rem of padding above its hairline.

**Known exception: the landing masthead sits inside `<main>`.** The hero grid puts the masthead and the hero text in the left column. The receipt spans both rows on the right. So the receipt hangs from the top edge of the page. The docs page uses a normal `<header>` before `<main>`.

## Elevation & Depth

The system is flat. There are no box shadows anywhere. Depth comes from two tones: Receipt Paper sits on Paper, with a 1px Hairline border on command boxes and code blocks. The receipt has no border. Its torn edges separate it from the page.

### Named Rules
**The No Shadow Rule.** No shadows, gradients used as fills, glow, or glass. If a surface needs separation, use Receipt Paper or one Hairline. The only gradients in the build are mask shapes for the torn edges and the dotted leader.

## Shapes

Corners are almost square: 1px on the focus ring, 2px on copy buttons and inline code, 3px on command boxes, code blocks, and stamps. Lines are 1px solid Hairline for structure, 1px dashed Faded Ink for receipt rules, and a 1px Ink left border on the blockquote.

The one irregular shape is the receipt. A CSS mask cuts a row of 7px sawtooth teeth into its top and bottom edges. In the desktop hero, the top edge is flat. The tape seems to come out of the top of the page, like printer paper. Stamps are the only rotated elements (between -3deg and 3.5deg).

## Components

### Buttons (copy)
Small, square-cornered, and quiet, except for the one red copy button in the hero.
- **Shape:** 2px radius, 1px border, min-height 2.25rem, min-width 4.5rem.
- **Primary (hero only):** Stamp Red fill with Receipt White text. Hover turns the fill to Ink.
- **Secondary:** Transparent with an Ink label and a Faded Ink border. Hover fills it with Paper and darkens the border to Ink.
- **Pressed and done:** Active moves the button down 1px. After a copy, the button turns Ink with Paper text and reads "Copied" for 2 seconds.
- **No JavaScript:** Copy buttons render `hidden` and `site/assets/copy.js` reveals them. Without the script, the commands stay selectable. If the clipboard is not available, the script selects the command and says so in the live region.

### Command box
A Receipt Paper box with a Hairline border and a 3px radius. A header row holds a 600-weight label and the copy button. Each command line is a block that starts with a Faded Ink `$ ` prompt and wraps with a hanging indent. An optional note in Faded Ink sits below.

### Receipt (signature component)
A narrow mono column on Receipt Paper with torn edges, used in the hero and in the example receipt section only.
- A bold header row (title and UTC time), dashed rules, numbered items, and a bold totals row.
- Each item line runs ID, title, a dotted leader (3px dots of Faded Ink), and a stamp on the right. Details sit below in Faded Ink, indented 3ch.
- The example receipt shows a full pre-formatted gate receipt inside the same tape. It scrolls sideways as a focusable labelled region. Status words in it use Proof Green.
- Print removes the mask, so the receipt prints as a plain block.

### Stamp
An uppercase mono word in a 2px current-color border with a 3px radius, rotated by a `--tilt` value. The SVG filter `#ink` (fractal noise through a color matrix) knocks out speckles so the ink looks uneven. The filter is declared once at the top of the landing page body. VERIFIED tilts -2.5deg in Proof Green. DROPPED tilts 3.5deg in Ochre Drop.

### Status label
The docs-page form of a status: Plex Mono 600 at 0.8125rem, no border, no rotation. Green for VERIFIED, ochre for DROPPED, Stamp Red for OPEN and FAILED, Ink for the rest.

### Navigation (masthead)
A flex row: the wordmark "itemized" in Newsreader at 1.75rem, then text links at 0.9375rem in Ink with no underline. Hover and the current page show a 1px underline. The current page carries `aria-current="page"`.

### Diagram figure
Inline SVG diagrams, drawn with diagram-design from `design/diagrams/*.html` with the `itemized` profile (`design/diagram-profile-itemized.md`). They are inline so they use the site fonts.
- Each SVG sits in a scroll container that is focusable (`tabindex="0"`), has `role="region"`, and has an `aria-label`. The SVG has a title and description.
- **Known exception: diagrams show at 1.5 times their viewBox width** (D1 at 56.25rem, D2 at 61.5rem), so the 8px labels render at 12px. On narrow screens they scroll sideways.
- At 66rem and below, a caption under the diagram says "Scroll sideways to see the whole diagram." Print hides it.

### Steps
A numbered list with a CSS counter. Each step has a Hairline on top, a mono step number in Faded Ink, a Newsreader title, and a short paragraph.

### Facts
The problem section is a definition list, not cards. Each fact sits between Hairlines, with a Newsreader title, a paragraph, and a small Faded Ink source line with a link.

### FAQ
A definition list. Each question is Newsreader at 1.375rem above a Hairline, with the answer below at a 60ch measure.

### Docs contents list
A "On this page" heading in 600-weight Faded Ink sans, then an ordered list of plain Ink links that underline on hover. From 62rem it is sticky. If it is taller than the viewport, it scrolls on its own.

### Tables
Full width, collapsed borders, 0.9375rem, tabular numbers. Each row has a Hairline below. Headers are 600-weight sans. Wide tables sit in a focusable, labelled scroll region. Code in a cell breaks only at spaces and `<wbr>`.

### Code
- **Inline code:** 0.875em mono on a Receipt Paper chip with a 2px radius. It can break at any character.
- **Code blocks:** 1rem padding on Receipt Paper with a Hairline border and a 3px radius, 0.8125rem mono. Short commands wrap. Long JSON blocks keep their lines and scroll sideways as focusable, labelled regions.

### Footer
A Hairline on top, then a wrapping row of small Faded Ink links that turn Ink on hover. It always credits Impeccable and Diagram Design.

### Motion
There is one animation. In the hero, the DROPPED stamp lands once on load: 560ms, `cubic-bezier(0.16, 1, 0.3, 1)`, 650ms delay, scaling from 1.7 to 1 and fading in. It runs only under `prefers-reduced-motion: no-preference`. With reduced motion, the stamp is in place from the start.

### Accessibility conventions
- Focus ring: 2px solid Stamp Red, 3px offset, on every focusable element.
- Every scroll region (diagrams, wide tables, long code, the example receipt) is focusable with `tabindex="0"`, has `role="region"`, and has an `aria-label`.
- A visually hidden live region (`role="status"`) reports copy results.
- A visually hidden class (`.vh`) uses `clip-path: inset(50%)`. Copy buttons carry hidden extra text that names what they copy.
- Interactive text targets get 0.25rem vertical padding.

## Do's and Don'ts

### Do:
- **Do** use `--paper` (#F4EDE0) as the background of every page.
- **Do** keep the receipt motif to the hero and the example receipt section. Keep every other section quiet.
- **Do** use only real receipts on the page, and state the run in the caption.
- **Do** separate sections with one 1px Hairline and `band` padding.
- **Do** put every scrollable block in a focusable, labelled region.
- **Do** respect `prefers-reduced-motion` for any motion you add.
- **Do** self-host every font and asset. The site makes no third-party requests.

### Do not:
- **Do not** add, remove, or change a color. The ten values in the frontmatter are locked.
- **Do not** use shadows, glow, glass, or gradient fills.
- **Do not** use Proof Green or Ochre Drop for anything but a status.
- **Do not** use stamp red on more than two elements per screen, not counting the focus ring.
- **Do not** set prose, names, or headings in mono.
- **Do not** add a second animation, or make the stamp animation repeat.
- **Do not** build rows of identical cards. Facts, steps, and FAQs are ruled lists.
- **Do not** add a dark mode.
