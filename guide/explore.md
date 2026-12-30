Try UI directions before you commit to one. These commands build something to look at and compare: working variants behind a picker, variants swapped into your running page, a canvas you can pan and zoom, or a reference's style rebuilt as real pieces. They present options and you pick. To review or polish finished UI, use the interface skill.

## prototype

Build several working versions of one piece of UI and flip between them with a picker before choosing one.

```prompt
/ui:design prototype a toast for failed payments
/ui:explore prototype the pricing card x5
```

Related: live, canvas, interface:shape

### How it works

- Handles one piece of UI per run. It reads your stack, tokens and the place the piece will live, then names three directions that differ in a real way, such as layout, density or motion. Add `x5` for five, the maximum.
- Puts them on a separate prototype page in your app, or in a single HTML file when there is no project. Production code stays untouched while you explore.
- A dark pill at the bottom of the page lists the variants by name and shows one at a time, full size, in realistic surroundings. Click a name, or press the number keys or left and right arrows to switch and `R` to replay motion.
- You get a table of when each variant is the right choice and what it costs, and then it waits for you.
- Say `keep <variant>` to move the winner into your code and delete the prototype page, or `riff <variant>` for a new set around that direction.

### Check the result

- Each variant works, with real interactions and believable content, and differs in more than color or wording.
- After you keep one, it works in its real location and nothing in your code imports the prototype page.

## live

Pick elements on your running page, ask for a change, and compare variants in place in the browser.

```prompt
/ui:design live on the dashboard page
/ui:explore live src/pages/Pricing.tsx
```

Related: generate, prototype, interface:polish

### How it works

- Needs a local dev server with hot reload running in your checkout, or a static HTML file. It does not work on production sites or native apps.
- Adds an overlay to the page in your browser. Click any element, choose an action or say what to change, optionally mark up the page with comments and strokes, and press Go.
- Variants, three by default, appear in place of the element. Step through them in the floating bar, adjust the Tune knobs when a variant has them, then Accept one or Discard them all.
- Accepting writes the chosen variant into your source and cleans up the temporary markup. Variants stay within your existing look unless you ask for a redesign.
- On first use it may need a small setup file, `.design/live/config.json`. If your content security policy blocks the overlay, it asks before adding a development-only exception. Click Exit or say stop to end the session.

### Check the result

- After Accept and cleanup, reload the page: the element matches the variant you chose.
- The diff shows normal source and styles in your project, with no leftover variant markers.
- After Discard, the original element is back.

## generate

Get live variants of one element you name, without selecting it in the browser yourself.

```prompt
/ui:design generate 3 bolder variants of the pricing cards
/ui:explore generate 4 calmer versions of the hero heading
```

Related: live, interface:bolder, interface:quieter

### How it works

- Needs a local dev server. It uses the one you have running, or starts your dev script if it finds none. Web only: for a native app it offers to change the source with `bolder` or `quieter` instead.
- Reads three things from your request: how many variants (three by default, up to eight), the direction (such as bolder, simpler, color or layout) and the element. If you give no direction, it asks.
- Opens the page, selects the element and starts the variants for you, then waits for your choice.
- In the browser, step through them with the arrows in the floating bar, adjust the Tune knobs if there are any, and Accept the one to keep or Discard them all.
- After you choose, it finishes any cleanup and closes live mode. It leaves your dev server running.

### Check the result

- The variants are of the element you named, in the number and direction you asked for.
- After Accept, the page reloads into the chosen design and the overlay is gone.

## canvas

Build a pan-and-zoom workspace in your project where ideas sit side by side as live, named previews you change by asking.

```prompt
/ui:design canvas for three layouts of the project card
/ui:explore canvas to compare checkout summary ideas
```

Related: component-canvas, prototype

### How it works

- Builds the canvas with your framework, components, tokens and themes, or extends an existing one. It asks before adding dependencies or touching shared code.
- Each preview is live: you can click, type and scroll in it. Drag empty space to pan, pinch or Ctrl/Cmd-scroll to zoom, and use the handle beside a name to move a preview. Fit-all and reset buttons bring you back.
- Click a preview's name to copy it, then use it in your next request. "Try another version of Pricing card, compact" adds a new preview and keeps the original. "Change this version" edits it in place.
- Previews use sample data, so nothing makes real requests or writes. Experiments stay on the canvas until you ask to move one into production.
- Your layout and view are saved in the browser. Text you type into previews is not.

### Check the result

- Every preview has a readable name, responds to input, and stays where you put it after a reload.
- The diff leaves your production components unchanged.
- The closing report says which checks ran and what was not tested.

## component-canvas

Lay out your existing components, with their variants and states, on one pan-and-zoom page.

```prompt
/ui:design component-canvas for the button, input and select
/ui:explore component-canvas src/components/ui/dialog.tsx
```

Related: canvas, design-system:extract

### How it works

- Reads each component's public API and shows every supported named variant and useful state for the components you asked for. It does not invent variants.
- Groups examples in titled, dashed outlines and compares one thing at a time: a size comparison keeps the same style, text and data.
- Components behave as they do in your app. Pan and zoom to look around, use the fit and reset buttons to find your way back, and switch between light and dark if your project supports both.
- Groups stay in place and cannot be dragged. Use `canvas` for a layout you can rearrange.
- Wraps your components without changing their source, and uses sample data instead of live services.

### Check the result

- The variants on the page match what each component supports, and the report lists any it left out and why.
- The diff shows no changes to component source.
- Hover, focus, typing and menus work inside the examples.

## extract-taste

Capture the style of a site, image, video or app as a canvas of measured values, short rules and rebuilt pieces you can build from.

```prompt
/ui:design extract-taste https://example.com
/ui:explore extract-taste references/poster.png
```

Related: refine-taste, design-system:document

### How it works

- Measures the source: colors, fonts, type sizes, spacing, borders and, where it moves, timing. This uses Node and a Chromium browser. Without them it still works and tells you which values were read by eye.
- Opens a canvas in your browser, saved at `.design/taste/<source>/index.html`, with 6 to 14 pieces you can pan, zoom and move.
- The pieces always include the palette, the fonts, the type scale, the source's most memorable moment, and one application of the style to something the source does not have.
- The top of the file holds reusable color, type and shape values, plus three to six one-line rules with exact numbers.
- Rebuilds everything with original words and drawn pictures. The source's own image appears once, for comparison, and is kept out of git.

### Check the result

- Put a piece beside the same part of the source: apart from the words, they should look the same.
- The application piece feels like the source without copying it.
- The report names any font swaps and anything it could not capture.

## refine-taste

Bring a captured taste canvas closer to its source, or steer it your way, one saved version at a time.

```prompt
/ui:design refine-taste .design/taste/example-com
/ui:explore refine-taste make the headings lighter in .design/taste/example-com
```

Related: extract-taste

### How it works

- Starts from a canvas made by `extract-taste` and opens it from a small server on your own machine.
- Comment on the canvas in the browser and press Send, or type feedback in chat. Each change becomes a new version, and it keeps listening for more.
- With no specific request, it compares each piece with the source and fixes the clearest differences, up to three versions per run.
- A change applies to the whole style: the value, its rule and every piece that uses it.
- Your choices are saved in `decisions.md` and hold in every later version, even where they differ from the source. Older versions are never changed.

### Check the result

- Step between versions with the arrows in the viewer. The pieces your request touched look different, and version 1 is still the original.
- `decisions.md` lists what you asked for, with its value and version.
