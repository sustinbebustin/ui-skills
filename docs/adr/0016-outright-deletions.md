---
status: accepted
---

# Outright deletions

These go nowhere in the merged repo: no skill, no reference, no engine code. Their rules survive only where the matrix already merged them into a kept row.

| Deleted | Why | Matrix effect |
|---|---|---|
| ibelick `ui-skills-root` | Routes to the ui-skills CLI and site, which are out of scope. It also collides with every UI prompt (inventory §6). | 21 rows dropped, including 2 `scope:ui-skills-cli` |
| emil `ask-emil` | A user-only router over emil's 22 skills, replaced by the six-skill taxonomy (ADR-0005). Removes a real person's name from the command surface. | 44 rows dropped |
| emil `ui-cheatsheet.md`, `performance-cheatsheet.md` | No skill loads them, and every row restates a skill rule | 18 rows already `merge` into their canonicals; no rule lost |
| impeccable browser `extension/`, `vscode/`, npm `cli/` wrapper, the provider build system, and `degraded/` inline agents | Only `crates/` (ADR-0002), the build and test inputs it compiles in, the skill prose, and the Claude agents and hooks are vendored. The others serve other harnesses (ADR-0003) or distribution channels. | No rows: these weren't inventoried as agent guidance |
| Media skills | ADR-0001 | 301 rows dropped there |

## Consequences

- With these deletions applied, every matrix row resolves: 5,309 keep, 1,239 merge, 630 drop, 0 pending.
- Dropping the extension also drops its MPL autoconsent obligation (ADR-0014). Its OFL fonts stay: the engine embeds the same three faces.
- Amended during the engine slice: `browser-bundle/`, `ui/component-review/`, `demos/landing-demo/` and `skill/scripts/` are vendored after all, because `crates/` compiles them in (`include_str!`, `include_bytes!`) or its tests read them. They are engine inputs, not separate products.
- `engine:cli` rows (28) stay: they're engine strings, not the npm wrapper.
