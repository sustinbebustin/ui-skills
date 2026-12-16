---
name: design-system--document-fixture-app
tags: [behavior, design-system, format]
allowed_tools: [Read, Glob, Grep, Skill]
---

Write a DESIGN.md for our invoicing app so other coding agents stay on-brand. These are the only styling files. Don't ask me questions: there's no creative north star, and you can't run commands here, so skip the lint step and say so.

`src/styles/tokens.css`:

```css
:root {
  --color-ink: #1a1a2e;
  --color-paper: #fbfaf7;
  --color-accent: #c2410c;
  --color-muted: #6b6b7b;
  --font-sans: "Inter", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --radius: 6px;
  --space-1: 4px;
  --space-2: 8px;
  --space-4: 16px;
}
```

`src/components/Button.css`:

```css
.button {
  font-family: var(--font-sans);
  background: var(--color-accent);
  color: var(--color-paper);
  border-radius: var(--radius);
  padding: var(--space-2) var(--space-4);
}
.button:hover { background: #9a3412; }
.button:focus-visible { outline: 2px solid var(--color-ink); outline-offset: 2px; }
```

`src/routes/invoices.tsx` renders a table of invoices in `--font-mono` for amounts and `--font-sans` elsewhere, with 16px gaps between rows.

Reply with the complete DESIGN.md in a single markdown code block.
