<!-- Derived from pbakaus/impeccable@c28cabf, modified -->
# document: write DESIGN.md

Posture: records what is built and confirmed; never changes product code.

Generate a root `DESIGN.md` capturing the current visual design system so agents stay on-brand. Record the design language that governs it, not every value that happens to exist.

## Boundaries

- Modify only `DESIGN.md` and its sidecar `.design/design.json`. Do not change product source, dependencies, configuration, or generated files.
- Use the DESIGN.md format contract below. Do not invent a competing schema.
- Do not copy every discovered token or component into the document.
- Do not convert repetition, local styling, or visual preference into product intent.
- Record the system as built. When explicit guidance conflicts with the build, document the guidance and flag the drift to the user.

## The format

DESIGN.md follows the [official DESIGN.md format spec](https://raw.githubusercontent.com/google-labs-code/design.md/main/docs/spec.md): optional YAML frontmatter carrying machine-readable tokens, followed by up to eight markdown sections in canonical order: `## Overview`, `## Colors`, `## Typography`, `## Layout`, `## Elevation & Depth`, `## Shapes`, `## Components`, and `## Do's and Don'ts`. A `## Themes` section follows `## Colors` when the spec can't represent theme modes. **Tokens in frontmatter are normative; prose explains how and where to apply them.** Omit irrelevant sections rather than inventing rules, keep exact header names for tooling, and preserve unknown sections while putting new guidance in canonical sections.

### The frontmatter: token schema

Start with the smallest valid frontmatter:

```yaml
---
version: alpha
name: <string>
description: <string>
---
```

Only `name` is required. Add `colors`, `typography`, `rounded`, `spacing`, or `components` only when a governing source already defines that named system or contract. Do not create token names to organize implementation values. Keep the YAML frontmatter tight so every entry matches a token the project actually uses:

```yaml
---
name: <project title>
description: <one-line tagline>
colors:
  primary: "#b8422e"
  neutral-bg: "#faf7f2"
typography:
  display:
    fontFamily: "Cormorant Garamond, Georgia, serif"
    fontSize: "4.5rem"
    fontWeight: 300
    lineHeight: 1
    letterSpacing: "0em"
rounded:
  sm: "4px"
  md: "8px"
spacing:
  sm: "8px"
  md: "16px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.neutral-bg}"
    rounded: "{rounded.sm}"
    padding: "16px 48px"
  button-primary-hover:
    backgroundColor: "{colors.primary-deep}"
---
```

Frontmatter rules:
- **Allowed top-level token groups:** Only `colors`, `typography`, `rounded`, `spacing`, and `components` (no top-level `motion:`, `breakpoints:`, or `shadows:`; those belong in the sidecar's `extensions`).
- **Token references:** Components may reference primitives with `{path.to.token}` (such as `{colors.primary}` or `{rounded.md}`); primitives may not reference each other.
- **Colors:** Use descriptive slugs (`oxblood-deep`, not `blue-800`). Hex is portable, but keep an incumbent `rgb()`, `hsl()`, `oklch()`, or wide-gamut value when it is the project's canonical source, and never contradict frontmatter values in prose.
- **Typography:** Include only real props per role (`fontFamily`, `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing`, `fontFeature`, `fontVariation`). The last two are optional.
- **Component sub-tokens:** Limited to 8 props (`backgroundColor`, `textColor`, `typography`, `rounded`, `padding`, `size`, `height`, `width`), with sibling variant keys (`button-primary`, `button-primary-hover`). Carry shadows, motion, focus rings, and `backdrop-filter` in the sidecar instead.
- **Open scale keys:** Keep the project's existing scale names instead of renaming to Material defaults, and omit empty groups.

Treat frontmatter shape as a hard gate, not a stylistic choice: a value that is a token group must be a mapping whose children are the schema's fields. Never emit scalar typography entries (`sans: Geist`), arbitrary nested source objects (`font-family: { mono: ... }`), or rounded keys copied from CSS variable names (`radius-sm`, `radius-md`, etc.).

- Use mappings, never sequences, for token groups. When a governing source defines one group-level token such as `--radius`, normalize it to `base`; otherwise preserve the source token names.
- Preserve semantic token names, not source object nesting. For example, write `typography.mono.fontFamily: Geist Mono`, never `typography.mono: Geist Mono`; write `rounded.base: 0.625rem` when the source has only `--radius`, never `rounded.radius` or derived radius steps.
- `colors` is a flat mapping of valid token names to values.
- `rounded` and `spacing` are flat mappings of valid token names to values.
- Every emitted token name must match `^[a-zA-Z0-9][a-zA-Z0-9-]*$`; reject and rewrite any key that would fail this test. Flatten nested roles: `background-primary`, not `background.primary`.
- If the source defines only `--radius`, write `rounded.base`, not `rounded.radius`; do not derive `sm`, `md`, `lg`, or `xl` from utility classes or repeated values. Before saving, inspect the parsed frontmatter and reject it yourself if any `typography` child is scalar or if `rounded` contains keys not present in the governing source.
- If normalization would require inventing a token name, field, scale, or semantic relationship, omit the candidate.

Resolve framework utilities through the active theme or configuration before writing exact values.

Identify the repository's export target before writing frontmatter: `css-tailwind` for Tailwind v4, `json-tailwind` for Tailwind v3, and `dtcg` otherwise. Token names must be valid for that target.

### Themes

Check the installed DESIGN.md specification before encoding theme modes:

```bash
npx @google/design.md spec
```

If the specification supports `themes` and `default-theme`, use its theme-aware token syntax. Otherwise, put the default-theme value under each canonical semantic token and preserve exact alternate-theme values in a `## Themes` table. Do not create parallel `-light` and `-dark` token names, discard alternate-theme values, or use unreleased syntax. A fallback Themes table is documentation only; do not pretend it makes the frontmatter theme-aware.

### Values and prose

- Put exact normative values in YAML frontmatter, except alternate-theme values when the installed specification cannot represent modes. Prose names the token (`{colors.primary}`), never repeats its value.
- Put supported rationale and application guidance in Markdown.
- Markdown records design intent and application guidance. Except for the fallback `## Themes` table, do not put token inventories, component configuration, source syntax, or documentation methodology in Markdown.
- Outside the Overview, every Markdown sentence must change an implementation choice. Delete component inventories, generic design advice, and prose that only restates YAML.
- Preserve the scope and direction of every rule.

## When to run

Run when the `interface` skill's new-work flow found an undocumented incumbent system, when a new world's first build finishes, when `DESIGN.md` has drifted, or before a major redesign.

If `DESIGN.md` already exists, **do not silently overwrite it**. Show the user the existing file first. Ask with AskUserQuestion: offer refresh, overwrite, or merge. The sole exception is the first build on a seeded world, which refreshes automatically without asking. Preserve accepted decisions from an existing `DESIGN.md` unless the user or current governing evidence replaces them.

A `DESIGN.md` seeded from a catalog world carries `world: "<id>"` in frontmatter and `seededFrom` in its sidecar. Preserve both unchanged across refreshes, overwrites, and merges; drop them only when an explicit redesign replaced that world (its direction roll passed `--replace-world`). They are the only provenance keys kept outside the schemas below.

## Choose the mode

- **Repository mode (default):** Extract tokens, components, and computed styles from existing code, then confirm qualitative language. Use when a local product repository is available. Create or update `DESIGN.md` at the root of the selected product. If the repository contains multiple deployable products, select the one named by the user. If the request does not identify one and ownership is ambiguous, ask before writing. Repository evidence may establish normative values, token names, component ownership, and documented rationale.
- **URL mode:** Use when the user provides a public URL without its source repository. Create a reconstructed `DESIGN.md` draft in the current workspace.
- **Seed mode:** For pre-implementation projects; ensure PRODUCT.md exists, run the `interface` skill's visual-world workshop, and write a directional seed until code exists.

Choose repository mode whenever source is available. A supplied URL may verify rendered presentation but does not replace repository evidence. Offer seed mode only if no tokens, components, or rendered site exist; never switch silently. `/ui:design-system document --seed` does not authorize replacing coherent incumbent code: offer repository mode or route an explicit redesign through the `interface` skill.

### Shared evidence pipeline

The modes differ only in how they collect evidence. They must use the same record and output pipeline:

```text
role → value → source → scope → recurrence → confidence
```

1. Record the source, scope, and recurrence for each candidate.
2. Omit candidates that are uncertain, local without a contract, or not implementation-relevant.
3. Validate frontmatter shape and export compatibility.
4. Write Markdown only after the normalized frontmatter passes.

Never let repository or URL evidence introduce a second token schema. The same flat token names, mapping-shaped typography, omission rules, and export gates apply to both modes.

The generated document is private until validation passes. Never return, display, or summarize a DESIGN.md draft before lint and export succeed. If validation reports an invalid shape or missing export category, rewrite the frontmatter and rerun; if the category cannot be repaired, remove it and report it as omitted.

## Repository mode

### Step 1: Find the design assets

Inspect in this order:

1. Existing `DESIGN.md` and explicit repository guidance
2. Tokens, themes, variables, and global styles
3. Shared primitives and their variants
4. Representative routes and rendered consumers
5. Surface-local implementations

Within tokens, search in priority order: (1) CSS custom properties (`--color-`, `--font-`, `--spacing-`, `--radius-`, `--shadow-`, `--ease-`, `--duration-`) with file and value; (2) `tailwind.config.{js,ts,mjs}` `theme.extend`; (3) CSS-in-JS themes (`theme.ts`, `tokens.ts`); (4) token files (`tokens.json`, `design-tokens.json`, Style Dictionary, W3C format); (5) core component library files (buttons, cards, inputs, nav, dialogs); (6) root global stylesheet; (7) live computed styles via browser tools when available to catch values tokens miss.

A source participates only when the selected product imports, references, inherits, or renders it. Exclude proposals, migrations, examples, generated outputs, legacy implementations, and similarly named packages unless the selected product uses them.

### Step 2: Decide what belongs, and stage frontmatter

In repository mode, find explicit product intent or a design reference before describing product character.

Write YAML only from named shared tokens and roles in governing sources. Do not turn utility classes, repeated literals, or component values into token scales.

Draft the YAML frontmatter and section facts from discovered tokens:
- **Colors:** Group by role (Primary, Secondary, Tertiary, Neutral); omit Secondary and Tertiary if only one accent exists.
- **Typography:** Map observed sizes and weights to display, headline, title, body, and label roles with families and scale ratio. Confirm any role mapping the source doesn't already name with the user before writing it.
- **Elevation, layout, shapes, and components:** Catalogue shadows (or state explicitly if flat with tonal layering), grid, breakpoints, spacing rhythm, radii, borders, and recurring component anatomy (shape, color, padding, and states).

In repository mode, every prose rule must be supported by explicit guidance, a named shared token or variant, or a shared owner used by at least two audited surfaces. Otherwise omit it.

### Step 3: Ask the user for qualitative language

Ask what cannot be auto-extracted in at most two structured rounds of up to three questions each, waiting between rounds:
- **Creative North Star:** One named metaphor (such as "The Editorial Sanctuary" or "The Lab Notebook") with 2 to 3 options honoring PRODUCT.md. Write one only if the user confirms it.
- **Overview voice:** Mood adjectives, 2 to 3 sentences of aesthetic philosophy, and confirmed visual anti-references.
- **Color character:** Descriptive names for key colors (suggesting 2 to 3 options per color).
- **Elevation and component philosophy:** Flat, layered, or lifted (ambient versus structural shadows), and component feel in one phrase.

Carry lines from PRODUCT.md only when they are durable visual constraints; keep page-level strategy in surface briefs. Do not invent brand personality, audience, or emotional rationale.

### Step 4: Write DESIGN.md

Start with the staged YAML frontmatter, then write the markdown body using exact canonical headings. Start with `## Overview`. Add only supported sections. Do not create a section merely because it exists in the format. Do not reorder or duplicate included sections. Add an unknown section only when supported guidance cannot fit a standard section.

```markdown
# Design System: [Project Title]

## Overview
**Creative North Star: "[Named metaphor]"** (only when the user confirmed one)
[The product's evidenced purpose and design direction in 2-3 paragraphs, confirmed visual rejections only, ending with a short **Key Characteristics:** bullet list.]

## Colors
[One-sentence palette character.]
### Primary / Secondary (optional) / Tertiary (optional) / Neutral
- **[Descriptive Name]** (`{colors.token}`): [Specific usage context and role.]
### Named Rules (optional)
**The [Rule Name] Rule.** [Memorable visual doctrine, aiming for 1 to 3 per section.]

## Themes (only when the spec can't encode modes)
[Table of alternate-theme values per semantic token.]

## Typography
**Display / Body / Label-Mono Fonts:** [Family role by token name], plus 1 to 2 sentences on character.
### Hierarchy
- **Display / Headline / Title / Body / Label** (`{typography.role}`): [Purpose.]

## Layout
[Grid, container behavior, density, breakpoints, and spacing rhythm, naming spacing tokens.]

## Elevation & Depth
[Shadows, tonal layering, or explicit "no shadows", plus **Shadow Vocabulary** (sidecar shadow name and usage) and optional Named Rules.]

## Shapes
[Corner radius strategy, borders, clipping, and recurring form language.]

## Components
For each existing component, its shape, color roles, padding, and hover, focus, active, error, and disabled states, by token reference.

## Do's and Don'ts
Grounded in the incumbent system or confirmed user choices (never task-local rules), under `### Do:` and `### Don't:`.
```

A rule learned from the user may carry an HTML comment with its date and the user's words (`<!-- 2026-11-12: "no border" -->`); it's invisible when rendered.

### Step 4b: Write the `.design/design.json` sidecar (extensions only)

The sidecar extends frontmatter with what the spec's schema cannot hold: tonal ramps, shadow, motion, and breakpoint tokens, self-contained component HTML and CSS snippets for shadow DOM rendering, and verbatim narrative. Regenerate it whenever you regenerate `DESIGN.md` (or update only the sidecar when the user requests a sidecar-only refresh).

```json
{
  "schemaVersion": 2,
  "generatedAt": "ISO-8601 string",
  "title": "Design System: [Project Title]",
  "extensions": {
    "colorMeta": {
      "primary": { "role": "primary", "displayName": "Editorial Magenta", "canonical": "oklch(60% 0.25 350)", "tonalRamp": ["...", "..."] }
    },
    "typographyMeta": {
      "display": { "displayName": "Display", "purpose": "Hero headlines only." }
    },
    "shadows": [{ "name": "ambient-low", "value": "0 4px 24px rgba(0,0,0,0.12)", "purpose": "..." }],
    "motion": [{ "name": "ease-out", "value": "cubic-bezier(0.23, 1, 0.32, 1)", "purpose": "..." }],
    "breakpoints": [{ "name": "sm", "value": "640px" }]
  },
  "components": [
    {
      "name": "Primary Button",
      "kind": "button | input | nav | chip | card | custom",
      "refersTo": "button-primary",
      "description": "One-line what and when.",
      "html": "<button class=\"ds-btn-primary\">SAVE CHANGES</button>",
      "css": ".ds-btn-primary { background: #191c1d; color: #fff; padding: 16px 48px; border: none; transition: background 0.2s; } .ds-btn-primary:hover { background: oklch(60% 0.25 350); }"
    }
  ],
  "narrative": {
    "northStar": "The Editorial Sanctuary",
    "overview": "Overview philosophy paragraphs verbatim.",
    "keyCharacteristics": ["..."],
    "rules": [{ "name": "The One Voice Rule", "body": "...", "section": "colors|typography|elevation" }],
    "dos": ["Do use ..."],
    "donts": ["Don't use ..."]
  }
}
```

Sidecar rules:
- **Metadata keys:** Key `colorMeta` and `typographyMeta` entries by the exact matching token name in the frontmatter's `colors` and `typography` groups.
- **Component snippets (5 to 10 key components):** Include canonical primitives (each button variant separately, inputs, navigation, chips, cards) plus distinctive signature components; skip plain layout wrappers. If no component library exists yet, synthesize canonical primitives from tokens so the panel renders something on day zero.
- **Shadow DOM self-containment:** Expand all Tailwind utilities to literal CSS, use `var(--token)` when exposed on `:root` (otherwise resolve JS themes to literal values), inline icons as SVG paths (never icon packages or `<img>`), include `:hover`, `:focus-visible`, and `:active` states, omit universal resets, and prefix every class with `ds-`.
- **Tonal ramps:** Give each color an 8-step `tonalRamp` from dark (~15% lightness) to light (~95%) using existing project scales or OKLCH synthesis with reduced chroma at the ends.
- **Verbatim narrative:** Copy `northStar`, `overview`, `keyCharacteristics`, every `**The [Name] Rule.**` (tagged by `section`), `dos`, and `donts` directly from `DESIGN.md` without rewording.

### Step 5: Prune, validate, confirm

Before saving, delete:

- any YAML token not already named by a governing source
- any page-local behavior presented as a product-wide rule
- any implementation pattern that conflicts with explicit guidance
- any exact implementation value outside YAML frontmatter or the fallback `## Themes` table
- any component configuration or documentation methodology in Markdown
- any sentence that does not change the resulting DESIGN.md

Run one final no-op pass: remove vague advice such as "be thorough," "keep it polished," or "use good judgment." Keep only evidence gates, schema constraints, or application rules that change the document. Then run the validation below.

Show the full `DESIGN.md`, highlight creative naming and rules, note that `.design/design.json` was written for live panel rendering, and offer to refine any section. Your own write is already the freshest source for this session.

## URL mode

URL mode requires rendered browser access. Inspect the DOM, computed styles, and publicly loaded stylesheets at desktop and mobile widths. Screenshots may support interpretation but cannot establish exact values by themselves.

Inspect the supplied page and shared chrome. For a site-wide request, sample up to three same-origin pages that represent distinct templates.

URL evidence may establish only observable visual patterns and computed values. It cannot establish internal token names, component ownership, undocumented rationale, or whether a pattern is intentionally canonical.

If rendered inspection is unavailable, ask for screenshots or source files. Do not create a DESIGN.md from copy, metadata, or HTML structure alone.

Sample representative elements for:

- colors and surface roles
- typography roles
- spacing and layout
- borders, radii, and elevation
- navigation, buttons, inputs, cards, and repeated content structures
- desktop and mobile presentation

Prefer computed values and loaded CSS declarations over visual estimation.

Before drafting URL-mode prose or YAML, build a private evidence ledger for each sampled page and viewport. For each candidate, record: page, viewport, element role, computed property/value, and the matching loaded-CSS declaration or custom property when available. Inspect the public stylesheets loaded by the page, including custom properties and media-query rules; a stylesheet value is usable only when it is connected to a rendered element or recurs across the sampled pages.

Promote a URL value into DESIGN.md when either (a) the rendered computed value and a loaded declaration/custom property agree, or (b) the same computed value recurs for the same role across the required samples. If neither condition holds, omit the value. You may preserve an exposed custom-property name only when its declaration and rendered use are directly observable; do not invent semantic aliases from a raw value.

For every URL-mode claim, require all three proofs before writing it:

1. Observation: the pattern or value is visible or computed on the rendered page.
2. Basis: it is measured, or recurs across the required sampled pages/viewports.
3. Consequence: it changes a concrete implementation choice in DESIGN.md.

If any proof is missing, omit the claim. Do not turn a visual impression into a token, a single occurrence into a site-wide rule, or a guessed value into YAML. Exact values require computed styles or loaded CSS; otherwise describe the role without a value or omit it.

In URL mode, do not invent product character; the Overview may state only the site's observable purpose and presentation, and must identify the document as reconstructed.

In URL mode, every prose rule must be directly observable. A site-wide rule must recur across at least two sampled templates; otherwise scope it to the inspected page. Use reconstructed role-based names and label the document as a draft.

URL-mode YAML is intentionally sparse, but not empty when measured evidence exists. Add a category when at least one supported value or role survives the three-proof gate. Colors may use computed values or verified public custom properties, but must remain flat and export-safe; typography must use canonical fields such as `fontFamily`, `fontSize`, `lineHeight`, and `fontWeight`; rounded and spacing values must come from computed styles or loaded declarations. Do not create aliases such as `primary`, `elevated`, or `display` merely to organize observations. A component section requires the same interaction or surface treatment to recur across at least two sampled pages and to change a concrete implementation choice.

URL reconstruction does not change the frontmatter schema. For example:

```yaml
typography:
  sans:
    fontFamily: Inter Variable
  display:
    fontFamily: Inter Variable
    fontSize: 64px
    lineHeight: 64px
    fontWeight: 510
```

Never emit URL-specific aliases such as `family`, `size`, `weight`, `mobile-display`, or nested `sans`/`mono` values inside a typography scale. Reconstructed role names may vary; schema field names may not.

For URL output, use `css-tailwind` as the compatibility export target unless the user specifies another target. Flatten reconstructed color roles into valid token names. Use `background-primary`, `foreground-secondary`, or `border-muted`, not nested keys such as `background.primary` or `foreground.secondary`.

Normalize URL frontmatter before writing any Markdown. The order is: collect evidence, choose the export target, map evidence into the canonical schema, reject invalid shapes, then write the document. Never draft prose first and retrofit the YAML afterward.

## Seed mode

For projects with no visual system yet, produce a user-chosen directional scaffold rather than fabricated tokens.

1. Ensure `PRODUCT.md` exists (complete [init](init.md) first if missing). Run the `interface` skill's new-work flow on the user's named first surface (or ask what they want to build first): **Create or replace the visual world** and **Commit the world** (skip asking again if new-work already completed the workshop this session). Stop before implementation.
2. Write minimal frontmatter (`name` and `description` only; skip `.design/design.json`) and lead the body with:
   `<!-- SEED: established with the user before implementation; re-run /ui:design-system document once there's code to capture the actual tokens and components. -->`
3. Use canonical sections: put the visual world thesis, material character, imagery stance, and motion grammar in **Overview** (keep first-surface composition in its surface brief); mark unresolved colors and fonts `[to be resolved during implementation]`; state **Layout**, **Elevation & Depth**, and **Shapes** as directional invariants; omit **Components**; record confirmed durable guardrails in **Do's and Don'ts**.
4. Show the seed `DESIGN.md`, note it is a seed, and advise rerunning `/ui:design-system document` once code exists.

## Validate

Run structural linting:

```bash
npx @google/design.md lint DESIGN.md
```

Then run one compatibility export using the target selected above:

```bash
npx @google/design.md export --format <format> DESIGN.md
```

Inspect the output. Every populated frontmatter category supported by the target must emit its corresponding token category; an empty or missing category is a schema failure even when the command exits successfully. Rewrite the frontmatter and rerun validation until the category is emitted, unless the target genuinely cannot represent it. Do not report success while any populated category is missing from the export. Do not return the document while lint or export fails. Do not remove supported design information solely to satisfy an exporter limitation; report that limitation instead. Do not create or retain exported files.

For `css-tailwind`, verify these output families: `colors` → `--color-*`, `typography.<name>.fontFamily` → `--font-*`, `typography.<name>.fontSize` → `--text-*`, `rounded` → `--radius-*`, and `spacing` → `--spacing-*`. Typography entries are named scales; put `fontFamily`, `fontSize`, and `lineHeight` inside each scale, never under arbitrary source nesting such as `font-family`. If `typography` is populated but the export contains neither `--font-*` nor `--text-*`, the document is invalid and must be rewritten before reporting.

When updating an existing document, preserve its original contents temporarily and run:

```bash
npx @google/design.md diff <previous-file> DESIGN.md
```

Restore any removed accepted decision unless current governing evidence or the user explicitly replaces it.

## Report

Return:

- mode and audited product or URL
- created or updated `DESIGN.md`
- governing sources used
- conflicts or unsupported areas omitted from the document
- final lint and export results

In URL mode, label the output as a reconstructed draft.

## Style guidelines

- Describe where and why each token is used, naming the token rather than repeating its value.
- Use **Named Rules** (`**The [Name] Rule.**`) for memorable visual doctrines, hard language for real invariants, softer language for provisional choices, and grounded one-sentence audit tests where evidence is solid.
- Never duplicate `PRODUCT.md` content or redefine frontmatter token values in prose.
