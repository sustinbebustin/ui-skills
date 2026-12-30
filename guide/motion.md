Motion for web UI: build, fix, review and remove animations and transitions. Every command shares one set of curves, durations and rules, and asks first whether something should move at all. A `DESIGN.md` in your project can set its own motion rules, and they win over the defaults. React Native and Expo motion belongs to the native skill.

## animate

Build one animation or transition from scratch, after checking that the element should animate at all.

```prompt
/ui:design animate the account menu in src/components/AccountMenu.tsx
/ui:motion animate the toast that confirms a saved invoice
```

Related: choreograph, review, native:animate

### How it works

- Asks how often people see the element and what the motion is for. Keyboard shortcuts and anything seen 100 or more times a day stay instant, and the command says why instead of writing code.
- Uses the cheapest tool that works: a CSS transition first, a motion library only for springs, layout, exit or gesture-driven motion.
- Animates `transform` and `opacity` with your project's existing curves and durations, or the skill's own values. Most UI motion stays under 300ms.
- Ships reduced motion and hover gating with the animation, not as a follow-up.
- On the web, captures the result frame by frame and has a separate reviewer check it. Without the `uie` engine installed, it checks the code instead and tells you nothing was captured.

### Check the result

- The summary names the purpose, the tool, the properties, the curve and the duration.
- A menu grows out of its trigger, and closing it early turns it around from where it is.
- With reduced motion on, the change still reads, as a fade without movement.

```before height=240
<style>
  .app{position:relative;width:240px;height:190px;font:14px system-ui,sans-serif;color:#1c1917}
  .btn{display:inline-block;padding:9px 14px;border:1px solid #78716c;border-radius:8px;cursor:pointer;user-select:none}
  .btn input{position:absolute;opacity:0}
  .btn:has(:focus-visible){outline:2px solid #1d4ed8;outline-offset:2px}
  .menu{display:none;position:absolute;top:48px;left:0;width:190px;padding:6px;box-sizing:border-box;
    background:#fff;border:1px solid #d6d3d1;border-radius:10px;box-shadow:0 8px 24px #0002}
  .app:has(:checked) .menu{display:block}
  .menu button{display:block;width:100%;padding:9px 10px;border:0;border-radius:6px;background:none;font:inherit;color:inherit;text-align:left}
</style>
<div class="app">
  <label class="btn"><input type="checkbox" checked>Account menu</label>
  <div class="menu"><button>Profile</button><button>Billing</button><button>Sign out</button></div>
</div>
```

```after height=240
<style>
  .app{--ease-out:cubic-bezier(0.23,1,0.32,1);position:relative;width:240px;height:190px;font:14px system-ui,sans-serif;color:#1c1917}
  .btn{display:inline-block;padding:9px 14px;border:1px solid #78716c;border-radius:8px;cursor:pointer;user-select:none;
    transition:transform 160ms var(--ease-out)}
  .btn:active{transform:scale(.97)}
  .btn input{position:absolute;opacity:0}
  .btn:has(:focus-visible){outline:2px solid #1d4ed8;outline-offset:2px}
  .menu{position:absolute;top:48px;left:0;width:190px;padding:6px;box-sizing:border-box;
    background:#fff;border:1px solid #d6d3d1;border-radius:10px;box-shadow:0 8px 24px #0002;
    transform-origin:top left;visibility:hidden;opacity:0;transform:scale(.95);
    transition:opacity 150ms var(--ease-out),transform 150ms var(--ease-out),visibility 150ms}
  .app:has(:checked) .menu{visibility:visible;opacity:1;transform:none;transition-duration:200ms}
  @starting-style{.app:has(:checked) .menu{opacity:0;transform:scale(.95)}}
  .menu button{display:block;width:100%;padding:9px 10px;border:0;border-radius:6px;background:none;font:inherit;color:inherit;text-align:left}
  .menu button:focus-visible{outline:2px solid #1d4ed8}
  @media (prefers-reduced-motion:reduce){.app .btn,.app .menu{transform:none}
    @starting-style{.app:has(:checked) .menu{transform:none}}}
</style>
<div class="app">
  <label class="btn"><input type="checkbox" checked>Account menu</label>
  <div class="menu"><button>Profile</button><button>Billing</button><button>Sign out</button></div>
</div>
```

