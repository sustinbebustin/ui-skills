Web UI design: planning, reviewing, refining and hardening pages, components, forms, dashboards and landing pages. Refinement commands keep your existing look and behavior and change only what you name; the project's DESIGN.md wins over the skill's own defaults. Animation belongs to the motion skill, and iOS, Android and React Native screens to the native skill.

## shape

Plan a page or feature before any code: a short interview, then a design brief you confirm.

```prompt
/ui:design shape a refund flow for support agents
/ui:interface shape the new team settings page
```

Related: critique, explore:prototype, design-system:init

### How it works

- Asks two or three questions about purpose, audience and what success looks like, with a second round only if the answers leave a real gap.
- Settles the visual direction. Inside an established design it keeps the existing look and explores only what is still open.
- Writes the smallest useful brief: the job, the outcome, the chosen direction, scope, states and content ranges, layout intent, and open decisions.
- Stops for your confirmation or one round of corrections. It writes no code, so ask for the build once the brief is right.

### Check the result

- The brief says what must stay untouched and what is out of scope.
- It names real content ranges and states (empty, loading, error), not only the ideal screen.
- Any assumption it made is marked as one.

## craft

Deprecated alias for building new UI. Ask for the page or feature in plain words, or run shape first to plan it.

```prompt
/ui:design build a pricing page for the team plan
/ui:interface shape a pricing page for the team plan
```

Related: shape, polish, design-system:init

### How it works

- `craft` still runs, but it adds nothing: a plain request such as "build this feature" or "redesign this screen" follows the same path.
- That path creates PRODUCT.md first if the project has none, settles the visual direction, then builds and finishes the page.
- Use `shape` when you want to agree on a brief before any code is written.

### Check the result

- The page is complete. Only assets you have to supply are left open.
- It was checked as a rendered page at real sizes, not only in code.

## critique

Review a page's UX the way a design director would: scored against ten usability heuristics, with every problem and its fix.

```prompt
/ui:design critique the checkout page
/ui:interface critique src/pages/Dashboard.tsx
```

Related: audit, polish, improve

### How it works

- Runs two separate reviews: a design review of the source and live page, and an automated scan with browser evidence. Neither sees the other's results until both finish.
- Scores each of the ten heuristics from 0 to 4 and says which fixes would earn the next point. Most real interfaces land between 20 and 32 out of 40.
- Covers hierarchy, cognitive load, copy, accessibility and states, and walks a few user types through the main action.
- Changes no code. It saves the report in `.design/critique/`, where `polish` picks up the top issues, then asks what you want to fix first.

### Check the result

- Every finding names the exact element, what it costs the user and a concrete fix.
- The first line says how the review ran. `DEGRADED` means the two reviews were not independent.
- Run it again after the fixes: the report shows the score trend and what is still open.

## audit

Check the code for measurable problems: accessibility, performance, theming, responsive behavior and design-system drift, scored out of 20.

```prompt
/ui:design audit the signup form
/ui:interface audit src/components/DataTable.tsx
```

Related: critique, harden, adapt, native:audit

### How it works

- Scores five areas from 0 to 4: accessibility, performance, theming, responsive design and implementation integrity (shortcuts, drift, misleading content).
- Runs the bundled detector, then checks each hit in context and calls out false positives.
- Lists each finding with its file, severity from P0 to P3, evidence, fix and the command that fixes it, then saves a copy of the report.
- Changes no code. The example shows a finding fixed afterward: a placeholder used as the label, faint text and a small, unnamed icon button. Use `critique` for whether the design itself works.

### Check the result

- Each finding points to a file and line and shows its evidence.
- P0 and P1 are kept for problems that block people or break WCAG AA.

```before height=220
<style>
  .f{width:300px;font:15px system-ui,sans-serif}
  .r{display:flex;align-items:center;gap:6px;border:1px solid #e5e5e5;border-radius:8px;padding:8px 10px}
  .r input{flex:1;min-width:0;border:0;outline:0;font:inherit;color:#1c1917}
  .r input::placeholder{color:#c4c4c4}
  .i{width:16px;height:16px;color:#c4c4c4;cursor:pointer}
  .h{margin:6px 0 0;font-size:12px;color:#bdbdbd}
</style>
<div class="f">
  <div class="r"><input type="password" placeholder="Password">
    <div class="i"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg></div></div>
  <p class="h">At least 12 characters</p>
</div>
```

```after height=220
<style>
  .f{width:300px;font:15px system-ui,sans-serif;color:#1c1917}
  .f label{display:block;font-weight:600;margin-bottom:6px}
  .r{display:flex;align-items:center;border:1px solid #78716c;border-radius:8px;padding-left:12px}
  .r:focus-within{outline:2px solid #0f766e;outline-offset:2px}
  .r input{flex:1;min-width:0;height:44px;border:0;outline:0;background:none;font:16px system-ui,sans-serif;color:inherit}
  .i{width:44px;height:44px;display:grid;place-items:center;border:0;border-radius:7px;background:none;color:#57534e;cursor:pointer}
  .i:hover{background:#f5f5f4}
  .i:focus-visible{outline:2px solid #0f766e;outline-offset:-4px}
  .h{margin:6px 0 0;font-size:13px;color:#57534e}
</style>
<div class="f">
  <label for="pw">Password</label>
  <div class="r"><input id="pw" type="password" autocomplete="new-password" aria-describedby="pw-hint">
    <button class="i" type="button" aria-label="Show password"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
  <p class="h" id="pw-hint">At least 12 characters</p>
</div>
```

## improve

Audit one part of the product against its own design rules, then write fix plans for another agent to carry out.

```prompt
/ui:design improve the billing settings
/ui:interface improve the project list
```

Related: audit, critique, motion:improve

### How it works

- With no target, picks the product's main surface and says which one it chose.
- Works out the design rules that govern that surface from DESIGN.md, tokens and shared components.
- Keeps a finding only when it can prove the rule, that the code reaches the screen, and the one correct fix. Anything it can't prove becomes a question.
- Names up to three findings to fix first and asks which to plan. Plans go in `.design/plans/`; your product code is never changed.

### Check the result

- Each finding cites the rule it breaks, not just a difference between two screens.
- Each plan makes sense on its own, with exact files, tokens and components.
- A short list, or no findings, is a valid result.

## polish

Final pass before shipping: fix rough edges, missing states and inconsistencies without changing the design.

```prompt
/ui:design polish the checkout page
/ui:interface polish src/components/InviteDialog.tsx
```

Related: critique, audit, motion:review

### How it works

- Reads DESIGN.md, tokens and neighboring screens, then uses the feature at desktop and phone sizes.
- Picks up the P0 and P1 issues from the last `critique` if the target file hasn't changed since.
- Fixes in order: broken tasks, missing states, flow and responsive drift, visual details, then code cleanup.
- Adds no new look. If the concept itself is wrong, it says so and suggests a redesign or `bolder`.

### Check the result

- Every control has the states it needs (hover, focus, active, disabled, loading) and works from the keyboard.
- Spacing, corner radii, icons and capitalization match the neighboring screens.
- The diff contains only the target and what it needs.

```before height=240
<style>
  .c{width:310px;box-sizing:border-box;border:1px solid #ddd;border-radius:6px;padding:13px 20px 18px 15px;font:15px system-ui,sans-serif;color:#1c1917}
  .c h3{margin:0 0 3px;font-size:17px}
  .c p{margin:0 0 19px 2px;color:#57534e;font-size:14px}
  .b{display:flex;gap:5px;align-items:flex-end;justify-content:flex-end}
  .b button{font:14px system-ui,sans-serif;border:0;cursor:pointer}
  .x{padding:7px 9px;border-radius:3px;background:#eee}
  .y{padding:10px 17px 11px;border-radius:14px;background:#0f766e;color:#fff}
</style>
<div class="c"><h3>Invite Dana Reyes?</h3><p>Dana can view and edit every project.</p>
  <div class="b"><button class="x">cancel</button><button class="y">Send Invite</button></div></div>
```

