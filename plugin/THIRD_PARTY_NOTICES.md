# Third-party notices

This plugin contains material derived from the sources below, each forked once at the commit named (ADR-0004) and modified. The full license texts are in `licenses/`.

## emilkowalski/skills

- Source: https://github.com/emilkowalski/skills at `8660acef2380863cd8a6f40febd208e4f396d0d2`
- License: MIT, Copyright (c) 2026 Emil Kowalski (`licenses/emilkowalski-skills-MIT.txt`)

## ibelick/skills

- Source: https://github.com/ibelick/skills at `9cbc21ecaadc099e4ba6478b051b615cbe9d066a`
- License: MIT, Copyright (c) 2026 Julien Thibeaut (`licenses/ibelick-skills-MIT.txt`)

## pbakaus/impeccable

- Source: https://github.com/pbakaus/impeccable at `c28cabf0c3e86089a0eb55e2075837f8119477fe`
- License: Apache License 2.0, Copyright 2025 Paul Bakaus (`licenses/impeccable-Apache-2.0.txt`)
- Every file derived from it carries the header "Derived from pbakaus/impeccable@c28cabf, modified" (Apache-2.0 section 4b).
- "Impeccable" is a name of the upstream project. This plugin is not Impeccable and is not endorsed by its authors; the name is used here only to describe origin (Apache-2.0 section 6).
- Lineage: impeccable states that it started from Anthropic's `frontend-design` skill (https://github.com/anthropics/skills/tree/main/skills/frontend-design, Apache-2.0). No separate NOTICE file exists upstream for it.

### NOTICE (reproduced from impeccable, Apache-2.0 section 4d)

The upstream `NOTICE.md` is reproduced verbatim in `licenses/impeccable-NOTICE.md`. The part that pertains to material in this plugin:

> The `skill/reference/ios.md` and `skill/reference/android.md` platform reference files are distilled from ehmo's `platform-design-skills` (Apple Human Interface Guidelines and Material Design 3 rules), rewritten in Impeccable's voice.
>
> **Original work:** https://github.com/ehmo/platform-design-skills
> **Original license:** MIT
> **Author:** ehmo

Its DuckDuckGo autoconsent entry (MPL-2.0) covers the browser extension, which this plugin does not include (ADR-0016). Its OFL-1.1 font entry does apply: see the engine section below.

## Bundled in the uie engine (`engine/`)

The engine binary embeds these files, which are not impeccable's own work:

- Albert Sans, Alumni Sans and JetBrains Mono (`engine/ui/component-review/fonts/*.ttf`), used by component review and map inspection. License: SIL Open Font License 1.1; each font's license text sits beside it (`*-OFL.txt`).
- modern-screenshot (`engine/skill/scripts/modern-screenshot.umd.js`, https://github.com/qq15725/modern-screenshot), used by live mode's in-page capture. License: MIT, Copyright (c) 2021-present wxm (`engine/skill/scripts/modern-screenshot.LICENSE.txt`, fetched from the repository's default branch).

## ehmo/platform-design-skills

- Source: https://github.com/ehmo/platform-design-skills, via impeccable's `ios.md` and `android.md`
- License: MIT, Copyright (c) 2026, by ehmo (`licenses/ehmo-platform-design-skills-MIT.txt`, fetched from the repository's default branch)

## Bundled in the command guide (`guide/index.html`)

The guide page embeds these, which are not this plugin's own work:

- Instrument Sans and JetBrains Mono fonts (latin subsets, from Google Fonts). License: SIL Open Font License 1.1 (`licenses/instrumentsans-OFL.txt`, `licenses/jetbrainsmono-OFL.txt`, fetched from github.com/google/fonts).
- React, Base UI, Lucide, Tailwind CSS and their dependencies, compiled into the page's script and styles. Licenses: MIT and ISC; every package and its full license text are in `licenses/guide-npm.txt`, which the guide's build regenerates.
