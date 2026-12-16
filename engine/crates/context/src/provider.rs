// Derived from pbakaus/impeccable@c28cabf, modified
//! Provider identity and skill-directory resolution for the binary.
//!
//! The JS scripts learn their provider at build time (`lib/provider.mjs`,
//! rewritten per harness) and find `../reference/` and `../SKILL.md` relative
//! to their own file. One binary serves every harness, so both are resolved
//! at run time:
//!
//! - **Skill dir**: `UIE_SKILL_DIR` when set; otherwise walk up from the
//!   executable's path (the binary ships at `<skill>/scripts/bin/<target>/` or
//!   is launched via `<skill>/scripts/uie`) until a directory holding
//!   `reference/ios.md` is found. `None` when neither works (source checkouts
//!   running `target/debug/uie` need the env var).
//! - **Provider id**: `UIE_PROVIDER_ID` when set; otherwise derived from
//!   the skill dir's harness folder (`<root>/.codex/skills/uie` ->
//!   `codex`); otherwise `source`, exactly what the JS reads in a source
//!   checkout. The command prefix is `$` for `codex`, `/` for everything else.
//! - **Self command**: the text a directive prints where the JS printed
//!   `node <scripts>/<script>.mjs`. `UIE_SELF` when set (the launcher
//!   exports it), else the executable path. Printed as `<self> <verb>`.

use crate::jsp;
use crate::util::Env;

pub const SOURCE_PROVIDER: &str = "source";

/// The plugin skill most verbs route through (`/ui:design audit`).
pub const DESIGN_SKILL: &str = "ui:design";
/// The plugin skill that owns the DESIGN.md / PRODUCT.md verbs
/// (`document`, `init`, `teach`, `extract`).
pub const DESIGN_SYSTEM_SKILL: &str = "ui:design-system";

pub struct Provider {
    pub id: String,
    pub command_prefix: String,
    /// `<prefix>ui:design`
    pub command: String,
    /// `<prefix>ui:design-system`, for `document`, `init`, `teach` and `extract`.
    pub system_command: String,
    pub skill_dir: Option<String>,
    /// True when the skill runs from an OpenAI / ChatGPT plugin bundle
    /// (`.codex-plugin/plugin.json` or `plugin.json` beside `skills/`).
    pub is_openai_plugin: bool,
    /// How to spell this binary in printed commands
    /// (`uie_common::launcher::spell_self` of `self_raw`).
    pub self_cmd: String,
    /// The unquoted self path, for callers that quote it themselves.
    pub self_raw: String,
}

fn exe_path() -> Option<String> {
    let exe = std::env::current_exe().ok()?;
    Some(exe.to_string_lossy().into_owned())
}

fn find_skill_dir_from(start: &str) -> Option<String> {
    let mut dir = start.to_string();
    loop {
        if crate::util::exists(&jsp::join(&[&dir, "reference", "ios.md"])) {
            return Some(dir);
        }
        let parent = jsp::dirname(&dir);
        if parent == dir {
            return None;
        }
        dir = parent;
    }
}

fn provider_and_root_from_skill_dir(skill_dir: &str) -> Option<(&'static str, String)> {
    // Muse keeps custom skills at <home>/workspace/custom-skills/uie:
    // the folder is named `custom-skills`, not `skills`, and its parent is the
    // Muse workspace folder.
    let parent = jsp::dirname(skill_dir);
    if jsp::basename(&parent) == "custom-skills" && jsp::basename(&jsp::dirname(&parent)) == "workspace" {
        return Some(("muse", jsp::dirname(&jsp::dirname(&parent))));
    }
    // <root>/<harness>/skills/uie
    let skills = jsp::dirname(skill_dir);
    if jsp::basename(&skills) != "skills" {
        return None;
    }
    let harness_dir = jsp::dirname(&skills);
    let harness = jsp::basename(&harness_dir);
    if harness == "config" && jsp::basename(&jsp::dirname(&harness_dir)) == ".gemini" {
        return Some(("antigravity", jsp::dirname(&jsp::dirname(&harness_dir))));
    }
    if harness == "agent" && jsp::basename(&jsp::dirname(&harness_dir)) == ".pi" {
        return Some(("pi", jsp::dirname(&jsp::dirname(&harness_dir))));
    }
    let provider = match harness.as_str() {
        ".claude" => "claude-code",
        ".cursor" => "cursor",
        ".devin" => "devin",
        ".dsh" => "dsh",
        ".gemini" => "gemini",
        ".codex" => "codex",
        ".agents" => "agents",
        ".github" => "github",
        ".kiro" => "kiro",
        ".opencode" => "opencode",
        ".pi" => "pi",
        ".omp" => "omp",
        ".qoder" => "qoder",
        ".trae" => "trae",
        ".trae-cn" => "trae-cn",
        ".rovodev" => "rovo-dev",
        ".vibe" => "vibe",
        ".agent" => "antigravity",
        ".hermes" => "hermes",
        _ => return None,
    };
    Some((provider, jsp::dirname(&harness_dir)))
}

