---
status: accepted
---

# Agent behavior and tooling, scoped by command

The owner delegated these resolutions to the recommendation. Most of these contradictions are boundary problems, so each rule is kept and scoped to the commands where it applies.

| Cluster | Resolution |
|---|---|
| `agent-behavior-004` decide vs present options | Build, animate and polish commands decide. Explore, prototype and overdrive present options. |
| `agent-behavior-005` ask vs default | Ask only when the answer changes the outcome and can't be inferred. Otherwise choose a default, state it, and proceed. |
| `agent-behavior-006` report vs fix | Audit, review and plan commands stop at the report. Fix commands (harden, layout-shift, mobile, motion performance) apply the fixes. |
| `process-system-114` interview first | New surfaces get 2-3 questions (impeccable `new-work`). `explore` prototypes restate the brief and build (emil `prototype`). |
| `process-system-119` variant presentation | Live prototypes show one variant at a time at full size (emil). Comps use the side-by-side decision page (impeccable). |
| `process-system-120` fidelity | Comps test a direction only. Prototypes fully work. |
| `process-system-035` className helper | `cn` (clsx + tailwind-merge) when Tailwind is present, otherwise clsx; cva for variants. |
| `tooling-001` capture | Engine `shot` or host browser tools first. Use the Playwright harness only for video (emil `fix-layout-shift`). `measure.mjs` stays inside taste extraction. |
| `tooling-002` output directories | A single neutral root `.design/`, with `critique/`, `plans/`, `taste/` and `live/` subdirectories. This replaces `.impeccable/`, `plans/` and `taste/<slug>/`, and avoids the trademark (ADR-0002). |
| `tooling-003` detect on URLs | `detect <url>` runs where the engine supports it. Dropped: `IMP-critique-061`, which contradicts impeccable's own live/critique flow. |
| `engine-text-035` ask about build path | Never ask (`concept-seed`). Dropped: the `context` verb's "offer the choice once" (`IMP-engine:context-078`). |

## Considered Options

One global rule per axis (always decide, always ask, always fix). Each one breaks a command whose purpose is the opposite, e.g. an audit that silently edits code.
