---
version: alpha
name: ui command guide
description: The ui plugin's command guide, set as a quiet docs site of neutral greys, white cards and live before/after wipes.
colors:
  term-ink: "#eeeeec"
  light:
    ground: "#f4f4f3"
    card: "#ffffff"
    well: "#e9e9e7"
    rule: "#e0e0dd"
    ink: "#1b1b1a"
    ink-2: "#464644"
    muted: "#6e6e6b"
    focus: "#2f5bd3"
    term: "#141413"
  dark:
    ground: "#121211"
    card: "#1b1b1a"
    well: "#262624"
    rule: "#2e2e2c"
    ink: "#ededeb"
    ink-2: "#c4c4c0"
    muted: "#9a9a96"
    focus: "#8fb0ff"
    term: "#0a0a09"
typography:
  sans:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, system-ui, sans-serif"
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
  title:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, system-ui, sans-serif"
    fontSize: "3.5rem"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.02em"
  title-mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "3.5rem"
    fontWeight: 500
    lineHeight: 1.05
    letterSpacing: "-0.03em"
  lead:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, system-ui, sans-serif"
    fontSize: "1.1875rem"
    fontWeight: 400
    lineHeight: 1.6
  heading:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, system-ui, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Instrument Sans, Helvetica Neue, Arial, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.7
---

# Design System: ui command guide

## Overview

The guide is a docs site: a sticky header with the guide's name, its two sections (Commands, Menus) and search; a sticky left sidebar listing every page; and one reading column. It is modelled on the impeccable.style docs at the owner's request, so it reads as reference material a returning user scans, not as a landing page.

The chrome is deliberately colourless. Neutral greys carry the frame, white cards lift off a pale ground, and the only saturated colour on any page belongs to the before/after examples, which are live HTML in sandboxed frames. The examples are the content; the frame stays out of their way. Rejected and replaced: the earlier per-chapter cloth colours and thumb-index tabs, which the owner called "rainbow, fruity".

**Key Characteristics:**
- Header plus sticky sidebar plus main column; below the large breakpoint the sidebar becomes a left drawer.
- Neutral grey ground, white cards with a soft three-layer shadow, near-black ink.
- Instrument Sans for reading, JetBrains Mono for every command name and prompt.
- Before/after shown as a split wipe: draggable on command pages, hover-scrubbed on cards.
- Prompts sit in a dark terminal block, each with its own copy button.

## Colors

A warm-neutral grey scale with no brand hue; one blue exists, and only for focus.

### Neutral
- **Ground** (`{colors.light.ground}`): the page, header, sidebar and drawer. The header and drawer head are painted ground, not card, so the chrome sits level with the page.
- **Card** (`{colors.light.card}`): every lifted surface: command cards, menu cards, menu steps, the Compare frame, related-command chips, the search dialog, the pressed filter chip.
- **Well** (`{colors.light.well}`): recessed fills: inline code, the filter-chip track, the How-to-ask panel (at reduced opacity), hover and highlighted rows, step-number discs, kbd keys, the empty preview stage.
- **Rule** (`{colors.light.rule}`): hairlines only: header and sidebar edges, figcaption and footer tops, dialog border, PrevNext borders, and the dark-theme card ring.
- **Ink** (`{colors.light.ink}`): headings, command names, the current nav entry and its left bar.
- **Ink 2** (`{colors.light.ink-2}`): body copy, leads, purposes, idle nav entries.
- **Muted** (`{colors.light.muted}`): metadata only: counts, skill names beside a command, the crumb, footer, before/after tags. Never on a well fill in light mode (see Do's and Don'ts).

### Primary
- **Focus** (`{colors.light.focus}`): the focus ring and the selection tint. It is the only hue in the chrome; do not use it for links, buttons or active states.

### Terminal
- **Term** (`{colors.light.term}`) and **Term ink** (`{colors.term-ink}`): the Prompts block and prose code blocks. Dark in both themes, because a prompt is something typed into a terminal.

### Named Rules
**The Examples Bring the Colour Rule.** The chrome never introduces a hue; any colour on a page comes from a live example inside a frame.

**The Hairline Rule.** Rule is for one-pixel edges between regions, never for filling or outlining a card in light mode; cards are separated by shadow.

## Themes

The frontmatter carries both modes as `light` and `dark` groups, switched by `prefers-color-scheme`. What changes beyond colour values:

| Concern | Light | Dark |
|---|---|---|
| Card separation | soft shadow (`shadow-card`) | one-pixel rule ring in place of the shadow |
| Prompts block | term fill only | term fill plus a rule ring |
| Scrim | shade at 32% | shade at 60% |
| Example frames | white page | still white page; examples are not re-themed |

## Typography

**Sans:** `{typography.sans}` (Instrument Sans) sets all reading text and page titles; quiet, slightly narrow, close to the docs feel the owner asked for. It is an intentional exception to the overused-font rule, recorded in `.design/config.json`.

**Mono:** `{typography.mono}` (JetBrains Mono) sets every command name (nav entries, card names, recipe titles, related chips, menu chains, search hits) and every prompt. Menu titles are plain language and stay in sans.

