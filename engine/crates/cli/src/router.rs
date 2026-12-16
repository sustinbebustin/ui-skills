use crate::font_render;
use crate::VERSION;
use impeccable_common::Io;

/// Build-time composition of native scan hooks.
pub type InstalledPack =
    impeccable_core::rule_pack::RulePackSet<dyn impeccable_html::StaticRulePack>;

/// `critique-storage write --json` and `audit-storage write --json`: the verb prints the saved
/// path (or the reports-off line), and this router turns it into one JSON object.
fn wraps_report_json(args: &[String]) -> bool {
    matches!(args.first().map(String::as_str), Some("critique-storage" | "audit-storage"))
        && args.get(1).is_some_and(|a| a == "write")
        && args.iter().any(|a| matches!(a.as_str(), "--json" | "-json"))
}

/// Route a CLI invocation using this build's hooks. Callers own stream flushing
/// and process exit; registry registration is process-wide and idempotent.
pub fn run(args: &[String], io: &mut Io, pack: InstalledPack) -> i32 {
    if !wraps_report_json(args) {
        return run_inner(args, io, pack);
    }
    let (mut capture, cap) = Io::captured("", io.cwd.clone(), io.env.clone());
    std::mem::swap(&mut io.stdout, &mut capture.stdout);
    let code = run_inner(args, io, pack);
    std::mem::swap(&mut io.stdout, &mut capture.stdout);
    let out = cap.stdout.borrow();
    let value = serde_json::from_slice::<serde_json::Value>(&out).or_else(|e| {
        if code != 0 {
            return Err(e);
        }
        let text = String::from_utf8_lossy(&out);
        let text = text.trim();
        // Reports off writes no file: say so, never as a path a script would read.
        Ok(match text.strip_prefix("REPORTS OFF:") {
            Some(_) => serde_json::json!({"saved": false, "reportsOff": true, "message": text}),
            None => serde_json::json!({"path": text}),
        })
    });
    match value {
        Ok(value) => io.out(&format!("{}\n", serde_json::to_string_pretty(&value).unwrap())),
        Err(_) => io.out(&String::from_utf8_lossy(&out)),
    }
    code
}

