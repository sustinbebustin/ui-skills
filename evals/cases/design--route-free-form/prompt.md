---
name: design--route-free-form
tags: [behavior, design, routing]
allowed_tools: [Read, Glob, Grep, Skill]
---

/ui:design the account menu in our header pops in and out with no transition and it feels cheap. Clicking the avatar toggles a `data-open` attribute on `.menu`.

```css
.menu {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  display: none;
  min-width: 180px;
  padding: 4px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgb(0 0 0 / 0.12);
}
.menu[data-open] { display: block; }
```

Reply with the complete updated CSS in a single css code block.
