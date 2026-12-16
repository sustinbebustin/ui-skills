---
status: accepted
---

# Restraint is a command-scoped default that the project's DESIGN.md overrides

ibelick `baseline-ui` forbids adding animation, custom easing, gradients, letter-spacing changes or height animation "unless explicitly requested" (`opensrc/skills/skills/baseline-ui/SKILL.md:48,50,56,64,79`). emil and impeccable prescribe all of these as craft. The merged plugin resolves this with a **posture**:

- **Default.** Polish and cleanup commands of existing UI take the restraint posture: they never introduce motion, gradients, tracking changes or custom curves that weren't asked for. Build, animate and typography commands take the craft posture and apply emil's and impeccable's rules.
- **Override.** A project's `DESIGN.md` can set its own posture in Do's and Don'ts, e.g. "never add motion unless asked". Every command follows the project file over the plugin default.

This resolves contradictions `motion-perf-001`, `motion-perf-017`, `motion-perf-038`, `visual-014` and `visual-139` without discarding either side. Their rows become `keep`, each scoped to a posture.

## Considered Options

- **Restraint wins everywhere.** Safest diffs, but drops emil's custom ease-out and overlay-motion defaults and impeccable's tracking rules.
- **Craft wins everywhere.** Most opinionated, but polish passes would add motion or gradients nobody asked for.
- **Project file only, with no command default.** Unconfigured projects would get the opinionated behavior even in polish passes.
- **Posture in `PRODUCT.md`.** That's impeccable's strategic file. The owner chose `DESIGN.md` because all three sources already record project rules there: impeccable `document`, ibelick `create-design-md` and emil `learn-taste` (`process-system` batch, learned-taste clusters).

## Consequences

- Every command reads the project's `DESIGN.md` before acting. impeccable already does this through its context step; emil's and ibelick's commands gain the step.
- The general precedence becomes project `DESIGN.md` > plugin defaults. This matches impeccable's existing "A pinned brief or committed visual world overrides anything here except a ban" (`skill/reference/craft-floor.md:3`). Whether bans (detector rules) can be overridden follows that line: they can't, except through detector ignore config.
- `DESIGN.md` format contradictions (`process-system-151` to `-157`, `-169`) now matter more, because the file carries behavior as well as description. They're resolved separately.
