# Impeccable engine: hosted-service dependency map

Source: `opensrc/impeccable` at `c28cabf0c3e86089a0eb55e2075837f8119477fe`, workspace version 0.1.51 (`opensrc/impeccable/Cargo.toml:9`). Tests excluded. Every `path:line` is relative to `/home/austin/dev/ui-skills` and was read before citing.

Facts only. "Signed out" = no sign-in recorded in `~/.impeccable/account/<issuer-hash>/`.

## Summary

| # | Remote host / endpoint | Module (`path:line`) | Verbs that reach it | Core feature? | Blocking? | Disable switch |
|---|---|---|---|---|---|---|
| 1 | `https://impeccable.style/api/version` (update check) | `opensrc/impeccable/crates/context/src/context_cli.rs:1199-1211` | `context` (every skill boot) | context boot | Inline, 1.2 s timeout, once per 24 h | `IMPECCABLE_NO_UPDATE_CHECK`, `IMPECCABLE_OFFLINE`, config `"updateCheck": false` |
| 2 | `https://impeccable.style/api/roll` (catalog worlds) | `opensrc/impeccable/crates/context/src/concept_seed.rs:153-172` | `concept-seed` | concept-seed | Inline, 4 s budget; degrades | `IMPECCABLE_OFFLINE`; `IMPECCABLE_CATALOG_DIR` replaces it |
| 3 | `https://impeccable.style/api/chosen` (choice ping, telemetry) | `opensrc/impeccable/crates/context/src/telemetry.rs:865-878` | `concept-seed --chosen`, `serve-question` page answer | concept-seed / decision page | Best effort, never fails caller | `DO_NOT_TRACK`, `IMPECCABLE_NO_TELEMETRY`, `"telemetry": false`, no explicit yes |
| 4 | `https://impeccable.style/worlds/cards/*` (world card images) | `opensrc/impeccable/crates/context/src/serve_question.rs:696-708` | `serve-question` (visualize NEXT line) | comps / visualize | Best effort, 8 s per image, parallel | `IMPECCABLE_IMAGE_GEN_FAKE`; base via `IMPECCABLE_CARD_BASE` |
| 5 | `https://api.openai.com/v1/images/{generations,edits}` | `opensrc/impeccable/crates/context/src/generate_image.rs:327-332,468,484` | `generate-image` | comps | Blocking for that verb; requires `OPENAI_API_KEY` | unset key; `IMPECCABLE_IMAGE_GEN_FAKE`; `OPENAI_BASE_URL` |
| 6 | `https://fonts.googleapis.com/css2` + `fonts.gstatic.com` | `opensrc/impeccable/crates/context/src/font_fetch.rs:12,95-96` | `font-fetch` | build (self-hosted fonts) | Blocking for that verb | none |
| 7 | `https://impeccable.style/api/download/bundle/universal` -> GitHub release | `opensrc/impeccable/crates/skills/src/bundle.rs:363-372,513-516` | `install`, `update`, `check`, `skills install/update`, `login` (first install) | skill install | Blocking | `IMPECCABLE_BUNDLE_PATH` (local bundle); host via `IMPECCABLE_UPDATE_HOST` |
| 8 | `https://github.com/pbakaus/impeccable/releases/download/engine-v*/…` | `opensrc/impeccable/crates/skills/src/engine_binary.rs:22,149-158` | `install`, `update` | engine binary | Best effort (launcher falls back) | binary already staged; `IMPECCABLE_DOWNLOAD_BASE` |
| 9 | `https://impeccable.style/api/commands` | `opensrc/impeccable/crates/skills/src/commands.rs:123-131` | `help` (not `--help`) | no | Blocking; exit 1 offline | none |
| 10 | `https://api.impeccable.style` (`/.well-known/*`, `/oauth/*`, `/cli/v1/*`, `/mcp`, `/v1/plans`) | `opensrc/impeccable/crates/account/src/config.rs:8` and all of `crates/account` | see sections below | Pro rules, uploads, plan lines | mixed | `IMPECCABLE_ACCOUNT_URL`; most need a sign-in |
| 11 | `wss://api.impeccable.style/cli/v1/needs-you/events` | `opensrc/impeccable/crates/cli/src/loop_listen.rs:663-676` | `loop listen` | no (Loop) | Long-running | do not run |
| 12 | GitHub release `Impeccable Loop.app` | `opensrc/impeccable/crates/cli/src/loop_install.rs:14,1099-1103` | `loop install/update`, `login` (`after_login`) | no (Loop, macOS) | Blocking for that verb | `IMPECCABLE_DOWNLOAD_BASE` |
| 13 | `https://fonts.googleapis.com/css2` loaded by Chrome | `opensrc/impeccable/crates/cli/src/font_render.rs:79-89` | `font-match` | comps (font matching) | Page load inside local Chrome | none |

