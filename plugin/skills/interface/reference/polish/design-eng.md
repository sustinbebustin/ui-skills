# Design engineering checks

Small details a polish pass catches by reading code and playing the interface, not by scanning.

## Taste

Study why the best interfaces feel the way they do. Reverse engineer animations. Inspect interactions. Be curious. Perceived speed is part of the design: a 180ms select animation feels more responsive than a 400ms one, so a slow interaction is a finding even when nothing is broken.

## Review format

On a component-level review of UI code (not an audit or critique, which use the shared findings table), give the findings as one markdown table with Before, After and Why columns, one row per issue, so each fix reads across a single row. The Why column says briefly why the change is right. Every row still carries its P-level in the After cell when the review feeds a larger report.

## Cheatsheet

- Headlines often want tighter tracking like `-0.02em` (craft posture only; restraint leaves tracking alone).
- A gradient that bands or looks muddy: use an eased gradient: extra color stops along an ease curve.
- Keep blur under 20px, animated `blur()` included. Heavy blur is expensive, especially in Safari.
- Only animate transform and opacity; they skip layout and paint.
- Add `will-change: transform` (only once you see it): a shift or dropped frames, never by default.
- Reduced motion: branch values in code, e.g. `const shouldReduceMotion = useReducedMotion();` then a zero-distance variant.
- For group entrances, follow the `motion` skill's choreograph (one entrance per container, non-uniform delays).

Motion decisions themselves belong to the `motion` skill: before writing any animation code, answer its decision questions (`/ui:motion animate`).

## Building components people love

1. **Developer experience is key.** The less friction to adopt, the more people will use it.
2. **Good defaults matter more than options.** Ship beautiful out of the box; most users never customize.
3. **Naming creates identity.** A memorable name beats a descriptive one when appropriate.
4. **Handle edge cases invisibly.** Pause toast timers when the tab is hidden. Fill gaps between stacked toasts with pseudo-elements to maintain hover state.
5. **Build a great documentation site.** Interactive examples with ready-to-use code snippets lower the barrier to adoption.

## Checking motion by eye

Review animations with fresh eyes, ideally the next day. Temporarily increase duration to 2-5x normal, or use browser DevTools animation inspector to slow playback, then ask:

- Do colors transition smoothly, or do you see two distinct states overlapping?
- Does the easing feel right, or does it start/stop abruptly?
- Is the transform-origin correct, or does the element scale from the wrong point?
- Are multiple animated properties (opacity, transform, color) in sync?
