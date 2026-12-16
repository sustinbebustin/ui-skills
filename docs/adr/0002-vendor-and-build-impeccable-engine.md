---
status: accepted
---

# Vendor and build impeccable's engine from source

The merged tool keeps impeccable's engine-backed features: live variant mode, the comp pipeline, screenshots (`shot`), the detector and the design hooks. It gets them by vendoring the Rust workspace (`opensrc/impeccable/crates/`, Apache-2.0) and building the binary itself, rather than downloading upstream's prebuilt release. The owner wants these features and full control of them; a prose-only merge would lose them.

## Considered Options

- **Prose only.** No runtime dependency, but it loses live mode, comps, screenshots, hooks and mechanical detection. The 749 `scope:engine` directives (`inventory.md` §8) would be rewritten or dropped. Rejected: the owner wants these features.
- **Pin upstream binary + mirror.** All features with no Rust to maintain, but engine behavior can't change without switching to building. Rejected in favor of ownership.
- **Pin upstream binary, no mirror.** This is current upstream behavior: `skill/scripts/impeccable:688` downloads from `github.com/pbakaus/impeccable/releases`. It breaks if a release is removed.
- **Optional engine.** Most portable, but two behaviors to keep in sync.
- **Chosen: vendor + build.**

## Consequences

- **Maintenance.** The owner maintains:
  - the Rust workspace of about 428k lines in `crates/`;
  - builds for 5 targets (upstream `CLAUDE.md`, "Engine binary");
  - the behavior oracle `tests/oracle/`;
  - a release or checksum pipeline replacing `ENGINE_VERSION` and `engine-checksums.txt`.
- **The launcher must change.** It may no longer download from upstream. `IMPECCABLE_BIN` and the local `bin/<os-arch>/` paths already exist.
- **Upstream engine changes stop arriving on their own.** Each one becomes a reviewed source diff. The engine is the most active part of impeccable: 2,113 repo-wide commits in 30 days, engine `0.1.51` beta.
- **The engine calls Impeccable's hosted service.** It has OAuth sign-in, uploads, design sync and Pro/plan gating (`crates/account`, `docs/CLI-CONTRACT.md:3215`, `:3968`). Whether to keep, stub or strip those is a separate decision.
- **Trademark.** Apache-2.0 §6 grants no trademark rights, so the built binary and the CLI shouldn't present themselves as "Impeccable".
- **Inventory gap.** The engine prints agent-facing instructions from Rust source (`crates/live/src/instructions.rs`, `crates/comp-verbs/src/build_phase.rs`, `crates/context/src/*`). Phase 1 inventoried only `registry.rs`, so these strings are being added to the matrix as `engine:<crate>` units.
- **Matrix.** The 749 `scope:engine` rows become ordinary rows and need owners in the taxonomy.
