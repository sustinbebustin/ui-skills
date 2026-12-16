## 6. Trigger-collision analysis

Static analysis of the frontmatter descriptions only. The listing a harness shows the model, with all three sources installed together, holds:

- 1 impeccable skill. In Claude Code it uses `claude-code-description`, which `plugin/skills/impeccable/SKILL.md` ships as its `description`.
- 17 model-invocable emil skills. Another 5 are `disable-model-invocation: true` and fire only on `/name`: `ask-emil`, `learn-taste`, `pick-ui-library`, `prototype`, `review-animations`.
- 15 ibelick skills.

That's 33 auto-triggerable descriptions. Impeccable's 5 agents are in the Agent listing, not the Skill listing. A prompt **collides** when two or more descriptions claim it. It **falls through** when none do. Phase 3 replaces this static read with a measured trigger matrix.

Impeccable's Claude Code description is deliberately broad: "Use to design, redesign, critique, audit, polish or animate a frontend: websites, landing pages, dashboards, app UI, components, native iOS/Android screens, or a design system (DESIGN.md)." It claims almost every UI prompt, so most collisions are "impeccable + a narrow skill".

| # | Representative prompt | Skills whose description claims it (quoted phrase) | Verdict |
|---|---|---|---|
| T1 | "the settings modal just appears instantly... make it animate in" (emil case `animate-modal-abrupt`) | emil `animate` ("animate something... build a transition"); impeccable ("animate a frontend") | Collision, 2 |
| T2 | "Add tasteful micro-interactions to the sidebar and cards so the app feels more alive" (impeccable case `motion`) | impeccable ("animate"); emil `animate` ("make a component feel alive"); emil `find-animation-opportunities` ("make this feel more alive") | Collision, 3 |
| T3 | "the progress bar animation stutters while the dashboard loads" (emil `perf-progress-width`) | emil `animation-performance` ("janky, choppy, stutters, or drops frames"); ibelick `fixing-motion-performance` ("animations stutter, transitions jank") | Collision, 2; near-identical scope |
| T4 | "The checkout flow feels rough around the edges. Do a final pass before we ship" (impeccable `polish`) | impeccable ("polish"); ibelick `baseline-ui` ("fast cleanup or polish pass"); ibelick `improve-ui` ("refine, improve, or clean up an interface"); emil `emil-design-eng` ("UI polish") | Collision, 4 |
| T5 | "Be honest: what is wrong with our signup page from a UX perspective?" (impeccable `critique`) | impeccable ("critique"); ibelick `improve-ui` ("review"); emil `emil-design-eng` ("reviewing a UI component's interactions and polish") | Collision, 3 |
| T6 | "Check our modal and form components for accessibility problems" (impeccable `a11y_review`) | ibelick `fixing-accessibility` ("reviewing WCAG compliance"); impeccable ("audit") | Collision, 2 |
| T7 | "Write a DESIGN.md for this app." (impeccable `design_md`) | impeccable ("a design system (DESIGN.md)"); ibelick `create-design-md` ("Create or update a DESIGN.md"); emil `learn-taste` writes "rules... in DESIGN.md" but is user-only | Collision, 2; both write the same file in different formats |
| T8 | "Build our pricing page in the style of linear.app" | ibelick `extract-taste` ("build 'in the style of' something"); impeccable ("design") | Collision, 2 |
| T9 | "Build a swipe-to-dismiss bottom sheet that follows the finger" | emil `gestures` ("sheet... swipe-to-dismiss"); emil `apple-design` ("drag/swipe/sheet interactions"); emil `mobile-native` ("a bottom sheet"); impeccable ("components") | Collision, 4. emil's own case `apple-photos-viewer` already `accept`s both `apple-design` and `gestures` |
| T10 | "Our web app works in Chrome but feels wrong on my phone" | emil `mobile-native` ("works in Chrome but feels wrong on my phone"); impeccable ("native iOS/Android screens", which actually means native apps) | Collision, 2; "native" means different things |
| T11 | "Our SwiftUI settings screen looks dated. Redesign it" (impeccable `ios_screen`) | impeccable ("native iOS... screens"); emil `write-swift` ("writing, reviewing... Swift") | Collision, 2 (design vs language) |
| T12 | "Make a launch video for our app" | ibelick `filming-software` ("launch videos"); ibelick `device-frames` ("launch videos") | Collision, 2; same phrase in both |
| T13 | "A hero image of the dashboard on a laptop for the launch post" | ibelick `photographing-software` ("hero images"); ibelick `device-frames` ("product images... App Store-style visuals") | Collision, 2 |
| T14 | "Stagger the list items on dashboard load" | emil `choreograph` ("staggered list... hero entrance"); emil `animate` ("build a transition") | Collision, 2 |
| T15 | "The dialog can't be closed while it's opening" | emil `interrupt-ui` ("can't be closed while it's opening"); emil `animate` ("how it interrupts") | Weak collision, 2 |
| T16 | "Explore 4 versions of the pricing card side by side" | ibelick `create-canvas` ("explore, compare, and iterate on anything"); ibelick `component-canvas` ("explore existing UI components and their variants"); impeccable ("design"); emil `prototype` (user-only) | Collision, 3; `create-canvas` claims "anything" |
| T17 | Any UI prompt | ibelick `ui-skills-root` ("Use before UI-related work") claims every UI prompt by design, and its body calls the ui-skills.com CLI | Universal collision |
| T18 | "Move the cart state to a Zustand store. No visual changes." (impeccable negative `redux_state`) | ibelick `ui-skills-root` ("before UI-related work") is the only risk | Should fire none |
| T19 | "Make the file upload handle long filenames, errors, 0 files, 500 files" (impeccable `harden_errors`) | emil `break-ui` ("long names... zero items... huge counts"); impeccable's non-Claude `description` says "edge cases", its Claude Code description does not | Collision outside Claude Code; in Claude Code `break-ui` only, though impeccable's eval expects impeccable |
| T20 | "Rewrite the confusing button labels and error messages in signup" (impeccable `ux_copy`) | impeccable's non-Claude description ("UX copy"); its Claude Code description names no copy work; no other skill claims copy | Fall-through risk in Claude Code |
| T21 | "The project form has 14 fields and people abandon it. Simplify it." (impeccable `clarify_distill`) | impeccable's non-Claude description ("simplify"); its Claude Code description says "redesign" only | Fall-through risk in Claude Code |
| T22 | "Our app is all grey. Add color and a dark mode." | impeccable only ("design, redesign") | Single owner |
| T23 | "Content jumps when the fonts load / fix CLS" | emil `fix-layout-shift` only | Single owner |
| T24 | "Fix the OG image and social share preview" | ibelick `fixing-metadata` only | Single owner |
| T25 | "what's it called when a button squishes on press?" | emil `animation-vocabulary` only | Single owner |
| T26 | "Sonner toasts render behind my dialog" | emil `ask-sonner` only | Single owner |
| T27 | "Show me what I built this week" | ibelick `session-reels` only | Single owner |
| T28 | "The app feels over-animated, tone it down" | emil `remove-animations` ("too much animation... tone down"); impeccable's non-Claude description ("making... loud UI quieter") | Collision outside Claude Code |

Name collisions, separate from description collisions:

- emil skill `animate` and the impeccable command `/impeccable animate`.
- impeccable's `pin` verb creates `/audit`, `/polish`, `/animate`... shims (upstream `CLAUDE.md`). A pinned `/animate` would shadow or clash with emil's `animate` skill.
- Both emil and impeccable use the word "audit" for different procedures (`improve-animations` AUDIT.md vs `/impeccable audit`).

Summary:

- Of 28 representative prompts, 17 collide in every harness and 2 more collide outside Claude Code (T19, T28).
- 2 risk falling through in Claude Code only (T20, T21), because impeccable ships a shorter Claude Code description than its generic one.
- 6 have a single owner; 1 is a negative that should fire nothing (T18).
- 1 skill (`ui-skills-root`) collides with everything.
- The densest cluster is motion: 11 emil skills plus impeccable plus ibelick `fixing-motion-performance`.