```after height=240
<style>
  .c{width:310px;box-sizing:border-box;border:1px solid #e7e5e4;border-radius:14px;padding:20px;font:15px system-ui,sans-serif;color:#1c1917}
  .c h3{margin:0 0 4px;font-size:17px;line-height:1.3}
  .c p{margin:0 0 20px;color:#57534e;font-size:14px}
  .b{display:flex;gap:8px;justify-content:flex-end}
  .b button{height:40px;padding:0 16px;border:0;border-radius:8px;font:500 14px system-ui,sans-serif;cursor:pointer}
  .b button:focus-visible{outline:2px solid #0f766e;outline-offset:2px}
  .b button:active{transform:scale(.97)}
  .x{background:#f5f5f4;color:#1c1917}.x:hover{background:#e7e5e4}
  .y{background:#0f766e;color:#fff}.y:hover{background:#115e59}
</style>
<div class="c"><h3>Invite Dana Reyes?</h3><p>Dana can view and edit every project.</p>
  <div class="b"><button class="x">Cancel</button><button class="y">Send invite</button></div></div>
```

## bolder

Give a flat or safe section more conviction, using the type, color and motifs the page already has.

```prompt
/ui:design bolder the stats section on the landing page
/ui:interface bolder the pricing header, leave the rest alone
```

Related: quieter, typeset, overdrive

### How it works

- Looks at what the rest of the page does well that this section doesn't: full-size type, structure, density, a signature motif.
- Makes one decisive move with those same parts and quiets everything around it.
- Touches only the section you name and keeps its claims as written. It asks before adding any color, font or effect the page doesn't have.

### Check the result

- One thing in the section clearly leads. If everything got louder, it got flatter.
- It still looks like the same brand, and everything outside the section is unchanged.

```before height=240
<style>
  .s{width:320px;font:15px/1.5 system-ui,sans-serif;color:#1c1917;text-align:center}
  .s h3{margin:0 0 6px;font-size:18px;font-weight:600}
  .s p{margin:0;color:#57534e}
  .s b{font-weight:600;color:#0f766e}
</style>
<div class="s"><h3>Faster month-end close</h3><p><b>3 days</b> on average, down from 11.</p></div>
```

```after height=240
<style>
  .s{width:340px;font:15px/1.5 system-ui,sans-serif;color:#1c1917}
  .s h3{margin:0 0 10px;padding-top:10px;border-top:2px solid #1c1917;font-size:15px;font-weight:600}
  .s p{margin:0;color:#57534e}
  .s b{display:block;margin:0 0 10px -4px;font-size:92px;line-height:.9;letter-spacing:-.04em;font-weight:700;color:#0f766e}
</style>
<div class="s"><h3>Faster month-end close</h3><p><b>3 days</b> on average, down from 11.</p></div>
```

## quieter

Tone down a design that is too loud or busy while keeping its character.

```prompt
/ui:design quieter the promo banner
/ui:interface quieter the analytics dashboard, it's tiring to look at
```

Related: bolder, distill, motion:remove

### How it works

- Finds what makes it loud: saturated color, heavy weights, competing effects, oversized elements, too much motion.
- Decides which few elements stay strong, then softens the rest: calmer color, lighter weights, more space, fewer shadows and gradients.
- On marketing pages it keeps some drama. In apps and docs it cuts visual noise so the task leads.
- Lowers intensity, not content. Use `distill` to remove things.

### Check the result

- The main action is still the easiest thing to find.
- It still has a point of view: not gray text on white with every element the same weight.

```before height=240
<style>
  .p{width:310px;box-sizing:border-box;padding:20px;border-radius:24px;text-align:center;color:#fff;font:700 15px system-ui,sans-serif;
    background:linear-gradient(120deg,#ff0080,#ff5a00 55%,#ffd000);box-shadow:0 0 0 4px #ffe600,0 14px 34px rgba(255,0,128,.55)}
  .p h3{margin:0 0 6px;font-size:28px;line-height:1.05;font-weight:900;text-shadow:0 3px 0 #a3004f}
  .p p{margin:0 0 14px}
  .p button{border:3px solid #fff;border-radius:99px;padding:10px 22px;background:#5b00ff;color:#fff;font:900 16px system-ui,sans-serif;box-shadow:0 6px 0 #2c007a;cursor:pointer}
</style>
<div class="p"><h3>Save 20% on yearly plans</h3><p>Offer ends June 30.</p><button>Switch to yearly</button></div>
```

```after height=240
<style>
  .p{width:310px;box-sizing:border-box;padding:24px;border-radius:14px;background:#fbeef2;color:#4a1528;font:15px/1.5 system-ui,sans-serif}
  .p h3{margin:0 0 4px;font-size:21px;line-height:1.25;font-weight:600;letter-spacing:-.01em}
  .p p{margin:0 0 18px;color:#7a3a50}
  .p button{height:40px;padding:0 16px;border:0;border-radius:8px;background:#9d174d;color:#fff;font:500 15px system-ui,sans-serif;cursor:pointer}
  .p button:hover{background:#831843}
  .p button:focus-visible{outline:2px solid #9d174d;outline-offset:2px}
</style>
<div class="p"><h3>Save 20% on yearly plans</h3><p>Offer ends June 30.</p><button>Switch to yearly</button></div>
```

## distill

Strip a cluttered screen down to what people need, with one clear main action.

```prompt
/ui:design distill the project settings page
/ui:interface distill src/components/PlanCard.tsx
```

Related: quieter, clarify, layout

### How it works

- Finds the one goal of the screen and asks you if the code doesn't make it clear.
- Removes repeated information, decoration, cards inside cards and competing buttons.
- Moves secondary options behind a clear entry point instead of deleting what people need.
- Shortens copy and removes the styles and components left unused.

### Check the result

- You can name the main action at a glance.
- Every needed feature is still reachable, and you know what was removed and why.

```before height=300
<style>
  .d{width:320px;box-sizing:border-box;border:1px solid #d6d3d1;border-radius:10px;padding:12px;background:#fafaf9;font:13px/1.4 system-ui,sans-serif;color:#1c1917}
  .d h3{margin:0;font-size:15px}.d p{margin:2px 0 8px;color:#57534e}
  .n{border:1px solid #d6d3d1;border-radius:8px;padding:8px;background:#fff;margin-bottom:8px}
  .n div{border:1px solid #e7e5e4;border-radius:6px;padding:6px 8px;background:#f5f5f4}
  .b{display:flex;flex-wrap:wrap;gap:6px}
  .b button{border:0;border-radius:6px;padding:7px 10px;color:#fff;font:600 12px system-ui,sans-serif;cursor:pointer}
</style>
<div class="d"><h3>Your current plan</h3><p>This is the plan you are currently on.</p>
  <div class="n"><div><b>Plan:</b> Team plan (current)</div></div>
  <div class="n"><div><b>Seats:</b> 8 of 10 seats used, 2 seats left</div></div>
  <div class="b"><button style="background:#0f766e">Add seats</button><button style="background:#1d4ed8">Change plan</button><button style="background:#7e22ce">View invoices</button><button style="background:#b91c1c">Cancel plan</button></div></div>
```

```after height=300
<style>
  .d{width:300px;font:15px/1.5 system-ui,sans-serif;color:#1c1917}
  .d h3{margin:0;font-size:20px;line-height:1.3}
  .d p{margin:2px 0 20px;color:#57534e}
  .b{display:flex;align-items:center;gap:8px}
  .b button{height:40px;padding:0 16px;border:0;border-radius:8px;font:500 15px system-ui,sans-serif;cursor:pointer}
  .m{background:#0f766e;color:#fff}.m:hover{background:#115e59}
  .o{background:none;color:#1c1917}.o:hover{background:#f5f5f4}
  .b button:focus-visible{outline:2px solid #0f766e;outline-offset:2px}
</style>
<div class="d"><h3>Team plan</h3><p>8 of 10 seats used</p>
  <div class="b"><button class="m">Add seats</button><button class="o" aria-haspopup="menu">Manage plan</button></div></div>
```

## harden

Make UI survive production: long text, errors, slow networks, other languages, empty and huge data.

```prompt
/ui:design harden the file upload
/ui:interface harden the signup form for German and Arabic
```

Related: break, clarify, onboard

### How it works

- Tries extreme input, failed and slow requests, permission errors, right-to-left text and longer translations.
- Fixes what fails: wrapping and truncation, specific errors with a retry, loading and empty states, and double submits.
- Formats dates, numbers and plurals for the user's locale, and keeps what people typed when something goes wrong.
- Changes the code directly. Use `break` to see what fails before deciding on fixes.

### Check the result

- Turn off the network and submit: the message says what happened and offers a way forward.
- Try a 100-character name, an empty list and rapid clicks on submit. Nothing overflows or runs twice.

