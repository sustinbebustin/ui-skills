//! JS: concept-seed.mjs -> `impeccable concept-seed`

use crate::catalog::*;
use crate::context::load_context;
use crate::jsp;
use crate::roll_selection::*;
use crate::seed_text as t;
use crate::seed_ledger::Ledger;
use crate::target_args::TargetOptions;
use crate::util::Env;
use impeccable_common::Io;
use serde_json::Value;
use sha2::{Digest, Sha256};

fn fill(tpl: &str, pairs: &[(&str, &str)]) -> String {
    let mut s = tpl.to_string();
    for (k, v) in pairs {
        s = s.replace(&format!("@@{}@@", k), v);
    }
    s
}

/// The mode file that carries a seed mode's rules: experience shares persuade's.
pub fn mode_rules_file(mode: &str) -> &'static str {
    match mode {
        "operate" => "mode-operate",
        "read" => "mode-read",
        _ => "mode-persuade",
    }
}

/// A level-2 section's body, verbatim: every line after `## <name>` up to the
/// next `## ` heading or EOF, trimmed of leading and trailing blank lines.
/// `None` when the heading is absent or the body is empty. CRLF tolerant.
pub fn extract_section(text: &str, name: &str) -> Option<String> {
    let text = text.replace("\r\n", "\n");
    let heading = format!("## {}", name);
    let mut lines = text.split('\n');
    lines.by_ref().find(|l| l.trim_end() == heading)?;
    let body: Vec<&str> = lines.take_while(|l| !l.starts_with("## ")).collect();
    let start = body.iter().position(|l| !l.trim().is_empty())?;
    let end = body.iter().rposition(|l| !l.trim().is_empty())?;
    Some(body[start..=end].join("\n"))
}

/// Whether a surface of this mode builds in code by default. Image comps of
/// working screens and documents rate below their code-led builds, so those
/// modes are code-led whatever build path the project recorded.
pub fn code_led_mode(mode: &str) -> bool {
    matches!(mode, "operate" | "read")
}

/// The MODE RULES block for `mode`, or the one-line fallback naming the file
/// when it cannot be read or lacks a section. Never fails the roll.
pub fn mode_rules_block(env: &Env, cwd: &str, mode: &str) -> String {
    let file = mode_rules_file(mode);
    let path = crate::provider::detect(env, cwd).reference_path(file);
    let shown = path.clone().unwrap_or_else(|| format!("reference/{}.md", file));
    let sections = path
        .as_deref()
        .and_then(crate::util::safe_read)
        .and_then(|text| Some((extract_section(&text, "Directions")?, extract_section(&text, "Comps")?)));
    match sections {
        Some((directions, comps)) => fill(t::MODE_RULES_BLOCK, &[("MODE", mode), ("PATH", &shown), ("DIRECTIONS", &directions), ("COMPS", &comps)]),
        None => fill(t::MODE_RULES_UNAVAILABLE, &[("PATH", &shown)]),
    }
}

/// The PRESENTATION block printed after every roll: new-work.md's decision
/// round, condensed. `build_path` is the recorded default and its file.
pub fn presentation_block(env: &Env, cwd: &str, scope: &str, reroll: usize, degraded: bool, register: Option<&str>, mode: Option<&str>, build_path: Option<&(String, String)>) -> String {
    let provider = crate::provider::detect(env, cwd);
    let sq = provider.verb_cmd("serve-question");
    let present = fill(if reroll > 0 { t::PRESENT_REROLL } else { t::PRESENT_FIRST }, &[("SQ", &sq)]);
    // Operate and Read surfaces build in code whatever the project records;
    // the recorded default governs Persuade and Experience.
    let mode_code = mode.filter(|m| code_led_mode(m));
    let code_led = mode_code.is_some() || build_path.map(|(v, _)| v == "code").unwrap_or(false);
    // A degraded roll is one text-only card, except the safer register,
    // whose lineup of grounded candidates plus canon is a full hand.
    let single_card = degraded && register != Some("safer");
    let comps = match (scope, single_card, code_led) {
        ("direction", true, _) => t::COMPS_DIRECTION_DEGRADED,
        ("direction", false, true) => t::COMPS_DIRECTION_CODE,
        ("direction", false, false) => t::COMPS_DIRECTION,
        (_, _, true) => t::COMPS_SURFACE_CODE,
        _ => t::COMPS_SURFACE,
    };
    let build = match (mode_code, build_path) {
        (Some(m), recorded) => {
            let recorded = match recorded {
                Some((value, source)) if value != "code" => format!(" (the recorded default {} from {} governs Persuade and Experience surfaces)", value, source),
                _ => String::new(),
            };
            fill(t::BUILD_PATH_MODE, &[("MODE", m), ("RECORDED", &recorded)])
        }
        (None, Some((value, source))) => fill(t::BUILD_PATH_RECORDED, &[("VALUE", value), ("SOURCE", source)]),
        (None, None) => t::BUILD_PATH_NONE.to_string(),
    };
    // Comps generated up front come before the wait. A code-led round's comps
    // wait for the flip --wait reports, but its sketches are written right
    // after serving, before the wait; a single text card has neither.
    let when = if scope == "direction" && single_card { t::WAIT_NOW } else if code_led { t::WAIT_AFTER_SKETCHES } else { t::WAIT_AFTER_COMPS };
    let wait = fill(t::PRESENT_WAIT, &[("SQ", &sq), ("WHEN", when)]);
    // The ask step leads a first roll only: a re-roll follows answers already given.
    let ask = if reroll == 0 { vec![t::PRESENT_ASK_FIRST] } else { vec![] };
    let mut out = [&[t::PRESENTATION_HEADER][..], &ask, &[present.as_str(), comps, &wait, &build, t::PRESENT_FALLBACK]].concat().join("\n") + "\n";
    if !(scope == "direction" && single_card) && env.get("OPENAI_API_KEY").is_some_and(|v| !v.is_empty()) {
        let gen = provider.verb_cmd("generate-image");
        out.push_str(&fill(t::PRESENT_IMAGE_GEN, &[("GEN", &gen), ("MODEL", crate::generate_image::DEFAULT_MODEL)]));
        out.push('\n');
    }
    out
}

fn vs(v: &Value, key: &str) -> String {
    match v.get(key) {
        None => "undefined".to_string(),
        Some(Value::Null) => "null".to_string(),
        Some(Value::String(s)) => s.clone(),
        Some(other) => crate::critique_storage::js_string_value(other),
    }
}

/// JS: renderChallenger
fn render_challenger(concept: &Value, index: usize) -> String {
    let system: Vec<String> = concept
        .get("system")
        .and_then(|s| s.as_array())
        .map(|a| a.iter().map(|r| fill(t::RENDER_CHALLENGER_RULE, &[("RULE", &value_str(r))])).collect())
        .unwrap_or_default();
    let (id, images) = challenger_card(concept);
    let quality_bar = match &images {
        Some((board, hero)) => fill(t::QUALITY_BAR_IMAGES, &[("BOARD", board), ("HERO", hero)]),
        None => t::QUALITY_BAR_NONE.to_string(),
    };
    fill(
        t::RENDER_CHALLENGER,
        &[
            ("INDEX_PLUS_ONE", &(index + 1).to_string()),
            ("CONCEPT_FORM", &vs(concept, "form")),
            ("CONCEPT_ID", &id),
            ("CONCEPT_SPARK", &vs(concept, "spark")),
            ("SYSTEM", &system.join("\n")),
            ("CONCEPT_WEBLEVERAGE", &vs(concept, "webLeverage")),
            ("QUALITYBAR", &quality_bar),
        ],
    )
}

/// A dealt challenger's catalog id and, when its catalog entry names both
/// (`cardBoard`, `cardHero`), its two card images: the QUALITY BAR line
/// prints them and the roll record carries them, from this one place.
fn challenger_card(concept: &Value) -> (String, Option<(String, String)>) {
    let image = |k: &str| concept.get(k).filter(|v| crate::staleness::js_truthy(v)).map(value_str);
    (vs(concept, "id"), image("cardBoard").zip(image("cardHero")))
}

fn value_str(v: &Value) -> String {
    match v {
        Value::String(s) => s.clone(),
        Value::Null => "null".to_string(),
        other => crate::critique_storage::js_string_value(other),
    }
}

/// JS: renderComposition
fn render_composition(c: &Value, index: Option<usize>) -> String {
    let grammar: Vec<String> = c
        .get("grammar")
        .and_then(|s| s.as_array())
        .map(|a| a.iter().map(|r| fill(t::RENDER_COMPOSITION_RULE, &[("RULE", &value_str(r))])).collect())
        .unwrap_or_default();
    fill(
        t::RENDER_COMPOSITION,
        &[
            ("COMP_INDEX_PREFIX", &index.map(|i| format!("{}. ", i + 1)).unwrap_or_default()),
            ("COMPOSITION_FORM", &vs(c, "form")),
            ("COMPOSITION_ID", &vs(c, "id")),
            ("COMPOSITION_SPARK", &vs(c, "spark")),
            ("GRAMMAR", &grammar.join("\n")),
            ("COMPOSITION_WEBLEVERAGE", &vs(c, "webLeverage")),
        ],
    )
}

struct Local {
    concepts: Vec<Value>,
    compositions: Vec<Value>,
}