## choreograph

Time several elements that move in response to one event, so they read as one gesture instead of a queue.

```prompt
/ui:design choreograph the welcome screen entrance in onboarding
/ui:motion choreograph the step change in src/checkout/Steps.tsx
```

Related: animate, interrupt, remove

### How it works

- Lists every element that moves and gives each a role: lead, support, decoration (fades only) or static. Most groups shrink at this step.
- Decides how each pair relates: together by default, overlapping when the order means something, one after the other only when showing both would look broken.
- Allows one entrance per container. If a panel slides in, its content is already there.
- Staggers by importance with uneven gaps, and never on menus, tabs or other UI people open many times a day. In product UI a stagger finishes in about 300ms.
- Writes a timeline of what starts when, what stays still and why, then builds it with the lightest tool that fits.

### Check the result

- The timeline has a row for every element, with its role, start, duration and relationship.
- Nothing you can see is waiting for an animation before it can be clicked.
- Triggering the sequence again halfway through does not stack or replay it out of order.

```before height=260
<style>
  .card{width:270px;padding:20px;box-sizing:border-box;border:1px solid #d6d3d1;border-radius:14px;font:14px/1.45 system-ui,sans-serif;color:#1c1917;animation:in .6s ease both}
  .card>*{animation:in .6s ease both}
  .pill{display:inline-block;padding:2px 10px;border-radius:99px;background:#dbeafe;color:#1e3a8a;font-size:12px;animation-delay:.5s}
  .card h3{margin:10px 0 4px;font-size:20px;line-height:1.25;animation-delay:.8s}
  .card p{margin:0 0 16px;color:#57534e;animation-delay:1.1s}
  .cta{padding:10px 16px;border:0;border-radius:8px;background:#1d4ed8;color:#fff;font:inherit;animation-delay:1.4s}
  @keyframes in{from{opacity:0;transform:translateY(28px)}}
</style>
<div class="card">
  <span class="pill">New workspace</span>
  <h3>Plan your first week</h3>
  <p>Add three tasks and we will lay them out for you.</p>
  <button class="cta">Add a task</button>
</div>
```

```after height=260
<style>
  .card{--ease-out:cubic-bezier(0.23,1,0.32,1);width:270px;padding:20px;box-sizing:border-box;border:1px solid #d6d3d1;border-radius:14px;font:14px/1.45 system-ui,sans-serif;color:#1c1917}
  .pill{display:inline-block;padding:2px 10px;border-radius:99px;background:#dbeafe;color:#1e3a8a;font-size:12px;animation:fade .4s var(--ease-out) both}
  h3{margin:10px 0 4px;font-size:20px;line-height:1.25;--rise:12px;animation:rise .6s var(--ease-out) both}
  p{margin:0 0 16px;color:#57534e;--rise:8px;animation:rise .5s var(--ease-out) 80ms both}
  .cta{padding:10px 16px;border:0;border-radius:8px;background:#1d4ed8;color:#fff;font:inherit;--rise:6px;animation:rise .5s var(--ease-out) 140ms both}
  .cta:focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
  @keyframes rise{from{opacity:0;transform:translateY(var(--rise))}}
  @keyframes fade{from{opacity:0}}
  @media (prefers-reduced-motion:reduce){.card>*{animation-name:fade;animation-delay:0s}}
</style>
<div class="card">
  <span class="pill">New workspace</span>
  <h3>Plan your first week</h3>
  <p>Add three tasks and we will lay them out for you.</p>
  <button class="cta">Add a task</button>
</div>
```

## gestures

Build or fix drag, swipe, sheet and press-and-hold interactions so they follow the finger and settle naturally.

```prompt
/ui:design gestures swipe to dismiss for the notification cards
/ui:motion gestures hold to delete in src/settings/DeleteProject.tsx
```

Related: interrupt, performance, native:animate

### How it works

