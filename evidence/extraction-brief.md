# Directive extraction brief

Method record for `inventory.md`. Every extractor follows this brief exactly so rows from different sources are comparable.

## Goal

Break assigned source files into **atomic directives**: one testable instruction per row. A reviewer must be able to look at a UI or a diff and say whether the directive was followed.

- Split compound sentences. "Use ease-out for enters and ease-in for exits" is two rows.
- Keep concrete values verbatim (durations, ratios, font names, px, cubic-beziers).
- Workflow steps count ("run the sequence in order", "quote the exact line in findings"). So do bans, defaults, thresholds and tool-usage instructions.
- Skip pure narrative, marketing, examples that only illustrate an already-extracted rule, and code samples. A code sample that is the *only* statement of a rule gets one row.
- Recipes and catalogs (`RECIPES.md`, `CATALOG.md`, `API.md`): one row per named recipe or entry stating what it prescribes, not one row per CSS property.
- Do not merge, judge or deduplicate. Extract what is there.

## Output

Write JSON Lines (one object per line, no trailing commas, UTF-8) to the file path given in your task. Fields:

| field | value |
|---|---|
| `id` | `<REPO>-<unit>-<NNN>`; REPO is `IMP`, `EMIL` or `IBE`; unit is the skill or reference slug; NNN zero-padded, sequential per unit in file order |
| `repo` | `impeccable`, `emilkowalski-skills` or `ibelick-skills` |
| `unit` | skill name, or for impeccable the reference/agent slug (e.g. `audit`, `craft-floor`, `agent:finish-reviewer`, `registry`) |
| `path` | path relative to `/home/austin/dev/ui-skills`, e.g. `opensrc/impeccable/skill/reference/audit.md` |
| `line` | integer start line (1-based, as `cat -n` / the Read tool shows it) |
| `line_end` | integer end line; same as `line` for single-line sources |
| `quote` | exact source text, copied verbatim, max ~30 words; must be a substring of the cited line(s) (trim with `...` only at ends) |
| `directive` | atomic imperative paraphrase, max ~20 words, e.g. "Animate only transform and opacity" |
| `concern` | one value from the list below |
| `strength` | `must`, `should`, `prefer`, `avoid`, `never`, `default` (overridable default), or `info` (factual heuristic) |
| `scope` | `web`, `react`, `react-native`, `ios`, `android`, `any`, or a short tag if narrower (e.g. `tailwind`, `swiftui`) |
| `upstream_rule_id` | impeccable `<!-- rule:... -->` id(s) on that line, comma-separated; registry id for registry rows; else empty |
| `condition` | provider/mode gate if the text sits inside one (e.g. `<codex>`, `mode:persuade`, `platform:ios`); else empty |

## Concern taxonomy (fixed; use exactly one)

`typography`, `color`, `layout-spacing`, `visual-detail` (borders, radii, shadows, icons, imagery, decoration), `motion`, `interaction` (states, gestures, input, feedback, interruption), `accessibility`, `copy` (UX writing, microcopy, tone), `responsive` (breakpoints, adaptation, viewport), `performance` (rendering, jank, layout shift, loading), `components` (primitives, library choice, component patterns), `design-system` (tokens, DESIGN.md, conventions capture), `taste` (anti-slop, distinctiveness, aesthetic direction), `critique-audit` (review/audit procedure, findings format, severity), `design-process` (briefs, exploration, variants, canvases, prototyping, build sequence), `platform-native` (iOS, Android, Swift, Expo, native conventions), `metadata` (SEO, OG, share cards, favicons), `media-production` (filming, photographing, device frames, reels, screenshots as deliverable), `tooling` (scripts, engine verbs, CLIs, hooks, installs, file locations), `agent-behavior` (how the agent should act: asking, verifying, output format, scope, initial responses).

If nothing fits, use the closest and prefix the directive with `[?]`.

## Backfill pass (coverage)

After the first pass, a script listed every prose line not cited by any row (`gaps/<repo>.json`, a temporary file not kept: path + uncited line ranges). The backfill pass accounts for every one of those lines, so nothing leaves the inventory silently:

- **The line states a rule, default, threshold, ban, workflow step or tool instruction** (even if the same skill says it elsewhere, e.g. a Quick Reference or Never Ship table): add a directive row as above. Id `<REPO>-<unit>-B<NNN>`. If it restates an existing row of the same skill, add field `restates` with that row's id (find it by searching the existing JSONL). Restatements are rows, not skips: their fate is decided later.
- **The line states no rule**: add a skip-ledger row `{"path", "line", "line_end", "reason", "note"}` where reason is one of `narrative` (framing, motivation, persona, philosophy prose), `example` (illustration of an already-cited rule; name the row id in note), `definition` (glossary term with no prescriptive content), `template` (body of an output template or sample file), `link` (URL or footer), `scaffold` (table header, list lead-in, label with no content of its own).

One skip row may cover a contiguous range with a single reason. Every gap line must end up cited by a directive row or covered by a skip row.

## Validation before you finish

1. Every line parses as JSON.
2. For every row, `quote` (minus leading/trailing `...`) appears in the cited line range. Check with a script, not by eye.
3. Report: rows written per unit, and any file sections you deliberately skipped and why.