fn load_local(catalog_dir: &str) -> Option<Local> {
    let cat = read_concept_catalog(&jsp::join(&[catalog_dir, "concept-ingredients.json"]), &jsp::join(&[catalog_dir, "concept-reviews.json"]))?;
    let errors = validate_concept_catalog(&cat.catalog, &cat.review_data);
    if !errors.is_empty() {
        return None;
    }
    let comp = read_composition_catalog(&jsp::join(&[catalog_dir, "composition-ingredients.json"]), &jsp::join(&[catalog_dir, "composition-reviews.json"]))?;
    Some(Local { concepts: cat.concepts, compositions: comp.compositions })
}

struct RollData {
    source: String,
    pool_revision: String,
    approved_count: String,
    catalog_count: String,
    challengers: Vec<Value>,
    compositions: Vec<Value>,
    composition_match: Option<CompositionMatch>,
}

pub struct SeedArgs {
    pub scope: Option<String>,
    pub key: String,
    pub reroll: f64,
    pub register: Option<Option<String>>, // None = not given; Some(None) = flag without value
    pub mode: Option<Option<String>>,
    pub grain: Option<Option<String>>,
    pub platform: Option<Option<String>>,
    pub candidate_count: f64,
    /// The recorded build-path default and its file (`recorded_build_path`).
    pub build_path: Option<(String, String)>,
    /// The engine generated `key` itself this run (no `--from`, no
    /// `IMPECCABLE_CONCEPT_SEED`), so it has no ledger to look for.
    pub fresh_key: bool,
    /// `--replace-world`: the user asked to replace a seeded world, so this
    /// direction roll deals catalog worlds instead of settling on it.
    pub replace_world: bool,
}

fn unit(scope: &str, salt: &str, key: &str) -> f64 {
    let d = Sha256::digest(format!("{}:{}:{}", scope, salt, key).as_bytes());
    u32::from_be_bytes([d[0], d[1], d[2], d[3]]) as f64 / 4294967295.0
}

/// What a roll leaves for its record: the catalog worlds it printed as
/// challengers (`{"id"}` each, plus `"board"` and `"hero"` when the catalog
/// names its card images).
pub(crate) struct RollMeta {
    pub worlds: Vec<Value>,
}

/// JS: renderConceptSeed
/// Returns the text plus the roll's `RollMeta`, for the roll record. `Err` is
/// an argument the roll refuses: the message for stderr, exit 1.
fn render_concept_seed(env: &Env, cwd: &str, a: &SeedArgs) -> Result<(String, RollMeta), String> {
    let (scope, reroll, roll, degraded, meta) = render_roll(env, cwd, a)?;
    // PRESENTATION closes every roll, where a middle-truncated read still
    // reaches it, like the restated lines above it.
    let register = a.register.clone().flatten();
    let reference = match Ledger::new(env, cwd).for_fresh_key(&a.key, a.fresh_key).reference(&a.key) {
        Some(r) => fill(t::SEED_REFERENCE, &[("REFERENCE", &r)]),
        None => t::SEED_REFERENCE_UNAVAILABLE.to_string(),
    };
    Ok((roll + &reference + &presentation_block(env, cwd, scope, reroll, degraded, register.as_deref(), a.mode.clone().flatten().as_deref(), a.build_path.as_ref()), meta))
}

