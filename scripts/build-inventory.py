"""Build the traceability matrix and inventory.md from the evidence base.

Usage: python3 scripts/build-inventory.py   (needs the sources in opensrc/; see scripts/fetch-sources.sh)

Inputs (all under evidence/):
  inventory.head.md, inventory.triggers.md   hand-written sections
  directives/*.jsonl                          extracted directives (extraction-brief.md)
  skips/*.jsonl                               skip ledger (extraction-brief.md, backfill pass)
  classification/*.rows.jsonl|clusters.jsonl  classification (classification-brief.md)
  decisions.jsonl, taxonomy.json              owner decisions (ADRs) and skill ownership (ADR-0005)
Outputs (generated, gitignored):
  evidence/matrix.jsonl   one row per directive: id, repo, unit, path, line, quote, fate, fate_target, fate_reason, target
  evidence/inventory.md   the human-readable inventory
Token costs are chars/4 estimates.
"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check import frontmatter as parse_frontmatter, jsonl, tok  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"
SRC = {"impeccable": "opensrc/impeccable", "emilkowalski-skills": "opensrc/emilkowalski-skills",
       "ibelick-skills": "opensrc/skills"}
TEXT = {".md", ".yaml", ".yml", ".json", ".txt"}
CODE = {".js", ".mjs", ".ts", ".css", ".html", ".sh", ".py", ".cmd"}
CONCERN_ORDER = ["typography", "color", "layout-spacing", "visual-detail", "taste", "responsive", "motion",
                 "performance", "interaction", "accessibility", "copy", "components", "design-system",
                 "design-process", "critique-audit", "platform-native", "metadata", "media-production",
                 "tooling", "agent-behavior"]


def jl(pattern):
    for f in sorted(EVIDENCE.glob(pattern)):
        yield from jsonl(f)


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def frontmatter(text):
    """A source unit's frontmatter fields plus its body length in characters and whether it's user-only."""
    fields, body = parse_frontmatter(text)
    fields = fields or {}
    return {**fields, "body": len(body), "user_only": fields.get("disable-model-invocation") == "true"}


directives = list(jl("directives/*.jsonl"))
skips = list(jl("skips/*.jsonl"))
cls = {r["id"]: r for r in jl("classification/*.rows.jsonl")}
clusters = {c["cluster"]: c for c in jl("classification/*.clusters.jsonl")}
# Later batches (engine-text) join rows into earlier clusters.
for j in jl("classification/*.joins.jsonl"):
    c = clusters[j["cluster"]]
    c["members"] = list(dict.fromkeys(c["members"] + j["add_members"]))
    c["repos"] = sorted(set(c.get("repos", [])) | {"impeccable"})
by_unit = collections.Counter((d["repo"], d["unit"]) for d in directives)

# Lead review of contradictions (classification/review.jsonl). A rejected contradiction is reclassified on its rows.
review = {r["cluster"]: r for r in jl("classification/review.jsonl")}
for cid, rv in review.items():
    if rv["verdict"] == "rejected" and cid in clusters:
        clusters[cid]["contradiction"] = None
        clusters[cid]["relation"] = rv["relation"]
        for rid in clusters[cid]["members"]:
            if cls.get(rid, {}).get("fate_reason") == "contradiction":
                cls[rid].update(relation=rv["relation"], fate=rv["fate"], fate_reason=f"contradiction rejected in lead review ({cid})")
# Owner decisions (decisions.jsonl): ordered rules, each citing its ADR, applied after classification.
dir_by_id = {d["id"]: d for d in directives}


def matches(rid, m):
    d, k = dir_by_id[rid], cls[rid]
    return all([
        "unit_in" not in m or d["unit"] in m["unit_in"],
        "repo" not in m or d["repo"] == m["repo"],
        "fate_reason" not in m or k.get("fate_reason") == m["fate_reason"],
        "fate" not in m or k.get("fate") == m["fate"],
        "cluster_in" not in m or k.get("cluster") in m["cluster_in"],
        "id_in" not in m or rid in m["id_in"],
        "side_with_prefix" not in m or any(
            rid in s.get("ids", []) and any(i.startswith(m["side_with_prefix"]) for i in s.get("ids", []))
            for s in ((clusters.get(k.get("cluster")) or {}).get("contradiction") or {}).get("sides", [])),
        "condition_any" not in m or any(t in (d.get("condition") or "") for t in m["condition_any"]),
        "condition_none" not in m or not any(t in (d.get("condition") or "") for t in m["condition_none"]),
    ])


decisions = list(jl("decisions.jsonl"))
for dec in decisions:
    for rid in cls:
        if matches(rid, dec["match"]):
            cls[rid].update(dec["set"])
            if dec["set"].get("fate") in ("keep", "drop", "pending"):
                cls[rid].pop("fate_target", None)
# Rows waiting on a pending canonical (engine-text batch) resolve once decisions have settled that canonical.
for rid, k in cls.items():
    if k.get("fate_reason") == "canonical-pending":
        tgt = cls.get(k.get("fate_target"), {})
        if tgt.get("fate") == "keep":
            k.update(fate="merge", fate_reason="")
        elif tgt.get("fate") == "drop":
            k.update(fate="drop", fate_reason=f"canonical {k['fate_target']} dropped: {tgt.get('fate_reason', '')}")
            k.pop("fate_target", None)
# Duplicates of a kept canonical merge into it; merges whose target was dropped are promoted to keep.
for rid, k in cls.items():
    c = clusters.get(k.get("cluster"), {})
    canon = c.get("canonical")
    if (k.get("fate") == "keep" and k.get("relation", "").startswith("duplicated") and canon and canon != rid
            and cls.get(canon, {}).get("fate") == "keep"):
        k.update(fate="merge", fate_target=canon)
for rid, k in cls.items():
    if k.get("fate") == "merge" and cls.get(k.get("fate_target"), {}).get("fate") == "drop":
        k.update(fate="keep", fate_reason=f"promoted: merge target {k['fate_target']} dropped")
        k.pop("fate_target", None)

# Target skill per row (taxonomy.json, ADR-0005): unit owner first, then concern owner. Merged rows follow their target.
tax = json.loads((EVIDENCE / "taxonomy.json").read_text()) if (EVIDENCE / "taxonomy.json").is_file() else None


def owner(rid):
    d = dir_by_id[rid]
    for skill, units in (tax or {}).get("unit_owner", {}).items():
        if d["unit"] in units:
            return skill
    return (tax or {}).get("concern_owner", {}).get(d["concern"], "?")


def target(rid):
    k = cls[rid]
    if k.get("fate") == "merge" and k.get("fate_target") in cls:
        return owner(k["fate_target"])
    return owner(rid) if k.get("fate") in ("keep", "pending", "merge") else ""


head_intro, head_rest = (EVIDENCE / "inventory.head.md").read_text().rstrip().split("\n## 1. Sources", 1)
out = [head_intro.rstrip(), ""]

# Section 0: headline findings
multi = [c for c in clusters.values() if len(set(c.get("repos", []))) > 1]
rel = collections.Counter(r["relation"] for r in cls.values())
pend_scope = collections.Counter(r["fate_reason"] for r in cls.values() if r.get("fate") == "pending")
repo_rows = collections.Counter(d["repo"] for d in directives)
dc_by = collections.Counter(dir_by_id[i]["concern"] for i, r in cls.items() if r["relation"] == "duplicated-cross")
out += ["## 0. Headline findings (generated)", "",
        f"- **{len(directives)} directives**: impeccable {repo_rows['impeccable']}, emil {repo_rows['emilkowalski-skills']}, "
        f"ibelick {repo_rows['ibelick-skills']}. Plus {len(skips)} skip-ledger entries covering the non-directive prose.",
        f"- **Cross-repo overlap at directive level is small.** {rel['duplicated-cross']} rows ({rel['duplicated-cross'] / len(cls):.0%}) "
        f"duplicate a directive in another repo. {len(multi)} of {len(clusters)} clusters span more than one repo; the rest are single-repo. "
        f"Overlap concentrates in: " + ", ".join(f"{k} {v}" for k, v in dc_by.most_common(4)) + ".",
        f"- **Most duplication is within a repo**: {rel['duplicated-intra']} `duplicated-intra` rows, mostly the same directive restated "
        "across a repo's own skills or summary tables (e.g. emil's easing values in animate, emil-design-eng, review-animations, improve-animations).",
        f"- **{len([c for c in clusters.values() if c.get('contradiction')])} contradictions**, concentrated in motion, critique/audit "
        "procedure and DESIGN.md format. Several sit inside one repo.",
        f"- **Scope decisions gate {sum(v for k, v in pend_scope.items() if k.startswith('scope') or k == 'harness')} rows**: "
        + ", ".join(f"{k} {v}" for k, v in pend_scope.most_common() if k.startswith("scope") or k == "harness")
        + f". Taxonomy gates {pend_scope['taxonomy']} routing rows.",
        "- **Known limitation**: classification ran in 8 concern batches. A directive restated under two concerns in different batches "
        "(e.g. reduced motion under `motion` and under `accessibility`) sits in two clusters. Owner assignment by concern in Phase 2 "
        "surfaces these; they are not counted as `duplicated-cross` above.", "", "## 1. Sources" + head_rest, ""]

# Section 5: unit inventory
out += ["## 5. Unit inventory", "",
        "Token tiers: **always** = name + description, in every session's skill listing (0 when user-only). "
        "**invoke** = `SKILL.md` body when the skill loads. **refs** = other text files in the skill dir, loaded on demand. "
        "**code** = scripts, executed but not loaded. chars/4 estimates.", ""]
for repo in ("emilkowalski-skills", "ibelick-skills"):
    base = ROOT / SRC[repo] / "skills"
    out += [f"### {repo}", "", "| Skill | Description (frontmatter, exact) | Other files | always | invoke | refs | code | Directives |",
            "|---|---|---|---|---|---|---|---|"]
    tot = [0, 0, 0, 0]
    for d in sorted(p for p in base.iterdir() if (p / "SKILL.md").is_file()):
        fm = frontmatter((d / "SKILL.md").read_text())
        refs = code = 0
        others = []
        for f in sorted(d.rglob("*")):
            if f.is_file() and f.name != "SKILL.md":
                others.append(str(f.relative_to(d)))
                n = f.stat().st_size
                if f.suffix in TEXT:
                    refs += n
                elif f.suffix in CODE:
                    code += n
        row = [0 if fm["user_only"] else tok(len(d.name) + len(fm.get("description", ""))), tok(fm["body"]), tok(refs), tok(code)]
        tot = [a + b for a, b in zip(tot, row)]
        name = f"`{d.name}`" + (" (user-only)" if fm["user_only"] else "")
        out.append(f"| {name} | {cell(fm.get('description', ''))} | {cell(', '.join(others)) or '--'} | "
                   + " | ".join(map(str, row)) + f" | {by_unit[(repo, d.name)]} |")
    out += [f"| **total** | | | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} | |", ""]

imp = ROOT / SRC["impeccable"]
src_fm = frontmatter((imp / "skill/SKILL.src.md").read_text())
plug_fm = frontmatter((imp / "plugin/skills/impeccable/SKILL.md").read_text())
out += ["### impeccable", "",
        "One skill, 24 commands routed to `reference/<command>.md`, 5 agents, 3 hooks, an engine launcher and a 63-rule detector registry. "
        "Paths cite `skill/` (source of truth; `plugin/` is generated from it).", "",
        f"- `skill/SKILL.src.md` `description` (non-Claude harnesses, exact): \"{src_fm.get('description', '')}\"",
        f"- `claude-code-description`, shipped as `plugin/skills/impeccable/SKILL.md` `description` (exact): \"{plug_fm.get('description', '')}\"",
        f"- always: {tok(len('impeccable') + len(plug_fm.get('description', '')))} tokens (Claude Code) / "
        f"{tok(len('impeccable') + len(src_fm.get('description', '')))} (other harnesses); invoke: {tok(plug_fm['body'])}.",
        "- Runtime output is also loaded: engine verbs print blocks into context (e.g. `concept-seed --mode` prints MODE RULES). "
        "That cost can't be measured statically and is left to Phase 3.", "",
        "| Unit | Kind | File | Loaded | Tokens | Directives |", "|---|---|---|---|---|---|"]
for f in sorted((imp / "skill/reference").glob("*.md")):
    out.append(f"| `{f.stem}` | reference | `skill/reference/{f.name}` | on demand | {tok(f.stat().st_size)} | {by_unit[('impeccable', f.stem)]} |")
for f in sorted((imp / "skill/agents").glob("*.md")):
    fm = frontmatter(f.read_text())
    u = "agent:" + f.stem.removeprefix("impeccable-")
    out.append(f"| `{u}` | agent | `skill/agents/{f.name}` | as subagent; description always | {tok(fm['body'])} (+{tok(len(fm.get('description', '')))}) | {by_unit[('impeccable', u)]} |")
for f in sorted((imp / "plugin/skills/impeccable/reference/degraded").glob("*.md")):
    out.append(f"| `degraded/{f.stem}` | inline fallback of agent | `plugin/skills/impeccable/reference/degraded/{f.name}` | harnesses without subagents | {tok(f.stat().st_size)} | 0 (generated copy) |")
out.append(f"| `hooks.json` | hooks | `plugin/hooks/hooks.json` (SessionStart, PostToolUse Edit\\|Write, Stop) | runs engine `hook` | -- | {by_unit[('impeccable', 'hooks.json')]} |")
out.append(f"| `registry` | detector rules | `crates/foundation/src/registry.rs` (63 built-ins) | enforced by engine | -- | {by_unit[('impeccable', 'registry')]} |")
for f in sorted((imp / "skill/scripts").rglob("*")):
    if f.is_file():
        out.append(f"| `{f.name}` | script/data | `skill/scripts/{f.relative_to(imp / 'skill/scripts')}` | executed / read by engine | {tok(f.stat().st_size)} (not loaded) | -- |")
out.append("")
out += ["Plugin manifests and assets: impeccable `plugin/.claude-plugin/plugin.json` (4.13.16); emil `.claude-plugin/{plugin,marketplace}.json` + `icon.png`; "
        "ibelick `.claude-plugin/{plugin,marketplace}.json`, `opencode.json`, `assets/cover.png`, `skills/improve-ui/agents/openai.yaml` (Codex/ChatGPT interface).", "",
        f"emil root files `ui-cheatsheet.md` ({by_unit[('emilkowalski-skills', 'ui-cheatsheet')]} directives) and `performance-cheatsheet.md` "
        f"({by_unit[('emilkowalski-skills', 'performance-cheatsheet')]}) are not skills. No skill or the README references them, so no harness loads them.", ""]

out += [(EVIDENCE / "inventory.triggers.md").read_text().rstrip(), ""]

# Section 7: overlap by concern, and contradictions
REL = ["duplicated-cross", "duplicated-intra", "complementary", "contradictory", "unique"]
out += ["## 7. Overlap by concern", "",
        "Relation counts per concern (rows). `duplicated-cross` = same directive in another repo. Unclassified rows are listed as `--`.", "",
        "| Concern | Rows | impeccable | emil | ibelick | " + " | ".join(REL) + " | clusters |", "|---" * (6 + len(REL)) + "|"]
for con in CONCERN_ORDER:
    rows = [d for d in directives if d["concern"] == con]
    rc = collections.Counter(cls.get(d["id"], {}).get("relation", "--") for d in rows)
    rp = collections.Counter(d["repo"] for d in rows)
    ncl = len({cls[d["id"]]["cluster"] for d in rows if d["id"] in cls})
    out.append(f"| {con} | {len(rows)} | {rp['impeccable']} | {rp['emilkowalski-skills']} | {rp['ibelick-skills']} | "
               + " | ".join(str(rc[r]) for r in REL) + f" | {ncl} |")
out.append("")

contra = [c for c in clusters.values() if c.get("contradiction")]
out += ["### Contradictions", "",
        f"{len(contra)} clusters with incompatible directives for the same target. Each one is resolved in Phase 2 (ADR or glossary entry); "
        "its rows stay `pending: contradiction` until then. The lead read every side's quote. Where a contradiction needed source "
        "context, the verdict is recorded in `classification/review.jsonl`.", ""]
rejected = [r for r in review.values() if r["verdict"] == "rejected"]
if rejected:
    out += ["Rejected as contradictions in lead review (rows reclassified `complementary`, fate `keep`):", ""]
    out += [f"- {r['cluster']}: {cell(r['note'])}" for r in rejected] + [""]


def within_one_repo(cluster):
    """Every side's ids share one repo prefix (IMP-, EMIL-, IBE-)."""
    sides = cluster["contradiction"].get("sides", [])
    return len({i.split("-")[0] for side in sides for i in side.get("ids", [])}) == 1


