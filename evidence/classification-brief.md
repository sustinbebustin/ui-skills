# Directive classification brief

Method record for `inventory.md`. Classifiers group extracted directives (`directives/*.jsonl`, schema in `extraction-brief.md`) into clusters of rules that say the same thing or speak to the same question, then mark each row's relation and proposed fate. Classifiers do not decide the open questions that belong to the owner (taxonomy, contradictions, scope); they mark those `pending` with a key so the grilling session can resolve them.

## Clusters

A **cluster** is a set of rows that answer the same design question, e.g. "what easing do entering elements use", "minimum body contrast", "is a kicker/eyebrow above headings allowed". Every row in your batch belongs to exactly one cluster. A rule with no counterpart is a singleton cluster.

- Cluster across repos first; that is the point. Then within a repo.
- Cluster by the question, not by the wording: "ease-out for enters" and "never ease-in on an entrance" share a cluster.
- Different scope (web vs react-native vs ios) for the same question: same cluster, relation `complementary` unless they genuinely conflict for the same target.
- Mode/provider/platform `condition`s: same rule under different conditions is still one cluster.

## Row relation (exactly one)

| relation | meaning |
|---|---|
| `duplicated-cross` | same rule (same direction, compatible values) also appears in another repo |
| `duplicated-intra` | same rule appears again only within the same repo (e.g. restated in a summary table or another skill of that repo) |
| `complementary` | same question, different but compatible content (adds a value, a case, a scope, a step) |
| `contradictory` | same question, incompatible answers for the same target. Both sides must be quoted in the cluster record |
| `unique` | singleton cluster |

Be strict on `contradictory`: different values within a stated tolerance, or a default vs an override that the source itself allows, are `complementary`. Two rows that would make an agent do different things for the same request are `contradictory`. Values that differ (e.g. 200ms vs 300ms max for the same element type) are contradictory unless one source explicitly allows the other.

## Proposed fate (exactly one)

| fate | when | fields |
|---|---|---|
| `keep` | canonical row of its cluster; complementary rows that add content; unique rows | `fate_reason` optional |
| `merge` | duplicated rows (cross or intra) that add nothing beyond the canonical row | `fate_target` = canonical row id |
| `drop` | only for reasons that need no owner decision: `self-reference` (upstream greeting/branding/persona boilerplate, e.g. "I'm ready to build animations... Emil Kowalski's philosophy"), `superseded:<id>` (strictly weaker version of a row kept elsewhere), `dead-link` (points at a skill/file/command that does not exist in the source repo) | `fate_reason` |
| `pending` | the fate depends on an owner decision | `fate_reason` = one key below |

Pending keys (use exactly these; add a new key only if none fits and say so in your report):

- `contradiction` -- row is a side of a contradictory cluster.
- `taxonomy` -- row routes between skills/commands (cross-skill routing, router tables), so its fate depends on the target skill boundaries.
- `scope:native` -- Swift/SwiftUI/Expo/React Native/Android engineering rules.
- `scope:media` -- filming, photographing, device frames, reels.
- `scope:canvas` -- canvases, prototype pickers, taste canvases.
- `scope:engine` -- depends on the impeccable engine binary, live mode, its hooks or its detector.
- `scope:ui-skills-cli` -- depends on the ui-skills.com registry/CLI.
- `harness` -- only meaningful for a specific provider/harness (`condition` carries `<codex>`, `<claude>`, `harness:*`, openai.yaml).

Choosing the canonical row: the most specific and value-bearing statement; on a tie, the shortest. Its fate is `keep`.

## Output

1. `classification/<batch>.rows.jsonl` -- one object per input row: `{"id", "cluster", "relation", "with": [ids of other rows in the cluster from other repos], "fate", "fate_target", "fate_reason"}`. Every input row exactly once.
2. `classification/<batch>.clusters.jsonl` -- one object per cluster: `{"cluster", "concern", "question", "canonical", "statement", "members": [ids], "repos": [..], "relation": dominant relation, "contradiction": null | {"axis": "...", "sides": [{"position": "...", "ids": [..], "quote": "<exact quote of one row>"}, ...]}}`. `statement` is the merged canonical rule in <= 30 words. Cluster ids: `<batch>-<NNN>`.

## Validation before you finish

Script-check: every input row appears exactly once in rows.jsonl; every row's cluster exists; every cluster's members match the rows; every `merge` target exists and is `keep`; every contradictory cluster has >= 2 sides from distinct rows with exact quotes copied from the input. Report: rows, clusters, counts per relation and per fate/pending key, and the list of contradiction axes (one line each).
