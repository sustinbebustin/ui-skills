# UI Skills

One owned repo of agent skills for UI work. It started as a one-time fork of three upstream skill repos and is maintained here on its own.

## Scope

**Concern**:
A design question area: typography, color, motion, accessibility, critique/audit procedure, and so on.
_Avoid_: Category, topic, domain

**Detector rule**:
A rule the engine enforces mechanically, from its built-in registry, rather than guidance the agent reads as prose.
_Avoid_: Lint, antipattern (alone)

**Capability area**:
A kind of work the tool covers. The areas are web UI core, canvases, native app UI and Swift engineering. Media production is out of scope.
_Avoid_: Pack, module, domain

**Engine**:
The vendored, self-built binary behind live variant mode, comps, screenshots, the detector and the design hooks. It is derived from impeccable's engine.
_Avoid_: CLI (alone), runtime, impeccable binary

**Harness**:
The agent application that loads the skills. The only target is Claude Code.
_Avoid_: Provider, client, host

## Plugin shape

**Skill**:
One of the six model-invocable entry points: interface, motion, design-system, explore, native, swift. Each is chosen by its description and owns a set of concerns.
_Avoid_: Pack, module, plugin (for one skill)

**Router**:
`/ui:design`, the one entry point the user types. It takes any skill's command or a plain request and loads the skills that do the work. It owns no concern, and the model never loads it on its own.
_Avoid_: Hub, dispatcher, the design skill (that skill is now `interface`)

**Guide**:
The local page `uie guide` opens: every command the router takes, with its purpose, example prompts, how it works and, for visual commands, a live before/after example, plus the **Menus**. It ships inside the plugin and is never hosted.
_Avoid_: Docs site, website

**Menu**:
A named sequence of **Commands** run in order to get one job done, such as building a landing page from nothing. The **Guide** lists them.
_Avoid_: Workflow, recipe chain

**Command**:
A named procedure inside a skill, loaded on demand, e.g. `interface polish` or `motion review`.
_Avoid_: Subskill, mode, verb (verbs belong to the engine)

**Owner**:
The single skill responsible for a concern. Guidance about that concern lives in it, and other skills defer to it.
_Avoid_: Maintainer, home

**Posture**:
How freely a command may add design moves nobody asked for. Under **restraint**, nothing new is added unasked. Under **craft**, the craft rules apply actively. Each command has a default posture, and a project's DESIGN.md can override it.
_Avoid_: Mode (impeccable uses mode for Persuade/Operate/Read/Experience), strictness

**Project design file**:
The project's own `DESIGN.md`. It records the project's visual system and its own rules, and it wins over plugin defaults.
_Avoid_: Style guide, design doc, taste file

**Finding**:
A single issue raised by a review, critique or audit. It carries a severity (P0-P3), a location, the problem, a fix, evidence and a confidence.
_Avoid_: Issue, comment, note

**Comp**:
A static direction test, used to choose a look before building. It is not expected to work.
_Avoid_: Mock, mockup

**Prototype**:
A fully working variant with real interactions, motion and copy, shown one at a time.
_Avoid_: Comp, sketch

## Skill selection

**Trigger collision**:
A user prompt that two or more skill descriptions claim, so the harness may load the wrong skill or several.
_Avoid_: Overlap (when meaning description overlap)

**Fall-through**:
A user prompt that no skill description claims, so no skill loads.

## Evaluation

**Arm**:
One configuration an eval case runs under: with the plugin, or with no plugin.
_Avoid_: Variant, side