/// The roll itself: (scope, re-roll round, text, degraded, records).
#[allow(clippy::type_complexity)]
fn render_roll(env: &Env, cwd: &str, a: &SeedArgs) -> Result<(&'static str, usize, String, bool, RollMeta), String> {
    let scope = match a.scope.as_deref() {
        Some("surface") => "surface",
        Some("direction") => "direction",
        _ => return Err("concept-seed: --scope must be direction or surface".into()),
    };
    if !(a.reroll.is_finite() && a.reroll.fract() == 0.0) || a.reroll < 0.0 {
        return Err("concept-seed: --reroll must be a non-negative integer".into());
    }
    let reroll = a.reroll as usize;
    let register: Option<&str> = match &a.register {
        None => None,
        Some(Some(r)) if r == "safer" || r == "bolder" => Some(r.as_str()),
        Some(_) => return Err("concept-seed: --register must be safer or bolder".into()),
    };
    if register.is_some() && reroll < 1 {
        return Err("concept-seed: --register steers a re-roll round; pass --reroll <n> with it".into());
    }
    if register.is_some() && scope != "direction" {
        return Err("concept-seed: --register applies to direction rounds only".into());
    }
    if a.replace_world && scope != "direction" {
        return Err("concept-seed: --replace-world applies to direction rounds only".into());
    }
    let mode: Option<&str> = match &a.mode {
        None => None,
        Some(Some(m)) if SEED_MODES.contains(&m.as_str()) => Some(m.as_str()),
        Some(_) => return Err("concept-seed: --mode must be persuade, operate, read, or experience".into()),
    };
    let grain: Option<&str> = match &a.grain {
        None => None,
        Some(Some(g)) if COMPOSITION_GRAINS.contains(&g.as_str()) => Some(g.as_str()),
        Some(_) => return Err(format!("concept-seed: --grain must be one of {}", COMPOSITION_GRAINS.join(", ")).into()),
    };
    let platform: Option<&str> = match &a.platform {
        None => None,
        Some(Some(p)) if COMPOSITION_PLATFORMS.contains(&p.as_str()) => Some(p.as_str()),
        Some(_) => return Err(format!("concept-seed: --platform must be one of {}", COMPOSITION_PLATFORMS.join(", ")).into()),
    };
    if !(a.candidate_count.is_finite() && a.candidate_count.fract() == 0.0) || a.candidate_count < 5.0 || a.candidate_count > 7.0 {
        return Err("concept-seed: --candidate-count must be an integer from 5 to 7".into());
    }
    let candidate_count = a.candidate_count as usize;
    let key = a.key.as_str();

    let index_salt = if reroll == 0 { "index".to_string() } else { format!("index:reroll-{}", reroll) };
    let build_index = 3 + (unit(scope, &index_salt, key) * (candidate_count as f64 - 2.0)).floor() as usize;
    let mut dealt: Vec<usize> = vec![build_index];
    let want = 3.min(candidate_count);
    let mut draw = 0usize;
    while scope == "surface" && dealt.len() < want {
        let idx = 1 + (unit(scope, &format!("{}:deal-{}", index_salt, draw), key) * candidate_count as f64).floor() as usize;
        if !dealt.contains(&idx) {
            dealt.push(idx);
        }
        if draw > 64 {
            let mut f = 1;
            while dealt.len() < want {
                if !dealt.contains(&f) {
                    dealt.push(f);
                }
                f += 1;
            }
        }
        draw += 1;
    }
    let dealt_str = dealt.iter().map(|d| d.to_string()).collect::<Vec<_>>().join(", ");

    let ctx = load_context(cwd, &TargetOptions::default(), env);
    // A seeded world settles every roll until the user asks to replace it;
    // that one direction roll passes --replace-world and deals worlds again.
    let seeded = crate::context::seeded_world(ctx.design.as_deref());
    let settled_world = seeded.as_ref().filter(|_| !a.replace_world).map(|id| {
        let exit = if scope == "direction" { t::SETTLED_REPLACE_EXIT } else { "" };
        format!("WORLD: settled ({id}, seeded from the catalog). The structures below are dealt inside it; do not roll, re-pick or replace the world.{exit}\n")
    });
    let replacing = seeded.as_ref().filter(|_| a.replace_world).map(|id| fill(t::REPLACING_WORLD, &[("WORLD", id)])).unwrap_or_default();
    // Bolder deals foreign worlds, which a settled world never shows: the
    // round runs as a plain re-roll of structures and says so.
    let settled_bolder = settled_world.is_some() && register == Some("bolder");
    let round_register = if settled_bolder { None } else { register };
    let compositions_enabled = env.get("IMPECCABLE_COMPOSITIONS").map(|v| v == "1").unwrap_or(false);

    // data resolution
    let catalog_dir = env.get("IMPECCABLE_CATALOG_DIR").filter(|v| !v.is_empty()).cloned().unwrap_or_else(|| {
        crate::provider::detect(env, cwd).skill_dir.map(|d| jsp::join(&[&d, "scripts"])).unwrap_or_else(|| ".".to_string())
    });
    let data: Option<RollData> = if let Some(local) = load_local(&catalog_dir) {
        let (approved_count, challengers) = if settled_world.is_some() {
            (local.concepts.iter().filter(|c| c.get("status").and_then(Value::as_str) == Some("approved")).count(), vec![])
        } else {
            let sel = select_approved_challengers(scope, key, reroll, mode, &local.concepts)?;
            (sel.approved.len(), sel.picks)
        };
        let comps = select_approved_compositions(scope, key, reroll, mode, grain, platform, &local.compositions, 3);
        Some(RollData {
            source: "local".into(),
            pool_revision: approved_pool_revision(&local.concepts),
            approved_count: approved_count.to_string(),
            catalog_count: local.concepts.len().to_string(),
            challengers,
            compositions: comps.picks,
            composition_match: Some(comps.match_),
        })
    } else {
        // A settled world needs no catalog to deal grounded structures: use
        // the full roll's blocks, with no world candidates, which must never
        // be shown here anyway.
        settled_world.as_ref().map(|_| RollData {
            source: "settled".into(),
            pool_revision: "none".into(),
            approved_count: "0".into(),
            catalog_count: "0".into(),
            challengers: vec![],
            compositions: vec![],
            composition_match: None,
        })
    };

    let mode_flag = mode.map(|m| format!(" --mode {}", m)).unwrap_or_default();
    let reroll_flag = if reroll > 0 { format!(" --reroll {}", reroll) } else { String::new() };
    let register_flag = register.map(|r| format!(" --register {}", r)).unwrap_or_default() + if a.replace_world { " --replace-world" } else { "" };
    let mode_or_unscoped = mode.unwrap_or("unscoped").to_string();
    let scope_upper = scope.to_uppercase();
    let build_index_s = build_index.to_string();
    let count_s = candidate_count.to_string();
    let common: Vec<(&str, &str)> = vec![
        ("SCOPE_UPPER", &scope_upper),
        ("SCOPE", scope),
        ("KEY", key),
        ("MODE_OR_UNSCOPED", &mode_or_unscoped),
        ("MODE_FLAG", &mode_flag),
        ("REROLL_FLAG", &reroll_flag),
        ("REGISTER_FLAG", &register_flag),
        ("CANDIDATECOUNT", &count_s),
        ("BUILDINDEX", &build_index_s),
        ("DEALT_INDICES", &dealt_str),
    ];
    let promoted = if scope == "direction" { fill(t::PROMOTED_DIRECTION, &common) } else { fill(t::PROMOTED_SURFACE, &common) };
    let challenger_instruction = if scope == "direction" { t::CHALLENGER_DIRECTION.to_string() } else { t::CHALLENGER_SURFACE.to_string() };
    let authority = replacing + if scope == "direction" { t::AUTHORITY_DIRECTION } else { t::AUTHORITY_SURFACE };
    // MODE RULES ride after RICHNESS (after AUTHORITY on the degraded paths,
    // which carry no RICHNESS), on every round including re-rolls.
    let mode_block = mode.map(|m| format!("\n{}", mode_rules_block(env, cwd, m))).unwrap_or_default();
    let richness = format!("{}{}", t::RICHNESS, mode_block);
    let assigned_or_dealt = if scope == "direction" { format!("ASSIGNED INDEX: {}", build_index) } else { format!("DEALT INDICES: {} (index {} leads)", dealt_str, build_index) };
    let restated_assigned_or_dealt = if scope == "direction" {
        fill(t::RESTATED_DIRECTION, &common)
    } else {
        fill(t::RESTATED_SURFACE, &common)
    };

    let Some(data) = data else {
        let authority = format!("{}{}", authority, mode_block);
        let degraded_header = fill(t::DEGRADED_HEADER, &common);
        if register == Some("safer") {
            let mut pairs = common.clone();
            pairs.push(("DEGRADEDHEADER", &degraded_header));
            pairs.push(("AUTHORITYINSTRUCTION", &authority));
            return Ok((scope, reroll, fill(t::DEGRADED_SAFER, &pairs), true, RollMeta { worlds: vec![] }));
        }
        let degraded_register = if register == Some("bolder") { t::DEGRADED_BOLDER.to_string() } else { String::new() };
        let mut pairs = common.clone();
        pairs.push(("NOCHALLENGERS", t::DEGRADED_NO_CATALOG));
        pairs.push(("DEGRADEDHEADER", &degraded_header));
        pairs.push(("DEGRADEDREGISTER", &degraded_register));
        pairs.push(("ASSIGNED_OR_DEALT", &assigned_or_dealt));
        pairs.push(("PROMOTEDINSTRUCTION", &promoted));
        pairs.push(("AUTHORITYINSTRUCTION", &authority));
        pairs.push(("RESTATED_ASSIGNED_OR_DEALT", &restated_assigned_or_dealt));
        return Ok((scope, reroll, fill(t::DEGRADED_BODY, &pairs), true, RollMeta { worlds: vec![] }));
    };

    let compositions: Vec<Value> = if compositions_enabled { data.compositions.clone() } else { vec![] };
    let grain_note = match &data.composition_match {
        Some(m) if m.grain.is_some() => {
            let g = m.grain.clone().unwrap();
            let comp_len = compositions.len().to_string();
            if m.grain_available == Some(0) {
                fill(t::GRAIN_NONE_AVAIL, &[("MATCH_GRAIN", &g)])
            } else if m.at_grain == Some(0) {
                fill(t::GRAIN_NONE_AT, &[("MATCH_GRAIN", &g), ("MATCH_GRAINAVAILABLE", &m.grain_available.unwrap_or(0).to_string())])
            } else if m.at_grain.unwrap_or(0) < compositions.len() {
                fill(t::GRAIN_PARTIAL, &[("MATCH_ATGRAIN", &m.at_grain.unwrap_or(0).to_string()), ("COMPOSITIONS_LENGTH", &comp_len), ("MATCH_GRAIN", &g)])
            } else {
                String::new()
            }
        }
        _ => String::new(),
    };
    let composition_block = if !compositions.is_empty() {
        let header = if scope == "direction" {
            "FIRST-SURFACE COMPOSITION INPUTS (identity-free; test them with shortlisted worlds and keep world plus composition one decision):"
        } else {
            "COMPOSITION CHALLENGERS (identity-free; dress them in the committed visual identity before judging):"
        };
        let rendered: Vec<String> = compositions.iter().enumerate().map(|(i, c)| render_composition(c, Some(i))).collect();
        fill(t::COMPOSITION_BLOCK, &[("COMPOSITION_HEADER", header), ("COMPOSITIONS_RENDERED", &rendered.join("\n")), ("GRAINNOTE", &grain_note)])
    } else {
        String::new()
    };
    let reroll_block = if reroll > 0 {
        let tag = round_register.map(|r| format!(" ({} REGISTER, user-requested)", r.to_uppercase())).unwrap_or_default();
        let derive = if round_register.is_some() { "" } else { t::REROLL_DERIVE_TEXT };
        let unavailable = if settled_bolder { t::SETTLED_BOLDER } else { "" };
        format!("{unavailable}{}", fill(t::REROLL_BLOCK, &[("REROLL", &reroll.to_string()), ("REROLL_REGISTER_TAG", &tag), ("REROLL_DERIVE", derive)]))
    } else {
        String::new()
    };
    let assigned_block = match round_register {
        None => fill(t::ASSIGNED_BLOCK, &[("ASSIGNED_OR_DEALT", &assigned_or_dealt), ("PROMOTEDINSTRUCTION", &promoted)]),
        Some("safer") => t::SAFER_BLOCK.to_string(),
        _ => t::BOLDER_BLOCK.to_string(),
    };
    let round_challenger_instruction = if round_register == Some("bolder") { t::BOLDER_CHALLENGER.to_string() } else { challenger_instruction };
    // The safer register spends its hand unseen, so it prints no challenger
    // and records no world.
    let mut worlds: Vec<Value> = Vec::new();
    let challenger_section = if let Some(world) = &settled_world {
        format!("{}{}", world, composition_block)
    } else if round_register == Some("safer") {
        String::new()
    } else {
        for c in &data.challengers {
            worlds.push(match challenger_card(c) {
                (id, Some((board, hero))) => serde_json::json!({ "id": id, "board": board, "hero": hero }),
                (id, None) => serde_json::json!({ "id": id }),
            });
        }
        let rendered: Vec<String> = data.challengers.iter().enumerate().map(|(i, c)| render_challenger(c, i)).collect();
        fill(
            t::CHALLENGER_SECTION,
            &[
                ("CHALLENGERS_RENDERED", &rendered.join("\n")),
                ("COMPOSITIONBLOCK", &composition_block),
                ("ROUNDCHALLENGERINSTRUCTION", &round_challenger_instruction),
            ],
        )
    };
    let restated = match round_register {
        None => restated_assigned_or_dealt,
        Some(r) => fill(t::RESTATED_REGISTER, &[("REGISTER", r), ("KEY", key)]),
    };
    let mut pairs = common.clone();
    pairs.push(("DATA_SOURCE", &data.source));
    pairs.push(("DATA_POOLREVISION", &data.pool_revision));
    pairs.push(("DATA_APPROVEDCOUNT", &data.approved_count));
    pairs.push(("DATA_CATALOGCOUNT", &data.catalog_count));
    pairs.push(("REROLLBLOCK", &reroll_block));
    pairs.push(("ASSIGNEDBLOCK", &assigned_block));
    pairs.push(("CHALLENGERSECTION", &challenger_section));
    pairs.push(("AUTHORITYINSTRUCTION", &authority));
    pairs.push(("RICHNESSINSTRUCTION", &richness));
    pairs.push(("RESTATED", &restated));
    Ok((scope, reroll, fill(t::MAIN, &pairs), false, RollMeta { worlds }))
}


