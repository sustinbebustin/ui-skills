---
status: accepted
---

# One DESIGN.md format, owned by `design-system`

impeccable `document`, ibelick `create-design-md` and emil `learn-taste` each write a different project design file. ADR-0007 makes that file carry behavior (posture), so the plugin needs one format. The owner delegated these resolutions to the recommendation.

- **Sections (`process-system-155`).** The canonical spec headers in order (impeccable `document.md`), plus ibelick's Themes. emil's learn-taste entries go under the matching canonical section, not his own section list (`EMIL-learn-taste-037`, `-038` dropped).
- **Values (`152`).** Exact values live only in the YAML token block. Prose describes intent. This follows ibelick's single source of truth; impeccable's "exact values in parentheses" rows are dropped.
- **Token mapping (`151`).** Tokens come from named shared tokens. Mapping observed values to roles (impeccable) happens only with the user's confirmation.
- **Typography props (`147`).** impeccable's seven properties, including `fontFeature` and `fontVariation`. ibelick's five-property limit (`IBE-create-design-md-052`) is dropped; the extra properties are optional.
- **Do's and Don'ts (`153`).** Sourced from the incumbent system or choices the user confirms (impeccable). ibelick's "explicit prohibitions from a governing source only" is dropped, because posture overrides belong here (ADR-0007).
- **Overview (`154`).** Evidenced purpose, plus a north star only if the user confirms one. The agent asks rather than inventing one.
- **Provenance (`157`).** A learned rule may carry emil's HTML comment with its date and source. It's invisible when rendered. ibelick's "no citations" (`IBE-create-design-md-077`) is dropped.
- **Built vs stated (`169`).** Record the system as built. When explicit guidance conflicts with the build, guidance wins and the drift is flagged.

## Considered Options

- **impeccable `document` verbatim.** It duplicates values in prose and YAML, and they drift.
- **ibelick verbatim.** No room for confirmed posture or for learned-taste provenance.
