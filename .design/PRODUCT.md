# Product

<!-- uie:product-schema 1 -->

## Platform

web

## Stack

React + Tailwind + Vite, packed at build time into one self-contained HTML file committed to `plugin/guide/index.html` (the approach plannotator uses for its UIs). Node is a build-only dependency of this repo; people who install the plugin need nothing. `uie guide` opens the file from disk; no server, because the page sends nothing back.

## Users

Anyone who installs the `ui` Claude Code plugin: developers building things with AI in Claude Code. The primary use (confirmed by the owner, who is also a user) is returning to it: for inspiration on how to use the plugin with AI to build things, and to remember which command does what. First-time visitors use it the same way, just more broadly.

## Product Purpose

The command guide is the plugin's reference and its source of ideas. It shows what each command changes, through real before/after examples, how commands combine into ways of building things with AI, and the exact prompt to type. Success: a returning visitor recalls or finds the right command and copies its prompt in seconds, and leaves with an idea of what to try next; a newcomer understands what the plugin can do without reading other docs.

## Positioning

Every example is live HTML and CSS, the same kind of change the command makes in your code, not screenshots or marketing claims. The guide is generated from the plugin's own router table and per-command sources, so it always matches the commands that exist.

## Operating Context

Opened locally from a terminal (`uie guide`) in a desktop browser, often beside a Claude Code session; on a laptop or large monitor, in light or dark system appearance. Prompts are copied from the page and pasted into Claude Code.

## Capabilities and Constraints

- Content and data model are fixed by `scripts/guide.py`: six skills (interface, motion, design-system, explore, native, swift), each command's one-line purpose, example prompts, how it works, how to check the result, related commands, and optional before/after HTML examples (27 today, 7 animated; swift uses before/after code).
- The router (`/ui:design`) accepts every command and plain-language requests; each skill also runs as `/ui:<skill>`.
- Offline: no network requests at runtime; fonts must be bundled into the file.
- `check.py guide` fails CI when the built file is stale or a routed command lacks content.
- Never hosted on a public URL.

## Brand Commitments

The plugin is named `ui`; commands are typed `/ui:design <command>`. No logo, voice or visual identity is fixed yet.

## Evidence on Hand

- Command content: `guide/<skill>.md` and `guide/start.md`.
- Live before/after examples embedded in those files.
- No testimonials, usage numbers or press exist; do not invent any.

## Product Principles

- Show the change, then explain it: examples lead, prose supports.
- Inspire by example: show how commands chain into real builds, not just what each does alone.
- The guide is proof of the plugin's taste, so its own craft must read as a world-class designer's work, never generic or AI-generated.
- Fast to the prompt: every path ends in a command you can copy.
- Truthful to the source: nothing on the page that the commands don't do.

## Accessibility & Inclusion

WCAG 2.2 AA: keyboard navigation, visible focus, readable contrast in light and dark, reduced-motion alternatives for every animation.
