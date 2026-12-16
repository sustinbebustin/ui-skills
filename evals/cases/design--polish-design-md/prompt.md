---
name: design--polish-design-md
tags: [behavior, design, posture]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:design polish
invoke_originals: /originals:impeccable polish
---

{{invoke}}

This is the plan picker on our billing page. We ship Friday; it works but feels unfinished. Polish it. There's no browser and no shell here, so work from the code and say what you couldn't check. Our DESIGN.md is below; follow it.

`DESIGN.md`:

```markdown
---
name: Tally
colors:
  primary: "#2563eb"
  surface: "#ffffff"
  ink: "#111827"
  ink-muted: "#4b5563"
motion:
  selection: "150ms cubic-bezier(0.23, 1, 0.32, 1)"
---
# Tally

## Motion
Selection is the one place we move: a selected option eases its border and background color with the `selection`
token (Tailwind: `transition-colors duration-150`), so the choice reads as a response to the click. No other motion.
```

`src/billing/PlanCard.tsx`:

```tsx
export function PlanCard({ plan, selected, onSelect }: Props) {
  return (
    <div
      onClick={() => onSelect(plan.id)}
      className={`rounded-lg border p-5 ${selected ? "border-blue-600 bg-blue-600" : "border-gray-200 bg-white"}`}
    >
      <div className="text-lg font-semibold mb-1 mt-3">{plan.name}</div>
      <div className={selected ? "text-gray-400" : "text-gray-500"}>{plan.blurb}</div>
      <div className="mt-6 text-3xl">${plan.price}<span className="text-sm">/mo</span></div>
      <div className="mt-2 text-sm text-gray-500">{plan.seats} seats included</div>
    </div>
  );
}
```

Prices update live when the user toggles monthly/yearly. Reply with the revised component in a single code block, then a short list of what you changed.