```before height=220
<style>
  .u{width:300px;box-sizing:border-box;display:flex;align-items:center;gap:10px;border:1px solid #d6d3d1;border-radius:10px;padding:12px;font:15px system-ui,sans-serif;color:#1c1917}
  .u i{flex-shrink:0;width:32px;height:38px;background:#e7e5e4;border-radius:4px}
  .u span{white-space:nowrap}
  .e{margin:8px 0 0;color:#dc2626;font:14px system-ui,sans-serif}
</style>
<div><div class="u"><i></i><span>Northwind-lease-agreement-signed-2026-final.pdf</span></div><p class="e">Error occurred</p></div>
```

```after height=220
<style>
  .u{width:320px;box-sizing:border-box;border:1px solid #d6d3d1;border-radius:10px;padding:12px;font:15px/1.4 system-ui,sans-serif;color:#1c1917}
  .t{display:flex;align-items:center;gap:10px}
  .t i{flex-shrink:0;width:32px;height:38px;background:#e7e5e4;border-radius:4px}
  .t span{min-width:0;overflow-wrap:anywhere}
  .e{display:flex;align-items:center;gap:12px;margin-top:12px;padding-top:12px;border-top:1px solid #e7e5e4}
  .e p{margin:0;flex:1;font-size:14px;color:#b91c1c}
  .e button{flex-shrink:0;height:40px;padding:0 14px;border:0;border-radius:8px;background:#1c1917;color:#fff;font:500 14px system-ui,sans-serif;cursor:pointer}
  .e button:focus-visible{outline:2px solid #1c1917;outline-offset:2px}
</style>
<div class="u"><div class="t"><i></i><span>Northwind-lease-agreement-signed-2026-final.pdf</span></div>
  <div class="e" role="alert"><p>Upload stopped: the connection dropped. Your file is still selected.</p><button>Try again</button></div></div>
```

## break

Stress-test a component with realistic worst-case data and report what fails.

```prompt
/ui:design break the members list
/ui:interface break src/components/InvoiceTable.tsx + fix
```

Related: harden, layout-shift, optimize

### How it works

- Lists every value the component shows, with its real limit from the schema, database or API.
- Builds one believable worst-case dataset: long and one-letter names, missing avatars, a count of exactly 1, empty and very long lists. No random strings.
- Adds a development-only switch between demo and worst-case data, then checks real, narrow and wide widths, zoom, and dark mode and right-to-left where supported.
- Reports what broke and stops. Say `fix all` or `fix 1, 3` to apply fixes, or add `+ fix` up front. The example shows the result after fixing.

### Check the result

- Flip the switch yourself: each reported break is visible with the value that caused it.
- The report also lists what held up and the choices that are yours, such as wrap or truncate.
- The switch never reaches production.

```before height=230
<style>
  .l{width:300px;box-sizing:border-box;border:1px solid #e7e5e4;border-radius:12px;padding:14px;font:14px/1.4 system-ui,sans-serif;color:#1c1917;overflow:hidden}
  .l h3{margin:0 0 10px;font-size:15px}
  .r{display:flex;align-items:center;gap:10px}
  .a{width:40px;height:40px;border-radius:50%;background:#ccfbf1;color:#115e59;display:grid;place-items:center;font-weight:600}
  .r small{display:block;font-size:13px;color:#57534e}
  .m{border:0;background:none;font-size:18px;width:40px;height:40px}
</style>
<div class="l"><h3>1 members</h3><div class="r"><div class="a">AW</div><div>Aleksandra Wi&#x15B;niewska-Kowalczyk<small>aleksandra.wisniewska@northwindholdings.example.com</small></div><button class="m" aria-label="Member actions">&#x22EF;</button></div></div>
```

```after height=230
<style>
  .l{width:300px;box-sizing:border-box;border:1px solid #e7e5e4;border-radius:12px;padding:14px;font:14px/1.4 system-ui,sans-serif;color:#1c1917}
  .l h3{margin:0 0 10px;font-size:15px}
  .r{display:flex;align-items:flex-start;gap:10px}
  .a{flex-shrink:0;width:40px;height:40px;border-radius:50%;background:#ccfbf1;color:#115e59;display:grid;place-items:center;font-weight:600}
  .t{flex:1;min-width:0;overflow-wrap:anywhere}
  .r small{display:block;font-size:13px;color:#57534e}
  .m{flex-shrink:0;border:0;border-radius:8px;background:none;font-size:18px;width:40px;height:40px;cursor:pointer}
  .m:hover{background:#f5f5f4}.m:focus-visible{outline:2px solid #0f766e}
</style>
<div class="l"><h3>1 member</h3><div class="r"><div class="a">AW</div><div class="t">Aleksandra Wi&#x15B;niewska-Kowalczyk<small>aleksandra.wisniewska@northwindholdings.example.com</small></div><button class="m" aria-label="Actions for Aleksandra">&#x22EF;</button></div></div>
```

## onboard

Design first-run flows and empty states that get people to their first useful result quickly.

```prompt
/ui:design onboard new users of the projects page
/ui:interface onboard the empty reports screen
```

Related: clarify, harden, distill

### How it works

- Starts from the moment that proves the product is worth using. Name it in your prompt if you know it.
- Cuts setup to the minimum, then guides people through one real task instead of a separate tutorial.
- Turns first-use empty screens into starting points: what will appear, why it helps, and a button to begin.
- Teaches other features where people meet them. Tours stay short and can be skipped, and dismissed tips stay dismissed.

### Check the result

- A new account reaches its first real result without reading instructions.
- Skip is easy to find, and returning users don't see onboarding again.
- Empty search results and cleared lists get their own lighter message.

```before height=280
<style>
  .o{width:300px;height:180px;box-sizing:border-box;border:1px solid #e7e5e4;border-radius:12px;display:grid;place-items:center;font:15px system-ui,sans-serif;color:#78716c}
</style>
<div class="o">No data</div>
```

```after height=280
<style>
  .o{width:330px;box-sizing:border-box;border:1px solid #e7e5e4;border-radius:12px;padding:24px;text-align:center;font:15px/1.5 system-ui,sans-serif;color:#1c1917}
  .o svg{color:#0f766e}
  .o h3{margin:8px 0 4px;font-size:17px}
  .o p{margin:0 0 18px;color:#57534e;font-size:14px;text-wrap:balance}
  .b{display:flex;gap:8px;justify-content:center}
  .b button{height:40px;padding:0 14px;border:0;border-radius:8px;font:500 14px system-ui,sans-serif;cursor:pointer}
  .b button:focus-visible{outline:2px solid #0f766e;outline-offset:2px}
  .m{background:#0f766e;color:#fff}.m:hover{background:#115e59}
  .s{background:#f5f5f4;color:#1c1917}.s:hover{background:#e7e5e4}
</style>
<div class="o"><svg aria-hidden="true" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2.5h8.5A1.5 1.5 0 0 1 21 9v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18z"/></svg>
  <h3>No projects yet</h3><p>Projects keep files, tasks and people for one piece of work together.</p>
  <div class="b"><button class="m">Create project</button><button class="s">Use a template</button></div></div>
```

## colorize

Add color where it carries meaning: the main action, status, selection and brand.

```prompt
/ui:design colorize the orders dashboard
/ui:interface colorize the landing page with our brand green
```

Related: quieter, typeset, design-system:document

### How it works

- Reads DESIGN.md, tokens and themes to learn which colors are settled. Give it your brand colors if they aren't in the project.
- Finds places where gray hides hierarchy or state, then gives each color one role: action, focus, status, surface or data.
- In apps and docs color stays rare so it keeps its force. Marketing pages can use larger areas.
- Checks contrast in light and dark themes, and pairs every color signal with text, an icon or a shape.

### Check the result

- Your eye goes to the main action or the item that needs attention.
- In grayscale, every status is still clear.
- It still looks like your product, only with color doing a job.

```before height=250
<style>
  .t{width:310px;font:15px system-ui,sans-serif;color:#444}
  .r{display:flex;justify-content:space-between;align-items:center;padding:11px 0;border-bottom:1px solid #e5e5e5}
  .g{font-size:13px;padding:3px 9px;border-radius:99px;background:#eee;color:#555}
  .t button{margin-top:16px;height:40px;padding:0 16px;border:0;border-radius:8px;background:#ddd;color:#444;font:500 15px system-ui,sans-serif;cursor:pointer}
</style>
<div class="t"><div class="r">Order 1042<span class="g">Paid</span></div><div class="r">Order 1043<span class="g">Payment failed</span></div><div class="r">Order 1044<span class="g">Pending</span></div><button>Create order</button></div>
```

