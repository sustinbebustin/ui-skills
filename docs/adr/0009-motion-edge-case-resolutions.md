---
status: accepted
---

# Motion edge cases: spring default, stagger, `mode="wait"`, view transitions

Four contradictions left after ADR-0008. Three are inside emil's own skills; one is between ibelick and impeccable.

| Cluster | Resolution | Kept side | Dropped |
|---|---|---|---|
| `motion-perf-019` default spring | `bounce: 0` (critically damped) by default; bounce 0.1-0.3 only for momentum, drag-to-dismiss and playful moments (cluster `motion-perf-020`) | emil `apple-design:85`, `choreograph` | `{duration: 0.5, bounce: 0.2}` "Apple-style" default in emil `animate:137`, `emil-design-eng`, `improve-animations`, `review-animations` |
| `motion-perf-053` stagger | Stagger only when order carries meaning or a list appears as a list; otherwise animate together | emil `choreograph:22` ("Order without meaning is just delay"), impeccable `animate` | "stagger whenever multiple elements enter together" in emil `emil-design-eng:605`, `animate`, `find-animation-opportunities` |
| `motion-perf-059` `AnimatePresence mode="wait"` | Allowed only when a container changes both width and height between dense views; elsewhere use `popLayout`/`sync` | both, scoped: emil `choreograph/RECIPES.md:214` and `interrupt-ui:50` | none |
| `motion-perf-066` view transitions | For navigation and in-page continuity on occasional state changes; not on high-frequency or interaction-heavy UI | both, scoped: impeccable `animate.md:71`, ibelick `fixing-motion-performance:111` | none |

## Why

- The bounce-0 default agrees with emil's own bounce allowance and with impeccable's `bounce-easing` detector rule. The 0.2 default would conflict with both.
- On stagger, the specialist skill for groups (`choreograph`) and impeccable agree. The general skills restate an older, blunter rule.
- The `mode="wait"` and view-transition conflicts are boundary problems, not opposite values. Scoping keeps both rules. The view-transition boundary reuses emil's existing frequency tiers (`animate/SKILL.md:45`), so it adds no new concept.

## Considered Options

- Spring: keep `bounce: 0.2`. Rejected: it likely trips the detector and contradicts emil's bounce rule.
- Stagger by default. Rejected: it contradicts emil's group-motion specialist.
- `mode="wait"`: never, or as the general default. Rejected: each loses a correct case.
- View transitions: navigation only, or anywhere continuity matters. Rejected: each discards one source's valid concern.
