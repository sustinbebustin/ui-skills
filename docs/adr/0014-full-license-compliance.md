---
status: accepted
---

# Full license compliance from day one, though the repo is private

Obligations under MIT and Apache-2.0 trigger on distribution. The owner chose to meet them anyway, so that sharing the repo later needs no cleanup and the eval criterion "every license obligation met" can be checked mechanically.

- `LICENSE`: the owner's own license for original work.
- `THIRD_PARTY_NOTICES.md`:
  - the MIT texts for emil (© 2026 Emil Kowalski), ibelick (© 2026 Julien Thibeaut) and ehmo `platform-design-skills` (the source of impeccable's `ios.md`/`android.md`, per impeccable `NOTICE.md`);
  - the Apache-2.0 text, with impeccable's `NOTICE.md` content reproduced (Apache §4d);
  - each source's repo and fork SHA (ADR-0004).
- Every file derived from impeccable (skill prose and the vendored `crates/`) gets a header: "Derived from pbakaus/impeccable@c28cabf, modified" (Apache §4b). MIT-derived files need no header, because the notices file satisfies MIT.
- No "Impeccable" name on the engine binary, commands, directories or plugin (Apache §6 grants no trademark rights). The plugin is `ui` (commands `/ui:design`, `/ui:motion`, ...), the engine binary is `uie`, and environment variables are renamed `UIE_*`. The output root is `.design/` (ADR-0013).
- impeccable `README.md:249` credits Anthropic `frontend-design` (Apache-2.0) as its starting point. That lineage is noted in the notices; no separate NOTICE file exists upstream to carry.

## Considered Options

- **Notices file only, with no per-file headers.** Fine while private, but it becomes blocking work before any share.
- **Defer until distribution.**

## Consequences

- A license check in the eval suite:
  - every vendored or derived file traces to a matrix row or carries a header;
  - the notices file lists all three sources plus ehmo;
  - the string "impeccable" doesn't appear in any user-facing name.
- impeccable `NOTICE.md` also lists the extension fonts (OFL) and autoconsent (MPL-2.0). These apply only if the browser extension is vendored; ADR-0002 vendors `crates/` only, so they're out unless that changes.
