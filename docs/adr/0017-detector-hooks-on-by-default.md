---
status: accepted
---

# Detector hooks are on by default

The plugin ships the engine's detector as Claude Code hooks, enabled without a consent step:

- `PostToolUse` on `Edit|Write`: a mechanical per-edit scan of UI files, with a 5-second timeout.
- `Stop`: a deep pass over touched UI files, with a 30-second timeout. It's silent when clean.
- `SessionStart`: context boot.

A project turns hooks off, or ignores rules, files or values, in `.design/config.json` (ADR-0013 root). The keys keep impeccable's shape: `hook.enabled`, `hook.quiet`, `hook.perEditRules`, `detector.ignoreRules`, `detector.ignoreFiles`, `detector.ignoreValues`, `detector.extensions` (`skill/reference/hooks.md:5-7`).

## Considered Options

- **Per-edit on, deep pass opt-in.** Avoids the Stop cost and keeps taste opinions out of unrelated work.
- **Opt-in per project.** This is impeccable's own model: hooks stay inert until local `hook.consent` is `"accepted"` (`hooks.md:17`). It costs nothing by default, but enforcement happens only when someone remembers to enable it.

## Consequences

- impeccable's consent and auto-repair flow (`hook.consent`, `MANUAL_DETECTOR_REQUIRED`) is removed from the vendored engine and the prose.
- Every UI edit in every project pays up to 5s, and sessions that touched UI files pay up to 30s at Stop. Findings enter context in non-design sessions too.
- Detector rules must agree with the merged canon, or the hooks will fight the skills. The open case is `bounce-easing` against emil's sanctioned springs (ADR-0008). A Phase 3 check runs the detector over the canonical motion examples and requires zero findings.
- The `hooks.json` shell wrapper loses its Windows and PowerShell branches and the `IMPECCABLE_HOOK_HARNESS: "vscode"` env (ADR-0003).
