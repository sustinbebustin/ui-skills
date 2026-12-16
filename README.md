# ui-skills

The `ui` Claude Code plugin: one set of UI skills consolidated from pbakaus/impeccable, emilkowalski/skills and ibelick/skills, each forked once (ADR-0004). Every kept source directive traces to the plugin line that carries it.

## Layout

| Path | What |
|---|---|
| `plugin/` | The plugin (`.claude-plugin/plugin.json` name `ui`): skills `design`, `design-system`, `explore`, `motion`, `native`, `swift` (invoked as `/ui:<skill>`); `agents/`; `hooks/hooks.json`; the `bin/uie` launcher; notices and licenses |
| `engine/` | The design engine `uie` (detector, context, comps, live mode, hooks): impeccable's Rust workspace forked at `c28cabf`, hosted service stripped (ADR-0002, ADR-0006) |
| `.claude-plugin/marketplace.json` | Marketplace entry pointing at `plugin/` |
| `evidence/` | The evidence base: extracted directives, skip ledger, classification, `decisions.jsonl` (owner decisions by ADR), `taxonomy.json` (skill ownership), token baseline `costs.json` |
| `trace/<skill>.jsonl` | Each kept matrix row -> plugin file, line and anchor text |
| `evals/` | `triggers.json` and behavior cases in `cases/<skill>--<case>/` (sources of truth) |
| `scripts/` | `build-inventory.py`, `check.py`, `trace.py`, `evals.py`, `fetch-sources.sh` |
| `docs/adr/`, `GLOSSARY.md` | Decisions and terms |

`opensrc/` (the sources), `build/` (the merged and originals eval plugins), `evals/results/` and `evidence/{matrix.jsonl,inventory.md}` are generated and gitignored.

emil's trigger and behavior cases come from `emilkowalski/skills@5eb02f7`, not the fork SHA: upstream deleted its `evals/` directory in `6b8c891`, before the fork point, so the last commit that has them is the source.

## Install

```sh
claude plugin marketplace add /path/to/ui-skills
claude plugin install ui@ui-skills
cargo build --release -p uie --manifest-path engine/Cargo.toml   # needs a Rust toolchain
install -D engine/target/release/uie ~/.uie/bin/uie
```

`plugin/bin/uie` runs `$UIE_BIN`, else `~/.uie/bin/uie` (`$UIE_HOME`), else the checkout's `engine/target/release/uie`. Nothing is downloaded. The hooks (SessionStart, PostToolUse on Edit|Write, Stop) are on by default (ADR-0017). They stay silent until the engine is installed. To turn them off for one project, set `hook.enabled: false` in `.design/config.json`.

Direction rolls (`uie concept-seed`) draw challenger worlds from a local catalog. Point `UIE_CATALOG_DIR` at a directory holding `concept-ingredients.json` and `concept-reviews.json`; `engine/tests/fixtures/concept-catalog` shows the format. The hosted catalog is gone (ADR-0006), so with no catalog the roll runs degraded: it has no challengers and no quality-bar boards. Rendered evidence (`uie shot`, `uie detect <url>`) needs a local Chrome or Chromium.

## Workflow

```sh
scripts/fetch-sources.sh                    # sources at their fork SHAs, into opensrc/
python3 scripts/check.py                    # Layer-1 checks: matrix, trace, tokens, license, service, canon, lint
                                            # (canon needs the built engine: it runs the detector over the motion examples)
python3 -m unittest discover -s scripts/tests
python3 scripts/trace.py update <skill>     # re-anchor the trace after editing a skill; auto-traces verbatim directives
python3 scripts/trace.py todo <skill>       # kept rows still untraced
python3 scripts/evals.py run behavior motion -- --runs 1   # spends model usage; see the script's docstring
```

A directive is dropped only through `evidence/decisions.jsonl` with an ADR; `check.py trace` fails if a kept row is untraced or a dropped row's text reappears.
