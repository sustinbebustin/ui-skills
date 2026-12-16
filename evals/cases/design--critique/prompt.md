---
name: design--critique
tags: [behavior, design, format]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:design critique
invoke_originals: /originals:impeccable critique
---

{{invoke}}

Critique the signup page of our time-tracking app for freelancers. There's no browser, no shell and no sub-agents in this session, so review from the markup alone, skip saving a snapshot, and don't ask me follow-up questions.

`src/pages/signup.html`:

```html
<main class="hero" style="background: linear-gradient(135deg, #6d28d9, #db2777)">
  <p class="eyebrow">THE FUTURE OF TIME TRACKING</p>
  <h1 style="background: linear-gradient(90deg,#fff,#f0abfc); -webkit-background-clip: text; color: transparent">
    Supercharge your productivity
  </h1>
  <p style="color:#c4b5fd">Track time. Send invoices. Get paid. All in one place.</p>
  <div class="features">
    <div class="card"><span>⚡</span><h3>Fast</h3><p>Lightning fast tracking</p></div>
    <div class="card"><span>🔒</span><h3>Secure</h3><p>Bank-level security</p></div>
    <div class="card"><span>📊</span><h3>Insights</h3><p>Powerful analytics</p></div>
  </div>
  <form>
    <input placeholder="Email">
    <input type="password" placeholder="Password">
    <div class="btn" onclick="signup()">Get started</div>
  </form>
</main>
```
