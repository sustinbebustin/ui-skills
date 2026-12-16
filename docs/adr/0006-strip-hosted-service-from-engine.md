---
status: accepted
---

# Strip Impeccable's hosted-service code from the vendored engine

The vendored engine (ADR-0002) keeps only local behavior. All code that talks to Impeccable's hosted service is removed:

- account sign-in, OAuth, uploads, design sync and Pro rule packs (`crates/account`);
- plan and "how we build" lines;
- Loop and journeys;
- telemetry pings and the daily update check;
- `install`/`update` bundle downloads;
- `help`'s command fetch;
- the online style-world catalog (`impeccable.style/api/roll`) and world-card images.

Third-party calls the owner controls stay: Google Fonts (`font-fetch`, `font-match`) and OpenAI image generation with the owner's own key (`generate-image`). The evidence is `.scratch/consolidation/engine-service-map.md`, which lists 13 remote endpoints with `path:line`.

## Considered Options

- **Default offline, keep the code.** The engine already honors `IMPECCABLE_OFFLINE`, `IMPECCABLE_NO_TELEMETRY` and `IMPECCABLE_NO_UPDATE_CHECK`. That's the smallest diff to vendored code, but dead service code and a trademarked service surface stay in the owned binary.
- **Keep the service integration.** Most comp capability (the online catalog with challengers), but a private tool would depend on, and report to, a third party's service.
- **Chosen: strip.**

## Consequences

- Live mode and `shot` are unaffected: both are loopback-only per the service map's "Core feature reachability".
- The comp pipeline loses its online catalog. Without a replacement, `concept-seed` produces its degraded seed with no challengers (`crates/context/src/concept_seed.rs:153-172`). The engine already reads a local catalog via `IMPECCABLE_CATALOG_DIR`, so authoring or sourcing a local catalog is follow-up work. It's an open risk for comp quality.
- The decision page shows comps without world-card images.
- Engine-printed directives gated on `signed-in`, `plan:pro` or the hosted service (51 rows) get fate `drop (hosted service stripped, ADR-0006)`.
- Signing public keys are compiled in from `scripts/*.json`, outside `crates/`, for bundle and Pro verification. Those code paths go, and with them the build dependency on the keys.