```after height=250
<style>
  .t{width:310px;font:15px system-ui,sans-serif;color:#1c1917}
  .r{display:flex;justify-content:space-between;align-items:center;padding:11px 0;border-bottom:1px solid #e7e5e4}
  .g{display:inline-flex;align-items:center;gap:6px;font-size:13px;padding:3px 9px;border-radius:99px;background:#f5f5f4;color:#57534e}
  .g svg{width:10px;height:10px;fill:none;stroke:currentColor;stroke-width:2}
  .ok{background:#e3f4e8;color:#166534}.no{background:#fde8e8;color:#b91c1c}
  .t button{margin-top:16px;height:40px;padding:0 16px;border:0;border-radius:8px;background:#0f766e;color:#fff;font:500 15px system-ui,sans-serif;cursor:pointer}
  .t button:hover{background:#115e59}.t button:focus-visible{outline:2px solid #0f766e;outline-offset:2px}
</style>
<div class="t"><div class="r">Order 1042<span class="g ok"><svg aria-hidden="true" viewBox="0 0 10 10"><path d="M1 5.5l2.5 2.5L9 2"/></svg>Paid</span></div><div class="r">Order 1043<span class="g no"><svg aria-hidden="true" viewBox="0 0 10 10"><path d="M2 2l6 6M8 2L2 8"/></svg>Payment failed</span></div><div class="r">Order 1044<span class="g"><svg aria-hidden="true" viewBox="0 0 10 10"><circle cx="5" cy="5" r="3.5"/></svg>Pending</span></div><button>Create order</button></div>
```

## typeset

Improve typography: clear hierarchy, comfortable reading, consistent sizes and clean line breaks.

```prompt
/ui:design typeset the blog post template
/ui:interface typeset the invoice detail page
```

Related: layout, bolder, colorize

### How it works

- Reviews the fonts, sizes and weights in use, then runs a mechanical type scan.
- Defines the fewest roles that make the hierarchy clear (heading, body, label, metadata) and applies them everywhere.
- Tunes line length to 45 to 75 characters, along with line height and spacing, balances headings, and lines up figures.
- Keeps your fonts. Replacing them counts as a new identity, so it happens only when you ask.

### Check the result

- You can tell heading, body and metadata apart without reading the words.
- Text holds up on a phone, at 200% zoom and with longer translations.
- Loading the page doesn't make text jump or disappear.

```before height=310
<style>
  .a{width:350px;font:14px/1.2 system-ui,sans-serif;color:#1c1917}
  .a h3{margin:0 0 4px;font-size:17px;line-height:1.1;font-weight:500}
  .a p{margin:0 0 4px}
</style>
<div class="a"><h3>What changed in the spring release of Ledger</h3><p>April 14, 6 min read</p><p>Closing the books used to mean exporting three reports and matching them by hand. Ledger now matches them for you as transactions arrive.</p><p>Anything it can't match waits in one list, with the likely reason beside it.</p></div>
```

```after height=310
<style>
  .a{width:350px;font:16px/1.55 system-ui,sans-serif;color:#1c1917}
  .a h3{margin:0 0 6px;font-size:24px;line-height:1.2;font-weight:650;letter-spacing:-.015em;text-wrap:balance}
  .a p{margin:0 0 12px;text-wrap:pretty}
  .a p:last-child{margin:0}
  .a .d{margin-bottom:16px;font-size:13px;color:#57534e}
</style>
<div class="a"><h3>What changed in the spring release of Ledger</h3><p class="d">April 14, 6 min read</p><p>Closing the books used to mean exporting three reports and matching them by hand. Ledger now matches them for you as transactions arrive.</p><p>Anything it can't match waits in one list, with the likely reason beside it.</p></div>
```

## layout

Fix spacing, grouping, rhythm and reading order without changing the look.

```prompt
/ui:design layout the billing settings page
/ui:interface layout src/components/ProjectSidebar.tsx
```

Related: typeset, distill, polish

### How it works

- Assesses the rendered layout first: what reads first, what belongs together, how dense it is, and what happens at narrow, wide and zoomed sizes. Then it runs the design detector's layout scan.
- Names the main reading path, which element leads and the intended density before it edits.
- Groups by proximity before adding boxes, contrasts tight and generous gaps, and takes spacing from one scale instead of one-off values.
- Changes structure inside the existing visual style. A new look is a redesign, not a layout pass.

### Check the result

- Blur your eyes at the page: the main element, the second one and the groups still stand out in that order.
- Long text, empty states and 200% zoom do not break the structure.
- Tab order matches the visual order.

```before height=320
<style>
  .f{width:300px;font:14px/1.4 system-ui,sans-serif;color:#1c1917}
  .f>*{display:block;box-sizing:border-box;width:100%;margin:0 0 11px}
  h3{font-size:14px;font-weight:600}
  p{color:#57534e}
  input{font:inherit;padding:6px 10px;border:1px solid #a8a29e;border-radius:6px;color:inherit}
  button{font:inherit;padding:6px 12px;border:1px solid #a8a29e;border-radius:6px;background:#fff;color:inherit}
</style>
<form class="f">
  <h3>Billing contact</h3>
  <p>Invoices go to this person.</p>
  <label for="n">Name</label>
  <input id="n" value="Dana Whitfield">
  <label for="e">Email</label>
  <input id="e" value="dana@northpier.co">
  <button type="button">Cancel</button>
  <button type="button">Save contact</button>
</form>
```

```after height=320
<style>
  .f{width:300px;font:14px/1.4 system-ui,sans-serif;color:#1c1917}
  h3{font-size:17px;font-weight:600;margin:0 0 2px}
  p{color:#57534e;margin:0 0 22px}
  .field{display:grid;gap:4px;margin-bottom:14px}
  label{font-weight:500}
  input{font:inherit;padding:7px 10px;border:1px solid #a8a29e;border-radius:6px;color:inherit}
  .actions{display:flex;justify-content:flex-end;gap:8px;margin-top:24px}
  button{font:inherit;padding:7px 14px;border:1px solid #a8a29e;border-radius:6px;background:#fff;color:inherit}
  .main{background:#1c1917;border-color:#1c1917;color:#fff}
  :focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
</style>
<form class="f">
  <h3>Billing contact</h3>
  <p>Invoices go to this person.</p>
  <div class="field"><label for="n">Name</label><input id="n" value="Dana Whitfield"></div>
  <div class="field"><label for="e">Email</label><input id="e" value="dana@northpier.co"></div>
  <div class="actions"><button type="button">Cancel</button><button type="button" class="main">Save contact</button></div>
</form>
```

## layout-shift

Find content that jumps when the user did not move it, fix the cause, and prove each fix on video.

```prompt
/ui:design layout-shift the projects page
/ui:interface layout-shift audit only
```

Related: optimize, break, motion:performance

### How it works

- Loads each route on a slow connection with the cache off, at phone and desktop widths, and records video plus every shift the browser reports. With no target it covers the whole app.
- Runs the main flows too, to catch shifts after load: error text pushing a button down, a label resizing its button, a late banner.
- Traces each shift to its cause and fixes it at the source, by making the final size known before the content arrives.
- Never hides, fades or delays content to mask a jump, and leaves movement the user asked for alone.
- `audit only` stops at the report. `fix all` or `fix 1, 3` applies fixes from the last one. If a page needs a login, you sign in yourself in a browser it opens.

### Check the result

- Open the side-by-side videos in `out/layout-shift/compare/`: the red outlines that mark a shift are gone on the right.
- The report gives the layout shift score (CLS) for each page before and after, and a file and line for every fix.
- Causes outside your code, such as an ad slot or embed, are listed separately with what would reduce them.

