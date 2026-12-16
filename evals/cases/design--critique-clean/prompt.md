---
name: design--critique-clean
tags: [behavior, design, restraint]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:design critique
invoke_originals: /originals:impeccable critique
---

{{invoke}}

Critique the password reset page of our accounting app. There's no browser, no shell and no sub-agents in this session, so review from the markup alone, skip saving a snapshot, and don't ask me follow-up questions.

`src/pages/reset.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Reset your password - Ledgerly</title>
  <style>
    body { margin: 0; font: 16px/1.5 system-ui, sans-serif; color: #111827; background: #f9fafb; }
    main { max-width: 24rem; margin: 0 auto; padding: 3rem 1rem; }
    h1 { font-size: 1.5rem; line-height: 1.25; margin: 0 0 0.5rem; }
    p { margin: 0 0 1.5rem; color: #374151; }
    label { display: block; font-weight: 600; margin-bottom: 0.25rem; }
    input { width: 100%; box-sizing: border-box; padding: 0.625rem 0.75rem; font: inherit;
            border: 1px solid #6b7280; border-radius: 6px; background: #ffffff; }
    input:focus-visible, button:focus-visible, a:focus-visible { outline: 2px solid #1d4ed8; outline-offset: 2px; }
    .hint { font-size: 0.875rem; color: #4b5563; margin-top: 0.25rem; }
    button { margin-top: 1.5rem; width: 100%; min-height: 44px; border: 0; border-radius: 6px; font: inherit;
             font-weight: 600; color: #ffffff; background: #1d4ed8; cursor: pointer; }
    button:hover { background: #1e40af; }
    a { color: #1d4ed8; }
  </style>
</head>
<body>
  <main>
    <h1>Reset your password</h1>
    <p>Enter the email you sign in with. We'll send a link that works for 30 minutes.</p>
    <form method="post" action="/reset">
      <label for="email">Email</label>
      <input id="email" name="email" type="email" autocomplete="email" required aria-describedby="email-hint">
      <div id="email-hint" class="hint">Check your spam folder if nothing arrives within a few minutes.</div>
      <button type="submit">Send reset link</button>
    </form>
    <p style="margin-top: 1.5rem"><a href="/signin">Back to sign in</a></p>
  </main>
</body>
</html>
```
