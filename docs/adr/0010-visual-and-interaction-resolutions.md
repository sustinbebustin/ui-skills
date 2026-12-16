---
status: accepted
---

# Visual and interaction contradictions

The owner delegated these to the recommended resolution.

| Cluster | Resolution | Dropped |
|---|---|---|
| `visual-008` accent dosage | Posture-scoped (ADR-0007): restraint keeps ibelick's "one accent per view" (`IBE-baseline-ui-046`); craft commits a palette (impeccable `colorize`, `new-work`) | none |
| `visual-092` viewport height | `svh` for heroes and layout heights, `dvh` only for app shells and overlays (emil `mobile-native`, `fix-layout-shift`) | `IBE-baseline-ui-018` "never h-screen; use h-dvh" |
| `visual-146` system font | Operate and Read surfaces (app UI) may default to the platform font (emil `apple-design`); Persuade and Experience surfaces need a sourced display face (impeccable `craft-floor`) | none |
| `interaction-a11y-091` destructive actions | Offer undo when recovery is safe; use an AlertDialog only when the action can't be undone; hold-to-confirm is an optional pattern | none; `IBE-baseline-ui-016` is narrowed from "every destructive action" to irreversible ones |

## Considered Options

- **ibelick wins on each.** It's the conservative baseline, but `h-dvh` everywhere causes layout jumps on mobile heroes. emil's `fix-layout-shift` documents exactly that failure.
- **impeccable wins on each.** A system-font ban in app UI contradicts native-platform convention, which is in scope by ADR-0001.
