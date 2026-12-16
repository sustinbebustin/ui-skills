"""Maintain trace/<skill>.jsonl: each kept matrix row -> the plugin file and line that carries it.

Usage:
  python3 scripts/trace.py update <skill>    re-anchor existing entries, auto-trace kept rows whose quote is in the plugin
  python3 scripts/trace.py todo <skill>      list the kept rows still untraced, with their directive
  python3 scripts/trace.py add <skill>       trace reworded rows by hand; stdin lines are <id><TAB><anchor>, or
                                             <id><TAB><anchor><TAB><file> for a row carried outside the skill
                                             (routing text in another skill, or engine source under engine/)

An entry is {"id", "file", "line", "anchor"}: `anchor` is text that starts on `line` (compared after
check.normalize). Rows reworded in the merge are traced with `add`, using an anchor from the new wording.
"""
import dataclasses
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check  # noqa: E402

ROOT = check.ROOT
SEGMENT_MIN = 30  # a quote fragment shorter than this is too generic to attribute
# Source unit names -> merged names (ADR-0005), and source file links -> merged ones. A stale anchor is retried
# with these applied, so a directive whose only change is a renamed cross-reference re-anchors without a hand trace.
RENAMES = [
    # impeccable placeholders and names, as rewritten for this plugin (patterns see normalized, lowercase text)
    (r"(\{\{scripts_path\}\}|<skill-base-dir>/scripts)/impeccable(\.cmd)?|npx impeccable", "uie"),
    (r"\{\{ask_instruction\}\}", "ask with askuserquestion."),
    (r"\{\{available_commands\}\}", "/ui:design polish, layout, typeset, colorize, clarify, harden, adapt, distill, quieter, "
     "bolder, onboard, delight, optimize, overdrive, break, layout-shift, mobile, metadata, and /ui:motion animate"),
    (r"(\{\{command_prefix\}\}|(?<![\w./-])/)impeccable (document|init|teach|extract)\b", r"/ui:design-system \2"),
    (r"(\{\{command_prefix\}\}|(?<![\w./-])/)impeccable (live|generate)\b", r"/ui:explore \2"),
    (r"(\{\{command_prefix\}\}|(?<![\w./-])/)impeccable\b(?![-_])", "/ui:design"),
    (r"impeccable_manual_edit_applier", "ui:manual-edit-applier"),
    (r"impeccable[-_](finish|asset|documenter|manual|motion)", r"ui:\1"),
    # the engine's own renames: live markers and attributes, the Windows launcher, the bare command name
    (r"data-impeccable-", "data-uie-"), (r"impeccable-(variants|carbonize|param-values)", r"uie-\1"),
    (r"impeccable\.cmd", "uie.cmd"), (r"(?<![\w/.-])impeccable (?=craft\b)", "/ui:design "),
    (r"\.impeccable/", ".design/"), (r"impeccable_", "uie_"), (r"(?<![\w/.-])impeccable (?=[a-z])", "uie "),
    (r"\.\./review-animations/standards\.md", "[standards](review/standards.md)"),
    (r"\[plan-template\.md\]\(plan-template\.md\)", "[plan template](improve/plan-template.md)"),
    (r"\[audit\.md\]\(audit\.md\)", "[audit](improve/audit.md)"),
    (r"\[recipes\.md\]\(recipes\.md\)", "[recipes](choreograph/recipes.md)"),
    (r"\[standards\.md\]\(standards\.md\)", "[standards](review/standards.md)"),
    (r"\.\./choreograph/skill\.md", "the choreograph command"),
    (r"audit\.md", "the audit reference"),
    (r"improve-animations (plan|execute)", r"/ui:motion improve \1"),
    (r"review-animations", "review"), (r"improve-animations", "improve"),
    (r"find-animation-opportunities", "find"), (r"remove-animations", "remove"), (r"interrupt-ui", "interrupt"),
    (r"animation-performance", "performance"), (r"animation-vocabulary", "vocabulary"), (r"animate-expo", "the native skill"),
]