- For a bottom sheet or drawer, uses Base UI's Drawer, or the drawer library your project already has. It builds the gesture by hand only when no library covers it.
- While the finger is down, the element follows it exactly, with no easing. Past an edge it resists instead of stopping dead.
- On release, a spring takes over at the speed of the finger. A quick flick dismisses as well as a long drag.
- Keeps every gesture catchable mid-flight, and sends an element out the way it came in.
- Makes holds uneven on purpose: a slow, linear fill while pressing and a fast 200ms return on release.

### Check the result

- Try it on a real phone. A trackpad does not show how touch feels.
- You can catch the element while it is settling and drag it back.
- Targets are at least 44 by 44px, and dragging does not scroll the page behind.

```before height=200
<style>
  .box{width:260px;text-align:center;font:14px system-ui,sans-serif;color:#1c1917}
  .hold{position:relative;height:32px;padding:0 14px;border:1px solid #b91c1c;border-radius:8px;background:#fff;color:#b91c1c;font:inherit;overflow:hidden;user-select:none}
  .fill{position:absolute;inset:0;display:grid;place-items:center;background:#b91c1c;color:#fff;
    clip-path:inset(0 100% 0 0);transition:clip-path 2s ease-in-out}
  .hold:active .fill{clip-path:inset(0)}
  p{margin:14px 0 0;color:#57534e;font-size:13px}
</style>
<div class="box">
  <button class="hold">Hold to delete<span class="fill" aria-hidden="true">Hold to delete</span></button>
  <p>Press and hold, then let go early.</p>
</div>
```

```after height=200
<style>
  .box{--ease-out:cubic-bezier(0.23,1,0.32,1);width:260px;text-align:center;font:14px system-ui,sans-serif;color:#1c1917}
  .hold{position:relative;height:44px;padding:0 20px;border:1px solid #b91c1c;border-radius:10px;background:#fff;color:#b91c1c;font:inherit;overflow:hidden;
    user-select:none;touch-action:manipulation;transition:transform 160ms var(--ease-out)}
  .hold:active{transform:scale(.97)}
  .hold:focus-visible{outline:2px solid #1d4ed8;outline-offset:2px}
  .fill{position:absolute;inset:0;display:grid;place-items:center;background:#b91c1c;color:#fff;
    clip-path:inset(0 100% 0 0);transition:clip-path 200ms var(--ease-out)}
  .hold:active .fill{clip-path:inset(0);transition:clip-path 2s linear}
  p{margin:14px 0 0;color:#57534e;font-size:13px}
  @media (prefers-reduced-motion:reduce){.hold:active{transform:none}}
</style>
<div class="box">
  <button class="hold">Hold to delete<span class="fill" aria-hidden="true">Hold to delete</span></button>
  <p>Press and hold, then let go early.</p>
</div>
```

## interrupt

Fix animations that jump, restart or ignore clicks when someone changes their mind halfway.

```prompt
/ui:design interrupt the filter drawer, it jumps when I close it while it is opening
/ui:motion interrupt src/components/Dialog.tsx
```

Related: gestures, animate, review

### How it works

- Lists everything that opens, closes, moves or switches, then interrupts each one partway: close while opening, toggle five times in a second, press Escape, click the page behind.
- Traces each jump to its cause, such as keyframes that always start from their first frame, a guard that ignores clicks, or an overlay that still catches them while it fades.
- Fixes the cause so the element moves from where it is right now, usually by replacing keyframes with a transition or a spring.
- Never disables the button or queues the click to hide a jump, and adds no new motion.

### Check the result

- Double-click any toggle. It turns around from where it is and ends in the state of your last click.
- The table names what was interrupted, what happened and the line that fixed it, followed by what did not break.
- Anything that needs a real finger on a real phone is listed.

