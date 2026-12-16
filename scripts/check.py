"""Layer-1 static checks for the ui plugin: matrix, trace, token, license, service, canon and lint rules (ADR-0004,
ADR-0006, ADR-0008, ADR-0009, ADR-0014, ADR-0015).

Usage: python3 scripts/check.py [matrix|trace|tokens|license|service|canon|lint ...]   (default: all)

Every check prints its problems and the run exits 1 if any check found one.
`matrix`, `trace` and `tokens` rebuild evidence/matrix.jsonl first (needs opensrc/; see scripts/fetch-sources.sh).
`canon` runs the built engine's detector ($UIE_BIN, else engine/target/release/uie).
"""
import dataclasses
import enum
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECKS = ("matrix", "trace", "tokens", "license", "service", "canon", "lint")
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
DROP_QUOTE_MIN = 40  # shorter quotes are too generic to attribute ("Use ease-out.")


class Fate(enum.Enum):
    KEEP = "keep"
    MERGE = "merge"
    DROP = "drop"


@dataclasses.dataclass(frozen=True)
class Row:
    """One matrix row: a source directive and its fate (evidence/matrix.jsonl)."""
    id: str
    repo: str
    unit: str
    path: str
    line: int
    quote: str
    directive: str
    fate: Fate
    fate_target: str | None
    fate_reason: str
    target: str

    @staticmethod
    def parse(raw):
        """A Row, or a problem string saying why `raw` isn't one."""
        rid = raw.get("id", "?")
        try:
            fate = Fate(raw.get("fate"))
        except ValueError:
            return (f"matrix: {rid} is {raw.get('fate') or 'unclassified'}; classify it or add an owner decision "
                    f"in evidence/decisions.jsonl")
        fields = {f.name: raw.get(f.name) for f in dataclasses.fields(Row) if f.name != "fate"}
        strings = ("id", "repo", "unit", "path", "quote", "directive")
        if any(not isinstance(fields[k], str) for k in strings) or not isinstance(fields["line"], int):
            return f"matrix: {rid} lacks one of {', '.join(strings)} or an integer line; rerun scripts/build-inventory.py"
        return Row(**{**fields, "fate": fate, "fate_reason": fields["fate_reason"] or "", "target": fields["target"] or ""})

    @property
    def engine_carried(self):
        """Whether the engine carries this directive (its prompts, detector registry or hooks), not skill text."""
        return self.path.startswith(("opensrc/impeccable/crates/", "opensrc/impeccable/plugin/hooks/"))

    @property
    def from_ref_file(self):
        """Whether the directive came from a file the source loads on demand, not its SKILL.md."""
        return not self.path.endswith("SKILL.md")


@dataclasses.dataclass(frozen=True)
class TraceEntry:
    """A kept row's place in the plugin: `anchor` is text that starts on `line` of `file` (after normalize)."""
    id: str
    file: str
    line: int
    anchor: str

    @staticmethod
    def parse(raw, where):
        ok = (isinstance(raw, dict) and all(isinstance(raw.get(k), str) and raw.get(k) for k in ("id", "file", "anchor"))
              and isinstance(raw.get("line"), int))
        if not ok:
            return f"{where}: an entry needs id, file, anchor (strings) and line (integer); got {raw!r}"
        return TraceEntry(raw["id"], raw["file"], raw["line"], raw["anchor"])

    def to_json(self):
        return json.dumps(dataclasses.asdict(self))


def tok(chars):
    """Token estimate used across the evidence base: characters / 4."""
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


def index(text):
    """The normalized text plus the source line of each of its characters. Normalized means lowercased,
    whitespace collapsed, and `**` / backticks removed, so a directive rewrapped, re-marked or re-capitalized
    still matches."""
    flat, line_of, n = [], [], 1
    prev_space = True
    for ch in re.sub(r"\*\*|`", "", text).lower():
        if ch.isspace():
            if not prev_space:
                flat.append(" ")
                line_of.append(n)
            prev_space = True
        else:
            flat.append(ch)
            line_of.append(n)
            prev_space = False
        if ch == "\n":
            n += 1
    if flat and flat[-1] == " ":
        flat.pop()
        line_of.pop()
    return "".join(flat), line_of


def normalize(text):
    return index(text)[0]