def renamed(text):
    out = check.normalize(text)
    for pat, rep in RENAMES:
        out = re.sub(pat, rep, out)
    return check.normalize(out)


SCRIPT_SUFFIXES = {".js", ".mjs", ".html", ".css", ".json", ".sh"}


def plugin_files(skill):
    """The skill's docs and scripts plus the plugin's agents, path -> line index. Scripts carry `Script ...` rows."""
    base = ROOT / f"plugin/skills/{skill}"
    files = sorted(p for p in base.rglob("*") if p.suffix == ".md" or p.suffix in SCRIPT_SUFFIXES) + check.agents(ROOT)
    return indexed(files)


# Every engine row searches its whole crate, so each file is read and indexed once per run, not once per row.
_indexes = {}


def indexed(paths):
    """Repo-relative path -> line index for each file. Plugin and engine files don't change during a run."""
    out = {}
    for p in paths:
        rel = str(p.relative_to(ROOT))
        if rel not in _indexes:
            _indexes[rel] = check.index(p.read_text(errors="replace"))
        out[rel] = _indexes[rel]
    return out


def engine_pools(row):
    """Where an engine-carried row can live now, narrowest first: its own file under engine/ (or the plugin's
    hooks.json), then the rest of its crate's sources."""
    rel = row.path.removeprefix("opensrc/impeccable/")
    if rel.startswith("plugin/hooks/"):
        hooks = ROOT / "plugin/hooks/hooks.json"
        return [indexed([hooks])] if hooks.is_file() else []
    own = ROOT / "engine" / rel
    crate = ROOT / "engine" / "/".join(rel.split("/")[:2])
    rest = sorted(p for p in crate.rglob("*") if p.is_file() and p.suffix in {".rs", ".js", ".md", ".json"}
                  and "target" not in p.parts and p != own) if crate.is_dir() else []
    return [pool for pool in (indexed([own]) if own.is_file() else {}, indexed(rest)) if pool]


def find(files, needle, near=None):
    """(file, line) of `needle`, preferring the hit nearest `near` = (file, line)."""
    hits = [(f, n) for f, idx in files.items() for n in check.find_lines(idx, needle)]
    if not hits:
        return None
    if near:
        same = [h for h in hits if h[0] == near[0]]
        if same:
            return min(same, key=lambda h: abs(h[1] - near[1]))
    return hits[0]


def find_anchor(files, text, near=None):
    """(anchor, (file, line)) for `text` as written, else with RENAMES applied; None if neither is found."""
    for anchor in (text, renamed(text)):
        hit = find(files, anchor, near)
        if hit:
            return anchor, hit
    return None


def untruncated(quote):
    """The quote without the ellipsis the inventory appends when it cuts a long quote short."""
    return re.sub(r"\s*(\.\.\.|…)$", "", quote)


def segments(quote):
    parts = re.split(r"(?<=[.;:!?])\s+|\s+[-—]\s+", untruncated(quote))
    return sorted((p.strip() for p in parts if len(check.normalize(p)) >= SEGMENT_MIN), key=len, reverse=True)


def load(skill):
    """This skill's trace entries, or exit with the malformed lines named."""
    entries, problems = check.load_trace(ROOT)
    if problems:
        sys.exit("\n".join(problems) + "\nFix these lines in the trace file; nothing was written.")
    return entries.get(skill, [])


def matrix():
    rows, problems = check.matrix_rows(ROOT)
    if problems:
        sys.exit("\n".join(problems))
    return rows


def trace_quote(pools, quote):
    """((anchor, (file, line)) or None, whether only a fragment matched): the whole quote in the first pool that
    has it, else its longest fragment that some pool has."""
    found = next((hit for pool in pools if (hit := find_anchor(pool, untruncated(quote)))), None)
    if found:
        return found, False
    found = next(((seg, hit) for pool in pools for seg in segments(quote) if (hit := find(pool, seg))), None)
    return found, found is not None


