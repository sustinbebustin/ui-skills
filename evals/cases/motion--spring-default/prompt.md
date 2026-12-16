---
name: motion--spring-default
tags: [behavior, motion, spring]
allowed_tools: [Read, Glob, Grep, Skill]
---

The underline under our active tab just jumps when you click another tab. Make it slide to the new tab with a spring. We use Motion (`motion/react`).

```tsx
import { useState } from "react";

const tabs = ["Overview", "Activity", "Settings"];

export function Tabs() {
  const [active, setActive] = useState(tabs[0]);
  return (
    <div className="tabs">
      {tabs.map((tab) => (
        <button key={tab} className="tab" onClick={() => setActive(tab)}>
          {tab}
          {active === tab && <div className="underline" />}
        </button>
      ))}
    </div>
  );
}
```

Reply with the complete updated component in a single tsx code block.