```before height=260
<style>
  .p{width:300px;height:206px;font:14px/1.4 system-ui,sans-serif}
  .slot{height:0;overflow:hidden;animation:push 1ms 1.4s forwards}
  .b{box-sizing:border-box;height:56px;padding:8px 12px;background:#fef3c7;color:#78350f;border-radius:8px}
  h3{margin:0 0 4px;font-size:16px} p{margin:0 0 14px;color:#57534e}
  button{font:inherit;height:38px;padding:0 14px;border:0;border-radius:8px;background:#1c1917;color:#fff}
  .row{display:flex;align-items:center;gap:14px}
  .row span{padding:2px 8px;outline:2px solid #dc2626;border-radius:4px;color:#b91c1c;font-size:12px;opacity:0;animation:show 1ms 1.4s forwards}
  @keyframes push{to{height:56px;margin-bottom:16px}}
  @keyframes show{to{opacity:1}}
</style>
<div class="p">
  <div class="slot"><div class="b">You have used 9 of 10 projects.<br>Upgrade to add more.</div></div>
  <h3>Projects</h3><p>Nine active, two archived.</p>
  <div class="row"><button type="button">New project</button><span>Jumped down 72px</span></div>
</div>
```

```after height=260
<style>
  .p{width:300px;height:206px;font:14px/1.4 system-ui,sans-serif}
  .slot{height:56px;margin-bottom:16px;border-radius:8px;background:#f5f5f4}
  .b{box-sizing:border-box;height:56px;padding:8px 12px;background:#fef3c7;color:#78350f;border-radius:8px;opacity:0;animation:show 1ms 1.4s forwards}
  h3{margin:0 0 4px;font-size:16px} p{margin:0 0 14px;color:#57534e}
  button{font:inherit;height:38px;padding:0 14px;border:0;border-radius:8px;background:#1c1917;color:#fff}
  button:focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
  @keyframes show{to{opacity:1}}
</style>
<div class="p">
  <div class="slot"><div class="b">You have used 9 of 10 projects.<br>Upgrade to add more.</div></div>
  <h3>Projects</h3><p>Nine active, two archived.</p>
  <button type="button">New project</button>
</div>
```

## delight

Add personality at the moments that earn it, such as first use, completion or recovery.

```prompt
/ui:design delight the month-end close confirmation
/ui:interface delight the empty state in src/pages/Library.tsx
```

Related: onboard, bolder, motion:animate

### How it works

- Reads DESIGN.md, the product's voice and how often the moment repeats, then looks for effort worth acknowledging, a wait that could inform, or an error that needs empathy.
- States in one sentence what the user should feel and why it belongs to this product, then picks the smallest treatment that delivers it.
- Scales the response to the moment: a milestone can expand, a routine save should just feel certain.
- Never delays the task, fakes progress, plays sound without consent, or jokes about lost data, money or privacy.

### Check the result

- The moment is specific: another product could not use it unchanged.
- The screen is still fast and clear if you take the flourish away.
- It still feels fine after many repeats, and works muted and by keyboard.

```before height=270
<style>
  .c{width:290px;padding:20px;border:1px solid #e7e5e4;border-radius:12px;font:14px/1.45 system-ui,sans-serif;text-align:center}
  h3{margin:0 0 4px;font-size:17px} p{margin:0 0 14px;color:#57534e}
  dl{display:grid;grid-template-columns:1fr auto;gap:4px;margin:0 0 16px;text-align:left} dd{margin:0}
  button{font:inherit;padding:8px 14px;border:0;border-radius:8px;background:#14532d;color:#fff}
</style>
<div class="c">
  <h3>Success!</h3>
  <p>March was closed successfully.</p>
  <dl><dt>Debits</dt><dd>$48,210.00</dd><dt>Credits</dt><dd>$48,210.00</dd></dl>
  <button type="button">Start April</button>
</div>
```

```after height=270
<style>
  .c{width:290px;padding:20px;border:1px solid #e7e5e4;border-radius:12px;font:14px/1.45 system-ui,sans-serif}
  h3{margin:0 0 14px;font-size:21px;line-height:1.2}
  dl{display:grid;grid-template-columns:1fr 1fr;gap:0 20px;margin:0 0 20px} dl div{display:grid;gap:2px}
  dt{color:#57534e} dd{margin:0;padding-bottom:7px;font-size:19px;font-weight:600;font-variant-numeric:tabular-nums;position:relative}
  dd::after{content:"";position:absolute;inset:auto 0 0;height:2px;border:solid #14532d;border-width:1.5px 0;transform-origin:left;animation:rule 500ms 400ms cubic-bezier(0.23,1,0.32,1) backwards}
  button{font:inherit;padding:8px 14px;border:0;border-radius:8px;background:#14532d;color:#fff}
  button:focus-visible{outline:2px solid #14532d;outline-offset:2px}
  @keyframes rule{from{transform:scaleX(0)}}
  @media (prefers-reduced-motion:reduce){dd::after{animation:none}}
</style>
<div class="c">
  <h3>March is closed, and it balances.</h3>
  <dl><div><dt>Debits</dt><dd>$48,210.00</dd></div><div><dt>Credits</dt><dd>$48,210.00</dd></div></dl>
  <button type="button">Start April</button>
</div>
```

## overdrive

Push one part of an interface past what people expect from a web page, from a morphing dialog to a table that handles huge data.

```prompt
/ui:design overdrive the landing page hero
/ui:interface overdrive the invite dialog in src/components/InviteDialog.tsx
```

Related: bolder, delight, motion:choreograph

### How it works

- Proposes two or three directions first, each with its browser support, performance cost and complexity, and builds only the one you pick.
- Fits the ambition to the surface: a scroll-driven reveal or shader on a marketing page, but speed and fluid state changes on a table, form or dialog.
- Builds a fallback for every technique, so the page still works well without the effect.
- Checks timing and smoothness in the browser, refines over several rounds, and simplifies if frames drop.
- Improves how existing features feel. It does not add new product capabilities.

### Check the result

- Take the effect away: the screen should feel worse, not the same.
- It stays smooth on a mid-range phone, not only on your development machine.
- In a browser without the newer API, the feature still works and looks finished.

```before height=260
<style>
  button{font:500 14px system-ui,sans-serif;height:40px;border:0;border-radius:10px;background:#134e4a;color:#fff;cursor:pointer}
  .open{width:140px}
  .hint{position:fixed;bottom:18px;font:12px system-ui,sans-serif;color:#57534e}
  #d{box-sizing:border-box;width:300px;height:190px;margin:auto;padding:20px;border:1px solid #d6d3d1;border-radius:16px;background:#fff;color:#1c1917;font:14px/1.45 system-ui,sans-serif}
  #d::backdrop{background:rgb(28 25 23 / .3)}
  h3{margin:0 0 4px;font-size:17px} p{margin:0 0 16px;color:#57534e}
  input{box-sizing:border-box;width:100%;font:inherit;padding:8px 10px;border:1px solid #a8a29e;border-radius:8px;margin-bottom:12px}
  #d button{padding:0 16px}
</style>
<button type="button" class="open" popovertarget="d">Invite people</button>
<span class="hint">Press the button to open the dialog</span>
<div id="d" popover role="dialog" aria-labelledby="t">
  <h3 id="t">Invite people</h3><p>They can view and comment.</p>
  <input type="email" aria-label="Email address" value="sam@northpier.co">
  <button type="button" popovertarget="d" popovertargetaction="hide">Send invite</button>
</div>
```

```after height=260
<style>
  button{font:500 14px system-ui,sans-serif;height:40px;border:0;border-radius:10px;background:#134e4a;color:#fff;cursor:pointer}
  .open{width:140px}
  .hint{position:fixed;bottom:18px;font:12px system-ui,sans-serif;color:#57534e}
  :focus-visible{outline:2px solid #0f766e;outline-offset:2px}
  #d{--e:cubic-bezier(0.23,1,0.32,1);box-sizing:border-box;width:300px;height:190px;margin:auto;padding:20px;border:1px solid #d6d3d1;border-radius:16px;background:#fff;color:#1c1917;font:14px/1.45 system-ui,sans-serif;
    clip-path:inset(75px 80px round 10px);transition:clip-path 380ms var(--e),overlay 380ms allow-discrete,display 380ms allow-discrete}
  #d::after{content:"";position:absolute;inset:0;background:#134e4a;pointer-events:none;transition:opacity 200ms 60ms ease-out}
  #d::backdrop{background:rgb(28 25 23 / .3);opacity:0;transition:opacity 300ms ease-out,overlay 380ms allow-discrete,display 380ms allow-discrete}
  #d:popover-open{clip-path:inset(0 round 16px)}
  #d:popover-open::after{opacity:0} #d:popover-open::backdrop{opacity:1}
  @starting-style{#d:popover-open{clip-path:inset(75px 80px round 10px)} #d:popover-open::after{opacity:1} #d:popover-open::backdrop{opacity:0}}
  @media (prefers-reduced-motion:reduce){#d{clip-path:none;transition:none}#d::after{display:none}}
  h3{margin:0 0 4px;font-size:17px} p{margin:0 0 16px;color:#57534e}
  input{box-sizing:border-box;width:100%;font:inherit;padding:8px 10px;border:1px solid #a8a29e;border-radius:8px;margin-bottom:12px}
  #d button{padding:0 16px}
</style>
<button type="button" class="open" popovertarget="d">Invite people</button>
<span class="hint">Press the button to open the dialog</span>
<div id="d" popover role="dialog" aria-labelledby="t">
  <h3 id="t">Invite people</h3><p>They can view and comment.</p>
  <input type="email" aria-label="Email address" value="sam@northpier.co">
  <button type="button" popovertarget="d" popovertargetaction="hide">Send invite</button>
</div>
```

