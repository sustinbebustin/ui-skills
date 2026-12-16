# ui-skills

The `ui` Claude Code plugin: one set of UI skills consolidated from pbakaus/impeccable, emilkowalski/skills and ibelick/skills, each forked once (ADR-0004). Every kept source directive traces to the plugin line that carries it.

## Layout

| Path | What |
|---|---|
| `plugin/` | The plugin (`.claude-plugin/plugin.json` name `ui`): `skills/`, `agents/`, notices and licenses |
| `.claude-plugin/marketplace.json` | Marketplace entry pointing at `plugin/` |
| `evidence/` | The evidence base: extracted directives, skip ledger, classification, `decisions.jsonl` (owner decisions by ADR), `taxonomy.json` (skill ownership), token baseline `costs.json` |
| `trace/<skill>.jsonl` | Each kept matrix row -> plugin file, line and anchor text |
| `evals/` | `triggers.json` and behavior cases in `cases/<skill>--<case>/` (sources of truth) |
| `scripts/` | `build-inventory.py`, `check.py`, `trace.py`, `evals.py`, `fetch-sources.sh` |
| `docs/adr/`, `GLOSSARY.md` | Decisions and terms |

`opensrc/` (the sources), `build/` (the merged and originals eval plugins), `evals/results/` and `evidence/{matrix.jsonl,inventory.md}` are generated and gitignored.

emil's trigger and behavior cases come from `emilkowalski/skills@5eb02f7`, not the fork SHA: upstream deleted its `evals/` directory in `6b8c891`, before the fork point, so the last commit that has them is the source.

## Workflow

```sh
scripts/fetch-sources.sh                    # sources at their fork SHAs, into opensrc/
python3 scripts/check.py                    # Layer-1 checks: matrix, trace, tokens, license, service, lint
python3 -m unittest discover -s scripts/tests
python3 scripts/trace.py update <skill>     # re-anchor the trace after editing a skill; auto-traces verbatim directives
python3 scripts/trace.py todo <skill>       # kept rows still untraced
python3 scripts/evals.py run behavior motion -- --runs 1   # spends model usage; see the script's docstring
```

A directive is dropped only through `evidence/decisions.jsonl` with an ADR; `check.py trace` fails if a kept row is untraced or a dropped row's text reappears.