def locate(text, needle):
    """1-based line numbers where `needle` starts in `text`, compared after normalize()."""
    return find_lines(index(text), needle)


def find_lines(idx, needle):
    hay, line_of = idx
    want = normalize(needle)
    hits, i = [], hay.find(want) if want else -1
    while i != -1:
        hits.append(line_of[i])
        i = hay.find(want, i + 1)
    return hits


def jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.is_file() else []


def skills(root):
    base = root / "plugin/skills"
    return sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


def agents(root):
    return sorted((root / "plugin/agents").glob("*.md"))


def parse_rows(raw_rows):
    """(rows, problems): every raw matrix row parsed, problems for the ones that aren't valid rows."""
    rows, problems = [], []
    for raw in raw_rows:
        parsed = Row.parse(raw)
        (rows if isinstance(parsed, Row) else problems).append(parsed)
    return rows, problems


def load_trace(root):
    """({skill: entries}, problems) from trace/*.jsonl; malformed lines become problems."""
    entries, problems = {}, []
    for p in sorted((root / "trace").glob("*.jsonl")):
        entries[p.stem] = []
        for n, line in enumerate(p.read_text().splitlines(), 1):
            if not line.strip():
                continue
            where = f"trace/{p.name}:{n}"
            try:
                parsed = TraceEntry.parse(json.loads(line), where)
            except json.JSONDecodeError as e:
                parsed = f"{where}: not valid JSON ({e.msg})"
            (entries[p.stem] if isinstance(parsed, TraceEntry) else problems).append(parsed)
    return entries, problems


def write_trace(path, entries):
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join(e.to_json() + "\n" for e in sorted(entries, key=lambda e: (e.file, e.line, e.id))))


def check_trace(root, rows, built):
    """Trace rules (ADR-0004). Only skills in `built` must have their keep rows traced, and engine-carried rows
    only once engine/ exists."""
    entries, problems = load_trace(root)
    has_engine = (root / "engine").is_dir()
    required = [r for r in rows if r.target in built and (has_engine or not r.engine_carried)]
    by_id = {r.id: r for r in rows}
    traced = set()
    for skill, skill_entries in entries.items():
        for e in skill_entries:
            where = f"trace/{skill}.jsonl: {e.id}"
            r = by_id.get(e.id)
            if r is None:
                problems.append(f"{where} is not a matrix row")
                continue
            if r.fate is Fate.DROP:
                problems.append(f"{where} is a drop row and must not be traced ({r.fate_reason})")
            if e.id in traced:
                problems.append(f"{where} is traced twice")
            traced.add(e.id)
            f = root / e.file
            if not e.file.startswith(("plugin/", "engine/")) or not f.is_file():
                problems.append(f"{where} cites a file that doesn't exist in plugin/ or engine/: {e.file}")
                continue
            text = f.read_text()
            lines = text.split("\n")
            if not 1 <= e.line <= len(lines):
                problems.append(f"{where} cites {e.file}:{e.line}, past the end of the file ({len(lines)} lines)")
            elif not lines[e.line - 1].strip():
                problems.append(f"{where} cites {e.file}:{e.line}, which is blank")
            elif e.line not in locate(text, e.anchor):
                problems.append(f"{where} anchor {e.anchor!r} doesn't start on {e.file}:{e.line}; run scripts/trace.py update")
    for r in required:
        if r.fate is Fate.KEEP and r.id not in traced:
            problems.append(f"trace/{r.target}.jsonl: keep row {r.id} is untraced")
        if r.fate is Fate.MERGE:
            end = merge_end(by_id, r)
            if end is None:
                problems.append(f"matrix: {r.id} merges into a chain that ends in no kept row")
            elif end.target in built and (has_engine or not end.engine_carried) and end.id not in traced:
                problems.append(f"trace/{end.target}.jsonl: {r.id} merges into {end.id}, which is untraced")
    problems += dropped_text(root, rows)
    return problems


def merge_end(by_id, row):
    """The kept row a merge row ultimately folds into (merges can chain), or None if the chain breaks or loops."""
    seen = set()
    while row and row.fate is Fate.MERGE and row.id not in seen:
        seen.add(row.id)
        row = by_id.get(row.fate_target)
    return row if row and row.fate is Fate.KEEP else None