No Cargo build script exists (`opensrc/impeccable/crates/html/src/cascade/build.rs` is a module, not a `build.rs`). `cargo build` performs no download (`opensrc/impeccable/CLAUDE.md:19`). The browser crate downloads nothing; it discovers an installed Chromium (`opensrc/impeccable/crates/browser/src/discovery.rs:1-21`).

Crates with no remote network code: `foundation`, `core`, `detect`, `html`, `browser` (CDP over loopback only), `live` (all HTTP to `127.0.0.1`/`localhost`: `opensrc/impeccable/crates/live/src/live_generate.rs:385-396`, `opensrc/impeccable/crates/live/src/server.rs:15-24`), `hook`, `comp`, `comp-verbs`, `shot`, `distill`, `foundations-scan`, `agents`, `bundle`, `wasm`, `xtask`, `common` (`opensrc/impeccable/crates/common/src/http.rs:1-6` is a local server core). Cargo deps confirm: `ureq` appears only in `account`, `cli`, `context`, `live`, `skills` Cargo.toml files.

Live-mode in-page JS (`opensrc/impeccable/skill/scripts/live-browser*.js`) contains no remote host (grep for `https?://` excluding localhost/w3.org returned nothing).

## Compiled-in endpoints, keys and identifiers

| What | Value | `path:line` |
|---|---|---|
| Account issuer default | `https://api.impeccable.style` | `opensrc/impeccable/crates/account/src/config.rs:8` |
| OAuth client id / scopes | `impeccable-cli`, `account:read rules:read` | `opensrc/impeccable/crates/account/src/config.rs:10-11` |
| Web app homes (prod / staging) | `https://app.impeccable.style/app`, `https://app.impeccable-staging.style/app` | `opensrc/impeccable/crates/account/src/config.rs:62-68` |
| Foundations connect fallback | `https://app.impeccable.style/app` | `opensrc/impeccable/crates/cli/src/router.rs:1097-1107` |
| Accepted account services for MCP entries | prod + `https://api.impeccable-staging.style` | `opensrc/impeccable/crates/cli/src/loop_connect.rs:27` |
| Retired web MCP URLs (replaced on connect) | `https://api.impeccable.style/mcp`, staging variants | `opensrc/impeccable/crates/cli/src/loop_connect.rs:31` |
| MCP artifact origins | `https://app.impeccable.style`, `https://impeccable.style` | `opensrc/impeccable/crates/mcp/src/lib.rs:85-87` |
| Site API base | `https://impeccable.style/api` | `opensrc/impeccable/crates/context/src/telemetry.rs:43-46` |
| Update host default | `https://impeccable.style` | `opensrc/impeccable/crates/context/src/context_cli.rs:1199-1204` |
| Skills API base | `https://impeccable.style` | `opensrc/impeccable/crates/skills/src/providers.rs:8` |
| Card image base | `https://impeccable.style/worlds/cards` | `opensrc/impeccable/crates/context/src/concept_seed.rs:136-138` |
| Engine/Loop download base | `https://github.com/pbakaus/impeccable/releases/download` | `opensrc/impeccable/crates/skills/src/engine_binary.rs:22`, `opensrc/impeccable/crates/cli/src/loop_install.rs:14` |
| Skill bundle must redirect to | `https://github.com/pbakaus/impeccable/releases/download/skill-v<semver>/universal.zip` | `opensrc/impeccable/crates/skills/src/bundle_signature.rs:24-30` |
| OpenAI base / model | `https://api.openai.com/v1`, `gpt-image-2.5-flare` | `opensrc/impeccable/crates/context/src/generate_image.rs:327-332`, `:9` |
| Google Fonts CSS API | `https://fonts.googleapis.com/css2` | `opensrc/impeccable/crates/context/src/font_fetch.rs:12` |
| Pro release public key | `scripts/cli-pro-release-keys.json` (`pro-2026-11`, Ed25519) via `include_str!` | `opensrc/impeccable/crates/account/src/pro/verify.rs:23-33` |
| Skill bundle signing key | `scripts/bundle-signing-keys.json` (`release-2026-09`) via `include_str!` | `opensrc/impeccable/crates/skills/src/bundle_signature.rs:19-22` |
| Loop download pins | `crates/cli/loop-checksums.txt` via `include_str!` | `opensrc/impeccable/crates/cli/src/loop_install.rs:13` |
| SARIF `informationUri` (text only) | `https://impeccable.style` | `opensrc/impeccable/crates/detect/src/sarif.rs:35` |
| Privacy URL (text only) | `https://impeccable.style/privacy` | `opensrc/impeccable/crates/context/src/telemetry.rs:997` |

