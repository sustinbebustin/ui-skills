---
status: accepted
---

# One review procedure, owned by `design`

Every review, critique and audit command in the merged plugin uses one finding format, and `motion` reuses it (ADR-0005). The owner delegated these resolutions to the recommendation.

- **Severity (`critique-copy-001`).** P0-P3 (Blocking, Major, Minor, Polish) from impeccable `audit`/`critique`. emil's labels become category tags on a finding, not scales: Broken/Ugly/Fragile (`break-ui`), Mis-tap/Jump/Jitter (`fix-layout-shift`), and HIGH/MEDIUM/LOW (`improve-animations`).
- **Finding record (`002`).** `ID | P | Where | What | Fix`, plus Evidence and Confidence from ibelick `improve-ui`. In `motion`, Fix renders as emil's Before/After/Why.
- **Verdict (`003`).** Diff reviews end in Block or Approve (emil `review-animations`). Engine-internal reviewer agents keep ship/fix/recapture.
- **Evidence bar (`004`).** Every finding cites evidence. Uncertain items are listed as questions, not findings. Dropped: "default to flagging; approval is earned" (`EMIL-review-animations-004`, `EMIL-ask-emil-014`, `IMP-agent:motion-reviewer-015`).
- **Cap (`005`).** Audits and critiques list every finding. ibelick's "stop at three" applies only to an improve-first summary.
- **Rendered evidence (`006`).** Inspect the rendered UI whenever browser or engine tooling exists. Dropped: ibelick's "only when the user provides it" (`IBE-improve-ui-007`, `-027`).
- **Scope (`007`).** Critique is holistic, accessibility included. Dropped: ibelick's filter that discards a11y, behavior and performance findings (`IBE-improve-ui-021`, `-028`, `-029`).

## Considered Options

- **Keep each source's format per command.** Rejected: it would leave four severity scales across one plugin, and a user comparing reviews couldn't rank findings.
- **emil's format canonical.** Rejected: it's designed for motion only and has no accessibility or heuristic axis.

## Consequences

The Phase 3 behavior evals grade the format: the P-level, evidence and verdict are present on every finding.
