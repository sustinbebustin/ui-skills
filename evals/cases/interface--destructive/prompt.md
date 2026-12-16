---
name: interface--destructive
tags: [behavior, interface]
allowed_tools: [Read, Glob, Grep, Skill]
---

Our React + Tailwind project-settings screen needs two new actions, and I want the UX right:

1. **Archive project.** Archived projects move to an Archive tab and can be restored any time.
2. **Delete workspace.** Permanently erases every project, invoice and member in the workspace. It can't be recovered.

We use Radix primitives already. Write the components for both actions in one code block, then explain in two or three sentences why each one behaves the way it does.
