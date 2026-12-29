---
version: 1
slug: "plugin-guide-index-html"
primary_target: "plugin/guide/index.html"
related_targets: ["guide/app"]
---

# Surface: ui command guide

- Scope: the whole guide (all commands, each skill, each command, menus) opened locally with `uie guide`.
- Mode: Read. Returning developers look up what a command does, copy its prompt, and find ideas for chaining commands into a build.
- Audience and job: see PRODUCT.md (Users, Product Purpose).
- Proof: the live before/after examples in guide/<skill>.md; nothing invented.
- Constraints: one self-contained offline HTML file; React + Tailwind + Vite build; bundled fonts; light and dark from system appearance; WCAG 2.2 AA.
- Decision: the user rejected the earlier "technical cookbook" direction (rainbow chapter colours, narrow display type) and asked for the impeccable.style docs pattern: sidebar docs layout, a command grid with before/after previews, and its command-page shape.

## Direction contract

- **THESIS:** The guide is a quiet docs site whose pictures are the commands' own before and after: a reader scans a grid of live previews, opens one, wipes between the two states, and copies the prompt.
- **OWN-WORLD:** Neutral pale-grey ground, white cards with a soft three-layer shadow, near-black ink, no brand colour; the examples bring the only colour. Instrument Sans for text, JetBrains Mono for command names and prompts. Prompts sit in a near-black terminal block. Dark appearance is the same layout on near-black with hairline-ringed cards.
- **STORY:** The visitor lands on all commands, reads how to ask, filters the grid by skill or scrubs a card's preview, opens a command, drags its before/after divider, copies a prompt from Try it, and follows related commands, the sidebar, a menu, or `/` search to the next one.
- **FIRST VIEWPORT:** Header (wordmark, Commands and Menus, search with `/`). Sticky left sidebar: Start here, the menus, then each skill's commands in mono with the open page marked. Main column: "See what every command does", a one-sentence lead, and the How to ask panel; the Pick a change grid starts at the fold.
- **FORM:** User-directed reference: the impeccable.style docs route (sidebar layout, command shelf with before/after split cards, command page with title left and comparison right). Taken as layout and structure only; their wordmark, name, yellow accent and Albert Sans are not used. Signature: the before/after wipe, scrubbed by hover on cards and dragged (or moved with arrow keys) on command pages.
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with verification in a real browser, the user's look, and DESIGN.md"

## Open decisions

- None blocking.
