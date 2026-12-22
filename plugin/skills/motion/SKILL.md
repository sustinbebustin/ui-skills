---
name: motion
description: "Motion for web UI: build, fix, review and audit animations and transitions, easing and duration, springs, gestures (drag, swipe, sheets, hold-to-confirm), group choreography and stagger, interruptibility, and animation performance (jank, dropped frames, will-change). Also removes animation an interface doesn't need, finds where motion belongs, and names motion effects (what a squish, morph or overscroll is called). Use whenever the request is about how something moves on screen, even inside a broader polish or review. Not for React Native or Expo motion (native skill) or static visual polish (interface skill)."
argument-hint: "[animate|choreograph|gestures|interrupt · review|improve|performance|remove|find · vocabulary] [target]"
---

<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# Motion

Before acting, read the project's `DESIGN.md` if it exists. Precedence: detector bans, then the project's `DESIGN.md` (its motion rules and Do's and Don'ts), then the defaults below.

## Commands

Pick the command from the request, load its reference, and follow it. Ask only when the answer changes the outcome and can't be inferred; otherwise state the default you chose and proceed.

| Command | Use when | Reference |
| --- | --- | --- |
| `animate` | Build an animation or transition from scratch | [animate](reference/animate.md) |
| `choreograph` | Several elements move in response to one event: stagger, sequence, view swap, hero entrance, multi-step flow | [choreograph](reference/choreograph.md) |
| `gestures` | Drag, swipe, fling, sheets, snap points, pull to refresh, hold to delete | [gestures](reference/gestures.md) |
| `interrupt` | Animations that jump, restart, ignore clicks or can't be reversed mid-flight. For building a drag or swipe from scratch use `gestures`; for reviewing easing and duration use `review` | [interrupt](reference/interrupt.md) |
| `performance` | Janky, choppy or dropped-frame motion; which property to animate; CSS vs JS on performance grounds | [performance](reference/performance.md) |
| `remove` | "Feels slow", "too much animation", tone down motion. For finding places that should animate, use `find`; for fixing animations that should stay, use `improve` or `review` | [remove](reference/remove.md) |
| `find` | Where should this interface animate, and where shouldn't it. For fixing existing animations, use `improve` or `review` instead | [find](reference/find.md) |
| `review` | Review a diff or component's motion; ends in Block or Approve | [review](reference/review.md) |
| `improve` | Audit a codebase's motion and write fix plans for other agents | [improve](reference/improve.md) |
| `vocabulary` | "What's it called when…": name a motion effect | [vocabulary](reference/vocabulary.md) |

Spring tuning, frame-level smoothness and the remaining shared rules are in [principles](reference/principles.md).

`find`, `review` and `improve` stop at the report (`improve execute <plan>` hands a plan the user picked to a subagent); `remove`, `interrupt` and `performance` change existing motion and add none; `animate`, `choreograph` and `gestures` build.

## Posture

- **Craft** (`animate`, `choreograph`, `gestures`): apply the values below actively.
- **Restraint** (any pass over existing UI that didn't ask for motion, such as a polish or cleanup): add no animation unless explicitly requested, introduce no custom easing curves unless requested, keep interaction feedback animation at or under 200ms, and avoid animating background or color except on small local UI such as text and icons. Keep functional motion; remove decorative animation; replace dramatic effects with gentle micro-interactions and shorten animation distances to 10–20px.
- A project's `DESIGN.md` can set either posture for its own product ("never add motion unless asked"); follow it over these defaults.

## Canonical values

These hold in every command (ADR-0008, ADR-0009). Every curve, duration and spring config comes from the codebase's tokens or from here; never approximate.

- **Should it animate at all?** Decide whether to animate by asking how often users will see it: 100+/day (keyboard shortcuts, command palette) never, even when asked: a disqualifier, not a judgment call, so leave it instant and say why; tens/day near-imperceptible or nothing; occasional (modals, drawers, toasts) standard; rare or first-time is where delight lives. Use motion only for state change, feedback, loading and reveal, and never move data the user is reading for style: do not apply decorative spring mouse-tracking to functional data like a banking graph.
- **Easing.** Use custom easing curves instead of built-in CSS easings. Entering or exiting: ease-out; moving on screen: ease-in-out; hover and color: ease; constant motion: linear. Never ease-in on UI: ease-out at 200ms feels faster than ease-in at 200ms because the movement is immediate.

```css
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);
--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
--ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
```

- **Duration.** Use 150–250 ms for most transitions; press feedback 100–160 ms. UI motion stays under 300 ms; modals, drawers, sheets and toasts are the exceptions (200–500 ms). Reduce any other UI duration above 300 ms to 150–250 ms. Make exit transitions faster than enter, e.g. enter 250ms, exit 200ms.
- **Properties.** Animate `transform` and `opacity`, plus `clip-path` and blur under 20px. Animate only compositor properties: never animate width, height, top, left, margin or padding when neighbors should not move. Use `translateY(100%)` to offset an element by its own height. Add `will-change` only after observing a shift or dropped frames. Design against an 8ms frame budget (120Hz).
- **Springs.** Default to `bounce: 0` (critically damped). Bounce 0.1–0.3 only for momentum, drag-to-dismiss and playful moments. Use springs for anything a user can touch.
- **Interruption.** Use CSS transitions, not keyframes, for rapidly triggered interactions so they retarget mid-animation. Use `@starting-style` for enter animations; fall back to a `data-mounted` attribute where unsupported.
- **Stagger** only when order carries meaning or a list appears as a list; otherwise animate the group together.
- **`AnimatePresence mode="wait"`** only when a container changes both width and height between dense views; elsewhere `popLayout` or `sync`.
- **View transitions** for navigation and occasional in-page continuity; never on high-frequency or interaction-heavy UI.
- **Asymmetric timing.** Make deliberate press phases slow (hold-to-delete 2s linear) and make release snappy at 200ms ease-out.
- **Reduced motion and hover gating** ship with every animation: fewer and gentler under `prefers-reduced-motion`, not none; gate `:hover` motion behind `(hover: hover) and (pointer: fine)`.

## Bans

The detector enforces these; no project file overrides them except detector ignore config.

- Do not use bounce or elastic easing curves; use exponential ease-out (quart/quint/expo). Spring bounce in the sanctioned cases above is not an easing curve.
- Do not pulse status dots decoratively; reserve pulse for genuinely live data.
- Do not animate a decorative blinking cursor in hero or landing sections.
- Do not use continuously auto-scrolling marquee content; let readers move at their own pace.
- No slow animations that cannot be skipped.
