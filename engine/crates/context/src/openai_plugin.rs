// Derived from pbakaus/impeccable@c28cabf, modified
//! Paths and one-time hook-offer state for the ChatGPT / OpenAI marketplace
//! plugin (`dist/openai-plugin.zip`), whose Codex hooks `uie hooks
//! install-codex` stages and `decline-codex-offer` records.
//!
//! - Never prints environment variable values.
//! - Never reads or opens credential files (such as `auth.json`) or `config.toml` contents.

use std::path::Path;

use crate::jsp;
use crate::util::{homedir, safe_read, Env};

fn non_empty_env<'a>(env: &'a Env, key: &str) -> Option<&'a str> {
    env.get(key).map(|v| v.trim()).filter(|v| !v.is_empty())
}

fn is_ephemeral_or_root_home(home: &str) -> bool {
    let trimmed = home.trim().trim_end_matches(['/', '\\']);
    if trimmed.is_empty() {
        return true;
    }
    let lower = trimmed.to_ascii_lowercase();
    matches!(
        lower.as_str(),
        "/" | "/root" | "/tmp" | "/var/tmp" | "/nonexistent"
    ) || lower.starts_with("/tmp/")
        || lower.starts_with("/var/tmp/")
}

/// Resolve Codex's home directory (`$CODEX_HOME`, else `<home>/.codex`).
pub fn codex_home_dir(cwd: &str, env: &Env) -> Option<String> {
    if let Some(custom) = non_empty_env(env, "CODEX_HOME") {
        return Some(jsp::resolve(cwd, &[custom]));
    }
    let home = homedir(env);
    if is_ephemeral_or_root_home(&home) {
        return None;
    }
    Some(jsp::join(&[&home, ".codex"]))
}

/// Path to Codex's user-level hooks manifest (`$CODEX_HOME/hooks.json`).
pub fn codex_hooks_manifest_path(cwd: &str, env: &Env) -> Option<String> {
    codex_home_dir(cwd, env).map(|h| jsp::join(&[&h, "hooks.json"]))
}

/// Resolve uie's user home (`$UIE_HOME`, else `<home>/.uie`).
pub fn uie_home_dir(env: &Env) -> Option<String> {
    if let Some(custom) = non_empty_env(env, "UIE_HOME") {
        return Some(custom.to_string());
    }
    let home = homedir(env);
    if is_ephemeral_or_root_home(&home) {
        return None;
    }
    Some(jsp::join(&[&home, ".uie"]))
}

/// Where a "no" to the one-time Codex plugin hook install offer is stored.
pub fn codex_hooks_offer_state_path(env: &Env) -> Option<String> {
    uie_home_dir(env).map(|h| jsp::join(&[&h, "codex-plugin-hooks.json"]))
}

/// Root directory for the self-contained Codex plugin hook launcher staged by
/// `uie hooks install-codex`.
pub fn staged_codex_hooks_root(env: &Env) -> Option<String> {
    uie_home_dir(env).map(|h| jsp::join(&[&h, "codex-hooks"]))
}

/// Launcher path written into `$CODEX_HOME/hooks.json` by `hooks install-codex`.
/// Kept under `skills/uie/scripts/uie` so every existing hook
/// recognizer (`context`, `doctor`, `hooks status`, `hooks reset`) recognizes
/// it natively without creating a duplicate `$uie` skill folder.
pub fn staged_codex_hook_launcher_path(env: &Env) -> Option<String> {
    staged_codex_hooks_root(env).map(|r| {
        jsp::join(&[&r, "skills", "uie", "scripts", "uie"])
    })
}

pub fn offer_declined(env: &Env) -> bool {
    let Some(path) = codex_hooks_offer_state_path(env) else {
        return false;
    };
    let Some(raw) = safe_read(&path) else {
        return false;
    };
    let Ok(v) = serde_json::from_str::<serde_json::Value>(&raw) else {
        return false;
    };
    v.get("offer").and_then(|o| o.as_str()) == Some("declined")
}

pub fn record_offer_declined(env: &Env) -> Result<String, String> {
    let path = codex_hooks_offer_state_path(env)
        .ok_or_else(|| "Could not determine user home directory.".to_string())?;
    if let Some(parent) = Path::new(&path).parent() {
        std::fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }
    let body = serde_json::json!({ "offer": "declined" });
    std::fs::write(&path, format!("{}\n", serde_json::to_string_pretty(&body).unwrap()))
        .map_err(|e| e.to_string())?;
    Ok(path)
}

pub fn clear_offer_declined(env: &Env) {
    if let Some(path) = codex_hooks_offer_state_path(env) {
        let _ = std::fs::remove_file(path);
    }
}

/// Check whether `skill_dir` sits inside an OpenAI / Codex plugin bundle
/// (sibling `.codex-plugin/plugin.json` or `plugin.json` above `skills/`, or
/// cached under `/.codex/plugins/`).
pub fn is_openai_plugin_skill_dir(skill_dir: &str) -> bool {
    let skills = jsp::dirname(skill_dir);
    if jsp::basename(&skills) != "skills" {
        return false;
    }
    let plugin_root = jsp::dirname(&skills);
    if Path::new(&jsp::join(&[&plugin_root, ".codex-plugin", "plugin.json"])).is_file() {
        return true;
    }
    let root_manifest = jsp::join(&[&plugin_root, "plugin.json"]);
    if Path::new(&root_manifest).is_file() {
        if let Some(raw) = safe_read(&root_manifest) {
            if let Ok(v) = serde_json::from_str::<serde_json::Value>(&raw) {
                if v.get("skills").is_some()
                    || v.get("extensions")
                        .and_then(|e| e.get("com.openai"))
                        .is_some()
                {
                    return true;
                }
            }
        }
    }
    let norm = skill_dir.replace('\\', "/");
    norm.contains("/.codex/plugins/")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn decline_state_persists_and_clears() {
        let tmp = std::env::temp_dir().join(format!("imp-openai-decline-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&tmp);
        let mut env = Env::new();
        env.insert("UIE_HOME".into(), tmp.to_string_lossy().into_owned());
        assert!(!offer_declined(&env));
        record_offer_declined(&env).unwrap();
        assert!(offer_declined(&env));
        clear_offer_declined(&env);
        assert!(!offer_declined(&env));
        let _ = std::fs::remove_dir_all(&tmp);
    }
}