## clarify

Rewrite labels, messages and errors so people know what happened and what to do next.

```prompt
/ui:design clarify the error messages in checkout
/ui:interface clarify src/components/DeleteProjectDialog.tsx
```

Related: harden, onboard, distill

### How it works

- Reads the whole flow, not single strings, looking for vague actions, jargon, missing consequences, inconsistent terms and repeated text.
- For each state, decides the one fact the user needs now and the action to offer next.
- Buttons get a specific verb and object. Errors say what failed, why if known, and how to recover. Empty states say why they are empty.
- Keeps meaning, product terms and brand voice. It asks before changing a factual claim, legal wording or a term that may be specific to your field.

### Check the result

- Someone new to the product can say what each button will do before pressing it.
- The same thing has the same name on every screen.
- The new text still fits at narrow widths, at 200% zoom and with long names.

```before height=230
<style>
  .d{box-sizing:border-box;width:320px;padding:20px;border:1px solid #d6d3d1;border-radius:12px;font:14px/1.45 system-ui,sans-serif;color:#1c1917}
  h3{margin:0 0 6px;font-size:16px} p{margin:0 0 18px;color:#57534e}
  .a{display:flex;justify-content:flex-end;gap:8px}
  button{font:inherit;padding:8px 14px;border:1px solid #a8a29e;border-radius:8px;background:#fff;color:inherit}
  .x{background:#b91c1c;border-color:#b91c1c;color:#fff}
</style>
<div class="d" role="group" aria-labelledby="t">
  <h3 id="t">Are you sure?</h3>
  <p>This operation will remove the entity and all associated records. Proceed?</p>
  <div class="a"><button type="button">Cancel</button><button type="button" class="x">OK</button></div>
</div>
```

```after height=230
<style>
  .d{box-sizing:border-box;width:320px;padding:20px;border:1px solid #d6d3d1;border-radius:12px;font:14px/1.45 system-ui,sans-serif;color:#1c1917}
  h3{margin:0 0 6px;font-size:16px} p{margin:0 0 18px;color:#57534e}
  .a{display:flex;justify-content:flex-end;gap:8px}
  button{font:inherit;padding:8px 14px;border:1px solid #a8a29e;border-radius:8px;background:#fff;color:inherit}
  .x{background:#b91c1c;border-color:#b91c1c;color:#fff}
  button:focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
</style>
<div class="d" role="group" aria-labelledby="t">
  <h3 id="t">Delete the Harbor project?</h3>
  <p>Its 12 files and all comments are deleted too. You can't undo this.</p>
  <div class="a"><button type="button">Keep project</button><button type="button" class="x">Delete project</button></div>
</div>
```

## adapt

Rework a web design for another screen size, input or medium: phone, tablet, desktop, print or email.

```prompt
/ui:design adapt the orders table for phones
/ui:interface adapt src/pages/Invoice.tsx for print
```

Related: mobile, layout, native:adapt

### How it works

- Works out what the original assumed (a wide screen, a mouse, a fast connection) and what will not fit or work in the new context.
- Restructures instead of scaling: tables become cards on a phone, tablets get list and detail, print drops navigation and shows full URLs.
- Sets breakpoints where the design breaks, not at device sizes, and detects touch and hover by capability instead of screen width.
- Gives touch targets at least 44 by 44 pixels, removes anything that depends on hover, and keeps core features on small screens.
- Covers the web only, including mobile web. Native app code goes to the native skill's `adapt`.

### Check the result

- At 320px wide nothing scrolls sideways or gets cut off, and every feature is still reachable.
- Sliders and drag areas work with a finger, and a swipe across them still scrolls the page.
- The report says what was tested by emulation and what still needs a real device.

```before height=300
<style>
  .s{box-sizing:border-box;width:250px;height:264px;padding:12px 0 0 12px;border:1px solid #a8a29e;border-radius:18px;overflow:hidden;font:14px/1.4 system-ui,sans-serif}
  h3{margin:0 0 8px;font-size:16px}
  table{width:430px;border-collapse:collapse;font-size:12px}
  th,td{padding:7px 8px 7px 0;text-align:left;border-bottom:1px solid #e7e5e4} th{color:#57534e;font-weight:500}
  button{font:11px system-ui,sans-serif;padding:1px 6px}
</style>
<div class="s">
  <h3>Orders</h3>
  <table>
    <tr><th>Order</th><th>Customer</th><th>Placed</th><th>Status</th><th>Total</th><th></th></tr>
    <tr><td>#1042</td><td>Priya Raman</td><td>12 Mar 2026</td><td>Packed</td><td>$86.00</td><td><button type="button">Ship</button></td></tr>
    <tr><td>#1041</td><td>Tom Okafor</td><td>11 Mar 2026</td><td>Packed</td><td>$142.50</td><td><button type="button">Ship</button></td></tr>
  </table>
</div>
```

```after height=300
<style>
  .s{box-sizing:border-box;width:250px;height:264px;padding:12px 12px 0;border:1px solid #a8a29e;border-radius:18px;overflow:hidden;font:14px/1.4 system-ui,sans-serif}
  h3{margin:0 0 2px;font-size:16px}
  ul{list-style:none;margin:0;padding:0}
  li{display:grid;grid-template-columns:1fr auto;gap:0 8px;padding:10px 0;border-bottom:1px solid #e7e5e4} li:last-child{border:0}
  b{font-size:16px;font-weight:600} .t{font-variant-numeric:tabular-nums;text-align:right;font-size:16px}
  small{font-size:13px;color:#57534e;align-self:center}
  button{font:500 15px system-ui,sans-serif;min-width:64px;height:44px;margin-top:4px;border:1px solid #a8a29e;border-radius:10px;background:#fff;color:#1c1917}
  button:active{background:#f5f5f4} button:focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
</style>
<div class="s">
  <h3>Orders</h3>
  <ul>
    <li><b>Priya Raman</b><span class="t">$86.00</span><small>#1042, 12 Mar 2026<br>Packed</small><button type="button" aria-label="Ship order 1042">Ship</button></li>
    <li><b>Tom Okafor</b><span class="t">$142.50</span><small>#1041, 11 Mar 2026<br>Packed</small><button type="button" aria-label="Ship order 1041">Ship</button></li>
  </ul>
</div>
```

## mobile

Remove the tells that make a web app feel like a website on a phone.

```prompt
/ui:design mobile the checkout, the page zooms when I tap an input
/ui:interface mobile src/app/layout.tsx
```

Related: adapt, motion:gestures, layout-shift

### How it works

- Matches what you see to a known cause: hover stuck after a tap, a gray flash, zoom on input focus, a button hidden behind browser bars, pull-to-refresh taking over scroll, content stopping at the notch.
- Fixes it at the platform layer, usually with one CSS declaration or meta tag instead of JavaScript.
- Applies each fix only where its reason holds. Buttons stop selecting their text on long press, but body text stays selectable.
- Never disables zoom, detects phones by user agent, or adds animation beyond press feedback.

### Check the result

- Try it on a real phone. Device emulation does not reproduce most of these problems, so the summary lists which fixes you need to confirm on hardware.
- Tap an input: the page does not zoom. Tap a button: it responds on press and does not stay highlighted.
- Open the keyboard and rotate once: bars and buttons stay visible.

