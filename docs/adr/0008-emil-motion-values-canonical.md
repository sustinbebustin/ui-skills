---
status: accepted
---

# emil's motion values are canonical in `motion`

Where motion values conflict, the `motion` skill uses emil's. The canonical set:

- Entrance ease-out is `cubic-bezier(0.23, 1, 0.32, 1)`.
- UI motion stays under 300ms; overlays (modals, drawers, sheets, toasts) are the exception.
- Animate `transform` and `opacity`, plus `clip-path` and blur under 20px.
- Design against an 8ms frame budget (120Hz).
- Add `will-change` only after observing a shift or dropped frames.

This resolves contradictions `motion-perf-018`, `-026`, `-037`, `-041`, `-044` and `-078`. Rows on emil's side of each contradiction are kept, including ibelick rows that agree with him (`IBE-baseline-ui-023`, `-025`). The other side gets 18 rows with fate `drop (superseded by emil canonical motion value, ADR-0008)`. Most are impeccable's: `animate.md` property palette and 300-500ms timings, `optimize.md` 16ms budget, `craft-floor.md:13` "reach past transform/opacity". Two are ibelick's: the 8px blur cap and `will-change` only during an active animation.

## Considered Options

- **emil + an "overdrive" exception.** Emil's values by default, with impeccable's richer palette and longer view transitions allowed in ambitious work. It keeps both stances but adds a scoping rule.
- **Decide each cluster separately.**
- **Chosen: emil canonical.**
  - Emil supplies 583 of the 757 surviving `motion` rows (`inventory.md` §8).
  - He restates these values consistently across 5 of his skills.
  - His eval suite graded them: `5eb02f7:evals/animate/*/graders/strong-ease-out.md`, `under-300ms.md`, `no-transition-all.md`.

## Consequences

- impeccable's `animate` and `optimize` commands, and the craft floor's motion line, are rewritten to emil's values when merged into `motion` and `design`.
- impeccable's detector bans bounce and elastic easing outright (`IMP-registry-010`, "feel dated and tacky"). emil allows bounce 0.1-0.3 for momentum, drag-to-dismiss and playful moments (cluster `motion-perf-020`, classified complementary). Whether the detector flags emil-sanctioned springs is unverified. If it does, the detector rule needs a scope exception; checking this is a Phase 3 task.
- View-transition scope (`motion-perf-066`) and emil's own internal contradictions (`motion-perf-019`, `-053`, `-059`) aren't covered here; they're decided separately.
