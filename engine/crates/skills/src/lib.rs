// Derived from pbakaus/impeccable@c28cabf, modified
//! uie-skills: `uie help|install|link|update|check` and the
//! legacy `uie skills <verb>` namespace, ported from
//! `cli/bin/commands/skills.mjs` (plus the slice of `cli/lib/impeccable-config.mjs`
//! it imports).
//!
//! Deliberate departures from the original JS behavior:
//!
//! 1. Nothing is downloaded: `install`, `update` and `check` read the skill
//!    bundle from `UIE_BUNDLE_PATH` (a directory or zip), `help` prints
//!    compiled-in usage, and no engine binary is fetched. After a skill
//!    directory is written, the launcher's and any staged binary's executable
//!    bit is repaired. See `bundle` and `engine_binary`.
//! 2. Hook manifests are rewritten to invoke the launcher
//!    (`"<skill>/scripts/uie" hook`, `uie.cmd` in the Codex
//!    `commandWindows` sibling) instead of `node "<skill>/scripts/hook.mjs"`.
//!    The command forms match what `uie hooks on`
//!    (`uie_hook::admin`) writes, and both paths recognize a manifest
//!    entry as ours through `uie_context::hook_markers`, so the two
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

use uie_common::Io;

// How a verb leaves: moved to uie-common with the prompts, so the account crate draws with them too.
pub use uie_common::flow::{Flow, R};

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