```before height=260
<style>
  .app{position:relative;width:280px;height:220px;padding:12px;box-sizing:border-box;border:1px solid #d6d3d1;border-radius:14px;overflow:hidden;font:14px system-ui,sans-serif;color:#1c1917}
  .btn{display:inline-block;padding:9px 14px;border:1px solid #78716c;border-radius:8px;cursor:pointer;user-select:none}
  .btn input{position:absolute;opacity:0}
  .btn:has(:focus-visible){outline:2px solid #1d4ed8;outline-offset:2px}
  .hint{margin-left:8px;color:#57534e;font-size:13px}
  .sheet{position:absolute;inset:auto 0 0;height:144px;padding:14px 16px;box-sizing:border-box;border-radius:14px 14px 0 0;background:#1e293b;color:#fff;
    animation:close calc(4*.5s) cubic-bezier(0.32,0.72,0,1) both}
  .app:has(:checked) .sheet{animation-name:open}
  .sheet p{margin:8px 0 0;color:#cbd5e1}
  @keyframes open{from{transform:translateY(100%)}to{transform:none}}
  @keyframes close{from{transform:none}to{transform:translateY(100%)}}
</style>
<div class="app">
  <label class="btn"><input type="checkbox" checked>Filters</label><span class="hint">Slowed 4x. Click twice.</span>
  <div class="sheet"><strong>Filters</strong><p>Status: open</p><p>Assigned to: anyone</p></div>
</div>
```

```after height=260
<style>
  .app{--ease-drawer:cubic-bezier(0.32,0.72,0,1);position:relative;width:280px;height:220px;padding:12px;box-sizing:border-box;border:1px solid #d6d3d1;border-radius:14px;overflow:hidden;font:14px system-ui,sans-serif;color:#1c1917}
  .btn{display:inline-block;padding:9px 14px;border:1px solid #78716c;border-radius:8px;cursor:pointer;user-select:none}
  .btn input{position:absolute;opacity:0}
  .btn:has(:focus-visible){outline:2px solid #1d4ed8;outline-offset:2px}
  .hint{margin-left:8px;color:#57534e;font-size:13px}
  .sheet{position:absolute;inset:auto 0 0;height:144px;padding:14px 16px;box-sizing:border-box;border-radius:14px 14px 0 0;background:#1e293b;color:#fff;
    visibility:hidden;transform:translateY(100%);transition:transform calc(4*.4s) var(--ease-drawer),visibility calc(4*.4s)}
  .app:has(:checked) .sheet{visibility:visible;transform:none;transition-duration:calc(4*.5s)}
  @starting-style{.app:has(:checked) .sheet{transform:translateY(100%)}}
  .sheet p{margin:8px 0 0;color:#cbd5e1}
  @media (prefers-reduced-motion:reduce){
    .app .sheet{transform:none;opacity:0;transition:opacity .2s ease,visibility .2s}
    .app:has(:checked) .sheet{opacity:1;transition-duration:.2s}
    @starting-style{.app:has(:checked) .sheet{transform:none;opacity:0}}
  }
</style>
<div class="app">
  <label class="btn"><input type="checkbox" checked>Filters</label><span class="hint">Slowed 4x. Click twice.</span>
  <div class="sheet"><strong>Filters</strong><p>Status: open</p><p>Assigned to: anyone</p></div>
</div>
```

## performance

Find why motion stutters or drops frames, name the cause, and fix it.

```prompt
/ui:design performance the sidebar stutters when it opens during a page change
/ui:motion performance src/components/PlanCard.tsx
```

Related: gestures, review, interface:optimize

### How it works

- Lists each animation with what drives it, which properties it changes and what else the page is doing at that moment.
- Checks the likely causes in order: layout properties such as `width` or `padding`, a busy main thread, a React render on every frame, an inherited CSS variable, heavy blur.
- Reports each finding with its cause and the before and after code, then applies the fixes in order of cost.
- Adds `will-change` only once a shift or dropped frames have been seen.
- Changes how motion runs, not whether it exists. It adds no motion and does not swap your animation library unless you ask.

### Check the result

- Every fix names its cause and says whether it was verified from code or still needs a device recording.
- Record the interaction on a mid-range phone. A fast laptop hides most dropped frames.
- Neighboring elements stay put while something animates.

