<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# Craft floor

Load this after direction is settled; build without announcing it. A pinned brief or committed visual world overrides anything here except a ban. When the design hook is active, act on its mechanical findings instead of re-auditing them.

## Verify

Check these together in each batched look at the render (web: `uie shot <page or url>`). When the app cannot run, start with committed visual-regression goldens or screenshot fixtures; verify target and freshness against current tokens, CSS, components, or assets, resolve conflicts, and compare theme/variant captures.

- **Contrast:** body/placeholder ≥4.5:1, large text ≥3:1. On colored surfaces, tint secondary text from that hue or foreground; never gray.
- **Depth:** shadows carry an offset and soft blur; zero-offset colored halos are decoration.
- **Spacing:** tight groups, generous separation, more space above a heading than below it. Check computed values.
- **Type:** body measure 65-75ch, display max 6rem, tracking floor -0.04em, balanced headings, clear scale/weight steps. Test real copy at every breakpoint and fix overflow.
- **Motion:** one authored moment, not scattered effects or identical section fades. Curves, durations and animatable properties come from the `motion` skill's canonical values.
- **States:** hover, disabled, loading, error, empty, plus real content, working controls, responsive layout, keyboard focus.
- **Browser surfaces:** theme text selection, caret, scrollbars, focus rings, underline offset, and tabular numerals from the palette instead of shipping browser defaults.
- **Copy:** the product's own language; controls name their action; errors name problem and recovery. Ask before replacing factual copy or adding claims.
- **Coverage:** every brief requirement present and findable within seconds.

## Refuse

Category defaults, not bans (except where marked ban): the brief can earn them; unchosen, rewrite the element.

Page scaffolds:

- Same-size icon+heading+text card grids as page structure; nested cards are always wrong.
- Hero-metric template: big number, small label, supporting stats, accent.
- Kicker or eyebrow above a heading (ban: no brief earns it back; delete the label).
- Section numbers (01 / 02 / 03) unless sequence carries needed information.
- Modals for tasks needing neither interruption nor protected focus.

Surface habits:

- Gradient text (use weight or size).
- Glass and blur as decoration rather than a specific effect.
- A bar down one side of a rounded box (one-sided border, inset shadow, or pseudo-element), any color or state. Use a full border, tint, or leading icon/label.
- Hard offset shadows (`box-shadow: 4px 4px 0`) outside a genuinely neobrutalist world.
- Sparklines, progress rings, and soft-shadowed rounded rectangles standing in for content.
- Monospace as a "technical" costume rather than for code, data, or measurement.
- System display faces (Impact, Arial Black, platform sans) as an own-world display voice on Persuade and Experience surfaces; Operate and Read surfaces may default to the platform font. Source and self-host a matching face (Google: `uie font-fetch <Family>`); closest installed font is a failure.
- Unicode glyphs or emoji standing in for icons. Draw icons from a real library or authored SVG in one consistent stroke and weight.
- Geometric masks (circle, polygon, radial-gradient cutout) approximating an organic photographic contour; derive an alpha matte or produce a cut-out asset.
- Loaded symbols as ornament (ban): emblems tied to militarism, supremacy, or hate movements (e.g. Rising Sun rays, Confederate battle flag, Nazi-era insignia or stylised variants); reach for neutral forms instead. Factual documentation stays as is.
- Light or dark picked by category instead of the physical use scene (who, where, ambient light).

## Baseline

These hold in every command, under both postures. Apply these constraints to any UI work in this conversation. To review a file against them, output for each violation:
- violations (quote the exact line/snippet)
- why it matters (1 short sentence)
- a concrete fix (code-level suggestion)

- Use the project's existing component primitives first. For anything with keyboard or focus behavior use accessible primitives (Base UI, React Aria, Radix), preferring Base UI for new ones when the stack allows; never mix primitive systems within one interaction surface, and never rebuild keyboard or focus behavior by hand unless explicitly requested.
- On a Tailwind stack, use the `cn` utility (`clsx` + `tailwind-merge`) for class logic (plain `clsx` without Tailwind; `cva` for real variants), `size-*` for square elements instead of `w-*` + `h-*`, and existing theme or Tailwind color tokens before introducing new ones. When JavaScript animation is required, use `motion/react` (formerly `framer-motion`).
- Destructive actions: offer undo when recovery is safe; use an `AlertDialog` only for actions that can't be undone.
- Use structural skeletons for loading states, and never block paste in `input` or `textarea` elements.
- Use `text-balance` for headings and `text-pretty` for body and paragraphs; `truncate` or `line-clamp` for dense UI.
- Use a fixed `z-index` scale (no arbitrary `z-*`).
- Pause looping animations when off-screen, and avoid animating large images or full-screen surfaces.
- Never use `useEffect` for anything that can be expressed as render logic.
- Never use purple or multicolor gradients, or glow effects as primary affordances.

## Restraint posture

Polish and cleanup passes over existing UI (`polish`, `distill`, `quieter`, `layout`, `clarify`, `harden`, `adapt`, `onboard`, `optimize`, `improve`) take the restraint posture unless the project's DESIGN.md sets its own. Under it:

- Never use gradients unless explicitly requested, and never modify `letter-spacing` (`tracking-*`) unless explicitly requested.
- Use the Tailwind default shadow scale unless explicitly requested, and limit accent color usage to one per view.
- Add no motion; the `motion` skill's restraint rules govern anything that already moves.

Build and typography commands (`shape`, new-work, `typeset`, `colorize`, `bolder`, `delight`, `overdrive`) take the craft posture and apply the floor above at full strength.

The floor holds mechanics, not direction. With every check green, spend the page on the committed world; when torn between refined and committed, commit.
