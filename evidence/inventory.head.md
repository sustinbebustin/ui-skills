# Consolidation inventory

Evidence base for merging three agent-skill repos into one owned repo. Every claim below cites a file, a commit or a command output. Generated sections are rebuilt by `build-inventory.py` from `directives/`, `skips/` and `classification/`; this header is hand-written.

Method:

- Extraction rules: [extraction-brief.md](extraction-brief.md).
- Classification rules: [classification-brief.md](classification-brief.md).
- Quote validation: every directive's `quote` is checked by script to be a substring of its cited `path:line` range.
- Coverage: every prose line of every source `.md` file (outside code fences, frontmatter and headings) is either cited by a directive row or listed in the skip ledger with a reason.

## 1. Sources

| Source dir | Upstream | Pinned SHA | Commit date | License | Copyright |
|---|---|---|---|---|---|
| `opensrc/impeccable` | `github.com/pbakaus/impeccable` | `c28cabf0c3e86089a0eb55e2075837f8119477fe` (main; `git describe`: `skill-v4.13.16-140`) | 2026-12-15 | Apache-2.0 (`LICENSE`) + `NOTICE.md` | 2025 Paul Bakaus (`LICENSE` appendix) |
| `opensrc/emilkowalski-skills` | `github.com/emilkowalski/skills` | `8660acef2380863cd8a6f40febd208e4f396d0d2` | 2026-12-13 | MIT (`LICENSE`) | 2026 Emil Kowalski |
| `opensrc/skills` | `github.com/ibelick/skills` | `9cbc21ecaadc099e4ba6478b051b615cbe9d066a` | 2026-12-11 | MIT (`LICENSE`) | 2026 Julien Thibeaut |

Out of scope: `github.com/ibelick/ui-skills` (`6cd5a3c`), the ui-skills.com directory site and CLI. It hosts no `SKILL.md`; its `src/data/registry.ts` lists 888 skills by `rawUrl` in other repos, including all three sources above. It was replaced by `ibelick/skills` as source #3 by owner decision. The one remaining dependency on it is `ui-skills-root`, which shells out to `npx ui-skills` (`opensrc/skills/skills/ui-skills-root/SKILL.md:35-38`).

Upstream versions: impeccable `plugin/.claude-plugin/plugin.json` says `4.13.16`. Tags `skill-v4.13.18` and `cli-v4.13.18` exist, but the pinned `main` does **not** contain them (`git merge-base --is-ancestor skill-v4.13.18 HEAD` fails). Releases are cut on release branches. For this inventory's scope the two states are equivalent: `git diff skill-v4.13.18 c28cabf -- skill crates plugin` leaves `skill/reference/` and `crates/` identical, and differs only in version stamps, checksums, a generated `live-browser.js` copy and `skill/hermes-plugin/` (see ADR-0004). emil `plugin.json` is `1.0.0`. ibelick `plugin.json` is `0.1.0`.

## 2. License obligations

| Source | Can copy / modify / keep private | Obligations that bind the merged repo |
|---|---|---|
| impeccable, Apache-2.0 | Yes. §2 grants reproduce, derivative works, sublicense. Private use triggers no notice duty; §4 duties attach on redistribution. | On any redistribution, including sharing the private repo with others: ship a copy of the license (§4a); mark modified files with prominent change notices (§4b); retain source copyright/attribution notices (§4c); carry the attribution notices from `NOTICE.md` that pertain to copied parts (§4d). §6 grants no trademark rights: the merged tool may not present itself as "Impeccable" beyond describing origin. |
| impeccable `NOTICE.md` third parties | Yes | `skill/reference/ios.md` and `android.md` are distilled from ehmo `platform-design-skills` (MIT), so copying them carries that attribution. The extension fonts (OFL-1.1) and DuckDuckGo autoconsent `extension/walks/consent-rules.js` (MPL-2.0) are in the browser extension, not the skill. They stay out of scope unless the extension is copied. |
| impeccable lineage | -- | README:249: "Impeccable started from Anthropic's frontend-design skill" (`github.com/anthropics/skills/skills/frontend-design`, Apache-2.0 `LICENSE.txt`, checked via GitHub API). No extra notice found in the impeccable tree. |
| impeccable engine | Source is Apache-2.0 (`crates/`) | Not vendored by default: `skill/scripts/impeccable` downloads a binary from `github.com/pbakaus/impeccable/releases` (line 688) at first run, verified against `engine-checksums.txt`. A merged repo that keeps engine-backed verbs takes on a runtime network dependency on upstream releases, or must build and ship the binary itself (about 340 MB for all targets per upstream `CLAUDE.md`). |
| emilkowalski-skills, MIT | Yes | Include the copyright and permission notice "in all copies or substantial portions". Redistribution is not required to trigger this; MIT attaches to copies. Modified text is fine. The author's name and persona appear inside skill text ("Emil Kowalski's animation philosophy"); keeping it is attribution, but rewriting it in his voice could misrepresent authorship. |
| ibelick/skills, MIT | Yes | Same as MIT above. `fixing-metadata` and `ui-skills-root` frontmatter repeat `license: MIT`. |

No source forbids private use, modification or a private derivative. None requires the derivative to be open-source.

## 3. Upstream activity

Commits touching the skill paths, from `git log --since=<date> -- <path>`:

| Source (path) | 30 d | 90 d | 180 d | Repo first commit | Authors (30 d) | Pattern |
|---|---|---|---|---|---|---|
| impeccable (`skill/`) | 180 | 443 | 978 | 2025-11-15 | Paul Bakaus 150, Abdul Wahab 20, Anirudh Sharma 8, others 2 | Daily releases; 2,113 repo-wide commits in 30 d; version-bumped plugin and engine; release branches |
| emil (`skills/`) | 10 | 21 | 40 | 2026-03-16 | Emil Kowalski 10 | Rewrites of skill prompts (`17a3441` "Unhobble skill prompts"), eval suite added then removed (`5eb02f7`, `6b8c891`) |
| ibelick (`skills/`) | 19 | 19 | 19 | 2026-11-30 | ibelick 19 | Young repo; active iteration on refine-taste/extract-taste |

Consequence for upstream strategy: keeping pace with impeccable would need a repeatable diff-and-review mechanism, because a one-time fork is stale within days. emil and ibelick change slowly enough for periodic manual review. The owner chose a one-time fork anyway and accepts the divergence (ADR-0004).

## 4. Existing eval assets

- **emil** `5eb02f7:evals/` (deleted at HEAD by `6b8c891` "Remove eval scripts so the plugin passes directory review", recoverable from history). It has:
  - `triggers.json`: about 60 trigger cases, `expect`/`accept`, plus 9 `none-*` negatives.
  - Behavior cases `animate/{button-press,command-palette,dropdown,modal,toast}` and `review-animations/{clean-popover,keyboard-palette,seeded-dropdown,seeded-toast}`, with regex/LLM graders.
  - A taste A/B harness and a `compare main` size-vs-score loop.
  - It is built for `claude plugin eval`.
- **impeccable** `tests/skill-behavior/activation.eval.mjs` + `activation-cases.mjs`: 54 cases (33 positive, 21 negative), scored on recall and false positives against 11 simulated neighbour skills; `tests/oracle/` engine goldens.
- **ibelick**: `skills/session-reels/test/security.mjs` only.

Each suite tests its own repo against non-UI neighbours. None tests against the other two repos. Their cases already disagree: impeccable `motion` ("Add some tasteful micro-interactions and transitions...") expects `impeccable`; emil `animate-*` cases expect `animate` for the same kind of request.