The Pro release key cannot be overridden in a release build: `IMPECCABLE_PRO_RELEASE_KEYS` is read only under the `test-release-keys` feature (`opensrc/impeccable/crates/account/src/pro/verify.rs:17-27`).

Files compiled in from outside `crates/` (a vendored copy that omits them will not build): `scripts/cli-pro-release-keys.json`, `scripts/bundle-signing-keys.json`, `browser-bundle/*.js`, `skill/scripts/live-browser*.js`, `skill/scripts/modern-screenshot.umd.js`, `ui/component-review/**` (fonts, CSS, JS), `demos/landing-demo/{DESIGN,PRODUCT}.md`, `DESIGN.md`, `tests/fixtures/roll-quota-parity.json` (from `include_str!`/`include_bytes!` scan of `crates/*/src`).

## Env vars that move or disable remote calls

| Variable | Effect | `path:line` |
|---|---|---|
| `IMPECCABLE_ACCOUNT_URL` | Account issuer (https, or http on loopback only) | `opensrc/impeccable/crates/account/src/config.rs:25-32` |
| `IMPECCABLE_API_URL` | Site API base for roll/chosen | `opensrc/impeccable/crates/context/src/telemetry.rs:43-46` |
| `IMPECCABLE_API_TIMEOUT` | Roll/chosen budget, ms (default 4000) | `opensrc/impeccable/crates/context/src/telemetry.rs:50-55` |
| `IMPECCABLE_UPDATE_HOST` | Update check and bundle resolver host | `opensrc/impeccable/crates/context/src/context_cli.rs:1199-1206`, `opensrc/impeccable/crates/skills/src/bundle.rs:513-516` |
| `IMPECCABLE_CARD_BASE` | Card image base | `opensrc/impeccable/crates/context/src/concept_seed.rs:136-138` |
| `IMPECCABLE_DOWNLOAD_BASE` | Engine + Loop download base | `opensrc/impeccable/crates/skills/src/engine_binary.rs:154-158`, `opensrc/impeccable/crates/cli/src/loop_install.rs:1099-1103` |
| `IMPECCABLE_BUNDLE_PATH` | Install/update/check from a local bundle, no network | `opensrc/impeccable/crates/skills/src/bundle.rs:369-371` |
| `IMPECCABLE_CATALOG_DIR` | Local roll catalog; API not called when it loads | `opensrc/impeccable/crates/context/src/concept_seed.rs:548-551` |
| `OPENAI_BASE_URL`, `OPENAI_API_KEY` | Image API base / key | `opensrc/impeccable/crates/context/src/generate_image.rs:327-332,387-390` |
| `IMPECCABLE_OFFLINE` | Skips roll request, update check, account DESIGN.md refresh | `opensrc/impeccable/crates/context/src/telemetry.rs:163-165`, `opensrc/impeccable/crates/context/src/concept_seed.rs:168`, `opensrc/impeccable/crates/context/src/context_cli.rs:1341`, `opensrc/impeccable/crates/account/src/design_file.rs:156,360` |
| `IMPECCABLE_NO_UPDATE_CHECK` | Skips update check | `opensrc/impeccable/crates/context/src/context_cli.rs:1341` |
| `DO_NOT_TRACK`, `IMPECCABLE_NO_TELEMETRY` | Telemetry off; also blocks every account upload and the signed-out sign-in-offer read | `opensrc/impeccable/crates/context/src/telemetry.rs:121-123`, `opensrc/impeccable/crates/account/src/uploads.rs:389-393`, `opensrc/impeccable/crates/account/src/sign_in_offer.rs:98-101` |
| `IMPECCABLE_NO_SIGN_IN_OFFER` | Forces sign-in "closed" (no well-known read) | `opensrc/impeccable/crates/account/src/sign_in_offer.rs:88-94` |
| `IMPECCABLE_PRO=off` / `IMPECCABLE_BIN` set / `IMPECCABLE_PRO_CHILD` | No Pro dispatch | `opensrc/impeccable/crates/account/src/pro/mod.rs:1101-1113` |
| `IMPECCABLE_NO_TASTE` | No taste refresh | `opensrc/impeccable/crates/context/src/taste.rs:75-78` |
| `IMPECCABLE_NO_SWITCH_SYNC` | No How-we-build sync | `opensrc/impeccable/crates/cli/src/switch_sync.rs:24`, `opensrc/impeccable/crates/account/src/switches.rs:84` |
| `CI` (non-empty) | Blocks uploads, setup report, taste/plan/switch/design-file workers | `opensrc/impeccable/crates/account/src/uploads.rs:381-383`, `opensrc/impeccable/crates/account/src/plan_hint.rs:115`, `opensrc/impeccable/crates/account/src/design_file.rs:156` |
| `IMPECCABLE_IMAGE_GEN_FAKE` | No image API call, no card fetch | `opensrc/impeccable/crates/context/src/generate_image.rs:357`, `opensrc/impeccable/crates/context/src/serve_question.rs:698` |
| `ALL_PROXY`/`HTTPS_PROXY`/`HTTP_PROXY`/`NO_PROXY`, `SSL_CERT_FILE`/`SSL_CERT_DIR` | Proxy and trust store for every HTTPS call | `opensrc/impeccable/crates/context/src/http.rs:16-24,45-52` |

