"""Static checks for the ui plugin: token, license, service, canon, lint and guide rules (ADR-0006, ADR-0008,
ADR-0009, ADR-0014, ADR-0015).

Usage: python3 scripts/check.py [tokens|license|service|canon|lint|guide ...]   (default: all)

Every check prints its problems and the run exits 1 if any check found one.
`canon` runs the built engine's detector ($UIE_BIN, else engine/target/release/uie).
"""
import dataclasses
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECKS = ("tokens", "license", "service", "canon", "lint", "guide")
HEADER = "Derived from pbakaus/impeccable@c28cabf, modified"
DESCRIPTION_CAP = 200  # tokens per skill description (ADR-0015)
DESCRIPTIONS_TOTAL_CAP = 1200
BODY_CAP = 3000  # tokens per SKILL.md body (ADR-0015)
NOTICE_NAMES = ["emilkowalski/skills", "ibelick/skills", "pbakaus/impeccable", "ehmo/platform-design-skills", "NOTICE"]
LICENSE_FILES = ["impeccable-Apache-2.0.txt", "impeccable-NOTICE.md", "emilkowalski-skills-MIT.txt",
                 "ibelick-skills-MIT.txt", "ehmo-platform-design-skills-MIT.txt"]
# Files that may name the upstream project, because they describe origin (ADR-0014).
ORIGIN_FILES = {"THIRD_PARTY_NOTICES.md", "LICENSE"}
SERVICE_HOSTS = ["impeccable.style", "api.impeccable"]
# Shared easing tokens; one value everywhere (ADR-0008, emil scripts/evals/lint.mjs).
CANONICAL_TOKENS = {
    "--ease-out": "cubic-bezier(0.23, 1, 0.32, 1)",
    "--ease-in-out": "cubic-bezier(0.77, 0, 0.175, 1)",
    "--ease-drawer": "cubic-bezier(0.32, 0.72, 0, 1)",
}
DERIVED_LIST = "scripts/derived-files.txt"  # plugin files derived from impeccable, fixed at the fork (ADR-0004)


def tok(chars):
    """Token estimate: characters / 4."""
    return round(chars / 4)


def frontmatter(text):
    """Parse flat `key: value` frontmatter, with `>`/`|` block scalars. Returns (fields or None, body)."""
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return None, text
    fields, key, block = {}, None, []
    for line in m.group(1).split("\n"):
        kv = re.match(r"^([\w-]+):\s*(.*)$", line)
        if kv and not line.startswith(" "):
            if key and block:
                fields[key] = " ".join(block)
            key, val = kv.group(1), kv.group(2).strip()
            block = []
            if val in (">", "|", ">-", "|-"):
                fields[key] = ""
            else:
                if val[:1] in "'\"" and val[-1:] == val[:1] and len(val) > 1:
                    val = val[1:-1]
                fields[key], key = val, None
        elif key and line.startswith(" "):
            block.append(line.strip())
    if key and block:
        fields[key] = " ".join(block)
    return fields, text[m.end():]


def skills(root):
    base = root / "plugin/skills"
    return sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


def user_only(path):
    """Whether a SKILL.md is invoked only by the user typing it, so the model never sees or loads it."""
    fields, _ = frontmatter(path.read_text()) if path.is_file() else (None, "")
    return (fields or {}).get("disable-model-invocation") == "true"


def model_skills(root):
    return [d for d in skills(root) if not user_only(d / "SKILL.md")]


def agents(root):
    return sorted((root / "plugin/agents").glob("*.md"))


def description_tokens(path):
    """Always-on cost of a skill or agent file: its name and description, or 0 for a user-only skill."""
    fields, _ = frontmatter(path.read_text())
    fields = fields or {}
    if user_only(path):
        return 0
    return tok(len(fields.get("name", path.stem)) + len(fields.get("description", "")))


