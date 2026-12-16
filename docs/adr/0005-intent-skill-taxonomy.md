---
status: accepted
---

# Six intent skills, one owner per concern

The plugin exposes six model-invocable skills. Each owns a fixed set of concerns and routes to commands inside it, the way impeccable routes `/impeccable polish` to `reference/polish.md`.

| Skill | Owns | Built from |
|---|---|---|
| `design` | typography, color, layout, visual detail, taste, copy, responsive, accessibility, critique/audit procedure, non-motion performance, metadata, components, design process (new work, shaping, comps) | impeccable core + commands, ibelick `baseline-ui`/`improve-ui`/`fixing-accessibility`/`fixing-metadata`, emil `emil-design-eng`/`break-ui`/`fix-layout-shift`/`mobile-native`, and the non-motion parts of `apple-design` |
| `motion` | motion, motion performance, gestures, interruption | emil's motion skills, impeccable `animate` + motion-reviewer, ibelick `fixing-motion-performance` |
| `design-system` | DESIGN.md, tokens, learned taste | impeccable `init`/`document`/`extract`/documenter, ibelick `create-design-md`, emil `learn-taste` |
| `explore` | variants, canvases, taste canvases, live variant mode | ibelick canvases + taste, emil `prototype`, impeccable `live`/`generate` |
| `native` | iOS, Android and React Native app UI | impeccable `ios`/`android`/`*.native`, emil `animate-expo` |
| `swift` | Swift language engineering | emil `write-swift` |

`pick-ui-library` and `ask-sonner` become user-only references under `design`. Row-level ownership is computed from `evidence/taxonomy.json`: a unit's owner first, otherwise its concern's owner. It's shown as the Target column of the matrix.

## Considered Options

- **One hub skill** (impeccable's model; upstream `CLAUDE.md` calls `/` menu pollution "real"). About 60 always-loaded tokens and no inter-skill collisions, but every route rides on one description and one router table, and Swift and native would sit inside a UI hub.
- **Upstream granularity**, about 28 narrow skills. Most precise triggering per task, but about 2.5-3k always-loaded tokens; the current set costs about 3.4k (`inventory.md` §5). Many boundaries to keep collision-free: 17 of 28 representative prompts collide today (§6).
- **Chosen: six intent skills.** About 500 always-loaded tokens, and collisions are possible only at six boundaries.

## Consequences

- `design` is by far the largest owner: 2,518 kept + 265 pending rows, 1,983 of them impeccable (`inventory.md` §8). Its router and per-command references carry the token budget. See the token-budget ADR.
- Boundary prompts to test in Phase 3: design vs motion ("add micro-interactions", T2); design vs explore ("show me variants"); design vs design-system ("document our tokens"); native vs swift ("redesign the SwiftUI screen", T11).
- The review procedure (findings format, severity) is shared by `design` critique/audit and `motion` review. It has one owner, `design`, and `motion` reuses it.
- Amended after the consolidation: the `design` skill above is renamed `interface`, and `/ui:design` becomes a user-only router (`disable-model-invocation`) that takes any skill's command or a plain request and loads the skills that do the work, in order. This restores impeccable's one entry point (`/impeccable <prompt>`) without merging the skills: the six descriptions still steer automatic triggering, and the router adds no always-loaded tokens. `check.py lint` fails when a router row names a command its skill has no `reference/<command>.md` for. User-facing text keeps saying `/ui:design <command>`, since the router forwards it.