pub fn run(args: &[String], io: &mut Io) -> i32 {
    if args.iter().any(|a| a == "--help" || a == "-h") {
        io.out("Usage: impeccable concept-seed [--scope surface|direction] [--mode <mode>] [--register safer|bolder] [--from <seed>] [--reroll <n>] [--replace-world]\nRolls the visual worlds a new design starts from. The skill's new-work reference says when to run it and how to read what it prints.\n");
        return 0;
    }
    let cwd = io.cwd.to_string_lossy().into_owned();
    let env = io.env.clone();
    let idx = |name: &str| args.iter().position(|a| a == name);
    // args[idx+1] may be undefined -> None
    let val = |name: &str| -> Option<Option<String>> { idx(name).map(|i| args.get(i + 1).cloned()) };
    // `--check-seed <reference>`: whether this machine rolled that seed, so a
    // reviewer can corroborate a brief's FORM line against the local ledger.
    if let Some(v) = val("--check-seed") {
        let v = v.unwrap_or_default();
        if v == "none" {
            let available = crate::seed_ledger::can_make_seed_salt(&env, &cwd);
            io.out(if available { "SEED NONE: this machine can make seed references, so a brief written here records one; `none` means the roll was skipped.\n" } else { "SEED NONE ACCEPTED: this machine has no seed salt, so no reference can exist and the brief rightly records none.\n" });
            return if available { 1 } else { 0 };
        }
        if impeccable_common::seed::parse_reference(&v).is_none() {
            io.out("SEED UNKNOWN: not a seed reference (`seed:` and 16 hex). A raw key never belongs in a brief.\n");
            return 1;
        }
        return match Ledger::resolve_key(&cwd, &v) {
            Ok(_) => {
                io.out(&format!("SEED KNOWN: {} was rolled on this machine.\n", v));
                0
            }
            Err(_) => {
                io.out(&format!("SEED UNKNOWN: {} was not rolled on this machine (or its record is gone); corroborate it against the roll output instead.\n", v));
                1
            }
        };
    }
    let ctx = load_context(&cwd, &TargetOptions::default(), &env);
    if !ctx.has_product {
        io.out("NO_PRODUCT_MD: the dice stay in the cup until product truth exists. Complete the init ask round and write PRODUCT.md first (reference/init.md), then re-run this exact command. Challengers fuse their form with facts from PRODUCT.md; without it every direction is ungrounded.\n");
        return 1;
    }
    let num = |v: Option<Option<String>>| -> Option<f64> { v.map(|x| x.map(|s| crate::critique_storage::js_number(&s)).unwrap_or(f64::NAN)) };
    let supplied = match val("--from") {
        Some(Some(k)) => Some(k),
        Some(None) => Some("undefined".to_string()),
        None => env.get("IMPECCABLE_CONCEPT_SEED").filter(|v| !v.is_empty()).cloned(),
    };
    let fresh_key = supplied.is_none();
    let given = supplied.unwrap_or_else(impeccable_common::seed::new_key);
    // A seed reference (what the surface brief records) stands for the key
    // this machine rolled it from; resolving it never touches or creates
    // `~/.impeccable/seed-salt`.
    let key = match Ledger::resolve_key(&cwd, &given) {
        Ok(k) => k,
        Err(r) => {
            io.err(&format!("concept-seed: {} is a seed reference this machine has no record of. A reference resolves only where its roll was made (in .impeccable/questions/seeds/, which is never committed). To reproduce that deal here, pass the original key with --from; otherwise roll anew without --from.\n", r));
            return 1;
        }
    };
    let seed = SeedArgs {
        scope: match val("--scope") {
            None => Some("surface".to_string()),
            Some(v) => v, // undefined value -> None -> invalid scope
        },
        key,
        reroll: num(val("--reroll")).unwrap_or(0.0),
        register: val("--register"),
        mode: val("--mode"),
        grain: val("--grain"),
        platform: val("--platform"),
        candidate_count: num(val("--candidate-count")).unwrap_or(7.0),
        build_path: crate::context_cli::recorded_build_path(&ctx, &cwd),
        fresh_key,
        replace_world: idx("--replace-world").is_some(),
    };
    match render_concept_seed(&env, &cwd, &seed) {
        Ok((text, meta)) => {
            // A valid roll: the scope and re-roll round passed validation.
            // serve-question reads the record to know a surface round when
            // it serves one, and which catalog worlds were dealt, so it can
            // name their card images when the comps are due (`record_roll`).
            let scope = seed.scope.as_deref().unwrap_or("surface");
            let ledger = Ledger::new(&env, &cwd).for_fresh_key(&seed.key, seed.fresh_key);
            ledger.record_key(&seed.key);
            crate::serve_question::record_roll(&cwd, scope, ledger.reference(&seed.key).as_deref(), seed.reroll as usize, &meta.worlds);
            if let Some(notice) = crate::serve_question::tracked_runtime_notice(&cwd) {
                io.out(&notice);
            }
            io.out(&text);
            0
        }
        Err(msg) => {
            io.err(&format!("{}\n", msg));
            1
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const MODE_FILE: &str = "# Operate mode\n\nIntro the engine ignores.\n\n## Directions\n\n- Keep standard navigation.\n\n  Indented continuation.\n\n## Comps\n- Show a working state.\n### Sub heading stays\n\n";

    /// The ledger the test runs see: the same pinned salt.
    fn tl(p: &std::path::Path) -> Ledger {
        Ledger::new(&Env::from([("IMPECCABLE_SEED_SALT".into(), "test-salt".into())]), &p.to_string_lossy())
    }

    fn temp_dir(name: &str) -> std::path::PathBuf {
        let dir = std::env::temp_dir().join(format!("impeccable-seed-{}-{}", name, std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        dir
    }

    /// A project with PRODUCT.md plus a skill dir holding the given mode files.
    fn fixture(name: &str, files: &[(&str, &str)]) -> (std::path::PathBuf, std::path::PathBuf) {
        let root = temp_dir(name);
        let proj = root.join("proj");
        std::fs::create_dir_all(&proj).unwrap();
        std::fs::write(proj.join("PRODUCT.md"), "# Product\n\n## Users\n\nPeople.\n").unwrap();
        let skill = root.join("skill");
        std::fs::create_dir_all(skill.join("reference")).unwrap();
        for (file, body) in files {
            std::fs::write(skill.join("reference").join(format!("{}.md", file)), body).unwrap();
        }
        (proj, skill)
    }

    fn seed(proj: &std::path::Path, skill: &std::path::Path, catalog: bool, args: &[&str]) -> (i32, String) {
        let catalog_dir = if catalog {
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../tests/fixtures/concept-catalog")
        } else {
            proj.join("no-such-catalog")
        };
        let env = Env::from([
            ("IMPECCABLE_SKILL_DIR".into(), skill.to_string_lossy().into_owned()),
            ("IMPECCABLE_CATALOG_DIR".into(), catalog_dir.to_string_lossy().into_owned()),
            ("IMPECCABLE_SEED_SALT".into(), "test-salt".into()),
            ("IMPECCABLE_NO_STALENESS_CHECK".into(), "1".into()),
            ("IMPECCABLE_SELF".into(), "impeccable".into()),
        ]);
        let (mut io, cap) = Io::captured("", proj.to_path_buf(), env);
        let argv: Vec<String> = args.iter().map(|s| s.to_string()).collect();
        let code = run(&argv, &mut io);
        let out = String::from_utf8(cap.stdout.borrow().clone()).unwrap();
        (code, out.replace('\\', "/"))
    }

    #[test]
    fn settled_rolls_replace_only_the_world_candidates() {
        let (proj, skill) = fixture("settled-roll", &[("mode-persuade", MODE_FILE)]);
        let args = ["--scope", "surface", "--mode", "persuade", "--from", "k1"];
        let (code, empty) = seed(&proj, &skill, true, &args);
        assert_eq!(code, 0);
        assert!(empty.contains("CHALLENGERS:\n"), "{empty}");
        assert!(empty.contains("     SOURCE ID: "), "{empty}");
        assert!(empty.contains("     QUALITY BAR: "), "{empty}");
        let catalog = load_local(&std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../tests/fixtures/concept-catalog").to_string_lossy()).unwrap();
        let before = empty.split("CHALLENGERS:\n").next().unwrap();
        let after = empty.split("PRODUCT.md and DESIGN.md constrain").nth(1).unwrap();
        // Only a seeded world settles the roll: a project with its own design
        // system keeps its challengers (new-work.md's established-world path).
        for seeded in [true] {
            if seeded {
                std::fs::write(proj.join("DESIGN.md"), "---\nworld: teletext-service\n---\n# Design\n").unwrap();
            } else {
                std::fs::remove_file(proj.join("DESIGN.md")).unwrap();
                std::fs::create_dir_all(proj.join("src")).unwrap();
                std::fs::write(proj.join("src/theme.css"), ":root { --ground: white; --ink: black; --accent: red; }\n").unwrap();
            }
            let (code, out) = seed(&proj, &skill, true, &args);
            assert_eq!(code, 0);
            let label = if seeded { "teletext-service, seeded from the catalog" } else { "this project's own design system" };
            let world = format!("WORLD: settled ({label}). The structures below are dealt inside it; do not roll, re-pick or replace the world.\n");
            assert_eq!(out, format!("{before}{world}PRODUCT.md and DESIGN.md constrain{after}"));
            for c in &catalog.concepts {
                assert!(!out.contains(&vs(c, "form")), "{out}");
            }
            for forbidden in ["CHALLENGERS:\n", "QUALITY BAR:", "SOURCE ID:", "/worlds/cards/"] {
                assert!(!out.contains(forbidden), "{out}");
            }
            let record: Value = serde_json::from_str(&std::fs::read_to_string(proj.join(".impeccable/questions/roll.json")).unwrap()).unwrap();
            assert!(record.get("worlds").is_none());
            let (code, direction) = seed(&proj, &skill, true, &["--scope", "direction", "--from", "k1"]);
            assert_eq!(code, 0);
            assert!(direction.contains(&world.replace(".\n", &format!(".{}\n", t::SETTLED_REPLACE_EXIT))), "{direction}");
            assert!(!direction.contains("CHALLENGERS:\n"));
        }
        // Once code carries a seeded world, its catalog id still names it.
        std::fs::write(proj.join("DESIGN.md"), "---\nworld: teletext-service\n---\n").unwrap();
        let (code, out) = seed(&proj, &skill, true, &args);
        assert_eq!(code, 0);
        assert!(out.contains("WORLD: settled (teletext-service, seeded from the catalog)."));
    }

    #[test]
    fn a_settled_bolder_round_runs_as_a_plain_reroll_inside_the_world() {
        // Catches: BOLDER_BLOCK forbidding grounded directions while the
        // settled world removed every challenger, leaving an empty hand.
        let (proj, skill) = fixture("settled-bolder", &[("mode-persuade", MODE_FILE)]);
        std::fs::write(proj.join("DESIGN.md"), "---\nworld: teletext-service\n---\n").unwrap();
        let (code, out) = seed(&proj, &skill, true, &["--scope", "direction", "--mode", "persuade", "--from", "k1", "--reroll", "1", "--register", "bolder"]);
        assert_eq!(code, 0);
        assert!(out.contains(t::SETTLED_BOLDER), "{out}");
        assert!(out.contains("ASSIGNED INDEX: "), "{out}");
        assert!(out.contains("WORLD: settled (teletext-service, seeded from the catalog)."), "{out}");
        for forbidden in [t::BOLDER_BLOCK, t::BOLDER_CHALLENGER, "(BOLDER REGISTER, user-requested)", "REGISTER (restated", "CHALLENGERS:\n"] {
            assert!(!out.contains(forbidden), "{forbidden}\n{out}");
        }
        // The rerun line still reproduces the round the user asked for.
        assert!(out.contains("--reroll 1 --register bolder --candidate-count"), "{out}");
    }

    #[test]
    fn replace_world_deals_worlds_again_and_says_what_the_rewrite_drops() {
        let (proj, skill) = fixture("replace-world", &[("mode-persuade", MODE_FILE)]);
        std::fs::write(proj.join("DESIGN.md"), "---\nworld: teletext-service\n---\n").unwrap();
        let args = ["--scope", "direction", "--mode", "persuade", "--from", "k1", "--replace-world"];
        let (code, out) = seed(&proj, &skill, true, &args);
        assert_eq!(code, 0);
        assert!(out.contains(&fill(t::REPLACING_WORLD, &[("WORLD", "teletext-service")])), "{out}");
        assert!(out.contains("CHALLENGERS:\n"), "{out}");
        assert!(!out.contains("WORLD: settled"), "{out}");
        assert!(out.contains("--from k1 --replace-world --candidate-count"), "{out}");
        // Bolder works again once the world is up for replacement.
        let (_, bolder) = seed(&proj, &skill, true, &["--scope", "direction", "--from", "k1", "--reroll", "1", "--register", "bolder", "--replace-world"]);
        assert!(bolder.contains(t::BOLDER_BLOCK) && !bolder.contains(t::SETTLED_BOLDER), "{bolder}");
        // A surface roll never replaces the world.
        let (code, _) = seed(&proj, &skill, true, &["--scope", "surface", "--from", "k1", "--replace-world"]);
        assert_eq!(code, 1);
        // With no seeded world the flag changes nothing but the rerun line.
        std::fs::remove_file(proj.join("DESIGN.md")).unwrap();
        let (_, plain) = seed(&proj, &skill, true, &args);
        assert!(!plain.contains("WORLD: replacing") && plain.contains("CHALLENGERS:\n"), "{plain}");
    }

    #[test]
    fn extracts_both_sections_verbatim_and_trimmed() {
        assert_eq!(extract_section(MODE_FILE, "Directions").unwrap(), "- Keep standard navigation.\n\n  Indented continuation.");
        assert_eq!(extract_section(MODE_FILE, "Comps").unwrap(), "- Show a working state.\n### Sub heading stays");
    }

    #[test]
    fn missing_or_empty_section_is_none() {
        assert_eq!(extract_section("# T\n\n## Directions\n\nx\n", "Comps"), None);
        assert_eq!(extract_section("# T\n\n## Directions\n\n\n## Comps\ny\n", "Directions"), None);
        assert_eq!(extract_section("# T\n\n### Directions\nx\n", "Directions"), None);
    }

    #[test]
    fn crlf_files_extract_like_lf() {
        let crlf = MODE_FILE.replace('\n', "\r\n");
        assert_eq!(extract_section(&crlf, "Directions"), extract_section(MODE_FILE, "Directions"));
        assert_eq!(extract_section(&crlf, "Comps"), extract_section(MODE_FILE, "Comps"));
    }

    #[test]
    fn mode_files_map_experience_to_persuade() {
        assert_eq!(mode_rules_file("persuade"), "mode-persuade");
        assert_eq!(mode_rules_file("experience"), "mode-persuade");
        assert_eq!(mode_rules_file("operate"), "mode-operate");
        assert_eq!(mode_rules_file("read"), "mode-read");
    }

    #[test]
    fn block_for_each_mode_names_its_file_and_bodies() {
        let files = [
            ("mode-persuade", "# P\n\n## Directions\nP directions.\n\n## Comps\nP comps.\n"),
            ("mode-operate", MODE_FILE),
            ("mode-read", "# R\r\n\r\n## Directions\r\nR directions.\r\n## Comps\r\nR comps.\r\n"),
        ];
        let (proj, skill) = fixture("each-mode", &files);
        let skill_s = skill.to_string_lossy().replace('\\', "/");
        for (mode, file, dir, comps) in [
            ("persuade", "mode-persuade", "P directions.", "P comps."),
            ("experience", "mode-persuade", "P directions.", "P comps."),
            ("operate", "mode-operate", "- Keep standard navigation.\n\n  Indented continuation.", "- Show a working state.\n### Sub heading stays"),
            ("read", "mode-read", "R directions.", "R comps."),
        ] {
            let (code, out) = seed(&proj, &skill, true, &["--scope", "direction", "--mode", mode, "--from", "k1"]);
            assert_eq!(code, 0, "{out}");
            let block = format!(
                "\nMODE RULES ({}, from {}/reference/{}.md). They govern this surface's directions and every comp you write or judge for it, the decision comps included; where shared guidance conflicts, these win.\nDIRECTIONS\n{}\nCOMPS\n{}\nA user- or brief-pinned decision beats the roll, always.\n",
                mode, skill_s, file, dir, comps
            );
            assert!(out.contains(&block), "{mode}: {out}");
            assert!(out.contains("behavior.\nMODE RULES ("), "block follows RICHNESS: {out}");
        }
    }

    #[test]
    fn no_mode_prints_no_block_and_richness_is_mode_neutral() {
        let (proj, skill) = fixture("no-mode", &[("mode-persuade", MODE_FILE)]);
        let (code, out) = seed(&proj, &skill, true, &["--scope", "direction", "--from", "k1"]);
        assert_eq!(code, 0, "{out}");
        assert!(!out.contains("MODE RULES"), "{out}");
        assert!(!out.contains("Persuade") && !out.contains("Operate or Read"), "{out}");
        assert!(out.contains("Keep a literal carrier only when it\nbecomes functional."), "{out}");
    }

    #[test]
    fn missing_file_or_section_prints_the_fallback_and_still_rolls() {
        let (proj, skill) = fixture("missing", &[("mode-operate", "# O\n\n## Directions\nonly directions\n")]);
        let skill_s = skill.to_string_lossy().replace('\\', "/");
        for (mode, file) in [("operate", "mode-operate"), ("read", "mode-read")] {
            let (code, out) = seed(&proj, &skill, true, &["--scope", "surface", "--mode", mode, "--from", "k1"]);
            assert_eq!(code, 0, "{out}");
            assert!(out.contains(&format!("\nMODE RULES unavailable: read {}/reference/{}.md before writing directions or comps.\n", skill_s, file)), "{out}");
            assert!(!out.contains("DIRECTIONS\n"), "{out}");
        }
    }

    #[test]
    fn rerolls_and_degraded_rolls_carry_the_block() {
        let (proj, skill) = fixture("reroll", &[("mode-persuade", MODE_FILE)]);
        let (_, out) = seed(&proj, &skill, true, &["--scope", "direction", "--mode", "persuade", "--from", "k1", "--reroll", "2", "--register", "bolder"]);
        assert!(out.contains("MODE RULES (persuade, from "), "{out}");
        let (_, out) = seed(&proj, &skill, false, &["--scope", "direction", "--mode", "experience", "--from", "k1"]);
        assert!(out.contains("source: degraded"), "{out}");
        assert!(out.contains("selected independently.\nMODE RULES (experience, from "), "block follows AUTHORITY: {out}");
        let (_, out) = seed(&proj, &skill, false, &["--scope", "direction", "--mode", "persuade", "--from", "k1", "--reroll", "1", "--register", "safer"]);
        assert!(out.contains("MODE RULES (persuade, from "), "{out}");
    }

    /// The PRESENTATION block: everything from its header to the end.
    fn presentation(out: &str) -> &str {
        let at = out.find("PRESENTATION (").unwrap_or_else(|| panic!("no PRESENTATION block: {out}"));
        &out[at..]
    }

    const ASK_FIRST_LINE: &str = "- Ask first: unless the user already answered this surface's questions in this session, ask them two or three product questions before you present this hand, through the structured question tool in one call (in chat, then wait for the answers, when there is none); new-work.md step 2 names them per mode. PRODUCT.md does not answer them.";

    const PRESENT_FIRST_LINE: &str = "- Present this hand on the decision page: write the options payload (`impeccable serve-question --schema` prints its shape), run `impeccable serve-question --start --payload <file>`, and open the URL it prints for the user.";

    #[test]
    fn direction_roll_ends_with_the_presentation_block() {
        let (proj, skill) = fixture("present-direction", &[("mode-persuade", MODE_FILE)]);
        let (code, out) = seed(&proj, &skill, true, &["--scope", "direction", "--mode", "persuade", "--from", "k1"]);
        assert_eq!(code, 0, "{out}");
        let block = presentation(&out);
        let reference = tl(&proj).reference("k1").unwrap();
        assert!(out.contains(&format!("seed key k1.\nSEED REFERENCE: {reference}. Write this, never the key, wherever the seed is recorded (the surface brief's FORM line, build-phase start --direction); on this machine --from accepts it in place of the key.\nPRESENTATION (the decision round, condensed from new-work.md;")), "the reference, then the block, follow the restated line: {out}");
        let lines: Vec<&str> = block.trim_end().split('\n').collect();
        assert_eq!(lines.len(), 7, "{block}");
        // The ask step leads a first roll (REN-2754): it says ask, never confirm.
        assert_eq!(lines[1], ASK_FIRST_LINE);
        assert!(!lines[1].contains("confirm"), "{block}");
        let lines: Vec<&str> = [&lines[..1], &lines[2..]].concat();
        assert_eq!(lines[1], PRESENT_FIRST_LINE);
        assert!(lines[2].starts_with("- With image generation, every card declares a comp under .impeccable/mocks/decision/, canon included, declined challengers excepted. Serve first"), "{block}");
        assert!(lines[2].contains("(a.png gets a.png.json)"), "{block}");
        // The wait follows comp generation, never precedes it.
        assert!(lines[3].starts_with("- After the last comp or sketch lands (at once when this round makes none), hold `impeccable serve-question --wait --key <key>`. If your shell hands back a session before --wait exits, keep polling that session until it exits; rerun --wait only after it exits 3"), "{block}");
        assert!(lines[4].starts_with("- Build path: none recorded"), "{block}");
        assert!(lines[4].contains("\"buildPath\": {\"value\": \"comp\", \"toggle\": true}"), "{block}");
        assert!(lines[5].starts_with("- The structured question tool is the fallback, never the first channel: take it when --start exits 2, when --wait exits 4"), "{block}");
        assert!(lines[5].contains("cannot hold a blocking --wait at all"), "{block}");
        assert!(lines[5].contains("asks nothing about the build path"), "{block}");
        assert!(!block.contains('\u{2014}'), "no em dashes: {block}");
        assert!(out.ends_with('\n'));
    }

    #[test]
    fn surface_roll_carries_wireframes_and_no_pick_or_canon() {
        // Persuade: the comp-led surface wording. Operate and Read surface rounds are code-led
        // (operate_and_read_surfaces_are_code_led_whatever_is_recorded).
        let (proj, skill) = fixture("present-surface", &[("mode-persuade", MODE_FILE)]);
        let (code, out) = seed(&proj, &skill, true, &["--scope", "surface", "--mode", "persuade", "--from", "k1"]);
        assert_eq!(code, 0, "{out}");
        let block = presentation(&out);
        assert!(block.contains(PRESENT_FIRST_LINE), "{block}");
        assert!(block.contains(ASK_FIRST_LINE), "a surface round asks too: {block}");
        assert!(block.contains("- With image generation, each dealt card declares a comp under .impeccable/mocks/decision/; serve first"), "{block}");
        assert!(block.contains("Without image generation, each card carries an HTML sketch: one self-contained file of the first viewport only"), "{block}");
        assert!(block.contains("any pictures must be inline data: URLs or inline SVG"), "{block}");
        assert!(out.contains("declare each card's html path and write\n  its HTML sketch after serving, lead first"), "{out}");
        assert!(!block.contains("canon included"), "{block}");
    }

    #[test]
    fn rerolls_deliver_through_update_on_the_same_key() {
        let (proj, skill) = fixture("present-reroll", &[("mode-persuade", MODE_FILE)]);
        for args in [
            &["--scope", "direction", "--mode", "persuade", "--from", "k1", "--reroll", "1"][..],
            &["--scope", "direction", "--mode", "persuade", "--from", "k1", "--reroll", "2", "--register", "bolder"][..],
            &["--scope", "direction", "--from", "k1", "--reroll", "1", "--register", "safer"][..],
            &["--scope", "surface", "--mode", "persuade", "--from", "k1", "--reroll", "1"][..],
        ] {
            let (code, out) = seed(&proj, &skill, true, args);
            assert_eq!(code, 0, "{out}");
            let block = presentation(&out);
            assert!(block.contains("- Re-roll round: while the page is open on a key, deliver this hand to it with `impeccable serve-question --update --key <same key> --payload <file>` and never --start a second server. A re-roll made before any page opened starts one with `impeccable serve-question --start --payload <file>`;"), "{args:?}: {block}");
            assert!(!block.contains("- Present this hand"), "{args:?}: {block}");
        }
    }

    #[test]
    fn degraded_rolls_present_on_the_page_too() {
        let (proj, skill) = fixture("present-degraded", &[("mode-persuade", MODE_FILE)]);
        let (_, out) = seed(&proj, &skill, false, &["--scope", "direction", "--mode", "persuade", "--from", "k1"]);
        assert!(out.contains("source: degraded"), "{out}");
        let block = presentation(&out);
        assert!(block.contains(PRESENT_FIRST_LINE), "{block}");
        assert!(block.contains(ASK_FIRST_LINE), "a degraded first roll asks too: {block}");
        assert!(block.contains("- This degraded hand goes on the page as a single text-only card with re-roll; it declares no comp."), "{block}");
        assert!(block.contains("- Right after serving, with no comp to generate first, hold `impeccable serve-question --wait --key <key>`."), "{block}");
        // Degraded safer keeps its lineup: the full-hand comp line, not one card.
        let (_, out) = seed(&proj, &skill, false, &["--scope", "direction", "--from", "k1", "--reroll", "1", "--register", "safer"]);
        let block = presentation(&out);
        assert!(block.contains("- Re-roll round:"), "{block}");
        // A re-roll follows answers already given: no ask line.
        assert!(!block.contains("- Ask first:"), "{block}");
        assert!(!block.contains("single text-only card"), "{block}");
        assert!(block.contains("every card declares a comp"), "{block}");
        let (_, out) = seed(&proj, &skill, false, &["--scope", "direction", "--from", "k1", "--reroll", "1", "--register", "bolder"]);
        assert!(presentation(&out).contains("single text-only card"), "{out}");
        let (_, out) = seed(&proj, &skill, false, &["--scope", "surface", "--mode", "persuade", "--from", "k1"]);
        assert!(presentation(&out).contains("each dealt card declares a comp"), "{out}");
    }

    #[test]
    fn operate_and_read_surfaces_are_code_led_whatever_is_recorded() {
        let (proj, skill) = fixture("present-mode-code-led", &[("mode-operate", MODE_FILE), ("mode-read", MODE_FILE), ("mode-persuade", MODE_FILE)]);
        let dir = proj.join(".impeccable");
        std::fs::create_dir_all(&dir).unwrap();
        let roll = |scope: &str, mode: &str| seed(&proj, &skill, true, &["--scope", scope, "--mode", mode, "--from", "k1"]).1;

        // Nothing recorded: Operate and Read are code-led, Persuade and Experience keep the comp default.
        for mode in ["operate", "read"] {
            let out = roll("direction", mode);
            let block = presentation(&out);
            assert!(block.contains(&format!("- Build path: code-led. A surface in {mode} mode builds in code whatever the project records. With image generation, put \"buildPath\": {{\"value\": \"code\", \"toggle\": true}} in the payload")), "{block}");
            assert!(block.contains("never offer to record a flip made on this surface"), "{block}");
            assert!(block.contains("- Code-led round: every card but the declined challengers carries an HTML sketch"), "{block}");
            assert!(block.contains("- After the last sketch lands, hold `impeccable serve-question --wait --key <key>`."), "{block}");
            assert!(presentation(&roll("surface", mode)).contains("- Code-led round: each dealt card carries an HTML sketch"), "{mode}");
        }
        for mode in ["persuade", "experience"] {
            assert!(presentation(&roll("direction", mode)).contains("- Build path: none recorded"), "{mode}");
        }

        // A recorded comp default still governs Persuade, and is named, not followed, on Operate and Read.
        std::fs::write(dir.join("config.json"), r#"{"buildPath": "comp"}"#).unwrap();
        let out = roll("direction", "operate");
        let block = presentation(&out);
        assert!(block.contains("- Build path: code-led. A surface in operate mode builds in code whatever the project records (the recorded default comp from .impeccable/config.json governs Persuade and Experience surfaces)."), "{block}");
        assert!(block.contains("\"buildPath\": {\"value\": \"code\", \"toggle\": true}"), "{block}");
        assert!(!block.contains("Serve first, then generate each comp in reading order"), "{block}");
        assert!(presentation(&roll("direction", "persuade")).contains("- Build path: recorded default comp (from .impeccable/config.json)."));

        // A recorded code default reads the same on Operate, with nothing extra to name.
        std::fs::write(dir.join("config.json"), r#"{"buildPath": "code"}"#).unwrap();
        assert!(presentation(&roll("direction", "read")).contains("A surface in read mode builds in code whatever the project records. With image generation"));
    }

    #[test]
    fn build_path_line_names_the_recorded_default() {
        let (proj, skill) = fixture("present-build-path", &[("mode-persuade", MODE_FILE)]);
        let dir = proj.join(".impeccable");
        std::fs::create_dir_all(&dir).unwrap();
        let roll = |scope: &str| seed(&proj, &skill, true, &["--scope", scope, "--mode", "persuade", "--from", "k1"]).1;

        std::fs::write(dir.join("config.json"), r#"{"buildPath": "code"}"#).unwrap();
        let out = roll("direction");
        let block = presentation(&out);
        assert!(block.contains("- Build path: recorded default code (from .impeccable/config.json). With image generation, put \"buildPath\": {\"value\": \"code\", \"toggle\": true} in the payload; without it there is no toggle and the build is code-led. Never ask the user about the build path."), "{block}");
        assert!(block.contains("- Code-led round: every card but the declined challengers carries an HTML sketch"), "{block}");
        assert!(block.contains("only when --wait prints BUILD PATH FLIPPED"), "{block}");
        assert!(block.contains("- After the last sketch lands, hold `impeccable serve-question --wait --key <key>`."), "{block}");
        let out = roll("surface");
        assert!(presentation(&out).contains("- Code-led round: each dealt card carries an HTML sketch"), "{out}");

        // The machine-local file wins over the committed one.
        std::fs::write(dir.join("config.local.json"), r#"{"buildPath": "comp"}"#).unwrap();
        let out = roll("direction");
        let block = presentation(&out);
        assert!(block.contains("- Build path: recorded default comp (from .impeccable/config.local.json)."), "{block}");
        assert!(block.contains("\"buildPath\": {\"value\": \"comp\", \"toggle\": true}"), "{block}");
        assert!(block.contains("Serve first, then generate each comp in reading order"), "{block}");

        // Only exact comp / code count; anything else reads as unrecorded.
        std::fs::remove_file(dir.join("config.local.json")).unwrap();
        std::fs::write(dir.join("config.json"), r#"{"buildPath": "comp-first"}"#).unwrap();
        let out = roll("direction");
        assert!(presentation(&out).contains("- Build path: none recorded"), "{out}");
    }

    #[test]
    fn every_roll_records_its_scope_for_serve_question() {
        let (proj, skill) = fixture("roll-record", &[]);
        let record = proj.join(".impeccable/questions/roll.json");
        let read = || serde_json::from_str::<Value>(&std::fs::read_to_string(&record).unwrap()).unwrap();
        // Invalid arguments are not rolls.
        let (code, _) = seed(&proj, &skill, true, &["--scope", "world", "--from", "k1"]);
        assert_eq!(code, 1);
        assert!(!record.exists());
        // A surface roll, then a direction re-roll replacing it.
        let (code, _) = seed(&proj, &skill, true, &["--scope", "surface", "--mode", "operate", "--from", "k1"]);
        assert_eq!(code, 0);
        let r = read();
        // The record names the roll by its seed reference, never its key, and holds no time.
        let k1 = tl(&proj).reference("k1").unwrap();
        assert_eq!((r["scope"].as_str(), r["seed"].as_str(), r["reroll"].as_u64()), (Some("surface"), Some(k1.as_str()), Some(0)));
        assert!(r.get("key").is_none() && r.get("at").is_none(), "{r}");
        // The record names every challenger the roll printed; one whose
        // catalog entry names card images carries the same board and hero
        // as its QUALITY BAR line, and one without says it has none.
        let (_, out) = seed(&proj, &skill, true, &["--scope", "surface", "--mode", "operate", "--from", "k1"]);
        let worlds = read()["worlds"].as_array().cloned().unwrap();
        assert_eq!(worlds.len(), out.matches("     SOURCE ID: ").count());
        assert_eq!(worlds.len(), out.matches("     QUALITY BAR: ").count());
        assert!(!worlds.is_empty());
        for w in &worlds {
            let id = w["id"].as_str().unwrap();
            assert!(out.contains(&format!("     SOURCE ID: {id}\n")), "{id}: {out}");
            match (w.get("board").and_then(Value::as_str), w.get("hero").and_then(Value::as_str)) {
                (Some(board), Some(hero)) => assert!(out.contains(&format!("     QUALITY BAR: board {board} · hero {hero}")), "{id}: {out}"),
                _ => assert!(out.contains(&format!("     QUALITY BAR: {}", t::QUALITY_BAR_NONE)), "{id}: {out}"),
            }
        }
        // The safer register prints no challenger, so it records no world.
        seed(&proj, &skill, true, &["--scope", "direction", "--from", "k1", "--reroll", "1", "--register", "safer"]);
        assert!(read().get("worlds").is_none(), "{}", read());
        let (code, _) = seed(&proj, &skill, false, &["--scope", "direction", "--from", "k2", "--reroll", "1"]);
        assert_eq!(code, 0);
        let r = read();
        let k2 = tl(&proj).reference("k2").unwrap();
        assert_eq!((r["scope"].as_str(), r["seed"].as_str(), r["reroll"].as_u64()), (Some("direction"), Some(k2.as_str()), Some(1)));
        // A degraded roll dealt no world: the record keeps its old shape.
        assert!(r.get("worlds").is_none(), "{r}");
    }

    #[test]
    fn settled_rolls_need_no_catalog() {
        let (proj, skill) = fixture("settled-no-catalog", &[("mode-persuade", MODE_FILE)]);
        std::fs::write(proj.join("DESIGN.md"), "---\nworld: teletext-service\n---\n").unwrap();
        for scope in ["surface", "direction"] {
            let (code, out) = seed(&proj, &skill, false, &["--scope", scope, "--from", "k1"]);
            assert_eq!(code, 0, "{out}");
            assert!(out.contains("WORLD: settled (teletext-service, seeded from the catalog)."), "{out}");
            assert!(!out.contains("CHALLENGERS:"), "{out}");
            assert!(out.contains("source: settled; approved pool: none; 0/0 human-approved"), "{out}");
            assert!(out.contains("PRESENTATION"), "{out}");
            assert!(!out.contains("No challengers this run"), "{out}");
        }
    }

    #[test]
    fn a_roll_with_no_catalog_says_so_and_never_asks_for_the_network() {
        let (proj, skill) = fixture("no-catalog", &[("mode-persuade", MODE_FILE)]);
        let (code, out) = seed(&proj, &skill, false, &["--scope", "direction", "--mode", "persuade", "--from", "k1"]);
        assert_eq!(code, 0, "{out}");
        assert!(out.contains("source: degraded"), "{out}");
        assert!(out.contains(t::DEGRADED_NO_CATALOG), "{out}");
        assert!(!out.contains("network-enabled") && !out.contains("http"), "{out}");
    }

    #[test]
    fn a_seed_reference_stands_for_its_key_on_the_machine_that_rolled_it() {
        let (proj, skill) = fixture("seed-reference", &[("mode-persuade", MODE_FILE)]);
        let (code, first) = seed(&proj, &skill, false, &["--scope", "direction", "--mode", "persuade", "--from", "3f9a1c2e"]);
        assert_eq!(code, 0, "{first}");
        let reference = tl(&proj).reference("3f9a1c2e").unwrap();
        assert!(first.contains(&format!("SEED REFERENCE: {reference}.")), "{first}");
        // The reference reproduces the same deal, keyed by the real key.
        let (code, again) = seed(&proj, &skill, false, &["--scope", "direction", "--mode", "persuade", "--from", &reference]);
        assert_eq!((code, again), (0, first));
        // A reference rolled elsewhere is refused with the way out, never rolled as a key.
        let env = Env::from([
            ("IMPECCABLE_SKILL_DIR".into(), skill.to_string_lossy().into_owned()),
            ("IMPECCABLE_NO_STALENESS_CHECK".into(), "1".into()),
            ("IMPECCABLE_SEED_SALT".into(), "test-salt".into()),
            ("HOME".into(), proj.join("home").to_string_lossy().into_owned()),
        ]);
        let (mut io, cap) = Io::captured("", proj.clone(), env);
        let unknown = tl(&proj).reference("elsewhere").unwrap();
        let argv: Vec<String> = ["--scope", "direction", "--from", unknown.as_str()].iter().map(|s| s.to_string()).collect();
        assert_eq!(run(&argv, &mut io), 1);
        let err = String::from_utf8(cap.stderr.borrow().clone()).unwrap();
        assert!(err.contains("is a seed reference this machine has no record of") && err.contains("pass the original key with --from"), "{err}");
    }

    #[test]
    fn check_seed_none_writes_no_seed_salt_and_a_bad_scope_is_refused() {
        let (proj, skill) = fixture("check-seed-none", &[("mode-persuade", MODE_FILE)]);
        let home = proj.join("home");
        let run_as = |args: &[&str]| {
            let env = Env::from([
                ("IMPECCABLE_SKILL_DIR".into(), skill.to_string_lossy().into_owned()),
                ("IMPECCABLE_NO_STALENESS_CHECK".into(), "1".into()),
                ("HOME".into(), home.to_string_lossy().into_owned()),
                ("USERPROFILE".into(), home.to_string_lossy().into_owned()),
            ]);
            let (mut io, cap) = Io::captured("", proj.clone(), env);
            let code = run(&args.iter().map(|s| s.to_string()).collect::<Vec<_>>(), &mut io);
            let out = String::from_utf8(cap.stdout.borrow().clone()).unwrap();
            let err = String::from_utf8(cap.stderr.borrow().clone()).unwrap();
            (code, out, err)
        };
        assert_eq!(run_as(&["--check-seed", "none"]).0, 1);
        assert!(!home.join(".impeccable/seed-salt").exists(), "--check-seed none writes no seed-salt");
        assert_eq!(run_as(&["--scope", "nowhere"]), (1, String::new(), "concept-seed: --scope must be direction or surface\n".to_string()));
    }

    #[test]
    fn without_a_salt_the_roll_offers_no_reference_and_records_no_seed() {
        let (proj, skill) = fixture("no-salt", &[("mode-persuade", MODE_FILE)]);
        let home = proj.join("home");
        std::fs::create_dir_all(home.join(".impeccable")).unwrap();
        std::fs::write(home.join(".impeccable/seed-salt"), "corrupt\n").unwrap();
        let env = Env::from([
            ("IMPECCABLE_SKILL_DIR".into(), skill.to_string_lossy().into_owned()),
            ("IMPECCABLE_CATALOG_DIR".into(), std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../tests/fixtures/concept-catalog").to_string_lossy().into_owned()),
            ("IMPECCABLE_NO_STALENESS_CHECK".into(), "1".into()),
            ("HOME".into(), home.to_string_lossy().into_owned()),
            ("USERPROFILE".into(), home.to_string_lossy().into_owned()),
        ]);
        let (mut io, cap) = Io::captured("", proj.clone(), env);
        let argv: Vec<String> = ["--scope", "direction", "--from", "k1"].iter().map(|s| s.to_string()).collect();
        assert_eq!(run(&argv, &mut io), 0);
        let out = String::from_utf8(cap.stdout.borrow().clone()).unwrap();
        assert!(out.contains("SEED REFERENCE: unavailable on this machine") && out.contains("`seed: none (unavailable)`") && !out.contains("SEED REFERENCE: seed:"), "{out}");
        let record: Value = serde_json::from_str(&std::fs::read_to_string(proj.join(".impeccable/questions/roll.json")).unwrap()).unwrap();
        assert!(record.get("seed").is_none() && record.get("key").is_none(), "{record}");
    }

    #[test]
    fn check_seed_corroborates_a_reference_against_this_machine() {
        let (proj, skill) = fixture("check-seed", &[("mode-persuade", MODE_FILE)]);
        let check = |v: &str| {
            let env = Env::from([("IMPECCABLE_SEED_SALT".into(), "test-salt".into()), ("HOME".into(), proj.join("home").to_string_lossy().into_owned())]);
            let (mut io, cap) = Io::captured("", proj.clone(), env);
            let code = run(&["--check-seed".to_string(), v.to_string()], &mut io);
            let out = String::from_utf8(cap.stdout.borrow().clone()).unwrap();
            (code, out)
        };
        let reference = tl(&proj).reference("k1").unwrap();
        assert_eq!(check(&reference).0, 1, "not rolled yet");
        seed(&proj, &skill, true, &["--scope", "direction", "--from", "k1"]);
        let (code, out) = check(&reference);
        assert_eq!((code, out.starts_with("SEED KNOWN")), (0, true), "{out}");
        assert!(check("k1").1.starts_with("SEED UNKNOWN: not a seed reference"));
        assert_eq!(check("none").0, 1, "a salt exists here, so none means skipped");
    }

    #[test]
    fn a_key_keeps_one_salt_one_ledger_and_one_reference_across_every_salt_switch() {
        // (name, home for round 0, what changes, home for round 1)
        #[derive(Clone, Copy)]
        enum Home {
            Writable,
            Blocked,
        }
        #[derive(Clone, Copy)]
        enum Switch {
            Nothing,
            HomeSaltAppears,
            StrayProjectSalt,
        }
        let table = [
            ("project then home appears", Home::Blocked, Switch::HomeSaltAppears, Home::Writable),
            ("home then stray project", Home::Writable, Switch::StrayProjectSalt, Home::Writable),
            ("home only", Home::Writable, Switch::Nothing, Home::Writable),
            ("project only", Home::Blocked, Switch::Nothing, Home::Blocked),
            ("home becomes unusable", Home::Writable, Switch::Nothing, Home::Blocked),
        ];
        for (i, (name, before, switch, after)) in table.into_iter().enumerate() {
            let (proj, skill) = fixture(&format!("salt-table-{i}"), &[("mode-persuade", MODE_FILE)]);
            // A home that cannot hold a directory stands in for a sandbox's read-only one.
            let blocked = proj.join("blocked-home");
            std::fs::write(&blocked, "").unwrap();
            let writable = proj.join("home");
            std::fs::create_dir_all(writable.join(".impeccable")).unwrap();
            let home_of = |h: Home| match h {
                Home::Writable => writable.clone(),
                Home::Blocked => blocked.clone(),
            };
            let env_for = |h: Home| {
                let h = home_of(h).to_string_lossy().into_owned();
                Env::from([
                    ("IMPECCABLE_SKILL_DIR".into(), skill.to_string_lossy().into_owned()),
                    ("IMPECCABLE_CATALOG_DIR".into(), proj.join("no-such-catalog").to_string_lossy().into_owned()),
                    ("IMPECCABLE_NO_STALENESS_CHECK".into(), "1".into()),
                    ("IMPECCABLE_SELF".into(), "impeccable".into()),
                    ("HOME".into(), h.clone()),
                    ("USERPROFILE".into(), h),
                ])
            };
            let call = |h: Home, args: &[&str]| -> (i32, String) {
                let (mut io, cap) = Io::captured("", proj.clone(), env_for(h));
                let argv: Vec<String> = args.iter().map(|s| s.to_string()).collect();
                let code = run(&argv, &mut io);
                let out = String::from_utf8(cap.stdout.borrow().clone()).unwrap();
                (code, out)
            };
            let reference_in = |out: &str| -> String {
                let line = out.lines().find(|l| l.starts_with("SEED REFERENCE: ")).unwrap_or_else(|| panic!("{name}: no reference line: {out}"));
                line.trim_start_matches("SEED REFERENCE: ").split('.').next().unwrap().to_string()
            };
            let (code, out0) = call(before, &["--scope", "direction", "--from", "k1"]);
            assert_eq!(code, 0, "{name}");
            let ref0 = reference_in(&out0);
            assert!(ref0.starts_with("seed:"), "{name}: {ref0}");
            match switch {
                Switch::Nothing => {}
                Switch::HomeSaltAppears => {
                    std::fs::create_dir_all(writable.join(".impeccable")).unwrap();
                    std::fs::write(writable.join(".impeccable/seed-salt"), "0123456789abcdef0123456789abcdef\n").unwrap();
                }
                Switch::StrayProjectSalt => {
                    std::fs::write(proj.join(".impeccable/questions/seed-salt"), "fedcba9876543210fedcba9876543210\n").unwrap();
                }
            }
            let (code, out1) = call(after, &["--scope", "direction", "--from", "k1", "--reroll", "1"]);
            assert_eq!(code, 0, "{name}");
            assert_eq!(reference_in(&out1), ref0, "{name}: one reference per key");
            let ledgers: Vec<String> = std::fs::read_dir(proj.join(".impeccable/questions/seeds")).unwrap().flatten().map(|e| e.file_name().to_string_lossy().into_owned()).filter(|n| n.ends_with(".json")).collect();
            assert_eq!(ledgers, vec![format!("{}.json", ref0.trim_start_matches("seed:"))], "{name}: one ledger, named by the reference");
            // The reference resolves: --check-seed, and --from reproduces round 1.
            let (code, out) = call(after, &["--check-seed", &ref0]);
            assert_eq!(code, 0, "{name}: {out}");
            let (code, again) = call(after, &["--scope", "direction", "--from", &ref0, "--reroll", "1"]);
            assert_eq!((code, again == out1), (0, true), "{name}: --from by reference reproduces the deal");
            // The ledger resolves the reference back to the key under the home in force.
            assert_eq!(Ledger::new(&env_for(after), &proj.to_string_lossy()).resolve(&ref0).as_deref(), Ok("k1"), "{name}");
        }
    }

    #[test]
    fn a_generated_key_takes_the_primary_salt_and_resolves() {
        let (proj, skill) = fixture("fresh-key", &[("mode-persuade", MODE_FILE)]);
        let (code, out) = seed(&proj, &skill, true, &["--scope", "direction"]);
        assert_eq!(code, 0, "{out}");
        let reference = out.lines().find_map(|l| l.strip_prefix("SEED REFERENCE: ")).unwrap().split('.').next().unwrap().to_string();
        let ledgers: Vec<String> = std::fs::read_dir(proj.join(".impeccable/questions/seeds")).unwrap().flatten().map(|e| e.file_name().to_string_lossy().into_owned()).filter(|n| n.ends_with(".json")).collect();
        assert_eq!(ledgers, vec![format!("{}.json", reference.trim_start_matches("seed:"))]);
        let key = tl(&proj).resolve(&reference).unwrap();
        assert!(key.len() == 32 && key.bytes().all(|b| b.is_ascii_hexdigit()), "{key}");
        assert_eq!(tl(&proj).reference(&key).unwrap(), reference, "the searched path agrees with the fresh one");
    }

    #[test]
    fn presentation_emits_image_gen_fallback_when_openai_key_set() {
        let mut env = Env::from([("IMPECCABLE_SELF".to_string(), "impeccable".to_string())]);
        let no_key = super::presentation_block(&env, ".", "direction", 0, false, None, Some("persuade"), None);
        assert!(!no_key.contains("IMAGE_GEN_AVAILABLE:"), "{no_key}");

        env.insert("OPENAI_API_KEY".to_string(), "sk-test".to_string());
        let with_key = super::presentation_block(&env, ".", "direction", 0, false, None, Some("persuade"), None);
        assert!(with_key.contains("- IMAGE_GEN_AVAILABLE: Prefer a harness-native image tool whenever one exists."), "{with_key}");
        assert!(with_key.contains("Visualizing a direction before building it measurably strengthens the result."), "{with_key}");

        // Single-card degraded direction rounds declare no comp, so no image-gen line.
        let degraded = super::presentation_block(&env, ".", "direction", 0, true, None, Some("persuade"), None);
        assert!(!degraded.contains("IMAGE_GEN_AVAILABLE:"), "{degraded}");

        // Degraded surface rounds still declare comps, so they keep the image-gen fallback line.
        let degraded_surface = super::presentation_block(&env, ".", "surface", 0, true, None, Some("persuade"), None);
        assert!(degraded_surface.contains("- IMAGE_GEN_AVAILABLE: Prefer a harness-native image tool whenever one exists."), "{degraded_surface}");
    }
}
