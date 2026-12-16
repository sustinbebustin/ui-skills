---
name: motion--list-stagger
tags: [behavior, motion, stagger]
allowed_tools: [Read, Glob, Grep, Skill]
---

The four KPI tiles at the top of our dashboard (revenue, active users, churn, NPS) just appear when the page loads. They're independent numbers in a 4-column grid. Give them an entrance animation.

```html
<section class="kpis">
  <article class="kpi">Revenue <strong>$48.2k</strong></article>
  <article class="kpi">Active users <strong>3,120</strong></article>
  <article class="kpi">Churn <strong>2.1%</strong></article>
  <article class="kpi">NPS <strong>41</strong></article>
</section>
```

```css
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.kpi { padding: 16px; border-radius: 12px; background: #fff; }
```

Reply with the complete updated CSS in a single css code block.
