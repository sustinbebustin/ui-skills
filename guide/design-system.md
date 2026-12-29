The files that tell every other command what your project looks like and who it is for: DESIGN.md (exact token values in YAML frontmatter, when to use them in prose) and PRODUCT.md (users, purpose, constraints, platform). The other `ui` skills read DESIGN.md before they work, and its rules can override their defaults, so a correct file improves every later result.

## document

Write or refresh DESIGN.md, the record of your visual system, from your code, a public URL, or a direction you choose before any code exists.

```prompt
/ui:design document the design system in apps/web
/ui:design-system document https://example.com
```

Related: init, extract, learn-taste

### How it works

- With a repository, it reads your tokens, themes, shared components and representative pages, and records only what the project already names. Repeated literals and utility classes do not become tokens.
- With only a public URL, it measures the rendered page at desktop and mobile widths and writes a draft labeled as reconstructed. With `--seed` and no code yet, it agrees a visual direction with you and writes a starting file to replace once code exists.
- For a repository, it asks a few questions about what code cannot show, such as mood, color names and how depth should feel.
- Writes `DESIGN.md` and usually its companion `.design/design.json`, and never changes product code. If DESIGN.md already exists, it shows you the file and asks whether to refresh, overwrite or merge.
- Runs a lint and a test export on the file before showing it to you.

### Check the result

- Every token in the frontmatter matches a token your project already defines. For a URL, every value was measured on the page.
- The report names the sources it used, what it left out, and the lint and export results.
- The prose says where and why to use a token, and does not repeat its value.

## extract

Pull repeated components, hard-coded values and patterns into your shared design system, then switch every use over to the shared version.

```prompt
/ui:design extract the save buttons in src/features/settings
/ui:design-system extract hard-coded colors and spacing in src/components/billing
```

Related: document, interface:polish

### How it works

- Finds your existing design system or shared UI folder and follows its naming and structure. If there is none, it asks where one should live before creating anything.
- Looks for components, values, type styles, layouts and animations used three or more times with the same purpose. Things that look alike but do different jobs stay separate.
- Builds the shared component or token, replaces each existing use, and deletes the old copies.
- Adds the new pieces to the component library docs and to DESIGN.md.
- Adds no new visual decisions.

### Check the result

- Searching for the old value or the old component finds no leftover copies.
- The screens it touched still look and behave as intended, now from one shared version.
- The new names match the conventions your project already uses.

```before height=240
<style>
  .list{width:320px;font:14px system-ui,sans-serif;color:#1f2937}
  .row{display:flex;align-items:center;justify-content:space-between;height:60px;border-bottom:1px solid #e5e7eb}
  .row:last-child{border-bottom:0}
  button{border:0;color:#fff;cursor:pointer}
  .a{background:#2563eb;padding:8px 14px;border-radius:6px;font:600 14px system-ui,sans-serif}
  .b{background:#3b5bdb;padding:11px 20px;border-radius:999px;font:700 15px system-ui,sans-serif}
  .c{background:#1e73be;padding:5px 9px;border-radius:0;font:400 12px system-ui,sans-serif}
</style>
<div class="list">
  <div class="row"><span>Profile</span><button class="a" aria-label="Save profile">Save</button></div>
  <div class="row"><span>Billing address</span><button class="b" aria-label="Save billing address">Save</button></div>
  <div class="row"><span>Notifications</span><button class="c" aria-label="Save notifications">Save</button></div>
</div>
```

```after height=240
<style>
  :root{--color-action:#2563eb;--radius-control:6px}
  .list{width:320px;font:14px system-ui,sans-serif;color:#1f2937}
  .row{display:flex;align-items:center;justify-content:space-between;height:60px;border-bottom:1px solid #e5e7eb}
  .row:last-child{border-bottom:0}
  .button{border:0;color:#fff;cursor:pointer;background:var(--color-action);padding:8px 14px;
    border-radius:var(--radius-control);font:600 14px system-ui,sans-serif}
  .button:focus-visible{outline:2px solid var(--color-action);outline-offset:2px}
</style>
<div class="list">
  <div class="row"><span>Profile</span><button class="button" aria-label="Save profile">Save</button></div>
  <div class="row"><span>Billing address</span><button class="button" aria-label="Save billing address">Save</button></div>
  <div class="row"><span>Notifications</span><button class="button" aria-label="Save notifications">Save</button></div>
</div>
```

## init

Set up PRODUCT.md, the record of who your product is for, what it does and what must not change. Also available as `teach`.

```prompt
/ui:design init this repo
/ui:design-system init apps/customer-portal
```

Related: document, interface:shape

### How it works

- Scans the repository first (docs, copy, routes, config, brand assets), so it asks only about what it cannot find.
- Interviews you in rounds of up to three questions: the primary user and their job, what makes the product different, and which constraints or facts later work must keep.
- Writes PRODUCT.md with confirmed facts and marked open decisions. Its `## Platform` line (`web`, `ios`, `android` or `adaptive`) tells other commands which platform rules to follow.
- May also save workflow settings, such as the setup file for live mode. It never overwrites an existing PRODUCT.md silently.
- Never writes DESIGN.md and does not ask about colors, fonts or style. Use `document` for those.

### Check the result

- PRODUCT.md exists, and every statement in it is something you confirmed or is marked as inferred or undecided.
- The `## Platform` value is right.
- It contains no palettes, page ideas, or invented testimonials, prices or numbers.

## learn-taste

Turn the design corrections you made in this session into lasting DESIGN.md rules, each with its reason, so you do not repeat them next time.

```prompt
/ui:design learn-taste from this session's card and dropdown fixes
/ui:design-system learn-taste prune
```

Related: document, extract

### How it works

- Reads the conversation for things you corrected, edited yourself, undid or nudged more than once. Name earlier sessions to include them.
- Drops one-off changes and bugs, then words each remaining correction as a rule for a kind of component, not only the one you fixed.
- Shows a table of proposed rules with your words, the reason and where each would go, then stops. Reasons it guessed are marked as inferred for you to confirm.
- Writes only what you approve with `write all` or `write 1, 3`. It suggests a lint rule or test when code can catch the mistake.
- Never changes component code or adds a rule you did not express. With `prune`, it proposes merges and fixes for the rules already in DESIGN.md.

### Check the result

- Each proposed rule traces back to something you said or changed.
- After you approve, the DESIGN.md diff holds only the items you picked.
- Each rule names a value, token or kind of component, so it makes sense without this conversation.