for c in sorted(contra, key=lambda c: c["cluster"]):
    x = c["contradiction"]
    note = review.get(c["cluster"], {}).get("note")
    tag = " *(within one repo)*" if within_one_repo(c) else ""
    out.append(f"- **{c['cluster']}** ({c.get('concern', '')}){tag}: {cell(x.get('axis', ''))}" + (f" -- review: {cell(note)}" if note else ""))
    for s in x.get("sides", []):
        ids = s.get("ids", [])
        first = dir_by_id.get(ids[0]) if ids else None
        loc = f"`{first['path']}:{first['line']}`" if first else ""
        out.append(f"  - {cell(s.get('position', ''))} ({', '.join(ids)}) {loc}: \"{cell(s.get('quote', ''))}\"")
out.append("")

# Section 8: fate summary
pend = collections.Counter(f"pending: {r.get('fate_reason', '?')}" if r.get("fate") == "pending" else r.get("fate", "?")
                           for r in cls.values())
out += ["## 8. Fate summary", "", "| Fate | Rows |", "|---|---|"]
out += [f"| {k} | {v} |" for k, v in sorted(pend.items(), key=lambda kv: -kv[1])]
out += [f"| unclassified | {sum(1 for d in directives if d['id'] not in cls)} |", ""]
if tax:
    per = collections.defaultdict(collections.Counter)
    for rid, k in cls.items():
        if k.get("fate") in ("keep", "pending"):
            per[owner(rid)][k["fate"]] += 1
    src = collections.defaultdict(collections.Counter)
    for rid, k in cls.items():
        if k.get("fate") in ("keep", "pending"):
            src[owner(rid)][dir_by_id[rid]["repo"]] += 1
    out += ["### Rows per target skill (ADR-0005)", "",
            "Surviving rows (`keep` + `pending`; merged rows fold into their target) per owning skill, by source repo.", "",
            "| Skill | keep | pending | impeccable | emil | ibelick |", "|---|---|---|---|---|---|"]
    for s in tax["skills"] + ["?"]:
        if s in per:
            out.append(f"| {s} | {per[s]['keep']} | {per[s]['pending']} | {src[s]['impeccable']} | "
                       f"{src[s]['emilkowalski-skills']} | {src[s]['ibelick-skills']} |")
    out.append("")