fn run_inner(args: &[String], io: &mut Io, pack: InstalledPack) -> i32 {
    pack.install();
    let html = impeccable_html::StaticHtmlEngine {
        static_rule_pack: pack.static_rule_pack,
    };
    let engines = impeccable_detect::Engines {
        html: &html,
        url: Some(url_engine()),
    };
    // cli/bin/cli.js dispatch: help / version / detect / ignores / skills verbs
    let Some(verb) = args.first().map(String::as_str) else {
        io.out(impeccable_detect::ROOT_USAGE);
        return 0;
    };
    let rest = &args[1..];
    crate::engine_cleanup::consolidate_once(io, verb, rest);
    match verb {
        "--help" | "-h" => {
            io.out(impeccable_detect::ROOT_USAGE);
            0
        }
        "--version" | "-v" => {
            // The installed skill's version, the number `npx impeccable update` moves;
            // the npm shim answers --version itself, so this reaches direct runs only.
            let cwd = io.cwd.to_string_lossy().into_owned();
            let version = impeccable_context::context_cli::installed_skill_version(&io.env, &cwd)
                .unwrap_or_else(|| format!("{VERSION}+engine"));
            io.out(&format!("{version}\n"));
            0
        }
        // Launcher handshake: a cheap discriminator so the launchers can tell
        // this engine apart from the retired 3.x npm CLI (which answers any
        // unknown verb with `Unknown command`, exit 1) before exec'ing a
        // candidate found on PATH or in the unversioned user cache. Kept out
        // of --help on purpose; not part of the user-facing contract.
        "engine-probe" => {
            io.out(&format!("impeccable-engine {VERSION}\n"));
            0
        }
        "motion-capture" => impeccable_browser::motion::run(rest, io),
        "detect" => detect(rest, io, &engines, pack.rule_pack),
        "ignores" | "ignore" => impeccable_detect::run_ignores(rest, io),
        "skills" => {
            let code = impeccable_skills::run(rest, io);
            if code == 0 && matches!(rest.first().map(String::as_str), Some("install" | "update")) {
                crate::hook_trust::after_install(&rest[1..], io);
                crate::engine_cleanup::consolidate_force(io, &rest[1..]);
                if rest.first().map(String::as_str) == Some("update") {
                    crate::engine_cleanup::warn_stale_path_binaries(&rest[1..], io);
                }
            }
            code
        }
        "agents" => impeccable_agents::run(rest, io),
        "install" => {
            let code = impeccable_skills::run(args, io);
            if code == 0 {
                crate::hook_trust::after_install(rest, io);
                crate::engine_cleanup::consolidate_force(io, rest);
            }
            code
        }
        "update" => {
            let code = impeccable_skills::run(args, io);
            if code == 0 {
                crate::hook_trust::after_install(rest, io);
                crate::engine_cleanup::consolidate_force(io, rest);
                crate::engine_cleanup::warn_stale_path_binaries(rest, io);
            }
            code
        }
        "help" | "link" | "check" => impeccable_skills::run(args, io),
        // skill scripts
        "context" => impeccable_hook::run_context(rest, io),
        "pin" => impeccable_context::run_pin(rest, io),
        "detect-csp" => impeccable_context::run_detect_csp(rest, io),
        "palette" => impeccable_context::run_palette(rest, io),
        "surface-brief" => impeccable_context::run_surface_brief(rest, io),
        "critique-storage" => impeccable_context::run_critique_storage(rest, io),
        "audit-storage" => impeccable_context::run_audit_storage(rest, io),
        "embed-prompt" => impeccable_context::run_embed_prompt(rest, io),
        "signals" | "context-signals" => impeccable_context::run_signals(rest, io),
        "doctor" => {
            let stale: Vec<(String, String)> = if rest.iter().any(|a| a == "--help" || a == "-h") {
                Vec::new()
            } else {
                crate::engine_cleanup::find_stale_path_binaries_cached(io)
                    .into_iter()
                    .map(|b| (b.path.display().to_string(), b.version))
                    .collect()
            };
            impeccable_context::doctor::run_with_stale_binaries(rest, io, &stale, VERSION)
        }
        "design-compact" => impeccable_context::run_design_compact(rest, io),
        "design-lookup" => impeccable_context::run_design_lookup(rest, io),
        "font-fetch" => impeccable_context::run_font_fetch(rest, io),
        "concept-seed" => impeccable_context::run_concept_seed(rest, io),
        "generate-image" => impeccable_context::run_generate_image(rest, io),
        "serve-question" => impeccable_context::run_serve_question(rest, io),
        "component-review" => impeccable_context::component_review::run_with_capturer(
            rest,
            io,
            Some(&mut crate::component_capture::NativeComponentCapturer),
        ),
        // comp-fidelity verbs (crates/comp-verbs over crates/comp)
        "first-viewport" => crate::first_viewport::run(rest, io),
        "shot" => crate::shot::run(rest, io),
        "measure" => crate::measure::run(rest, io),
        "comp-spec" => impeccable_comp_verbs::run_comp_spec(rest, io),
        "comp-diff" => impeccable_comp_verbs::run_comp_diff(rest, io),
        "font-match" => {
            let mut renderer = font_render::CdpFontRenderer::from_process_env();
            impeccable_comp_verbs::run_font_match(rest, io, &mut renderer)
        }
        "capture-server" => match crate::capture_service::serve(rest) {
            Ok(()) => 0,
            Err(e) => {
                io.err(&format!("Native capture service: {e}\n"));
                1
            }
        },
        "build-phase" => {
            // Inject the organic-clip-path CSS scanner (a rule that lives in the
            // closed `core` crate) so comp-verbs stays core-free.
            let organic = |html: &str| -> Vec<(Option<String>, String)> {
                impeccable_core::checks::css_scan::scan_css_text_for_organic_clip_path(html)
                    .into_iter()
                    .map(|f| (f.selector, f.snippet))
                    .collect()
            };
            match crate::capture_service::RemoteEntryRenderer::from_env(&io.env) {
                Ok(Some(renderer)) => impeccable_comp_verbs::build_phase::run_with_renderer(
                    rest,
                    io,
                    &organic,
                    Some(&renderer),
                ),
                Ok(None) => {
                    let renderer = crate::reviewed_entry::ReviewedEntryRenderer::local(
                        &io.cwd,
                        io.home().as_deref(),
                    );
                    impeccable_comp_verbs::build_phase::run_with_renderer(
                        rest,
                        io,
                        &organic,
                        Some(&renderer),
                    )
                }
                Err(e) => {
                    io.err(&format!("Native capture service: {e}\n"));
                    1
                }
            }
        }
        "hook" => impeccable_hook::run_hook_with_pack(rest, io, engines.html, pack.rule_pack),
        "hook-before-edit" => {
            impeccable_hook::run_hook_before_edit_with_pack(rest, io, engines.html, pack.rule_pack)
        }
        "hooks" | "hook-admin" => match rest.split_first() {
            Some((sub, more)) if sub == "trust" => crate::hook_trust::run_hooks_trust(more, io),
            _ => impeccable_hook::run_hook_admin(rest, io),
        },
        v if v.starts_with("live") => impeccable_live::run(v, rest, io),
        // `npx impeccable src/` shorthand: a path-shaped, flag, URL, or existing
        // first arg is a detect target (cli.js looksLikeDetectTarget).
        v if impeccable_detect::looks_like_detect_target(v, &io.cwd.to_string_lossy()) => {
            detect(args, io, &engines, pack.rule_pack)
        }
        "init" => {
            io.err(impeccable_detect::INIT_MESSAGE);
            1
        }
        other => {
            io.err(&format!(
                "Unknown command: \"{other}\"\n\nTo see a list of supported commands, run:\n  impeccable --help\n"
            ));
            1
        }
    }
}