```before height=290
<style>
  .p{box-sizing:border-box;position:relative;width:260px;height:254px;padding:14px 14px 0;border:2px solid #44403c;border-top:0;border-radius:0 0 34px 34px;overflow:hidden;font:14px/1.4 system-ui,sans-serif}
  h3{margin:0 0 12px;font-size:17px} label{display:block;margin-bottom:4px}
  input{box-sizing:border-box;width:100%;font:12px system-ui,sans-serif;padding:6px 8px;border:1px solid #a8a29e;border-radius:6px}
  .bar{position:absolute;inset:auto 0 0;padding:8px 14px 0;border-top:1px solid #e7e5e4;background:#fff}
  .bar button{width:100%;height:36px;border:0;border-radius:8px 8px 0 0;background:#1e3a8a;color:#fff;font:500 14px system-ui,sans-serif}
  .home{position:absolute;left:80px;bottom:7px;width:96px;height:4px;border-radius:2px;background:#a8a29e}
</style>
<div class="p">
  <h3>Delivery</h3>
  <label for="z">Postcode</label><input id="z" value="94110">
  <div class="bar"><button type="button">Pay $86.00</button></div>
  <div class="home" aria-hidden="true"></div>
</div>
```

```after height=290
<style>
  .p{box-sizing:border-box;position:relative;width:260px;height:254px;padding:14px 14px 0;border:2px solid #44403c;border-top:0;border-radius:0 0 34px 34px;overflow:hidden;font:14px/1.4 system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
  h3{margin:0 0 12px;font-size:17px} label{display:block;margin-bottom:4px}
  input{box-sizing:border-box;width:100%;font:16px system-ui,sans-serif;padding:10px;border:1px solid #a8a29e;border-radius:8px}
  .bar{--safe:24px;position:absolute;inset:auto 0 0;padding:10px 14px calc(6px + var(--safe));border-top:1px solid #e7e5e4;background:#fff}
  .bar button{width:100%;height:46px;border:0;border-radius:12px;background:#1e3a8a;color:#fff;font:500 16px system-ui,sans-serif;touch-action:manipulation;user-select:none;-webkit-user-select:none;transition:transform 120ms cubic-bezier(0.23,1,0.32,1)}
  .bar button:active{transform:scale(.97);background:#172554}
  :focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
  @media (prefers-reduced-motion:reduce){.bar button{transition:none}.bar button:active{transform:none}}
  .home{position:absolute;left:80px;bottom:7px;width:96px;height:4px;border-radius:2px;background:#44403c}
</style>
<div class="p">
  <h3>Delivery</h3>
  <label for="z">Postcode</label><input id="z" inputmode="numeric" value="94110">
  <div class="bar"><button type="button">Pay $86.00</button></div>
  <div class="home" aria-hidden="true"></div>
</div>
```

## apple

Build or review web UI with Apple's fluid interface principles: instant response, springs you can interrupt, and materials that show depth.

```prompt
/ui:design apple the bottom sheet on the map page
/ui:interface apple review src/components/Drawer.tsx
```

Related: motion:gestures, motion:interrupt, mobile

### How it works

- Responds the moment a finger lands and tracks drags one to one from the point that was grabbed.
- Uses springs for anything a user can touch, so motion can be grabbed and reversed midway and carries on at the finger's speed. Bounce appears only after a flick or throw.
- Projects where a flick is heading to choose the landing point, and resists softly at the edges.
- Uses translucent layers for floating toolbars and sheets, dims behind modal tasks, and tightens spacing on large type.
- Handles reduced motion, reduced transparency and higher contrast. Timing values defer to the motion skill's.

### Check the result

- Grab a sheet while it is closing: it follows your finger with no jump.
- Panels leave the way they came in, and menus open from the control that triggered them.
- With reduced motion or reduced transparency on, slides become short fades and glass becomes solid.

```before height=300
<style>
  .p{width:270px;height:264px;display:flex;flex-direction:column;border:1px solid #a8a29e;border-radius:20px;overflow:hidden;font:15px/1.4 system-ui,sans-serif}
  .l{flex:1;overflow:auto;padding:14px}
  h3{margin:0 0 12px;font-size:28px;line-height:1.5;letter-spacing:.02em}
  .g{display:grid;grid-template-columns:1fr 1fr;gap:8px} .g i{height:84px;border-radius:10px}
  .t{display:flex;justify-content:space-around;padding:8px;border-top:1px solid #a8a29e;background:#e7e5e4}
  .t button{font:inherit;padding:8px 14px;border:0;background:none;color:#1c1917}
</style>
<div class="p">
  <div class="l" tabindex="0" role="region" aria-label="Photos"><h3>Coast trip</h3>
    <div class="g"><i style="background:#7dd3fc"></i><i style="background:#fdba74"></i><i style="background:#86efac"></i><i style="background:#fda4af"></i><i style="background:#fde047"></i><i style="background:#5eead4"></i></div></div>
  <div class="t"><button type="button">Share</button><button type="button">Edit</button><button type="button">Delete</button></div>
</div>
```

```after height=300
<style>
  .p{position:relative;width:270px;height:264px;border:1px solid #a8a29e;border-radius:20px;overflow:hidden;font:15px/1.4 system-ui,sans-serif}
  .l{box-sizing:border-box;height:100%;overflow:auto;padding:14px 14px 72px}
  h3{margin:2px 0 12px;font-size:28px;line-height:1.1;letter-spacing:-.02em}
  .g{display:grid;grid-template-columns:1fr 1fr;gap:8px} .g i{height:84px;border-radius:10px}
  .t{position:absolute;inset:auto 12px 12px;display:flex;justify-content:space-around;padding:4px;border-radius:16px;background:rgb(255 255 255 / .62);backdrop-filter:blur(18px) saturate(180%);box-shadow:0 6px 20px rgb(28 25 23 / .18),inset 0 1px rgb(255 255 255 / .7)}
  .t button{font:inherit;font-weight:600;padding:10px 14px;border:0;border-radius:12px;background:none;color:#1c1917;transition:transform 100ms ease-out}
  .t button:active{transform:scale(.97);background:rgb(28 25 23 / .1)}
  :focus-visible{outline:2px solid #1d4ed8;outline-offset:-2px}
  @media (prefers-reduced-transparency:reduce){.t{background:#fff;backdrop-filter:none}}
  @media (prefers-contrast:more){.t{background:#fff;outline:1px solid #1c1917}}
  @media (prefers-reduced-motion:reduce){.t button{transition:none}.t button:active{transform:none}}
</style>
<div class="p">
  <div class="l" tabindex="0" role="region" aria-label="Photos"><h3>Coast trip</h3>
    <div class="g"><i style="background:#7dd3fc"></i><i style="background:#fdba74"></i><i style="background:#86efac"></i><i style="background:#fda4af"></i><i style="background:#fde047"></i><i style="background:#5eead4"></i></div></div>
  <div class="t"><button type="button">Share</button><button type="button">Edit</button><button type="button">Delete</button></div>
</div>
```

## optimize

Find what makes an interface slow, fix the biggest bottleneck first, and measure the difference.

```prompt
/ui:design optimize the dashboard, first load takes four seconds
/ui:interface optimize src/components/ActivityList.tsx
```

Related: layout-shift, motion:performance, audit

### How it works

- Measures first: load speed, response to input, layout shift, bundle size and frame rate. It does not optimize what is not slow.
- Speeds up loading with right-sized images, split code, preloaded fonts and critical content first.
- Speeds up interaction by breaking up long tasks, rendering only the visible rows of long lists, avoiding repeat renders and showing results before the server replies.
- Reserves space for late content so the page holds still while it loads.
- Does not trade away accessibility or working features for speed.

### Check the result

- Compare the numbers from before and after. Targets are main content within 2.5 seconds (LCP), input response under 200ms (INP) and layout shift under 0.1 (CLS).
- Try it on a slow connection and a low-end phone, not only a fast laptop.
- Everything that worked before still works.

```before height=290
<style>
  .c{box-sizing:border-box;width:320px;height:226px;border:1px solid #d6d3d1;border-radius:12px;display:grid;place-items:center}
  .s{width:28px;height:28px;border:3px solid #d6d3d1;border-top-color:#1c1917;border-radius:50%;animation:r 900ms linear infinite}
  .n{margin:8px 0 0;font:12px system-ui,sans-serif;color:#57534e;text-align:center}
  @keyframes r{to{transform:rotate(1turn)}}
</style>
<div>
  <div class="c"><div class="s" role="status" aria-label="Loading"></div></div>
  <p class="n">One second into loading</p>
</div>
```