```before height=200
<style>
  .wrap{width:300px;font:14px system-ui,sans-serif;color:#1c1917}
  .row{display:flex;gap:8px;justify-content:center}
  .plan{padding:0;border:0;background:none;font:inherit;color:inherit;cursor:pointer}
  .face{display:block;padding:14px 16px;border:1px solid #78716c;border-radius:10px;background:#fff;transition:all .2s ease}
  .plan:hover .face,.plan:focus-visible .face{padding:22px 28px}
  p{margin:12px 0 0;color:#57534e;font-size:13px;text-align:center}
</style>
<div class="wrap">
  <div class="row">
    <button class="plan"><span class="face">Solo</span></button>
    <button class="plan"><span class="face">Team</span></button>
    <button class="plan"><span class="face">Studio</span></button>
  </div>
  <p>Hover a plan and watch the others.</p>
</div>
```

```after height=200
<style>
  .wrap{width:300px;font:14px system-ui,sans-serif;color:#1c1917}
  .row{display:flex;gap:8px;justify-content:center}
  .plan{padding:0;border:0;background:none;font:inherit;color:inherit;cursor:pointer}
  .face{display:block;padding:14px 16px;border:1px solid #78716c;border-radius:10px;background:#fff;transition:transform .2s ease}
  .plan:focus-visible{outline:2px solid #1d4ed8;outline-offset:4px;border-radius:10px}
  @media (hover:hover) and (pointer:fine){.plan:hover .face{transform:scale(1.06)}}
  p{margin:12px 0 0;color:#57534e;font-size:13px;text-align:center}
  @media (prefers-reduced-motion:reduce){.plan .face{transition:none}.plan:hover .face{transform:none;border-color:#1c1917}}
</style>
<div class="wrap">
  <div class="row">
    <button class="plan"><span class="face">Solo</span></button>
    <button class="plan"><span class="face">Team</span></button>
    <button class="plan"><span class="face">Studio</span></button>
  </div>
  <p>Hover a plan and watch the others.</p>
</div>
```

## remove

Delete or tone down animation that makes an interface feel slow, and keep the motion that earns its place.

```prompt
/ui:design remove the animation that slows down the reports dashboard
/ui:motion remove src/components/CommandMenu.tsx
```

Related: find, improve, interface:quieter

### How it works

- Puts every animation through one set of questions: is it triggered by the keyboard, seen 100 or more times a day, on data people are reading, or without a purpose you can name?
- Deletes what fails, and reduces what is useful but too much, such as a hover lift that becomes a color change.
- Checks what depends on an animation before deleting it: hidden start states, code that waits for it to end, focus that moves after it.
- Only subtracts. Motion that should stay but is badly built is listed for `improve`, and it asks before removing a library.

### Check the result

- The report shows what was deleted or reduced and the reason for each, and what was kept and why.
- Nothing that used to fade in is now invisible.
- The type checker and tests still pass, if the project has them.

```before height=230
<style>
  .list{width:290px;font:14px system-ui,sans-serif;color:#1c1917}
  .head{display:flex;align-items:center;gap:8px;margin:0 0 6px;font-weight:600}
  .dot{width:8px;height:8px;border-radius:50%;background:#15803d;animation:pulse 1s ease-in-out infinite}
  .row{display:flex;justify-content:space-between;width:100%;padding:11px 12px;border:0;border-bottom:1px solid #e7e5e4;background:#fff;color:#44403c;font:inherit;cursor:pointer;
    transition:all .4s ease;animation:in .7s ease both}
  .row:nth-of-type(2){animation-delay:.25s}.row:nth-of-type(3){animation-delay:.5s}
  .row:hover{scale:1.06;box-shadow:0 8px 20px #0003;color:#1d4ed8}
  @keyframes in{from{opacity:0;transform:translateY(24px)}}
  @keyframes pulse{50%{transform:scale(1.8);opacity:.3}}
</style>
<div class="list">
  <p class="head"><span class="dot"></span>Revenue by region</p>
  <button class="row"><span>North</span><span>$48,200</span></button>
  <button class="row"><span>South</span><span>$31,750</span></button>
  <button class="row"><span>West</span><span>$27,900</span></button>
</div>
```

