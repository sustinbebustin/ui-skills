# Menus

A menu is a few commands run in order to get one job done. Run each step as its own `/ui:design` command, or describe the whole job in one sentence and let the router plan the steps.

## A landing page from nothing

You have a product and no page yet.

```prompt
/ui:design build a landing page for my product
```

1. `init` Say who the product is for and what it does. Once per project.
2. `shape` Plan the page: a short interview, then a brief you confirm.
3. `critique` Once the page is built, score it the way a design director would.
4. `polish` Fix the rough edges and missing states the critique found.
5. `find` Find the few places where motion would help.
6. `motion:animate` Build those animations, one at a time.

## Give an existing app a proper look

The app works, but it looks like nobody designed it.

```prompt
/ui:design make the dashboard look designed
```

1. `document` Record the look you have in DESIGN.md, so every pass matches it.
2. `critique` Find the biggest problems first.
3. `typeset` Fix the type: hierarchy, sizes and line breaks.
4. `layout` Fix spacing, grouping and reading order.
5. `colorize` Add colour where it carries meaning.
6. `polish` A final pass over everything the others touched.

## Get a page ready to ship

The design is done; now make it hold up in production.

```prompt
/ui:design get the checkout page ready to ship
```

1. `interface:audit` Check accessibility, performance and responsive behaviour.
2. `break` Throw worst-case data at it and see what fails.
3. `harden` Fix long text, errors, slow networks and empty states.
4. `clarify` Rewrite labels and error messages so people know what to do.
5. `polish` The last pass before shipping.

## Calm down a cluttered screen

Too many things compete for attention.

```prompt
/ui:design the settings page is too busy, simplify it
```

1. `distill` Strip it down to what people need, with one main action.
2. `quieter` Tone down what is still too loud.
3. `layout` Regroup what is left so it reads in order.
4. `clarify` Tighten the labels that remain.

## Make a web app feel native on a phone

It works on mobile, but it feels like a website.

```prompt
/ui:design make the app feel native on phones
```

1. `interface:adapt` Rework the layout for small screens and touch.
2. `mobile` Remove the tells that give a website away on a phone.
3. `gestures` Make swipes and sheets follow the finger.
4. `layout-shift` Stop content from jumping while it loads.

## Borrow the taste of a site you admire

You like how another site looks and want your page to feel that way.

```prompt
/ui:design capture the style of https://example.com and use it here
```

1. `extract-taste` Capture its style as measured values, rules and rebuilt pieces.
2. `refine-taste` Bring the capture closer to the source, or steer it your way.
3. `document` Write that style into your DESIGN.md.
4. `polish` Bring your existing pages in line with it.

## Try directions before you commit

You are not sure what a piece of UI should look like.

```prompt
/ui:design show me three versions of the pricing table
```

1. `prototype` Build working versions behind a picker and flip between them.
2. `live` Or pick the element on your running page and compare variants in place.
3. `polish` Finish the version you chose.

## Motion that feels right

Animations feel slow, jumpy or random.

```prompt
/ui:design the menus and dialogs feel janky, fix the motion
```

1. `motion:review` Review the motion you have against a strict bar.
2. `remove` Delete the animation that only slows people down.
3. `interrupt` Fix animations that jump when someone changes their mind.
4. `choreograph` Time the elements that move together as one gesture.
5. `motion:performance` Find and fix dropped frames.

## Teach it your taste

You keep correcting the same things.

```prompt
/ui:design remember the corrections I made today
```

1. `learn-taste` Turn this session's corrections into DESIGN.md rules, each with its reason.
2. `extract` Move the repeated pieces into your shared components and tokens.
