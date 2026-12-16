---
status: accepted
---

# Token budget: 200-token descriptions, 3k-token SKILL.md, references on demand

The token budget applies to each of the six skills (ADR-0005). Tokens are estimated as characters/4, the same estimate the inventory uses.

| Tier | Loaded when | Cap |
|---|---|---|
| Frontmatter `description` | every session | 200 tokens per skill, 1.2k total |
| `SKILL.md` body | skill invoked | 3k tokens (router, core rules, posture) |
| `reference/<command>.md` | command routed | No fixed cap. A skill's total for a covered command must not exceed what the originals load for it. |

Baseline (`inventory.md` §5, in-scope units only):
- **Always-loaded today:** about 3.2k tokens. emil is about 2.3k, ibelick about 1.1k, and impeccable about 50, because Claude Code reads its short `claude-code-description`.
- **On invoke:** up to about 72k (emil), 33k (ibelick) and 1.8k plus 93k of references (impeccable).

## Considered Options

- **Only the originals-sum criterion, with no caps.** `design` (about 2.8k surviving rows) could then load a large body on every design prompt.
- **Tighter caps: 120-token descriptions and a 2k body.** Descriptions that short risk more fall-through. Prompts T20 (copy) and T21 (simplify) already fall through today.

## Consequences

- `design` must be a thin router with per-command references. Its core rules (craft floor, posture, review procedure) have to fit in 3k tokens.
- CI measures every tier and fails when a cap is exceeded or a command's load exceeds its originals' load.
- Amended once the consolidation finished (ADR-0004): the comparison against the originals' load is retired with the evidence base. CI keeps the fixed caps: 200 tokens per description, 1.2k for all descriptions, 3k per `SKILL.md` body.