def dropped_text(root, rows):
    """A drop row's quote must not reappear in the plugin, unless a surviving row says the same words."""
    surviving = {normalize(r.quote) for r in rows if r.fate is not Fate.DROP}
    drops = [r for r in rows if r.fate is Fate.DROP and len(normalize(r.quote)) >= DROP_QUOTE_MIN
             and normalize(r.quote) not in surviving]
    problems = []
    for f in sorted((root / "plugin/skills").rglob("*.md")) + agents(root):
        idx = index(f.read_text())
        for r in drops:
            hits = find_lines(idx, r.quote)
            if hits:
                problems.append(f"trace: drop row {r.id} reappears at {f.relative_to(root)}:{hits[0]} ({r.fate_reason})")
    return problems


def cost_key(row):
    """The evidence/costs.json key for a matrix row's source unit."""
    if row.repo == "ibelick-skills":
        return ("skills", row.unit)
    if row.repo == "impeccable":
        if row.unit == "skill":
            return (row.repo, "impeccable (SKILL.md)")
        if row.unit.startswith("agent:"):
            return (row.repo, "agent:impeccable-" + row.unit.removeprefix("agent:"))
        return (row.repo, "ref:" + row.unit)
    return (row.repo, row.unit)


def loaded_files(skill_dir, start):
    """`start` plus every skill file it links to, transitively: what a routed command pulls into context."""
    seen, todo = set(), [start]
    while todo:
        f = todo.pop()
        if f in seen or not f.is_file():
            continue
        seen.add(f)
        for t in link_targets(f.read_text()):
            for cand in (f.parent / t, skill_dir / t):
                if cand.is_file() and cand.resolve().is_relative_to(skill_dir.resolve()) and cand.name != "SKILL.md":
                    todo.append(cand.resolve())
    return seen


def description_tokens(path):
    """Always-on cost of a skill or agent file: its name and description, or 0 for a user-only skill."""
    fields, _ = frontmatter(path.read_text())
    fields = fields or {}
    if fields.get("disable-model-invocation") == "true":
        return 0
    return tok(len(fields.get("name", path.stem)) + len(fields.get("description", "")))


def check_tokens(root, rows, costs):
    """Token rules (ADR-0015): description and body caps, per-command load and total always-on load against
    what the originals cost for the source units the trace places in the plugin."""
    cost = {(c["repo"], c["unit"]): c for c in costs}
    by_id = {r.id: r for r in rows}
    traced_in = {}
    for skill_entries in load_trace(root)[0].values():
        for e in skill_entries:
            if e.id in by_id:
                traced_in.setdefault((root / e.file).resolve(), []).append(by_id[e.id])
    return (caps(root) + command_loads(root, cost, traced_in)
            + always_on(root, cost, [r for found in traced_in.values() for r in found]))


def caps(root):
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


def command_loads(root, cost, traced_in):
    """Per command (each top-level reference file plus what it links, with SKILL.md), the merged load must not
    exceed what the originals loaded for the source units traced into those files."""
    problems = []
    for d in skills(root):
        main = d / "SKILL.md"
        if not main.is_file():
            continue
        body = tok(len(frontmatter(main.read_text())[1]))
        # A router body alone is not a command; a skill with no references is one command.
        commands = {ref.stem: loaded_files(d, ref.resolve()) for ref in sorted((d / "reference").glob("*.md"))}
        for cmd, files in (commands or {"SKILL.md": set()}).items():
            merged = body + sum(tok(len(f.read_text())) for f in files)
            # Per unit: whether its on-demand load counts too. Each impeccable reference is its own unit whose whole
            # cost is on-demand; an emil or ibelick unit's reference files count once a row from one is traced.
            counts_refs = {}
            for f in files | {main.resolve()}:
                for r in traced_in.get(f, []):
                    key = cost_key(r)
                    if key in cost:
                        counts_refs[key] = counts_refs.get(key, False) or r.repo == "impeccable" or r.from_ref_file
            originals = sum(cost[k].get("on_invoke", 0) + (cost[k].get("on_demand_refs", 0) if refs else 0)
                            for k, refs in counts_refs.items())
            if merged > originals:
                problems.append(f"tokens: {d.name} {cmd} loads {merged} tokens, more than the {originals} the originals "
                                f"loaded for the same source units ({', '.join(sorted(u for _, u in counts_refs)) or 'none traced'})")
    return problems


