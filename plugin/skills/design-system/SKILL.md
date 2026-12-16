---
name: design-system
description: "Project design system files: write, refresh or reconstruct DESIGN.md (tokens in YAML frontmatter, intent in prose) from a codebase or a public URL, capture product truth in PRODUCT.md (init), extract repeated UI into shared components and tokens, and turn a session's design corrections into DESIGN.md rules. Use when asked to document, record or update a design system, style guide, design tokens or DESIGN.md. Not for building or restyling UI (design skill) or for motion (motion skill)."
---

<!-- Derived from pbakaus/impeccable@c28cabf, modified -->

# design-system

One DESIGN.md format for the whole plugin (ADR-0012). Every other `ui` skill reads DESIGN.md before it works, and its Do's and Don'ts can override their defaults, so this skill owns how the file is written.

| Command | Use it for | Load |
|---|---|---|
| `document` | Write or refresh DESIGN.md: record the incumbent system from code (repository mode), reconstruct one from a public site (URL mode), or seed one before code exists | [document](reference/document.md) |
| `extract` | Pull repeated components, hard-coded values and patterns into the shared system, then migrate their uses | [extract](reference/extract.md) |
| `init` | Capture durable product truth in PRODUCT.md; never writes DESIGN.md | [init](reference/init.md) |
| `learn-taste` | Turn the user's corrections in this session into DESIGN.md rules with their why, or lint checks. Runs only when the user asks | [learn-taste](reference/learn-taste.md) |

With no command, infer it from the request: "document our tokens" or "write a DESIGN.md" is `document`; "make these three buttons one component" is `extract`; "remember that I want X" is `learn-taste`. Ask only when two commands would produce different files.

## The format in one paragraph

DESIGN.md is YAML frontmatter plus canonical Markdown sections. Exact values live only in the frontmatter's token groups (`colors`, `typography`, `rounded`, `spacing`, `components`); prose says where and why each token applies. Tokens come from named shared tokens in the project; mapping observed values to roles happens only after the user confirms it. [document](reference/document.md) is the full spec, and the other commands follow it.

## System rules for every command

These apply whenever a `ui` command touches styles, not only inside this skill.

- Read DESIGN.md, representative tokens, shared components, patterns, and neighboring flows, or follow coherent project conventions when no formal system exists.
- Do not invent values when the repository provides a token or component contract.
- MUST use Tailwind CSS defaults unless custom values already exist or are explicitly requested.
- Role names and tokens should describe purpose rather than values. Name reusable spacing and container roles semantically.
- Define primitive values and semantic tokens when the project has a token system. Theme changes should normally remap semantic roles.
- Merge similar styles, use utilities consistently.
- Maintain a short terminology glossary when inconsistency spans the product.
- Missing DESIGN.md never erases coherent code identity; document it instead of inventing one.

### Drift

Classify each drift before fixing it: a **missing token** that needs a reusable value, a **one-off implementation** that a shared component should replace, a **conceptual mismatch** against comparable product areas, or a **local defect** that is incomplete or inconsistent. Fix the cause at the narrowest correct level, and ask whenever a binding system principle cannot be inferred.

Drift signals to check for: Colors not using design tokens; Using wrong tokens, mixing token types; Values that don't update on theme change; and Visual consistency (colors, typography, spacing, components) across comparable areas.

Remove debug code, dead styles, and polish-created duplication, replace one-offs with shared components, and promote only genuinely reusable values to tokens.

## Reuse

Reach for the existing system first. If a new primitive is required, state why the existing system cannot express the decision.

## When DESIGN.md changes

- An addition to an existing surface inherits its world: no concept tournament, and no DESIGN.md change unless the user approves a durable system change. On a new or replacement world, the documenter writes DESIGN.md from the built world at finish; ordinary extensions do not rewrite DESIGN.md.
- A surface brief stays small (scope, mode, audience, job, proof, constraints, direction, open decisions) without duplicating PRODUCT.md or DESIGN.md tokens.
- After a build's last correction, if DESIGN.md exists at the write boundary on a new or replacement world or approved system change, show it first. Ask with AskUserQuestion: refresh, overwrite, or merge. Then spawn the shipped documenter, `ui:documenter`, in parallel with the post-correction review (respawn it after any later correction batch once the prior run returns), passing the project root, artifact path, direction contract, PRODUCT.md, [document](reference/document.md), write boundary, and that choice. Without subagents, follow [document](reference/document.md) yourself in a separate pass and say so at finish.
- New, replacement, seeded worlds, and approved system changes must write token-bearing DESIGN.md and `.design/design.json`; extensions check against the incumbent system, preserve files, report evidence, and leave pre-existing drift alone.
- When a world named in the request has to be written from the engine's catalog and `uie world <id>` writes nothing, ask, then replace DESIGN.md and `.design/design.json` with `--print`'s `design_md` and `sidecar`.
- When a replacement world was rolled over a seeded one, tell the documenter at finish that this world replaced the seeded one.
- Record a standing preference as a brand commitment in PRODUCT.md.