def update(skill):
    rows = matrix()
    files = plugin_files(skill)
    entries = load(skill)
    # Entries traced outside the skill re-anchor in their own file; new rows still auto-trace inside the skill.
    cited = dict(files) | indexed({ROOT / e.file for e in entries if e.file not in files and (ROOT / e.file).is_file()})
    stale, out = [], []
    for e in entries:
        found = find_anchor(cited, e.anchor, (e.file, e.line))
        if found:
            anchor, (file, line) = found
            e = dataclasses.replace(e, anchor=anchor, file=file, line=line)
        else:
            stale.append(e)
        out.append(e)
    traced = {e.id for e in out}
    # A prose row auto-traces into prose only: a short quote of it would otherwise land in minified script text.
    docs = {f: idx for f, idx in files.items() if f.endswith(".md")}
    auto = partial = 0
    has_engine = (ROOT / "engine").is_dir()
    for r in rows:
        if r.fate is not check.Fate.KEEP or r.target != skill or r.id in traced:
            continue
        # Engine-carried rows are engine text: they trace into the engine file that carries them, never into skill
        # prose, where a short quote of theirs would land on unrelated text.
        if r.engine_carried and not has_engine:
            continue
        pools = engine_pools(r) if r.engine_carried else [docs if r.path.endswith(".md") else files]
        found, by_fragment = trace_quote(pools, r.quote)
        partial += by_fragment
        if found:
            anchor, (file, line) = found
            out.append(check.TraceEntry(r.id, file, line, check.normalize(anchor)))
            auto += 1
    check.write_trace(ROOT / f"trace/{skill}.jsonl", out)
    print(f"trace/{skill}.jsonl: {len(out)} entries ({auto} new, {partial} of them by a quote fragment)")
    for e in stale:
        print(f"  stale: {e.id} anchor {e.anchor!r} not found in plugin files; retrace it with `add`")
    return 1 if stale else 0


def add(skill, pairs):
    """Trace reworded rows by hand: each pair is an id and an anchor from the new wording."""
    entries = {e.id: e for e in load(skill)}
    files = plugin_files(skill)
    failed = 0
    for rid, anchor, file in pairs:
        if file:
            path = ROOT / file
            if not file.startswith(("plugin/", "engine/")) or not path.is_file():
                print(f"  not found: {rid} file {file!r} is not a file under plugin/ or engine/; nothing written for it")
                failed = 1
                continue
            hit = find(indexed([path]), anchor)
        else:
            hit = find(files, anchor)
        if not hit:
            print(f"  not found: {rid} anchor {anchor!r}; nothing written for it")
            failed = 1
            continue
        entries[rid] = check.TraceEntry(rid, hit[0], hit[1], check.normalize(anchor))
    check.write_trace(ROOT / f"trace/{skill}.jsonl", entries.values())
    return failed


def todo(skill):
    traced = {e.id for e in load(skill)}
    left = [r for r in matrix() if r.fate is check.Fate.KEEP and r.target == skill and r.id not in traced]
    for r in sorted(left, key=lambda r: (r.path, r.line)):
        print(f"{r.id}\t{r.path.removeprefix('opensrc/')}:{r.line}\t{r.directive}")
    print(f"{len(left)} untraced kept rows for {skill}")
    return 0


def parse_pairs(text):
    """(id, anchor, file or None) from `<id><TAB><anchor>[<TAB><file>]` lines, or exit naming the first line
    without a tab."""
    pairs = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        if "\t" not in line:
            sys.exit(f"stdin line {n} has no tab: {line!r}. Each line is <id><TAB><anchor>[<TAB><file>]; nothing was written.")
        rid, anchor, *file = line.split("\t", 2)
        pairs.append((rid.strip(), anchor.strip(), file[0].strip() if file else None))
    return pairs


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("update", "todo"):
        sys.exit({"update": update, "todo": todo}[sys.argv[1]](sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == "add":
        sys.exit(add(sys.argv[2], parse_pairs(sys.stdin.read())))
    print(__doc__)
    sys.exit(2)