def check_tokens(root):
    """Token caps (ADR-0015): each skill description, all descriptions together, and each SKILL.md body."""
    problems, total = [], 0
    for d in skills(root):
        main = d / "SKILL.md"
        if not main.is_file():
            continue
        desc = description_tokens(main)
        total += desc
        if desc > DESCRIPTION_CAP:
            problems.append(f"tokens: {d.name} description is {desc} tokens (cap {DESCRIPTION_CAP})")
        body = tok(len(frontmatter(main.read_text())[1]))
        if body > BODY_CAP:
            problems.append(f"tokens: {d.name} SKILL.md body is {body} tokens (cap {BODY_CAP})")
    if total > DESCRIPTIONS_TOTAL_CAP:
        problems.append(f"tokens: descriptions total {total} tokens (cap {DESCRIPTIONS_TOTAL_CAP})")
    return problems


ENGINE_COMMENTED = {".rs", ".toml", ".md", ".js", ".mjs", ".ts", ".html", ".css"}  # file types that can carry a header
# Engine files that are not impeccable's work: notices, and a third-party library under its own license.
ENGINE_NOT_DERIVED = {"NOTICE.md", "modern-screenshot.umd.js"}


def engine_derived(rel):
    """Whether `rel` (relative to engine/) is impeccable source that must carry the derivation header. Build output and
    the vendored test data under engine/tests (fixtures, recorded oracle vectors) are upstream's inputs, not its code."""
    return (rel.suffix in ENGINE_COMMENTED and rel.name not in ENGINE_NOT_DERIVED
            and "target" not in rel.parts and rel.parts[0] != "tests")


def check_license(root):
    problems = []
    plugin = root / "plugin"
    notices = plugin / "THIRD_PARTY_NOTICES.md"
    text = notices.read_text() if notices.is_file() else ""
    problems += [f"license: THIRD_PARTY_NOTICES.md doesn't name {n}" for n in NOTICE_NAMES if n not in text]
    problems += [f"license: plugin/licenses/{n} is missing" for n in LICENSE_FILES if not (plugin / "licenses" / n).is_file()]
    # Impeccable-derived files: the plugin files listed at the fork, plus the vendored engine.
    derived = set()
    listed = root / DERIVED_LIST
    if listed.is_file():
        for rel in (l.strip() for l in listed.read_text().splitlines()):
            if not rel or rel.startswith("#"):
                continue
            if not (root / rel).is_file():
                problems.append(f"license: {DERIVED_LIST} lists {rel}, which doesn't exist; update the list if it moved")
            derived.add(rel)
    engine = root / "engine"
    if engine.is_dir():
        derived |= {str(p.relative_to(root)) for p in engine.rglob("*") if p.is_file() and engine_derived(p.relative_to(engine))}
    for rel in sorted(derived):
        p = root / rel
        if p.is_file() and HEADER not in p.read_text(errors="replace"):
            problems.append(f"license: {rel} is derived from impeccable but lacks the header \"{HEADER}\"")
    # No user-facing name uses the trademark: paths, frontmatter names, env vars (ADR-0014).
    if plugin.is_dir():
        for p in sorted(plugin.rglob("*")):
            rel = p.relative_to(plugin)
            if rel.parts[0] == "licenses" or rel.name in ORIGIN_FILES:
                continue
            if "impeccable" in str(rel).lower():
                problems.append(f"license: plugin/{rel} has \"impeccable\" in its path")
            if p.is_file():
                body = p.read_text(errors="replace")
                fields, _ = frontmatter(body)
                if fields and "impeccable" in fields.get("name", "").lower():
                    problems.append(f"license: plugin/{rel} is named {fields['name']}")
                for env in sorted(set(re.findall(r"\bIMPECCABLE_\w+", body))):
                    problems.append(f"license: plugin/{rel} uses env var {env} (rename to UIE_*)")
                # Prose and code may name the upstream only in the derivation header.
                for n, line in enumerate(body.splitlines(), 1):
                    if re.search(r"impeccable(?!_)", line, re.I) and HEADER not in line:
                        problems.append(f"license: plugin/{rel}:{n} names Impeccable; only the derivation header may")
    return problems