```after height=230
<style>
  .list{width:290px;font:14px system-ui,sans-serif;color:#1c1917}
  .head{display:flex;align-items:center;gap:8px;margin:0 0 6px;font-weight:600}
  .dot{width:8px;height:8px;border-radius:50%;background:#15803d}
  .row{display:flex;justify-content:space-between;width:100%;padding:11px 12px;border:0;border-bottom:1px solid #e7e5e4;background:#fff;color:#44403c;font:inherit;cursor:pointer;
    transition:color .15s ease}
  .row:focus-visible{outline:2px solid #1d4ed8;outline-offset:-2px}
  @media (hover:hover) and (pointer:fine){.row:hover{color:#1d4ed8}}
</style>
<div class="list">
  <p class="head"><span class="dot"></span>Revenue by region</p>
  <button class="row"><span>North</span><span>$48,200</span></button>
  <button class="row"><span>South</span><span>$31,750</span></button>
  <button class="row"><span>West</span><span>$27,900</span></button>
</div>
```

## find

Find the few places where motion would help an interface, with an exact recipe for each.

```prompt
/ui:design find where the onboarding flow should animate
/ui:motion find src/pages/settings
```

Related: animate, improve, remove

### How it works

- Looks for real gaps: buttons with no press feedback, content that appears or vanishes with no bridge, panels with no link to their trigger, drags with no physics, flat success moments.
- Tests each candidate on how often it is seen, what the motion is for, whether it fits the time budget, and whether it would get in the way of data people are reading.
- Suggests at most five to seven for a whole app, fewer for one view, ordered by how much they help.
- Reports only and changes no code. Pass a suggestion to `animate` to build it, or to `improve plan` for a written plan.

### Check the result

- Each suggestion names a file and line, a purpose, and the exact curve, duration and properties.
- A second list shows what was considered and rejected, and which question ruled it out.
- A short list, or an empty one, is a good result.

## review

Review the motion in a diff or component against a strict bar, ending in Block or Approve.

```prompt
/ui:design review the animation changes on this branch
/ui:motion review src/components/Dropdown.tsx
```

Related: improve, animate, interrupt

### How it works

- Measures each animation against ten standards, including purpose, frequency, easing, duration, origin, interruption, performance and reduced motion.
- Flags known problems on sight: `transition: all`, entrances from `scale(0)`, `ease-in` on UI, motion on a keyboard shortcut.
- Prefers the simplest fix, starting with deleting the animation, then reducing it, before retuning it.
- Reviews motion only and changes no code. Suspicions without evidence go in a separate list of questions.

### Check the result

- Every finding has a severity, a file and line, and the before and after values.
- The review ends with a clear Block or Approve.
- To fix what it found, run `animate`, `interrupt`, `performance` or `remove` on the component, then review again.

## improve

Audit the motion across a codebase and write fix plans that another agent can carry out.

```prompt
/ui:design improve the animations across the web app
/ui:motion improve quick
```

Related: review, find, interface:improve

### How it works

- Maps the motion first: libraries, existing curves and durations, the product's personality, and how often each animated element is used.
- Audits eight areas, from purpose and easing to accessibility and missed opportunities. `quick` covers only high-traffic components and `deep` covers the whole repo.
- Shows a table of findings ordered by impact against effort, then waits for you to pick which ones become plans.
- Writes one self-contained plan per finding in `.design/plans/motion/`, with exact files, values, steps and checks.
- Never edits your source itself. `improve execute <plan>` hands one plan to a subagent in a separate worktree and reviews the diff.

### Check the result

- Each finding points to a file and line you can open.
- Each plan makes sense on its own, without the conversation that produced it.
- After fixes land, `improve reconcile` marks finished plans done and refreshes the rest.

## vocabulary

Name a motion effect you can describe but not name.

```prompt
/ui:design vocabulary when a menu grows out of the button you clicked
/ui:motion vocabulary the iOS scroll that resists and snaps back
```

Related: animate, find

### How it works

- Matches what you see or feel, such as "springy" or "draws itself in", to a term in a fixed glossary.
- Gives the best match first with its definition, then one or two close alternatives and how they differ.
- When nothing fits exactly, names the closest term and says it is an approximation.
- Only names the effect. It does not design or build one.

### Check the result

- The definition matches what you had in mind. If not, check the alternatives.
- Use the term in your next prompt, such as `/ui:motion animate` with "origin-aware" and the menu's file.