## Auth / session (`crates/account`)

All account HTTP goes through one client that refuses any URL off the issuer origin and follows no redirects (`opensrc/impeccable/crates/account/src/http.rs:78-133`).

| `path:line` | Endpoint | What | Verbs | Blocking | Removed/stubbed |
|---|---|---|---|---|---|
| `opensrc/impeccable/crates/account/src/oauth.rs:79-84` | `GET /.well-known/oauth-authorization-server` | OAuth metadata (authorize at `impeccable.style/app/oauth/authorize` per metadata) | `login` | Blocking | No sign-in |
| `opensrc/impeccable/crates/account/src/lib.rs:90-98` | metadata, browser authorize, `POST token_endpoint` | PKCE login, loopback callback on `127.0.0.1` | `login`, MCP held calls | Blocking (300 s default, `IMPECCABLE_LOGIN_TIMEOUT`) | No sign-in |
| `opensrc/impeccable/crates/account/src/session.rs:1027-1032` | `POST /oauth/token` (refresh) | Token refresh on any authenticated call | all signed-in calls | Blocking within caller deadline | Sessions expire |
| `opensrc/impeccable/crates/account/src/lib.rs:279-285` | `revocation_endpoint` | Revoke refresh token | `logout` | Blocking | Local logout still works |
| `opensrc/impeccable/crates/account/src/session.rs:1188-1189` | `GET /cli/v1/entitlement` | Pro flag + plan id | `login`, `whoami`, `plan-refresh` | Blocking / detached | No Pro, no `PLAN:` line |
| `opensrc/impeccable/crates/account/src/plans.rs:41-44` | `GET /v1/plans` (no token) | Plan catalog copy | `whoami` | Optional | Plain Pro line |
| `opensrc/impeccable/crates/account/src/sign_in_offer.rs:114-123` | `GET /.well-known/oauth-authorization-server` field `impeccable_sign_in_open` | Launch flag; cached 24 h (1 h on failure); 2 s deadline | `login` (first install), `pro`, `agent-lines`, `loop *`; detached `sign-in-offer-refresh` from `context` via `plan_hint::at_boot` | Inline 2 s or detached | Flag reads closed |
| `opensrc/impeccable/crates/account/src/setup_status.rs:15` | `GET /cli/v1/setup` | Account setup lines | `status`, `login` summary | Blocking | No status lines |
| `opensrc/impeccable/crates/cli/src/loop_signin.rs:143-145,240` | `POST /cli/v1/loop/sign-in`, `GET /cli/v1/setup` | Loop app sign-in handoff | `loop` / `login` with Loop | Blocking | Loop sign-in |