fn provider_from_skill_dir(skill_dir: &str) -> Option<&'static str> {
    provider_and_root_from_skill_dir(skill_dir).map(|(p, _)| p)
}

/// The install root (`<home>` or `<project>`) containing a known harness's
/// installed skill folder, or `None` for a source checkout or unknown layout.
pub fn install_root_from_skill_dir(skill_dir: &str) -> Option<String> {
    provider_and_root_from_skill_dir(skill_dir).map(|(_, root)| root)
}

pub fn detect(env: &Env, cwd: &str) -> Provider {
    let skill_dir = match env.get("UIE_SKILL_DIR").filter(|v| !v.trim().is_empty()) {
        Some(v) => Some(jsp::resolve(cwd, &[v.trim()])),
        None => exe_path().and_then(|p| find_skill_dir_from(&jsp::dirname(&p))),
    };
    let is_openai_plugin = skill_dir
        .as_deref()
        .is_some_and(crate::openai_plugin::is_openai_plugin_skill_dir);
    let id = match env.get("UIE_PROVIDER_ID").filter(|v| !v.trim().is_empty()) {
        Some(v) => v.trim().to_string(),
        None => skill_dir
            .as_deref()
            .and_then(provider_from_skill_dir)
            .or(if is_openai_plugin { Some("codex") } else { None })
            .unwrap_or(SOURCE_PROVIDER)
            .to_string(),
    };
    let command_prefix = match id.as_str() {
        "codex" => "$",
        "pi" => "/skill:",
        _ => "/",
    }
    .to_string();
    let command = format!("{command_prefix}{DESIGN_SKILL}");
    let system_command = format!("{command_prefix}{DESIGN_SYSTEM_SKILL}");
    let self_raw = match env.get("UIE_SELF").filter(|v| !v.trim().is_empty()) {
        Some(v) => v.trim().to_string(),
        None => exe_path().unwrap_or_else(|| "uie".to_string()),
    };
    let self_cmd = uie_common::launcher::spell_self(&self_raw);
    Provider { id, command_prefix, command, system_command, skill_dir, is_openai_plugin, self_cmd, self_raw }
}

impl Provider {
    /// `<skill>/reference/<name>.md`
    pub fn reference_path(&self, name: &str) -> Option<String> {
        self.skill_dir.as_ref().map(|d| jsp::join(&[d, "reference", &format!("{}.md", name)]))
    }
    /// `<skill>/SKILL.md`
    pub fn skill_md_path(&self) -> Option<String> {
        self.skill_dir.as_ref().map(|d| jsp::join(&[d, "SKILL.md"]))
    }
    /// The command a directive should print for a sibling verb, in place of
    /// `node <scripts>/<verb>.mjs`.
    pub fn verb_cmd(&self, verb: &str) -> String {
        format!("{} {}", self.self_cmd, verb)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn muse_skill_dir_resolves_to_muse() {
        let base = if cfg!(windows) { r"C:\Users\u" } else { "/home/u" };
        let dir = jsp::join(&[base, "workspace", "custom-skills", "uie"]);
        assert_eq!(provider_from_skill_dir(&dir), Some("muse"));
        // A `custom-skills` folder outside a Muse workspace is not Muse.
        let other = jsp::join(&[base, "custom-skills", "uie"]);
        assert_eq!(provider_from_skill_dir(&other), None);
    }

    fn with_self(value: &str) -> Provider {
        let env: Env = [("UIE_SELF".to_string(), value.to_string())].into_iter().collect();
        detect(&env, "/project")
    }

    #[test]
    fn spaced_cmd_launcher_prints_with_the_call_operator() {
        // PowerShell rejects `"<path>" <verb>` and splits an unquoted spaced
        // path; `& "<path>" <verb>` runs (#744). The raw path stays available
        // for callers that quote it themselves.
        let p = with_self(r"C:\Users\A B\skill\scripts\uie.cmd");
        assert_eq!(p.verb_cmd("context"), r"& 'C:\Users\A B\skill\scripts\uie.cmd' context");
        assert_eq!(p.self_raw, r"C:\Users\A B\skill\scripts\uie.cmd");
    }

    #[test]
    fn other_spellings_are_unchanged() {
        for value in [r"C:\skill\scripts\uie.cmd", "/Users/a b/skill/scripts/uie", "npx uie"] {
            let p = with_self(value);
            assert_eq!(p.self_cmd, value);
            assert_eq!(p.self_raw, value);
        }
    }

    #[test]
    fn pi_skill_dirs_use_skill_command_prefix() {
        let base = if cfg!(windows) { r"C:\Users\u" } else { "/home/u" };
        for dir in [
            jsp::join(&[base, ".pi", "skills", "uie"]),
            jsp::join(&[base, ".pi", "agent", "skills", "uie"]),
        ] {
            assert_eq!(provider_from_skill_dir(&dir), Some("pi"), "{dir}");
            let env: Env = [("UIE_SKILL_DIR".to_string(), dir)].into_iter().collect();
            let p = detect(&env, base);
            assert_eq!(p.id, "pi");
            assert_eq!(p.command_prefix, "/skill:");
            assert_eq!(p.command, "/skill:ui:design");
        }
    }
}