# Section 9: traceability matrix
out += ["## 9. Traceability matrix", "",
        "Every source directive, grouped by concern. **Fate**: `keep`, `merge -> <id>` (folded into that row), "
        "`drop (<reason>)`, or `pending (<decision>)` until a Phase 2 decision resolves it. **Cluster** links rows that answer the same question; "
        "cluster statements are in `classification/*.clusters.jsonl`.", ""]
for con in CONCERN_ORDER:
    rows = sorted((d for d in directives if d["concern"] == con), key=lambda d: (cls.get(d["id"], {}).get("cluster", "~"), d["id"]))
    if not rows:
        continue
    out += [f"### {con} ({len(rows)})", "", "| Id | Source | Directive | Str. | Cond. | Cluster | Relation | Fate | Target |", "|---|---|---|---|---|---|---|---|---|"]
    for d in rows:
        k = cls.get(d["id"], {})
        fate = k.get("fate", "--")
        if fate == "merge":
            fate = f"merge -> {k.get('fate_target', '?')}"
        elif fate in ("drop", "pending") or k.get("fate_reason"):
            fate = f"{fate} ({k.get('fate_reason', '')})" if k.get("fate_reason") else fate
        out.append(f"| {d['id']} | `{d['path'].removeprefix('opensrc/')}:{d['line']}` | {cell(d['directive'])} | {d['strength']} | "
                   f"{cell(d.get('condition', ''))} | {k.get('cluster', '--')} | {k.get('relation', '--')} | {cell(fate)} | {target(d['id']) if tax and d['id'] in cls else ''} |")
    out.append("")