def always_on(root, cost, traced_rows):
    """The plugin's always-on load (skill and agent descriptions) must not exceed the originals' always-on load
    for every source unit the trace places in the plugin."""
    merged = sum(description_tokens(d / "SKILL.md") for d in skills(root) if (d / "SKILL.md").is_file())
    merged += sum(description_tokens(a) for a in agents(root))
    units = {cost_key(r) for r in traced_rows} & cost.keys()
    originals = sum(cost[k].get("always", 0) for k in units)
    if merged > originals:
        return [f"tokens: always-on load is {merged} tokens, more than the {originals} the originals' traced units cost"]
    return []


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
    # Impeccable-derived files: any file a trace cites for an impeccable row, plus the vendored engine.
    derived = {e.file for found in load_trace(root)[0].values() for e in found if e.id.startswith("IMP-")}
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
        tax = root / "evidence/taxonomy.json"
        names = set(json.loads(tax.read_text())["skills"]) if tax.is_file() else set()
        seen = set()
        for c in json.loads(triggers.read_text())["cases"]:
            if c["id"] in seen:
                problems.append(f"lint: evals/triggers.json has duplicate id {c['id']}")
            seen.add(c["id"])
            for s in [c["expect"], *c.get("accept", [])]:
                if s is not None and s not in names:
                    problems.append(f"lint: evals/triggers.json {c['id']} names unknown skill {s}")
            if c["expect"] and not c.get("originals"):
                problems.append(f"lint: evals/triggers.json {c['id']} has no originals skills to compare against")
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
        fields, body = frontmatter(prompt.read_text())
        for arm in ("merged", "originals"):
            if "{{invoke}}" in body and not (fields or {}).get(f"invoke_{arm}"):
                problems.append(f"lint: {prompt.relative_to(root)} uses {{{{invoke}}}} but sets no invoke_{arm}")
    return problems


def build_matrix(root):
    """Regenerate evidence/matrix.jsonl. Returns None, or what failed and how to recover."""
    run = subprocess.run([sys.executable, str(root / "scripts/build-inventory.py")], capture_output=True, text=True)
    if run.returncode == 0:
        return None
    last = (run.stderr.strip().splitlines() or ["no error output"])[-1]
    hint = " opensrc/ is missing: run scripts/fetch-sources.sh first." if not (root / "opensrc").is_dir() else ""
    return f"scripts/build-inventory.py failed (exit {run.returncode}): {last}.{hint} evidence/ is unchanged."


def matrix_rows(root):
    """(rows, problems) from a freshly built evidence/matrix.jsonl; a failed build is the only problem."""
    failed = build_matrix(root)
    if failed:
        return [], [f"matrix: {failed}"]
    return parse_rows(jsonl(root / "evidence/matrix.jsonl"))


def load_costs(root):
    """The originals' token baseline, or a problem string if it's missing."""
    path = root / "evidence/costs.json"
    if not path.is_file():
        return "tokens: evidence/costs.json is missing; it is the originals' token baseline and is tracked in git"
    return json.loads(path.read_text())


def main(argv):
    names = argv or list(CHECKS)
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        print(f"unknown check: {', '.join(unknown)}\n{__doc__}")
        return 2
    rows, row_problems = matrix_rows(ROOT) if {"matrix", "trace", "tokens"} & set(names) else ([], [])
    if not rows and row_problems:
        print(f"[FAIL] matrix\n  {row_problems[0]}")
        return 1
    built = [d.name for d in skills(ROOT)]

    def tokens():
        costs = load_costs(ROOT)
        return [costs] if isinstance(costs, str) else check_tokens(ROOT, rows, costs)

    run = {
        "matrix": lambda: row_problems,
        "trace": lambda: check_trace(ROOT, rows, built),
        "tokens": tokens,
        "license": lambda: check_license(ROOT),
        "service": lambda: check_service(ROOT),
        "canon": lambda: check_canon(ROOT, os.environ.get("UIE_BIN") or ROOT / "engine/target/release/uie"),
        "lint": lambda: check_lint(ROOT),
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
