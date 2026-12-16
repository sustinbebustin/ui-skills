---
status: accepted
---

# Target Claude Code only

The merged tool ships as a single Claude Code plugin. Directives gated to other harnesses are dropped: `<codex>`, `<antigravity>`, `<grok-build>`, `<github-copilot>`, and `harness:codex|grok-build|hermes|copilot|gemini|other` conditions, plus ibelick's `improve-ui/agents/openai.yaml`. That's 58 rows with fate `drop (non-target harness, ADR-0003)`. Directives gated to `<claude>` / `harness:claude-code` are kept.

## Considered Options

- **Portable (all harnesses).** Keep impeccable's multi-provider build: one source generating provider `SKILL.md` files, conditional blocks, and inline agent fallbacks (`plugin/skills/impeccable/reference/degraded/`). It reaches the most harnesses, but every harness quirk joins the build and test surface. Hook wiring alone covers 6 harness manifest formats (`skill/reference/hooks.md`).
- **Claude Code + Codex.** Keeps the second-largest conditional block set (`<codex>`, 28 rows), but doubles the trigger and eval matrix.
- **Chosen: Claude Code only.** It's the owner's harness, and `claude plugin eval` runs the whole Phase 3 suite. emil already ships Claude Code only.

## Consequences

- impeccable's provider build step, its `degraded/` inline-agent fallbacks and its non-Claude hook manifests aren't needed. The vendored engine (ADR-0002) still contains multi-harness hook code that becomes dead code to strip or ignore.
- Skill descriptions are written for the Claude Code skill listing only. impeccable already keeps a separate `claude-code-description` for it, which is shorter than its generic one and is the cause of the fall-through risks T20/T21 (`inventory.md` §6).
- Some `<codex>` anti-slop rules are absent from the Claude path upstream, e.g. `craft-floor.md:45-51` on tracking floor, card radii and sketchy SVG. They're dropped with this ADR. To keep any of them for Claude, re-add it explicitly with its own row.
- Making the tool portable later means rebuilding a provider layer.
