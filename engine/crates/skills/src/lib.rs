//! impeccable-skills: `impeccable help|install|link|update|check` and the
//! legacy `impeccable skills <verb>` namespace, ported from
//! `cli/bin/commands/skills.mjs` (plus the slice of `cli/lib/impeccable-config.mjs`
//! it imports).
//!
//! Deliberate departures from the original JS behavior:
//!
//! 1. Nothing is downloaded: `install`, `update` and `check` read the skill
//!    bundle from `IMPECCABLE_BUNDLE_PATH` (a directory or zip), `help` prints
//!    compiled-in usage, and no engine binary is fetched. After a skill
//!    directory is written, the launcher's and any staged binary's executable
//!    bit is repaired. See `bundle` and `engine_binary`.
//! 2. Hook manifests are rewritten to invoke the launcher
//!    (`"<skill>/scripts/impeccable" hook`, `impeccable.cmd` in the Codex
//!    `commandWindows` sibling) instead of `node "<skill>/scripts/hook.mjs"`.
//!    The command forms match what `impeccable hooks on`
//!    (`impeccable_hook::admin`) writes, and both paths recognize a manifest
//!    entry as ours through `impeccable_context::hook_markers`, so the two
//!    never drift on detection. See `hook_manifest`.
//!
//! Everything else (messages, exit codes, flags, prompts, file layout)
//! follows the JS byte for byte.

pub mod bundle;
pub mod commands;
pub mod engine_binary;
pub mod hook_manifest;
pub mod prompt;
pub mod providers;
pub mod util;

use impeccable_common::Io;

// How a verb leaves: moved to impeccable-common with the prompts, so the account crate draws with them too.
pub use impeccable_common::flow::{Flow, R};

/// JS: skills.mjs#run, wrapped in cli.js's `main().catch(...)`.
pub fn run(args: &[String], io: &mut Io) -> i32 {
    match commands::run(args, io) {
        Ok(()) => 0,
        Err(Flow::Exit(code)) => code,
        Err(Flow::Abort) => {
            io.out("\nAborted.\n");
            130
        }
        Err(Flow::Throw(msg)) => {
            io.err(&format!("{msg}\n"));
            1
        }
    }
}
