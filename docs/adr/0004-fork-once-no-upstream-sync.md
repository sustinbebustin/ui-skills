---
status: accepted
---

# Fork once; no upstream sync

The merged repo is a one-time fork of the three source repos at the SHAs pinned in `inventory.md` §1. Upstream changes after that point are not pulled, reviewed or tracked. The owner accepts divergence in exchange for zero sync upkeep.

## Considered Options

- **Lock file + directive-level review script.** Upstream clones are pinned in `upstream.lock`. A script re-extracts directives from changed files and maps them to matrix rows, and only the engine is vendored as a squashed subtree. It gives traceable upstream review, but the script must be maintained.
- **Subtree all three, or submodules pinned at SHAs.** Upstream changes arrive as diffs, but the merged skills are rewritten from the matrix rather than copied verbatim, so text diffs don't apply to them mechanically. Only the engine would merge cleanly.
- **Chosen: fork once, no sync.**

## Consequences

- impeccable diverges fastest. Its skill path had 180 commits in the 30 days before the fork, and the engine is a `0.1.x` beta (`inventory.md` §3). Fixes and features after the fork must be ported by hand if ever wanted.
- The vendored engine (ADR-0002) is a one-time copy of `crates/`. Its oracle tests (`tests/oracle/`) are the only regression gate for engine changes the owner makes.
- `opensrc/` clones remain the evidence base for the matrix and license attribution. The fork SHAs are recorded here and in the repo's attribution notices; they are the provenance of every kept directive.
- impeccable fork point is `c28cabf` (`main`). It's equivalent in scope to release `skill-v4.13.18` (engine `0.1.53`). `git diff skill-v4.13.18 c28cabf -- skill crates plugin` shows identical `skill/reference/` and `crates/`. The only differences are version stamps, engine checksums, the generated `plugin/.../live-browser.js` copy, and the Hermes plugin dropped by ADR-0003. The upstream `ENGINE_VERSION` on `main` says `0.1.51` while its crates match `0.1.53`. Since the engine is self-built (ADR-0002), the merged repo assigns its own engine version.
- The Phase 1 extraction tooling (`evidence/`, `scripts/build-inventory.py`) is not productized into an upstream review loop.
- Amended once the consolidation finished: the evidence base, the trace, `opensrc/` and the "originals" eval arm are deleted. They existed to prove the merge dropped nothing silently. Kept afterwards, they tied CI to upstream commits staying fetchable and froze skill text to trace anchors. The repo now depends on no upstream repo. Provenance lives in the attribution notices, the derivation headers (listed in `scripts/derived-files.txt`) and git history.
