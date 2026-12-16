---
status: accepted
---

# Capability scope: web UI core plus canvases, native app UI and Swift; no media production

The merged tool covers web UI work (design, motion, critique, accessibility, design-system capture), plus three further areas:

- canvases for exploring variants and taste;
- native app UI (iOS, Android, React Native motion);
- Swift engineering.

ibelick's media-production skills are dropped: `filming-software`, `photographing-software`, `device-frames` and `session-reels`. Their 301 directives get fate `drop (out of scope: media, ADR-0001)`.

## Considered Options

- **Web core only.** Smallest and cleanest. It would discard native/RN guidance the owner needs.
- **Everything in.** Media production has zero rule overlap with the other repos (`inventory.md` §7: media-production has 0 `duplicated-cross` and 0 `contradictory` rows across 287 rows, 265 of them ibelick). It would only add description surface. It also brings in the trigger collisions T12 (`filming-software` vs `device-frames`, both say "launch videos") and T13 (`photographing-software` vs `device-frames`), plus runtime dependencies on Chrome and ffmpeg (`session-reels` `export.ts`).
- **Chosen: core + canvases + native + Swift.**
  - Canvases sit in the explore-variants loop that impeccable `visualize`/`live` and emil `prototype` also cover (contradiction `process-system-119` on variant presentation), so they merge rather than sit beside the core.
  - Native and Swift are kept for the owner's own app work, even though `write-swift` is language guidance rather than UI.

## Consequences

- The 556 `scope:native` and 405 `scope:canvas` pending rows become ordinary rows and need owners in the taxonomy.
- Dropping media removes trigger collisions T12 and T13.
- `mobile-native` (mobile web) was never in question; it is web core.
