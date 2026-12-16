# UI Skills

One owned repo of agent skills for UI work, consolidated from three upstream skill repos and kept traceable to them.

## Sources and evidence

**Source repo**:
An upstream repo whose skills are being consolidated, pinned to a commit: impeccable, emilkowalski-skills, ibelick-skills.
_Avoid_: Upstream skill, original, vendor

**Unit**:
One loadable piece of a source repo: a skill, a reference file, an agent, a hook, a script, or a detector rule.
_Avoid_: Module, component

**Directive**:
One atomic, checkable instruction in a source repo, cited to its `path:line`. A reviewer can say whether a UI or a diff followed it.
_Avoid_: Rule (alone), guideline, tip

**Detector rule**:
A directive that impeccable's engine enforces mechanically, from its built-in registry, rather than one the agent reads as prose.
_Avoid_: Lint, antipattern (alone)

**Concern**:
The design question area a directive belongs to: typography, color, motion, accessibility, critique/audit procedure, and so on, from a fixed list.
_Avoid_: Category, topic, domain

**Cluster**:
The set of directives, across all source repos, that answer the same design question.
_Avoid_: Group, duplicate set

**Contradiction**:
A cluster in which two directives would make an agent do different things for the same target. Differences a source itself allows are not contradictions.
_Avoid_: Conflict (when meaning a style difference)

**Fate**:
What happens to a directive in the consolidated repo: keep, merge into another directive, drop with a stated reason, or pending until a decision resolves it.
_Avoid_: Status, disposition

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
One of the six model-invocable entry points: design, motion, design-system, explore, native, swift. Each is chosen by its description and owns a set of concerns.
_Avoid_: Pack, module, plugin (for one skill)

**Command**:
A named procedure inside a skill, loaded on demand, e.g. `design polish` or `motion review`.
_Avoid_: Subskill, mode, verb (verbs belong to the engine)

**Owner**:
The single skill responsible for a concern. Directives about that concern live in it, and other skills defer to it.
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

**Originals**:
The source repos' in-scope units at their fork commits, loaded together as one plugin with their names unchanged, so the merged plugin can be scored against what it replaces. Never shipped.
_Avoid_: Baseline (alone), source plugin

**Arm**:
One configuration an eval case runs under: the merged plugin, the originals, or no plugin.
_Avoid_: Variant, side