Local only: credential store (`opensrc/impeccable/crates/account/src/store.rs`, OS keychain or 0600 file); `IMPECCABLE_CREDENTIAL_STORE`, `IMPECCABLE_NO_KEYCHAIN_PROMPT` (`opensrc/impeccable/crates/account/src/store.rs:157-165`).

## Sync / uploads

Every upload kind is off until the person says yes; `CI` and any telemetry opt-out beat a yes (`opensrc/impeccable/crates/account/src/uploads.rs:1-15,369-394`). Kinds: design, critiques, screenshots, prototypes, setup (`opensrc/impeccable/crates/account/src/uploads.rs:43-74`). All need a sign-in.

| `path:line` | Endpoint | What | Verbs | Blocking | Removed/stubbed |
|---|---|---|---|---|---|
| `opensrc/impeccable/crates/account/src/uploads.rs:26,808-823` | `GET /cli/v1/sharing` | Pull upload switches from account Settings, 2 s | `login`, `status`, `setup-report`, before every upload | Bounded 2 s | Local switches only |
| `opensrc/impeccable/crates/account/src/design_sync.rs:36-41,206-210` | `POST /cli/v1/design` | Upload DESIGN.md + sidecar after a full scan | `detect` (via `opensrc/impeccable/crates/cli/src/router.rs:622-632`), `design-refresh` | After output, 2 s budget; never changes detect output/exit | Nothing in detect breaks |
| `opensrc/impeccable/crates/account/src/design_file.rs:1-7,335,154-160` | `GET /cli/v1/design/file` (ETag) | Account-served DESIGN.md when repo has none; needs scope `design:read` | `context` (detached `design-file-refresh`, `opensrc/impeccable/crates/cli/src/router.rs:364-397`), `design-lookup` (cache only, `:443-471`) | Detached; boot reads cache | No fallback DESIGN.md |
| `opensrc/impeccable/crates/account/src/critiques.rs:295-301` | `/.well-known/...` field `impeccable_critique_uploads` | Server kill switch for critique uploads, cached 5 min | critique saves | Bounded | Uploads off |
| `opensrc/impeccable/crates/account/src/critiques.rs:509,529,565` | `POST /cli/v1/critiques` | Upload saved critique/audit report; requires `~/.impeccable/critiques.json` `sync: true` (`:12-20,233-252`) | `critique-storage write`, `audit-storage write` (`opensrc/impeccable/crates/cli/src/router.rs:405-428`), `critiques` | After local save | Local report unaffected |
| `opensrc/impeccable/crates/account/src/critiques.rs:582-587`, `opensrc/impeccable/crates/cli/src/critique_frames.rs:148-151,186-189` | `POST /cli/v1/critiques/captures`, `/cli/v1/critiques/{id}/captures` | Detached browser screenshots of the critiqued URL, uploaded | `critique-frames` (detached) | Detached, best effort | No hosted frames |
| `opensrc/impeccable/crates/account/src/prototypes.rs:54-77` | `POST /cli/v1/prototypes` | Record accepted live variant (count/target only) | `live-accept`, `live-poll` accept (`opensrc/impeccable/crates/cli/src/router.rs:551-573`) | After accept; `live-poll --json` waits at most 2 s | Live accept unaffected |
| `opensrc/impeccable/crates/account/src/setup.rs:69-79,288-292,355` | `POST /cli/v1/setup/reports`, `/cli/v1/setup/forget` | Machine setup inventory | detached `setup-report` scheduled by `context`, `detect`, `doctor`, `whoami`, `agents`, `skills`, `install`, `update`, `check` (`opensrc/impeccable/crates/cli/src/router.rs:1137-1153`); `setup` | Detached | None |
| `opensrc/impeccable/crates/account/src/taste.rs:60-80,219` | `GET /cli/v1/taste` | Taste cache read; needs sign-in with taste | detached `taste-refresh` from the same verb list (`opensrc/impeccable/crates/cli/src/router.rs:102-119`), `taste` | Detached | No `YOUR_TASTE` |
| `opensrc/impeccable/crates/account/src/taste.rs:560-568` | `POST /cli/v1/taste/calls` | Capture a design call; scope `taste:write` | `taste` | Blocking | n/a |
| `opensrc/impeccable/crates/account/src/switches.rs:152-196,229,241` | `GET /cli/v1/agents[?repo=]`, `POST /cli/v1/agents/me` | How-we-build switches | `hook` on SessionStart (1.5 s, only if account dir exists, `opensrc/impeccable/crates/cli/src/agent_lines.rs:78-91`, `opensrc/impeccable/crates/hook/src/hook.rs:1314`), detached `agent-lines-refresh`/`switches-refresh` from `context` (`opensrc/impeccable/crates/cli/src/router.rs:121,352-361`), `switches`, `agent-lines` | Bounded / detached | No `HOW_WE_BUILD` lines |
| `opensrc/impeccable/crates/account/src/world.rs:1-9,236` | `GET /cli/v1/worlds/{id}/seed` | Seed DESIGN.md from catalog world (plan-gated server-side) | `world` | Blocking | Verb unusable |
| `opensrc/impeccable/crates/account/src/journeys.rs:1-12,27-29` | `/cli/v1/journeys`, `/cli/v1/workflows`, `/cli/v1/personas` | Hosted persona journeys; scope `journeys:start` | `journeys` | Blocking, polls | Verb unusable |
| `opensrc/impeccable/crates/mcp/src/lib.rs:1-14,1767-1769` | `POST {issuer}/mcp` | Stdio MCP server proxying every request to the hosted MCP | `mcp` | Per call | Remote tools gone; browser relay half is local (`opensrc/impeccable/crates/mcp/src/browser.rs:1-11`) |
| `opensrc/impeccable/crates/mcp/src/lib.rs:1998-2000,2024-2027` | `POST /cli/v1/needs-you/claims`, well-known field `impeccable_needs_you_claims` | Loop "needs you" claims | `mcp` | Bounded | Claims not taken |
| `opensrc/impeccable/crates/cli/src/loop_listen.rs:646-676` | `GET /cli/v1/needs-you/deliveries`, `wss /cli/v1/needs-you/events` | Loop delivery listener | `loop listen` | Long-running | Loop delivery |

