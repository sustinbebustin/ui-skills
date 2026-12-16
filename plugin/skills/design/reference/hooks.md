<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# hooks: manage the design detector hook

Posture: changes only hook and detector config, through `uie hooks`.

Manage the **design detector hook** for the current project.

The plugin ships the hook in its own `hooks/hooks.json`, on by default: no install step and no consent step. The hook runs the design detector on direct edits to UI files (`.tsx`, `.jsx`, `.html`, `.vue`, `.svelte`, `.astro`, `.css`, `.scss`, `.sass`, `.less`, plus `.ts` and `.js` in projects with PRODUCT.md, DESIGN.md, or `.design/`). Rules run in two tiers: per-edit scans flag immediate mechanical defects (broken images, overflow, contrast failures, gradient text, glow shadows, design-system drift), while broader taste and rhythm checks run once in a deduplicated `Stop` deep pass over touched UI files (silent when clean). Set `hook.perEditRules: "all"` in `.design/config.json` to run every rule per edit. The per-edit scan has a 5-second timeout and the Stop pass a 30-second one. Clean plain `.ts`/`.js` files stay silent unless an issue fires; clean UI files emit a short ack unless `hook.quiet: true`. Reflexes no scanner catches live in [craft-floor.md](craft-floor.md).

**Config and scope.** Shared settings live in `.design/config.json` under `hook` (`enabled`, `quiet`, `auditLog`, `perEditRules`) and `detector` (`ignoreRules`, `ignoreFiles`, `ignoreValues`, `designSystem.enabled`, `extensions`). Developer overrides live in gitignored `.design/config.local.json`. Legacy env overrides (`UIE_HOOK_DISABLED`, `UIE_HOOK_QUIET`, `UIE_HOOK_LOG`) still win when set. Add server template stacks under `detector.extensions` as `{ "ext": ".blade.php", "engine": "html" }` (`engine` defaults to `"html"` or accepts `"text"`; suffix matching supports double extensions like `.html.erb` and adds to built-ins). Manual `uie detect` reads the same `detector` filters (`--no-config` bypasses them; `uie ignores` edits them directly); `hook.enabled` affects automatic hooks only.

**Claude Code** is the only harness: the hooks load with the plugin, so project `.claude/settings.local.json` and `.claude/settings.json` need no hook entries, and `hooks on`/`off` only toggles `hook.enabled`.

## Routing

First argument is the action (default: `status`).

| Action | What it does |
|---|---|
| `status` | Print hook state, shared/local config paths, ignores, and env overrides. |
| `on` | Set `hook.enabled: true` in `.design/config.json`. |
| `off` | Set `hook.enabled: false` in `.design/config.json`. |
| `ignore-rule <id>` | Append `<id>` to `detector.ignoreRules` (`overused-font` requires `--all-values`); project-wide suppression. |
| `ignore-file <glob>` | Append `<glob>` to `detector.ignoreFiles`; suppresses **every** rule for matching files. |
| `ignore-value <id> <value> [--shared] [--reason '...']` | Append a shared rule/value suppression to `.design/config.json`. |
| `ignore-value <id> <value> --local [--reason '...']` | Append a private suppression to `.design/config.local.json`. |
| `ignore-value <id> '*' --file <glob> [--file <glob>...]` | Disable one rule in matching files only (bare `'*'` without `--file` is refused). |
| `reset` | Remove project config and the dedup cache (never touches team-shared `.claude/settings.json`). |

## Flow

1. Resolve the action (default `status`) and run verbatim:

   ```bash
   uie hooks <action> [args...]
   ```

2. On `off`, add one line: "Done. New edits will not trigger the design hook in this project until you run `/ui:design hooks on`."
3. On `on`, report the resulting `hook.enabled` state and any env override that still disables it.
4. On `ignore-value`, `ignore-file`, or `ignore-rule`, print the output (default is shared `.design/config.json`; pass `--local` only when asked for a private exception).
5. On `status`, print the output without commentary unless asked a follow-up.

## Triage findings

The hook never writes ignore config; route every exception through `uie hooks`. Triage each finding into three outcomes:
- **Real design problem**: fix it; never add an ignore to skip a fix.
- **Confident false positive or sanctioned exception**: persist the narrowest ignore yourself and disclose it. Name concrete evidence in `--reason` as `'<who decided: evidence>'` (demo/fixture, bad-design docs, literal domain motion, or an actual user confirmation; write "user confirmed" only when they did).
- **Unsure**: leave it standing with a one-line reason; ask only when you cannot decide.

Self-serve stops at `ignore-value`; ask the user before adding `ignore-file` or `ignore-rule`. Follow the narrowest-scope ladder:
1. **Value-specific** (`overused-font`, `bounce-easing`, or any line printing `ignore-value <rule> <value>`): run `uie hooks ignore-value` with `--reason` (never `ignore-rule overused-font` for one font).
2. **One rule in one file** (no value command, such as `side-tab`): inspect with `uie detect <path>`, then run `uie hooks ignore-value <id> '*' --file '<path>' --reason '...'`.
3. **Whole file** (`ignore-file <path>`): only when the entire file is out of review scope (fixture, generated artifact, deliberate slop demo); it silences all current and future rules permanently.
4. **Whole rule** (`ignore-rule <id>`, or `ignore-rule overused-font --all-values`): only when the user asks to suppress that rule project-wide.
5. **Inline waivers**: prefer config ignores; use `uie-disable <rule>` (whole file) or `uie-disable-line` / `uie-disable-next-line` (one line, optional reason after `:` or `--`) only when a standalone exported file must carry its own waiver (`--no-inline-ignores` or `--no-config` bypasses it).

```bash
uie hooks ignore-value overused-font Inter --shared --reason 'User confirmed Inter is intentional'
uie hooks ignore-value bounce-easing bounce-ball --shared --reason 'Agent: literal ball-bounce animation'
uie hooks ignore-value design-system-font-size '*' --file 'src/overlay/widget.js' --reason 'Widget uses its own type scale'
uie hooks ignore-rule overused-font --all-values --reason 'User asked to ignore overused fonts generally'
uie hooks ignore-file 'src/legacy/Card.tsx'
```

## Constraints and failure modes

- Never hand-edit `.design/config.json` or `.design/config.local.json` from this command; always use `uie hooks` so schema validation runs. Exception: `detector.extensions` has no admin subcommand, so edit only that field when adding a template stack.
- Never modify the hook launcher or engine binary from this flow.
- **Trust disclosure**: when asked, state plainly that the hook runs the engine unsandboxed with the agent's environment and network access, and that the engine is built from source vendored in this plugin; **never** call it sandboxed.
- Post-edit hooks emit reminders and never block writes.
- Malformed `.design/config.json` or `config.local.json` files are ignored gracefully and flagged by `uie hooks status`.
- For project-wide disable requests, lead with `/ui:design hooks off` (`UIE_HOOK_DISABLED=1` overrides a single shell).
