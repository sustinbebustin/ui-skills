---
name: design
description: "One entry point for UI work: name a command, or just describe the task, and it routes to the right ui skill."
argument-hint: "[shape · critique|audit|polish · bolder|quieter|distill|colorize|typeset|layout|delight|overdrive · harden|clarify|adapt|onboard|optimize · animate|review · init|document|extract · prototype|live|generate] [target] | [request]"
disable-model-invocation: true
---

# Design

Route the request to the `ui` skills that do the work. This skill carries no design guidance of its own; the skills it loads do.

## Route

1. **No argument:** present the menu in [routing](reference/routing.md).
2. **A question about which command or workflow fits** ("what should I run before shipping?"): answer from the Commands table and [routing](reference/routing.md#workflow-questions), without loading a skill.
3. **The first word is a command in the table:** that row's skill runs it. Shared names resolve by target:
   - `audit`, `adapt`: `native` for native app code (SwiftUI, UIKit, Compose, React Native, Expo) or a project whose PRODUCT.md or `uie context` reports platform `ios`, `android` or `adaptive`; otherwise `interface`.
   - `animate`: `native` for React Native or Expo; otherwise `motion`.
   - `improve`: `motion` when the subject is animation; otherwise `interface`.
   - `performance`: `swift` for Swift code; otherwise `motion` (animation jank). Page load and runtime speed are `interface optimize`.
   - `teach` is `design-system init`.
4. **Anything else:** cover the request with the fewest steps, in the order the work runs: product and system files (`init`, `document`), then building or restructuring, then motion, then the finishing pass (`polish`). A step can name a skill without a command when the skill picks its own playbook, such as a new page (`interface`) or a Swift data race (`swift`).

Pick the closest route and say it in one line before starting (`Route: interface polish, then motion review`). Ask only when two routes would produce different deliverables.

## Run

Load each step with the Skill tool: skill `ui:<skill>`, args the command (if any) followed by the user's request as they wrote it, so the skill sees everything they said. Finish each step to its own completion criteria before loading the next. When a step stops for the user (a picker, a plan to approve, a Block verdict), stop the route there and name the steps still to run.

The route is done when every step has finished, or one stopped for the user and the remaining steps are named.

## Commands

| Skill | Commands |
|---|---|
| `interface` | `shape` `craft` `critique` `audit` `improve` `polish` `bolder` `quieter` `distill` `harden` `break` `onboard` `colorize` `typeset` `layout` `layout-shift` `delight` `overdrive` `clarify` `adapt` `mobile` `apple` `optimize` `metadata` `sonner` `pick-ui-library` `hooks` `doctor` |
| `motion` | `animate` `choreograph` `gestures` `interrupt` `performance` `remove` `find` `review` `improve` `vocabulary` |
| `design-system` | `init` `document` `extract` `learn-taste` |
| `explore` | `prototype` `live` `generate` `canvas` `component-canvas` `extract-taste` `refine-taste` |
| `native` | `audit` `adapt` `animate` |
| `swift` | `language` `concurrency` `performance` `testing` |