## Pro gating and plan hints

| `path:line` | Endpoint | What | Verbs | Blocking | Removed/stubbed |
|---|---|---|---|---|---|
| `opensrc/impeccable/crates/cli/src/main.rs:17-29` -> `opensrc/impeccable/crates/account/src/pro/mod.rs:1100-1182` | none at dispatch (file reads) | Every scan checks for an installed signed Pro build and `exec`s it with `IMPECCABLE_PRO_CHILD=1` | `detect`, detect path shorthand, `hook`, `hook-before-edit` (`opensrc/impeccable/crates/cli/src/router.rs:698-711`) | Local; spawns detached `pro-refresh` when due | Signed out -> `Decision::Open`, no network (`opensrc/impeccable/crates/account/src/pro/mod.rs:960-966`) |
| `opensrc/impeccable/crates/account/src/pro/mod.rs:590-598` | `GET /cli/v1/manifest?engine=&target=` (signed, header `x-impeccable-signature`) | Pro build manifest | `pro-refresh`, `login` | Detached | Open rules only |
| `opensrc/impeccable/crates/account/src/pro/mod.rs:624-631` | `GET /cli/v1/artifact/{sha256}` (600 s deadline) | Download Pro engine binary | `pro-refresh` | Detached | Open rules only |
| `opensrc/impeccable/crates/account/src/pro/mod.rs:655-660` | `POST /cli/v1/lease` | 48 h lease JWS | `pro-refresh` | Detached | Pro lapses after lease |
| `opensrc/impeccable/crates/account/src/pro/mod.rs:754-757` | `GET /.well-known/impeccable-cli-keys.json` | Lease verification keys (on unknown kid) | `pro-refresh` | Detached | Lease unverifiable |
| `opensrc/impeccable/crates/account/src/pro/verify.rs:23-33` | compiled key | Manifest trust root | dispatch + refresh | n/a | Pro artifact never trusted |
| `opensrc/impeccable/crates/account/src/plan_hint.rs:102-110,135-150` | `/cli/v1/entitlement` via `plan-refresh` | Cached `pro`/`team` word for `context`'s `PLAN:` line; shown only if signed in and sign-in open | `context` (`opensrc/impeccable/crates/cli/src/router.rs:122-124,339-347`) | Boot reads cache; refresh detached | No `PLAN:` line |