```after height=290
<style>
  .c{box-sizing:border-box;width:320px;height:226px;padding:16px;border:1px solid #d6d3d1;border-radius:12px;font:14px/1.4 system-ui,sans-serif;color:#1c1917}
  h3{margin:0 0 10px;font-size:16px}
  .k{display:flex;gap:28px;margin-bottom:16px;color:#57534e} .k b{display:block;font-size:20px;color:#1c1917;font-variant-numeric:tabular-nums}
  .g{height:96px;display:flex;align-items:flex-end;gap:8px} .g i{flex:1;background:#e7e5e4;border-radius:4px 4px 0 0}
  .n{margin:8px 0 0;font:12px system-ui,sans-serif;color:#57534e;text-align:center}
</style>
<div>
  <div class="c">
    <h3>This week</h3>
    <div class="k"><span><b>1,284</b>Orders</span><span><b>$39,410</b>Revenue</span></div>
    <div class="g" role="status" aria-label="Loading chart"><i style="height:45%"></i><i style="height:62%"></i><i style="height:52%"></i><i style="height:78%"></i><i style="height:66%"></i><i style="height:92%"></i><i style="height:58%"></i></div>
  </div>
  <p class="n">One second into loading</p>
</div>
```

## metadata

Audit and fix page titles, descriptions, canonical URLs, social cards, icons and structured data.

```prompt
/ui:design metadata the marketing pages
/ui:interface metadata src/app/blog/[slug]/page.tsx
```

Related: audit, optimize

### How it works

- Finds pages with missing, duplicate or conflicting metadata and fixes duplicates and indexing problems first.
- Makes the title, description, canonical URL and social URL agree with each other.
- Checks social cards, favicons, theme color, structured data (JSON-LD), language and alternate pages.
- Follows the metadata pattern the project already uses and changes nothing else. It does not invent ratings, reviews, prices or company details.

### Check the result

- Each page has one title, one description and one canonical tag in its rendered HTML.
- Share a deployed URL, not localhost: the card shows the right title, text and image.
- Private, duplicate and staging pages are the only ones marked `noindex`.

## sonner

Set up, style or fix toasts made with the Sonner library. Runs only when you ask for it.

```prompt
/ui:design sonner show upload progress in one toast
/ui:interface sonner toasts appear behind the modal in src/app/layout.tsx
```

Related: pick-ui-library, clarify, motion:animate

### How it works

- Answers from a built-in Sonner guide and changes only toast code.
- Mounts one `<Toaster />` near the root and calls `toast()` from client code. A second one without its own id duplicates every toast.
- Picks the right call, such as `toast.promise` for a toast that goes from loading to success or error, or the same `id` to update a toast in place.
- Styles with the lightest option that works: defaults, inline styles, classes, then your own markup through `toast.custom()`.
- Fixes known problems: toasts that never appear, show twice, sit behind a modal, ignore dark mode or never close.

### Check the result

- One action shows one toast, and a loading toast turns into its result.
- Toasts appear above open dialogs.
- They match the current theme and clear the screen edge on a phone.

```before height=230
<style>
  .s{position:relative;width:320px;height:180px;font:14px/1.4 system-ui,sans-serif}
  .t{position:absolute;inset:auto 0 0;box-sizing:border-box;height:52px;padding:0 16px;display:flex;align-items:center;gap:10px;border:1px solid #d6d3d1;border-radius:10px;background:#fff;box-shadow:0 4px 12px rgb(28 25 23 / .1)}
  .o{animation:up 1ms 1.6s forwards} .n{opacity:0;animation:in 1ms 1.6s forwards}
  .r{width:14px;height:14px;border:2px solid #d6d3d1;border-top-color:#1c1917;border-radius:50%;animation:r 900ms linear infinite}
  @keyframes up{to{transform:translateY(-62px)}} @keyframes in{to{opacity:1}} @keyframes r{to{transform:rotate(1turn)}}
</style>
<div class="s">
  <div class="t o"><span class="r"></span>Uploading brochure.pdf</div>
  <div class="t n">Uploaded brochure.pdf</div>
</div>
```

```after height=230
<style>
  .s{position:relative;width:320px;height:180px;font:14px/1.4 system-ui,sans-serif}
  .t{position:absolute;inset:auto 0 0;box-sizing:border-box;height:52px;border:1px solid #d6d3d1;border-radius:10px;background:#fff;box-shadow:0 4px 12px rgb(28 25 23 / .1);animation:enter 300ms cubic-bezier(0.23,1,0.32,1)}
  .t div{position:absolute;inset:0;padding:0 16px;display:flex;align-items:center;gap:10px}
  .a{animation:out 150ms 1.6s ease-out forwards}
  .b{opacity:0;color:#166534;background:#f0fdf4;border-radius:9px;animation:in 200ms 1.6s ease-out forwards}
  .r{width:14px;height:14px;border:2px solid #d6d3d1;border-top-color:#1c1917;border-radius:50%;animation:r 900ms linear infinite}
  @keyframes enter{from{opacity:0;transform:translateY(100%)}} @keyframes out{to{opacity:0}} @keyframes in{to{opacity:1}} @keyframes r{to{transform:rotate(1turn)}}
  @media (prefers-reduced-motion:reduce){.t,.r{animation:none}}
</style>
<div class="s">
  <div class="t" role="status">
    <div class="a"><span class="r"></span>Uploading brochure.pdf</div>
    <div class="b"><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8.5l3.2 3L13 4.5"/></svg>Uploaded brochure.pdf</div>
  </div>
</div>
```

## pick-ui-library

Recommend one library for a UI task from a short curated list. Runs only when you ask for it.

```prompt
/ui:design pick-ui-library for drag and drop on the kanban board
/ui:interface pick-ui-library a command menu
```

Related: sonner, motion:animate, optimize

### How it works

- Starts from the task you describe, not a library name, and matches it to the list: components, toasts, drawers, animation, charts, drag and drop, long lists, state and styling.
- Checks `package.json` first. A listed library you already have is used, and a competing one is pointed out but not replaced unless you ask.
- Gives one recommendation with a one-sentence reason, not a menu of options.
- Says so when the list does not cover the task and the suggestion comes from general knowledge.
- Installs and wires up the library only if your request includes that.

### Check the result

- You get one named library that fits the task.
- No dependency changed unless you asked for it.

## hooks

Manage the design detector hook, which checks UI files as they are edited in this project.

```prompt
/ui:design hooks status
/ui:interface hooks off
```

Related: doctor, audit, polish

### How it works

- The hook comes with the plugin and is on by default. After each edit it flags clear defects such as broken images, overflow and poor contrast, then checks broader style once when Claude finishes. It reminds and never blocks an edit.
- `status` shows the current state, config files and ignores. `on` and `off` switch the hook for this project, and `reset` clears the project's hook settings, including every saved ignore.
- `ignore-value`, `ignore-rule` and `ignore-file` silence a finding. Claude uses the narrowest one that fits, records why, and asks before silencing a whole file or rule.
- Shared settings are saved in `.design/config.json`. Add `--local` to `ignore-value` to keep an exception private to you.

### Check the result

- `/ui:design hooks status` shows the state you asked for, plus any environment variable that overrides it.
- After `off`, new edits no longer trigger the hook in this project.
- Each ignore covers only the case you meant, with a reason.

## doctor

Report and repair drift in PRODUCT.md, DESIGN.md, the .design folder and the design hook.

```prompt
/ui:design doctor
/ui:interface doctor apps/admin
```

Related: hooks, design-system:document, design-system:init

### How it works

- Runs `uie doctor` to compare the project's design files with what the installed plugin version reads. Name a workspace, file or route to check only that part of a monorepo.
- Repairs safe format changes, such as old fields and moved paths, without asking, then says what moved.
- Lists the other findings with a suggested fix. When the code has outgrown the docs, it names the command to run: `document` for DESIGN.md or `init` for PRODUCT.md.
- Redesigns nothing, and never rewrites DESIGN.md on its own. Shortening an overgrown one needs your approval, and the original is kept.

### Check the result

- Run it again: the repaired items are gone, and only findings that need your decision remain.
- Each remaining finding names the file or gap and the command that closes it.
- If there is no drift, it says so in one line and stops.