# Section 10: skip ledger
out += ["## 10. Skip ledger", "",
        "Source prose lines that carry no directive, with the reason. Together with section 9 this covers every prose line of every source `.md` file.", "",
        "| Source | Lines | Reason | Note |", "|---|---|---|---|"]
for s in sorted(skips, key=lambda s: (s["path"], s["line"])):
    rng = f"{s['line']}" if s["line"] == s["line_end"] else f"{s['line']}-{s['line_end']}"
    out.append(f"| `{s['path'].removeprefix('opensrc/')}` | {rng} | {s['reason']} | {cell(s.get('note', ''))} |")
out.append("")

(EVIDENCE / "inventory.md").write_text("\n".join(out))
with (EVIDENCE / "matrix.jsonl").open("w") as f:
    for d in directives:
        k = cls.get(d["id"], {})
        f.write(json.dumps({"id": d["id"], "repo": d["repo"], "unit": d["unit"], "concern": d["concern"], "path": d["path"],
                            "line": d["line"], "quote": d["quote"], "directive": d["directive"], "cluster": k.get("cluster"),
                            "fate": k.get("fate"), "fate_target": k.get("fate_target"), "fate_reason": k.get("fate_reason", ""),
                            "target": target(d["id"]) if tax and d["id"] in cls else ""}) + "\n")
print(f"wrote inventory.md: {len(directives)} directives, {len(cls)} classified, {len(clusters)} clusters, {len(contra)} contradictions, {len(skips)} skips")
