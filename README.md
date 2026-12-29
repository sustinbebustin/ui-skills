# ui-skills

The `ui` Claude Code plugin: one set of UI skills consolidated from pbakaus/impeccable, emilkowalski/skills and ibelick/skills, each forked once and maintained here with no upstream sync (ADR-0004).

## Layout

| Path | What |
|---|---|
| `plugin/` | The plugin (`.claude-plugin/plugin.json` name `ui`): the router `design` (`/ui:design <command or request>`, the usual entry point) and the skills `interface`, `design-system`, `explore`, `motion`, `native`, `swift` (also invocable directly as `/ui:<skill>`); `agents/`; `hooks/hooks.json`; the `bin/uie` launcher; notices and licenses |
| `engine/` | The design engine `uie` (detector, context, comps, live mode, hooks): impeccable's Rust workspace forked at `c28cabf`, hosted service stripped (ADR-0002, ADR-0006) |
| `.claude-plugin/marketplace.json` | Marketplace entry pointing at `plugin/` |
| `evals/` | `triggers.json`, behavior cases in `cases/<skill>--<case>/`, and `distractors.json` (neighbour skills loaded beside the plugin) |
| `guide/` | The command guide: content in `start.md`, `menus.md` (workflows) and one `<skill>.md` per routed skill (purpose, prompts, how it works, before/after HTML); the React app in `app/`, built into one self-contained `plugin/guide/index.html` |
| `scripts/` | `check.py` (static checks), `guide.py` (turns guide/*.md into the app's `data.json`), `evals.py` (eval runner), `derived-files.txt` (plugin files that must carry the impeccable derivation header) |
| `docs/adr/`, `GLOSSARY.md` | Decisions and terms |

`build/` (the eval plugin), `evals/results/` and `engine/target/` are generated and gitignored.

## Install

```sh
claude plugin marketplace add /path/to/ui-skills
claude plugin install ui@ui-skills
cargo build --release -p uie --manifest-path engine/Cargo.toml   # needs a Rust toolchain
install -D engine/target/release/uie ~/.uie/bin/uie
```

`uie guide` opens the command guide (every command, example prompts, before/after examples) in a browser; `uie guide --path` only prints its path. It ships with the plugin, so it works before the engine is installed.

`plugin/bin/uie` runs `$UIE_BIN`, else `~/.uie/bin/uie` (`$UIE_HOME`), else the checkout's `engine/target/release/uie`. Nothing is downloaded. The hooks (SessionStart, PostToolUse on Edit|Write, Stop) are on by default (ADR-0017). They stay silent until the engine is installed. To turn them off for one project, set `hook.enabled: false` in `.design/config.json`.

Direction rolls (`uie concept-seed`) draw challenger worlds from a local catalog. Point `UIE_CATALOG_DIR` at a directory holding `concept-ingredients.json` and `concept-reviews.json`; `engine/tests/fixtures/concept-catalog` shows the format. The hosted catalog is gone (ADR-0006), so with no catalog the roll runs degraded: it has no challengers and no quality-bar boards. Rendered evidence (`uie shot`, `uie detect <url>`) needs a local Chrome or Chromium.

## Workflow

```sh
python3 scripts/check.py                    # static checks: tokens, license, service, canon, lint, guide
                                            # (canon needs the built engine: it runs the detector over the motion examples)
pnpm --dir guide/app install                # once; Node 24 and pnpm, needed only to build the guide
pnpm --dir guide/app build                  # rebuild plugin/guide/index.html after editing guide/ or a router command
python3 -m unittest discover -s scripts/tests
python3 scripts/evals.py run behavior motion -- --runs 1   # spends model usage; see the script's docstring
python3 scripts/evals.py compare evals/results/<run>
```
