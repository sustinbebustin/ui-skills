<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# principles: shared motion rules

Rules every command draws on, beyond the canonical values in SKILL.md.

## Springs, the Apple way

Use springs for anything a user can touch. Specify springs by damping ratio and response, not mass/stiffness/damping:

- **Damping ratio** controls overshoot. `1.0` = critically damped, no bounce. Lower = bouncier.
- **Response** is how quickly the value reaches the target. A spring has no fixed duration; its settle time emerges from the parameters.

Start most UI springs at damping 1.0 (critically damped, no bounce): default UI spring damping 1.0, response 0.3–0.4. Add bounce (damping ~0.8) only when the gesture itself carried momentum. Concrete values:

| Interaction | Damping | Response |
| --- | --- | --- |
| Move / reposition | `1.0` | `0.4` |
| Rotation | `0.8` | `0.4` |
| Drawer / sheet | `0.8` | `0.3` |

In Motion, default to `bounce: 0` springs; reserve bounce for momentum-driven interactions. Spring physics via motion, GSAP or a custom solver.

- Use independent X and Y springs for 2D motion; a single spring on a 2D distance desyncs.
- Hand release velocity to the spring, normalised as `gestureVelocity / (target − current)`.
- Project a flick's landing point as `current + (v/1000)·d/(1−d)`, with `d ≈ 0.998`.

## Frames and direction

- Make the in-between frames point at the outcome, not just interpolate blindly to it.
- For very fast motion, a subtle motion blur or stretch encodes speed.
- For glass and blur surfaces, animate blur radius and scale together on enter/exit, so the surface materializes rather than fades.
- Press feedback: `:active { transform: scale(0.97) }` with `transition: transform 100ms ease-out`. Combine blur masking with the `scale(0.97)` press for button state transitions.
- Prefer a faster-spinning spinner; it makes loading feel faster at the same load time.
- Animate transform and opacity, not height/width/top/margin/padding, when neighbors should not move.

## Clip-path and depth recipes

- **Hold-to-delete:** a clip-path `inset` overlay animates to `inset(0 0 0 0)` over 2s linear while pressed; release snaps back in 200ms ease-out.
- **Image reveal on scroll:** animate clip-path from `inset(0 0 100% 0)` to `inset(0 0 0 0)` when in view.
- **Comparison slider:** overlay two images and clip the top one with a clip-path `inset` adjusted by drag position.
- Use `rotateX`/`rotateY` with `transform-style: preserve-3d` for CSS depth effects without JavaScript.

## Libraries

Use plain CSS transitions for simple hover or fade. Use motion (Framer Motion) for springs, layout animations and enter/exit; the Web Animations API for choreography without a dependency; NumberFlow for animating numbers (counters, prices, stats); torph for animated text; `tw-animate-css` for entrance and micro-animations in Tailwind.

## Ambitious work

When the brief asks for an ambitious, authored surface (rare, first-time, or marketing moments):

- Welcome ambitious motion and interaction as long as it keeps semantics, performance and fallbacks.
- Author one motion moment; no scattered effects or identical section fades.
- Add the signature interaction, reveals and motion as their own phase, after layout and content settle.
- Techniques: View Transitions API for shared-element morphing (cross-document is unsupported in Firefox); animate data transitions by morphing chart states (D3 transition or View Transitions); WebGL (Three.js, OGL, regl) for effects CSS cannot express.
- Refine easing, stagger offsets and secondary motion; do not ship the first working version.
- For delight moments, build the motion with the `animate` command.
