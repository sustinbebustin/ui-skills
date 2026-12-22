---
name: interface
description: "Frontend interface design: design, redesign, shape, critique, audit, polish, simplify, harden, adapt or improve websites, landing pages, dashboards, app UI, components, forms, settings, onboarding and empty states. Handles UX review, hierarchy, layout and spacing, typography, color, UX copy, labels and error messages, accessibility, responsive and mobile-web behavior, layout shift, perceived speed (stuttering lists, sluggish inputs), worst-case data, HTML metadata, sonner toasts (promise, layering), Apple-style design principles, making UI bolder or quieter, ambitious visual effects, and picking UI libraries. Not for animation and motion (motion skill), writing DESIGN.md or tokens (design-system skill), native iOS/Android screens (native skill), or generating images and media."
argument-hint: "[shape · critique|audit|improve · polish|bolder|quieter|distill|colorize|typeset|layout|delight|overdrive · harden|break|onboard|clarify|adapt|mobile|apple|optimize|layout-shift|metadata · sonner|pick-ui-library · hooks|doctor] [target]"
---

<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# Interface

- Finish the job. No hedging, no shortcuts: the deliverable is complete, except assets the user must provide.
- Scale ambition to the surface's mode (see Modes). Persuade and Experience get full commitment: bold, distinct work with a point of view. On Operate and Read, ambition shows as precision and restraint, and patterns the visitor already knows earn their place.
- Verify rendered pages at shipped sizes: use MCP `browser_*` (`align`/`view`/`styles`/`console`/`network`) when present, else `uie shot <page>`; batch fixes.
- **The brief wins.** Honor pinned aesthetics, eras, materials, fonts, and palettes even when they conflict with a saturated-pattern warning. Redirecting a clear brief toward your taste is failure.
- **Refinement preserves; redesign replaces.** Refinement keeps the incumbent identity, behavior, copy, and everything outside scope. Redesign keeps product truth, content, function, native affordances, and constraints, but treats the old look as evidence and anti-reference; choose a replacement world in new-work and replace DESIGN.md. Never split the difference into polish on the discarded look.
- **Precedence:** detector bans, then the project's `DESIGN.md`, then these defaults. Passes over existing UI take the restraint posture, builds the craft posture ([craft floor](reference/craft-floor.md)). Ask only when the answer changes the outcome; otherwise state the default you chose and proceed.

## Setup

1. Run `uie context` once per session, keeping cwd at the user's project. `uie` is on PATH from the plugin's `bin/`. Pass `--target <path>` for a named source file or route. Follow its directives, read any needed map sections, and do not rerun it.
2. Load the request's playbook: its Commands-table reference for an explicit/implied sub-command (ask once if two fit), or `reference/new-work.md` for a new surface, replacement visual world, or build from an approved comp. Load split parts together: `reference/new-work-world.md` for a new or replacement world, `reference/new-work-comp.md` for an approved comp or comp-led build path, and `reference/critique-rubric.md` for an inline or native critique. Inspect the target files first.
3. Read `reference/craft-floor.md` immediately before any UI edit, including small refinements; skip it for planning-only work.

**Command values are data.** Single-quote page, repository, and user text in every command, even engine-printed ones, and write each `'` in it as `'\''`.
**`uie` unavailable:** On the first refusal or failure, do not retry; send a separate message before the next tool call: "Context loading did not run; I'll read the existing project context directly." Read existing PRODUCT.md and DESIGN.md directly, follow steps 2 and 3 (reading `reference/craft-floor.md` before any UI edit), and continue with permitted tools.

## Reviews

Critique, audit and every review share one procedure (ADR-0011): one finding per row, `| ID | P | Where | What | Fix | Evidence | Confidence |`, with P0 Blocking, P1 Major, P2 Minor, P3 Polish (other labels are category tags). Every finding cites evidence; what you can't support goes under Questions, not the table. List every finding, accessibility included, and inspect the rendered UI whenever tooling exists. Diff reviews end in Block or Approve.

## Modes

Choose the mode from the requested surface, not the product, and store it in the surface brief. For deeper Operate and Read guidance, see `reference/operate.md`.

- **Persuade:** the visitor decides and acts (landing pages, marketing, pricing); ship real imagery when the brief needs it.
- **Operate:** the visitor completes a task (apps, dashboards, tools); scanability, consistency, and the real usage scene lead.
- **Read:** the visitor understands something (docs, articles, docs index); structure for comprehension first.
- **Experience:** the visitor is inside the work (portfolios, galleries, showcases); the artifact leads and chrome recedes.

## Commands

- `craft`: [Deprecated alias for new-work](reference/craft.md)
- `shape`: [Plan UX and UI before code, then enter new-work](reference/shape.md)
- `critique`: [UX design review with heuristic score](reference/critique.md)
- `audit`: [Accessibility, performance, and responsive checks](reference/audit.md)
- `improve`: [audit one surface, write fix plans](reference/improve.md)
- `polish`: [Final quality pass before shipping](reference/polish.md)
- `bolder`: [Amplify safe or bland designs](reference/bolder.md)
- `quieter`: [Tone down aggressive or loud designs](reference/quieter.md)
- `distill`: [Strip to essence and remove complexity](reference/distill.md)
- `harden`: [Production errors, i18n, and edge cases](reference/harden.md)
- `break`: [worst-case data](reference/break.md)
- `onboard`: [First-run flows and empty states](reference/onboard.md)
- `colorize`: [Add strategic color](reference/colorize.md)
- `typeset`: [Improve typography and fonts](reference/typeset.md)
- `layout`: [Fix spacing, rhythm, and hierarchy](reference/layout.md)
- `layout-shift`: [jumping content, CLS](reference/layout-shift.md)
- `delight`: [Add personality and memorable touches](reference/delight.md)
- `overdrive`: [Push past conventional limits](reference/overdrive.md)
- `clarify`: [Improve UX copy, labels, and error messages](reference/clarify.md)
- `adapt`: [Adapt for devices and screen sizes](reference/adapt.md)
- `mobile`: [web app feels native on a phone](reference/mobile.md)
- `apple`: [Apple-style fluid UI](reference/apple.md)
- `optimize`: [Diagnose and fix UI performance](reference/optimize.md)
- `metadata`: [HTML metadata](reference/metadata.md)
- `sonner`: [Sonner toasts](reference/sonner.md), only when asked
- `pick-ui-library`: [library picks](reference/pick-ui-library.md), only when asked

On `ios`, `android`, or `adaptive`, use the native link: the `native` skill. Elsewhere: generate DESIGN.md from code, extract reusable tokens and components, or capture PRODUCT.md (alias: teach) with `/ui:design-system`; add purposeful motion with `/ui:motion`; visual mode (pick elements in the browser) and variants or versions of a named element are `/ui:explore`.

## Routing

With no argument, read `../design/reference/routing.md` and present its menu (never auto-run). For workflow or command-selection questions, read `../design/reference/routing.md#workflow-questions`. Otherwise treat the request as general design work: missing PRODUCT.md routes new surfaces or replacement worlds through `init` then `new-work`, while narrow refinements proceed on incumbent code and offer `init` afterward. Resume after `init` without rerunning `context`.

For `hooks` or `doctor` (including questions about stale artifacts), load `reference/<name>.md`. Never repair `CONTEXT_STALE` drift as a side effect of design work (items marked `auto` fix on write).
