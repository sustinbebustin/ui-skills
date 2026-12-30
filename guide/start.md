Type `/ui:design` and then a command and what to work on, or just describe what you want. The router picks the skill, splits a plain request into the right commands and runs them in order.

```
/ui:design polish the checkout page
/ui:design the account menu pops in and out, make it feel smoother
```

With no argument, `/ui:design` reads your project and suggests the two or three most useful next commands. Each skill also runs on its own as `/ui:<skill> <command>`, and Claude loads the right skill by itself when a request fits it.

## Before you start

- Run `/ui:design init` once per project. It writes PRODUCT.md (who the product is for and what it must do), which every design command reads.
- Run `/ui:design document` to record the existing look in DESIGN.md, so later work matches it.
- The design engine `uie` checks your edits as you work. Install it once from a ui-skills checkout: `cargo build --release -p uie --manifest-path engine/Cargo.toml`, then `install -D engine/target/release/uie ~/.uie/bin/uie`.
