---
name: native
description: "Native mobile app UI: iOS and iPadOS (SwiftUI, UIKit) and Android (Compose) screens that follow HIG and Material, adapting native designs across devices, auditing native apps, and React Native or Expo animation with Reanimated, gestures and haptics. Not for web or mobile-web UI (interface skill) or Swift language questions (swift skill)."
argument-hint: "[audit|adapt|animate] [target]"
---

<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# Native

- Precedence: detector bans, then the project's `DESIGN.md`, then the platform reference, then these defaults.
- Run `uie context` once per session from the project (`uie` is on PATH from the plugin's `bin/`). Its `## Platform` (`ios`, `android` or `adaptive`) picks the platform reference: [ios](reference/ios.md), [android](reference/android.md), both for `adaptive`. Read it before any design or audit work. If `uie` fails, read PRODUCT.md's `## Platform` directly.
- **`live`, `generate`, and the bundled `uie detect` are web-only.** If `setup.platform` is `ios`, `android`, or `adaptive`, don't lead with any of them.
- Design passes (polish, layout, typeset, colorize, clarify, harden and the rest) run through the `interface` skill, which follows the platform reference on native.

## Commands

- `audit`: [code-level quality audit against the platform](reference/audit.md)
- `adapt`: [adapt a native design to another device, orientation or platform](reference/adapt.md)
- `animate`: [React Native and Expo animation](reference/animate.md)