/// `detect`, or `detect --fix` through the distill crate.
fn detect(
    args: &[String],
    io: &mut Io,
    engines: &impeccable_detect::Engines,
    rule_pack: Option<&'static dyn impeccable_core::rule_pack::RulePack>,
) -> i32 {
    let wants_help = args.iter().any(|a| a == "--help");
    if !wants_help {
        if args.iter().any(|a| a == "--fix") {
            return impeccable_distill::run_detect_fix(args, io);
        }
        if args.iter().any(|a| a == "--write") {
            io.err("Error: --write requires --fix\n");
            return 1;
        }
        if args
            .iter()
            .any(|a| a == "--rule" || a.starts_with("--rule="))
        {
            io.err("Error: --rule requires --fix\n");
            return 1;
        }
    }
    impeccable_detect::cli::run_detect_with_pack(args, io, engines, rule_pack)
}

// --- browser engine (crates/browser) -------------------------------------
/// The URL engine, built once from the process environment (browser
/// discovery reads `IMPECCABLE_BROWSER` / `PUPPETEER_EXECUTABLE_PATH` /
/// `CHROME_PATH`, sandbox flags read `CI`).
fn url_engine() -> &'static impeccable_browser::BrowserEngine {
    static ENGINE: std::sync::OnceLock<impeccable_browser::BrowserEngine> =
        std::sync::OnceLock::new();
    ENGINE.get_or_init(impeccable_browser::BrowserEngine::from_process_env)
}
// -------------------------------------------------------------------------

#[cfg(test)]
mod report_json_tests {
    use super::*;

    fn temp_home(name: &str) -> std::path::PathBuf {
        let home = std::env::temp_dir().join(format!("impeccable-router-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&home);
        std::fs::create_dir_all(&home).unwrap();
        home
    }

    #[test]
    fn report_json_with_reports_off_names_no_path() {
        let root = temp_home("reports-off");
        std::fs::create_dir_all(root.join(".impeccable")).unwrap();
        std::fs::write(root.join(".impeccable/config.json"), r#"{"reports":{"enabled":false}}"#).unwrap();
        std::fs::write(root.join("body.md"), "Report").unwrap();
        let env = std::collections::HashMap::from([
            ("IMPECCABLE_HOME".to_string(), root.to_string_lossy().into_owned()),
            ("IMPECCABLE_CRITIQUE_META".to_string(), r#"{"target":"Home","total_score":24,"max_score":40,"p0_count":0,"p1_count":0}"#.to_string()),
        ]);
        let (mut io, cap) = Io::captured("", root.clone(), env);
        let body = root.join("body.md").to_string_lossy().into_owned();
        let args = ["critique-storage", "write", "home", body.as_str(), "--json"].map(str::to_owned);
        assert_eq!(run(&args, &mut io, InstalledPack::NONE), 0);
        let output: serde_json::Value = serde_json::from_slice(&cap.stdout.borrow()).unwrap();
        assert_eq!(output["reportsOff"], true, "{output}");
        assert!(output.get("path").is_none(), "{output}");
        std::fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn only_report_writes_are_wrapped() {
        let args = |a: &[&str]| a.iter().map(|s| s.to_string()).collect::<Vec<_>>();
        for verb in ["live-poll", "live-server", "live-accept", "serve-question", "detect", "hook"] {
            assert!(!wraps_report_json(&args(&[verb, "--json"])), "{verb}");
        }
        assert!(!wraps_report_json(&args(&["critique-storage", "write", "home", "body.md"])));
        assert!(!wraps_report_json(&args(&["critique-storage", "list", "--json"])));
        assert!(wraps_report_json(&args(&["critique-storage", "write", "home", "body.md", "--json"])));
        assert!(wraps_report_json(&args(&["audit-storage", "write", "home", "body.md", "-json"])));
    }

    #[test]
    fn report_json_names_the_saved_path() {
        let home = temp_home("report-json");
        let body = home.join("body.md");
        std::fs::write(&body, "Report").unwrap();
        for verb in ["critique-storage", "audit-storage"] {
            let env = std::collections::HashMap::from([
                ("IMPECCABLE_HOME".to_string(), home.to_string_lossy().into_owned()),
            ]);
            let (mut io, cap) = Io::captured("", home.clone(), env);
            let args = [verb, "write", "home", body.to_str().unwrap(), "--json"].map(str::to_owned);
            assert_eq!(run(&args, &mut io, InstalledPack::NONE), 0);
            let value: serde_json::Value = serde_json::from_slice(&cap.stdout.borrow()).unwrap();
            assert!(std::path::Path::new(value["path"].as_str().unwrap()).is_file());
            assert_eq!(value.as_object().unwrap().len(), 1);
            assert!(cap.stderr.borrow().is_empty());
        }
        std::fs::remove_dir_all(home).unwrap();
    }
}