def check_service(root):
    problems = []
    for top in ("plugin", "engine"):
        base = root / top
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if not p.is_file() or {"target", "licenses"} & set(p.relative_to(base).parts):
                continue
            text = p.read_text(errors="replace") if p.stat().st_size < 5_000_000 else ""
            for host in SERVICE_HOSTS:
                if host in text:
                    problems.append(f"service: {p.relative_to(root)} names the hosted service ({host}); ADR-0006 strips it")
    if (root / "engine/crates/account").exists():
        problems.append("service: engine/crates/account exists; ADR-0006 removes the account crate")
    return problems


CANON_LANGS = {"css", "js", "jsx", "ts", "tsx", "html"}  # fence languages the detector reads; each is its file suffix
# A curve the detector must flag, so a detector that flags nothing can't pass the canon check vacuously.
BOUNCE_PROBE = ".probe { transition: transform 300ms cubic-bezier(0.68, -0.55, 0.265, 1.55); }\n"
ENGINE_BUILD = "cargo build --release -p uie --manifest-path engine/Cargo.toml"


@dataclasses.dataclass(frozen=True)
class CanonExample:
    source: str  # repo-relative markdown file the code block came from
    line: int  # line of the block's opening fence
    suffix: str
    code: str


@dataclasses.dataclass(frozen=True)
class Finding:
    """One detector finding, as `uie detect --json` reports it."""
    rule: str
    file: str
    line: int
    snippet: str

    @staticmethod
    def parse_all(raw):
        """The findings in `raw`, or None when it is not a list of findings."""
        if not isinstance(raw, list):
            return None
        out = []
        for f in raw:
            if not (isinstance(f, dict) and isinstance(f.get("antipattern"), str) and isinstance(f.get("file"), str)):
                return None
            line = f.get("line")
            out.append(Finding(f["antipattern"], f["file"], line if isinstance(line, int) else 0, str(f.get("snippet", ""))))
        return out


def canon_examples(root):
    """Every code block in the motion skill a detector can scan: the canonical motion examples (ADR-0008)."""
    out = []
    for f in sorted((root / "plugin/skills/motion").rglob("*.md")):
        text = f.read_text()
        for m in re.finditer(r"^```(\w+)\n(.*?)^```", text, re.S | re.M):
            lang = m.group(1).lower()
            if lang in CANON_LANGS:
                out.append(CanonExample(str(f.relative_to(root)), text.count("\n", 0, m.start()) + 1, f".{lang}", m.group(2)))
    return out