### Hierarchy
- **Title** (`{typography.title}`): one per page, the `h1`. The token is its desktop size; it shrinks fluidly on narrow viewports (the fluid formula is in the sidecar's `typographyMeta`, since the spec cannot hold it).
- **Title mono** (`{typography.title-mono}`): the same slot on a command page, where the title is the command name.
- **Lead** (`{typography.lead}`): the paragraph under a title, at a short measure.
- **Heading** (`{typography.heading}`): section heads within a page (Try it, Pick a change, Or run it step by step).
- **Body** (`{typography.body}`): long-form text rendered from the guide sources.

Smaller text (card purposes, metadata, nav entries) runs in a narrow band below body size with no named step (sidecar `layout.smallTextBand`); pick from that band rather than adding a new size.

## Layout

- The header is sticky; the sidebar is sticky beneath it with its own scroll, shown from the `lg` breakpoint. Below `lg` the same tree opens in a left drawer from a menu button; choosing a page closes it. Exact measures are in the sidecar's `layout` extension.
- The header's section links appear from `md`; search stays visible at every width, collapsing to its icon below `sm`.
- The main column is centred and capped wide enough for a four-card row; its side padding grows with the viewport.
- Reading text is capped well inside the column: recipe and menu bodies narrower than the column, leads and intros narrower still.
- Command cards fill a grid of 1, 2 (`sm`), 3 (`xl`) and 4 (`2xl`) columns. Cards with a before/after sort first so the grid opens on pictures.
- On a command page from `xl`, the title block and the Compare split sit side by side, the preview taking the larger share.
- Vertical rhythm between page sections is large and even; within a card, tight.

## Elevation & Depth

Lifted, ambient and soft: one shadow, `shadow-card`, layered from three faint shade layers. Surfaces are either flat on the ground (chrome, PrevNext) or lifted to card level; there is no second elevation step except the search dialog.

**Shadow Vocabulary:**
- `shadow-card`: every card at rest, the search trigger, the pressed filter chip, before/after tags. In dark mode it becomes a rule ring.
- `card-hover` (the `shadow-card-hover` token): a rule ring added to `shadow-card` on hover for linked cards; the card does not move or scale.
- `dialog`: a deeper two-layer shade for the search dialog only.

**The One Lift Rule.** A surface is either on the ground or one step up on `shadow-card`; hover adds an edge, not height.

## Shapes

Soft, small radii from the Tailwind scale: `rounded-md` for buttons, nav items and the logo tile; `rounded-lg` for cards, chips and the search trigger; `rounded-xl` for large panels (Compare, Prompts, How-to-ask, search dialog, filter track). Nav entries are rounded on the right only, with a thin rounded bar on the left marking the current page. Step numbers sit in full circles.

## Components

- **Header:** ground fill, rule bottom edge. A dark ink tile reading `ui` in mono beside the guide name; section links in ink-2 that turn ink and medium weight when current. Search trigger is a card-coloured field with `shadow-card`, muted text, and a `/` kbd on well.
- **Sidebar nav:** groups headed in small semibold ink; skill group heads are links to the skill page. Entries ink-2, mono for commands; current entry semibold ink with a two-pixel ink bar at the left. The current entry scrolls into view on route change.
- **Prompts:** term-filled block with a small header line ("Type in Claude Code"), one row per prompt divided by faint term-ink lines, a faint `›` gutter, the prompt in mono and selectable as a whole, and a copy button that shows a check and "Copied" briefly, or asks the reader to select the text when the clipboard refuses.
- **Compare:** a card-framed stage of two live iframes clipped at a shared divider. The divider is a `divider` line (a fixed near-black, `#1b1b1a`, in both themes because it sits on the examples' white page) with a small handle holding a vertical grip icon, a slider for keyboard (arrows, shift for larger steps, Home and End) and pointer drag. A figcaption offers Before, Split and After snaps, Replay for animated examples, and a muted hint.
- **Command card:** whole card is one link. A scaled, non-interactive preview stage on top whose split follows the pointer and resets to centre on leave; commands without an example show their first prompt in a small card instead. Below, the command name in mono and its purpose in ink-2. Hover adds the `card-hover` ring and underlines the name.
- **Filter chips:** a well track holding chip buttons; the pressed chip becomes a card with `shadow-card`; each shows a tabular count.
- **Menu step:** a card row with a well disc holding the step number, the command name in mono linking to its page, the skill name in muted, and a one-line note.
- **PrevNext:** two flat bordered links at a page's end, rule border darkening to ink-2 on hover.
- **Search dialog:** card with rule border and the `dialog` shadow, a large unboxed input, results as two-column rows (title, then muted location and detail), highlighted row on well, and a key-hint footer.

Focus everywhere is the global two-pixel focus outline with a small offset; components do not restyle it.

## Do's and Don'ts

### Do:
- Do set every command name and prompt in mono, and every other label in sans.
- Do let examples sit on a white page in both themes; the chrome themes, the examples do not.
- Do add a new surface as either flat on ground or a card on `shadow-card`.
- Do end every command path in a Prompts block with copy.

### Don't:
- Don't give chapters, skills or menus their own colour; the guide has no categorical palette.
- Don't use focus blue for anything but focus and selection.
- Don't put muted text on a well fill in light mode; it falls below AA. Use ink-2 there.
- Don't outline light-mode cards with rule; use the shadow.
- Don't move or scale cards on hover; add the ring.