Pro decision when entitled but build not ready: `hook` returns 0 without running open rules, `detect` prints a notice and exits 1 (`opensrc/impeccable/crates/account/src/pro/mod.rs:1126-1145`).

## Telemetry

| `path:line` | What | Gate |
|---|---|---|
| `opensrc/impeccable/crates/context/src/telemetry.rs:189-191` | `may_send`: not opted out, home config writable, explicit `"telemetry": true` + `"telemetryAnswered": 1` | Unanswered sends nothing |
| `opensrc/impeccable/crates/context/src/telemetry.rs:865-878` | `POST {api}/chosen`, header `X-Impeccable-Client` | `may_send` |
| `opensrc/impeccable/crates/context/src/concept_seed.rs:210-214` | agent `--chosen` rerun ping | `may_send` |
| `opensrc/impeccable/crates/context/src/serve_question.rs:2472-2515` | decision page sends ping itself on answer | `telemetry_disabled`, `may_send` |
| `opensrc/impeccable/crates/context/src/concept_seed.rs:166-171` | Roll request still sent under telemetry opt-out; carries client header | only `IMPECCABLE_OFFLINE` skips |

The roll itself carries seed key, scope, mode, grain, platform, reroll (`opensrc/impeccable/crates/context/src/concept_seed.rs:153-165`).

## Downloads / updates

| `path:line` | Host | What | Verbs | Verification |
|---|---|---|---|---|
| `opensrc/impeccable/crates/skills/src/bundle.rs:513-516,519-545` | `impeccable.style/api/download/bundle/universal` -> GitHub | Skill bundle | `install`, `update`, `check` (`opensrc/impeccable/crates/skills/src/commands.rs:200,803,930,1156`) | Signature vs compiled key (`opensrc/impeccable/crates/skills/src/bundle_signature.rs:19-30`) |
| `opensrc/impeccable/crates/skills/src/engine_binary.rs:149-175` | GitHub releases | Engine binary into user cache | `install`, `update` (`opensrc/impeccable/crates/skills/src/commands.rs:826,850,980,1292`) | Digest resolved before download; failure non-fatal |
| `opensrc/impeccable/crates/cli/src/loop_install.rs:113-130` | GitHub releases | Loop.app zip | `loop install/update` | `loop-checksums.txt` pins |
| `opensrc/impeccable/crates/context/src/context_cli.rs:1339-1370` | `impeccable.style/api/version` | `UPDATE_AVAILABLE` directive | `context` (`:1520`) | n/a |
| `opensrc/impeccable/skill/scripts/impeccable:687-700` (launcher, not engine) | GitHub releases | First-run engine download | any skill verb when no binary found | `engine-checksums.txt`; refuses without a digest |
| `opensrc/impeccable/cli/bin/cli.js:29` (npm shim) | GitHub releases | Engine download fallback | `npx impeccable` | checksum-verified |

Launcher resolution order starts with `$IMPECCABLE_BIN` (`opensrc/impeccable/skill/scripts/impeccable:4`); setting it also disables Pro dispatch (`opensrc/impeccable/crates/account/src/pro/mod.rs:1104`).

## Other remote hosts

- OpenAI image API: `generate-image` only; `--ref` URLs downloaded (5 redirects) before upload (`opensrc/impeccable/crates/context/src/generate_image.rs:416-440`).
- Google Fonts: `font-fetch` downloads WOFF2 into the project (`opensrc/impeccable/crates/context/src/font_fetch.rs:1-6`); `font-match` renders candidates via Google Fonts links in local Chrome (`opensrc/impeccable/crates/cli/src/font_render.rs:79-89`); `build-phase` scaffold writes a Google Fonts `<link>` into generated HTML (`opensrc/impeccable/crates/comp-verbs/src/build_phase.rs:1100-1113`), fetched only when that page is opened.
- Decision page (`serve-question`) is served locally on `127.0.0.1` (`opensrc/impeccable/crates/context/src/serve_question.rs:2206-2214`); sketch CSP allows `fonts.googleapis.com`/`fonts.gstatic.com` only (`:2366-2370`). There is no hosted question page.
- `detect <url>`, `shot`, `measure`, `first-viewport`: load the user-supplied URL in a local Chromium; no service call.