def detect(binary, target):
    """The detector's findings for `target`, or a problem string when it can't run or prints something else."""
    cmd = f"`{binary} detect --json --no-config {target}`"
    try:
        done = subprocess.run([str(binary), "detect", "--json", "--no-config", str(target)],
                              capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"canon: {cmd} did not run ({e}); rebuild the engine with `{ENGINE_BUILD}` and rerun"
    try:
        findings = Finding.parse_all(json.loads(done.stdout))
    except json.JSONDecodeError:
        findings = None
    if findings is None:
        return (f"canon: {cmd} printed no findings list (exit {done.returncode}; stdout {done.stdout[:200]!r}; "
                f"stderr {done.stderr.strip()[:300]!r}); run it by hand to see why")
    return findings


def check_canon(root, binary):
    """The engine's detector must report nothing on the motion canon and still flag a bounce curve (ADR-0008,
    ADR-0009, ADR-0017): otherwise the hooks fight the skill they ship with."""
    if not (root / "engine").is_dir():
        return []
    if not pathlib.Path(binary).is_file():
        return [f"canon: no engine binary at {binary}; build it with `{ENGINE_BUILD}` (or set UIE_BIN) and rerun"]
    examples = canon_examples(root)
    with tempfile.TemporaryDirectory() as tmp:
        scan, probe = pathlib.Path(tmp) / "canon", pathlib.Path(tmp) / "probe"
        scan.mkdir()
        probe.mkdir()
        files = {}
        for i, e in enumerate(examples):
            p = scan / f"example-{i}{e.suffix}"
            p.write_text(e.code)
            files[str(p)] = e
        (probe / "bounce.css").write_text(BOUNCE_PROBE)
        found, control = detect(binary, scan), detect(binary, probe)
    problems = [r for r in (found, control) if isinstance(r, str)]
    if problems:
        return problems
    if not any(f.rule == "bounce-easing" for f in control):
        problems.append("canon: the detector did not flag a bounce curve, so a clean canon proves nothing")
    for f in found:
        e = files.get(f.file)
        where = f"{e.source}:{e.line + max(f.line, 1)}" if e else f.file
        problems.append(f"canon: {where} trips {f.rule} ({f.snippet}); the detector and the motion canon disagree: "
                        "fix the rule or the example")
    return problems


def check_lint(root):
    problems = []
    for d in skills(root):
        f = d / "SKILL.md"
        rel = f.relative_to(root)
        if not f.is_file():
            problems.append(f"lint: {d.relative_to(root)} has no SKILL.md")
            continue
        fields, _ = frontmatter(f.read_text())
        if fields is None:
            problems.append(f"lint: {rel} has no frontmatter")
            continue
        if fields.get("name") != d.name:
            problems.append(f"lint: {rel} name \"{fields.get('name')}\" doesn't match its folder \"{d.name}\"")
        if not fields.get("description"):
            problems.append(f"lint: {rel} has no description")
        for md in sorted(d.rglob("*.md")):
            problems += lint_links(root, d, md)
        if user_only(f):
            problems += lint_routes(root, f)
        problems += lint_hint(root, f, fields.get("argument-hint", ""))
    for agent in agents(root):
        fields, _ = frontmatter(agent.read_text())
        if not fields or fields.get("name") != agent.stem or not fields.get("description"):
            problems.append(f"lint: {agent.relative_to(root)} needs frontmatter with name \"{agent.stem}\" and a description")
    for md in sorted((root / "plugin").rglob("*.md")) if (root / "plugin").is_dir() else []:
        problems += lint_tokens(root, md)
    problems += lint_eval_cases(root)
    return problems


def link_targets(text):
    """Markdown links to .md files and backticked `reference/x.md` paths."""
    targets = {m.group(1) for m in re.finditer(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)", text)}
    targets |= {m.group(1) for m in re.finditer(r"`((?:reference|\.\./[\w-]+)/[\w./-]+\.md)`", text)}
    return sorted(t for t in targets if not re.match(r"^https?:", t))


def lint_links(root, skill_dir, md):
    problems = []
    for t in link_targets(md.read_text()):
        # Links resolve from the file, or from the skill root (how SKILL.md routes name references).
        if not (md.parent / t).is_file() and not (skill_dir / t).is_file():
            problems.append(f"lint: {md.relative_to(root)} links to {t}, which doesn't resolve")
    return problems


ROUTE_ROW = re.compile(r"^\|\s*`([\w-]+)`\s*\|([^|\n]*)\|", re.M)


def lint_routes(root, router):
    """A router's table rows (`| `skill` | `command` ... |`) must name real skills, and each command must have
    the skill's reference/<command>.md, so a rename or removal in a skill can't leave the router pointing at nothing."""
    problems = []
    names = {d.name for d in skills(root)}
    rel = router.relative_to(root)
    for m in ROUTE_ROW.finditer(router.read_text()):
        skill = m.group(1)
        if skill not in names:
            problems.append(f"lint: {rel} routes to unknown skill {skill}")
            continue
        for command in re.findall(r"`([\w-]+)`", m.group(2)):
            if not (root / "plugin/skills" / skill / "reference" / f"{command}.md").is_file():
                problems.append(f"lint: {rel} routes {command} to {skill}, which has no reference/{command}.md")
    return problems


def lint_hint(root, skill_md, hint):
    """The commands an argument-hint lists in its first bracket (`[shape · audit|critique] [target]`) must exist: the
    skill's reference/<command>.md, or for a router a command in its table, so the autocomplete never offers a dead one."""
    m = re.match(r"\s*\[([^\]]*)\]", hint)
    if not m:
        return []
    rel = skill_md.relative_to(root)
    if user_only(skill_md):
        known = {c for row in ROUTE_ROW.finditer(skill_md.read_text()) for c in re.findall(r"`([\w-]+)`", row.group(2))}
    else:
        known = {p.stem for p in (skill_md.parent / "reference").glob("*.md")}
    return [f"lint: {rel} argument-hint offers {c}, which isn't one of its commands"
            for c in (w.strip() for w in re.split(r"[·|]", m.group(1))) if c and c not in known]


def lint_tokens(root, md):
    problems = []
    text = md.read_text()
    for token, value in CANONICAL_TOKENS.items():
        for m in re.finditer(rf"{re.escape(token)}:\s*(cubic-bezier\([^)]*\))", text):
            norm = re.sub(r"\s+", " ", m.group(1)).replace("( ", "(").replace(" )", ")")
            if norm != value:
                problems.append(f"lint: {md.relative_to(root)} sets {token} to {m.group(1)}; the canonical value is {value}")
    return problems


def gates(grader_file):
    """Whether a grader counts toward the eval gate: deterministic and scored in both arms."""
    fields, _ = frontmatter(grader_file.read_text())
    fields = fields or {}
    return fields.get("type") != "llm" and fields.get("arm") != "with-only"


def lint_eval_cases(root):
    problems = []
    evals = root / "evals"
    if not evals.is_dir():
        return problems
    triggers = evals / "triggers.json"
    if triggers.is_file():
        names = {d.name for d in model_skills(root)}
        seen = set()
        for c in json.loads(triggers.read_text())["cases"]:
            if c["id"] in seen:
                problems.append(f"lint: evals/triggers.json has duplicate id {c['id']}")
            seen.add(c["id"])
            for s in [c["expect"], *c.get("accept", [])]:
                if s is not None and s not in names:
                    problems.append(f"lint: evals/triggers.json {c['id']} names {s}, which isn't a model-invoked skill; "
                                    "trigger cases test only skills the model can load")
    for prompt in sorted(evals.rglob("prompt.md")):
        rel = prompt.relative_to(evals)
        if "results" in rel.parts or "fixtures" in rel.parts:
            continue
        graders = prompt.parent / "graders"
        if not graders.is_dir() or not any(graders.glob("*.md")):
            problems.append(f"lint: {prompt.parent.relative_to(root)} has no graders")
        elif not any(gates(g) for g in graders.glob("*.md")):
            problems.append(f"lint: {prompt.parent.relative_to(root)} has no gating grader: model-judged and "
                            "with-only graders never gate (eval-spec), so add a regex or tool grader")
        if "{{invoke}}" in prompt.read_text():
            problems.append(f"lint: {prompt.relative_to(root)} still uses {{{{invoke}}}}; write the /ui: command in the prompt")
    return problems


def check_guide(root):
    """The guide must cover every routed command, and its data and built page must match the sources, so `uie guide`
    never shows a stale page. The page is checked by the data fingerprint it carries; CI rebuilds it to check the app."""
    import guide  # guide imports check, so load it only when this check runs

    data, problems = guide.build(root)
    if problems:
        return problems
    rebuild = "run pnpm --dir guide/app build"
    stored = root / guide.DATA
    text = guide.serialize(data)
    if not stored.is_file() or stored.read_text() != text:
        return [f"guide: {guide.DATA} is stale; {rebuild}"]
    out = root / guide.OUT
    stamp = f'<meta name="guide-data" content="{guide.fingerprint(text)}">'
    if not out.is_file() or stamp not in out.read_text():
        return [f"guide: {guide.OUT} was built from other content than {guide.DATA}; {rebuild}"]
    return []


def main(argv):
    names = argv or list(CHECKS)
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        print(f"unknown check: {', '.join(unknown)}\n{__doc__}")
        return 2
    run = {
        "tokens": lambda: check_tokens(ROOT),
        "license": lambda: check_license(ROOT),
        "service": lambda: check_service(ROOT),
        "canon": lambda: check_canon(ROOT, os.environ.get("UIE_BIN") or ROOT / "engine/target/release/uie"),
        "lint": lambda: check_lint(ROOT),
        "guide": lambda: check_guide(ROOT),
    }
    failed = 0
    for n in names:
        problems = run[n]()
        print(f"[{'FAIL' if problems else 'ok'}] {n}" + (f": {len(problems)} problem(s)" if problems else ""))
        for p in problems:
            print(f"  {p}")
        failed += bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
