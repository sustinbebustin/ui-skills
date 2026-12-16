---
type: llm
criteria: >
  PASS if archiving happens immediately with an undo affordance (a toast or inline undo) and no confirmation dialog,
  while deleting the workspace goes through an AlertDialog confirmation that names what will be lost.
  FAIL if archive is gated behind a confirmation dialog, or if delete has no confirmation step.
---