## Core feature reachability

"None" = no hosted-service call on that path for a signed-out user.

| Feature (verbs) | Calls a remote host? | Which | Required? |
|---|---|---|---|
| Live mode (`live*`) | Only after accept, signed in, prototypes switch on | `POST /cli/v1/prototypes` | No; local server and page JS are loopback only |
| Comps: visualize / decision page (`serve-question`) | Yes | card images, `/api/chosen` | No; images listed by URL when unfetched |
| Comps: `concept-seed` | Yes | `/api/roll` | No; degraded seed with no challengers, or local catalog via `IMPECCABLE_CATALOG_DIR` |
| Comps: `generate-image` | Yes | OpenAI | Yes for that verb (harness image tool is the alternative) |
| `comp-spec`, `comp-diff`, `font-match`, `build-phase` | `font-match` loads Google Fonts in Chrome | Google Fonts | `font-match` needs it to render candidates |
| `shot` screenshots | None (`opensrc/impeccable/crates/shot` has no network deps) | - | - |
| `detect` | Signed in: Pro dispatch (local), detached `pro-refresh`, DESIGN.md upload after scan | account | No |
| Hooks (`hook`, `hook-before-edit`) | Pro dispatch (local); SessionStart How-we-build read if signed in (1.5 s) | account | No |
| `context` boot / `concept-seed` | Update check inline; detached workers if signed in (setup-report, taste, plan, switches, design-file, sign-in offer) | impeccable.style, account | No |
| `critique-storage`/`audit-storage` | Signed in + `sync: true` + server flag + switch | account | No |
| `install`/`update`/`check` | Yes | bundle + GitHub | Yes unless `IMPECCABLE_BUNDLE_PATH` |
| `font-fetch` | Yes | Google Fonts | Yes |

## Gated features

| Feature | Gate | `path:line` |
|---|---|---|
| Pro rule pack in `detect`/hooks | Signed in, entitled, signed manifest + lease | `opensrc/impeccable/crates/account/src/pro/mod.rs:1-26,960-1027` |
| `pro` verb visible | sign-in open flag | `opensrc/impeccable/crates/cli/src/router.rs:263-270` |
| `pro` row in `--help` | cached sign-in open flag | `opensrc/impeccable/crates/cli/src/router.rs:1118-1131` |
| `PLAN:` line, Foundations connect hint | cached plan `pro`/`team` + signed in + sign-in open | `opensrc/impeccable/crates/account/src/plan_hint.rs:102-110`, `opensrc/impeccable/crates/cli/src/router.rs:339-347,533-537` |
| `HOW_WE_BUILD` lines | signed in, cached switches | `opensrc/impeccable/crates/cli/src/router.rs:352-361` |
| Account DESIGN.md fallback | signed in + `design:read` scope | `opensrc/impeccable/crates/account/src/design_file.rs:50-52,104-111` |
| Taste | signed in with taste; server says "Taste comes with Impeccable Pro and Team" | `opensrc/impeccable/crates/account/src/taste.rs:13,64-80` |
| `world` | server plan gate | `opensrc/impeccable/crates/account/src/world.rs:4-6` |
| `journeys` | scope `journeys:start` | `opensrc/impeccable/crates/account/src/journeys.rs:5-6` |
| All uploads (design, critiques, screenshots, prototypes, setup) | "signed-in Pro/Team CLI" + per-kind switch | `opensrc/impeccable/crates/account/src/uploads.rs:33` |
| Critique uploads | server flag `impeccable_critique_uploads` | `opensrc/impeccable/crates/account/src/critiques.rs:256-257,295-301` |
| Install-on-login sign-in step | sign-in open flag | `opensrc/impeccable/crates/cli/src/router.rs:166-196` |
| Pro command list (`login`, `loop`, `taste`, `world`, `journeys`, `walkthrough`) | listed as Pro/Team in usage text | `opensrc/impeccable/crates/detect/src/lib.rs:96-107` |

`walkthrough` is listed as Pro but makes no account call (no `impeccable_account`/`ureq` use in `opensrc/impeccable/crates/cli/src/walkthrough.rs`).
