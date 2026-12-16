"""Trigger and behavior evals: the merged plugin against the originals and against no plugin.

Usage:
  python3 scripts/evals.py gen                         build both eval plugins and render their cases
  python3 scripts/evals.py run triggers [skill] [-- <claude plugin eval flags>]
  python3 scripts/evals.py run behavior [skill] [-- <claude plugin eval flags>]
  python3 scripts/evals.py compare <results-dir>       apply the pass criteria to a run's JSON results

Sources of truth: evals/triggers.json and evals/cases/<skill>--<case>/. `gen` builds two eval-only plugins under
build/: `merged` (a copy of plugin/) and `originals` (the in-scope source units at their fork SHAs, names
verbatim). Both carry the same distractor skills, impeccable's COMPETITORS listing, so near-neighbour negatives
meet a realistic skill list. A behavior case prompt may contain `{{invoke}}`, replaced per arm by its
`invoke_merged` / `invoke_originals` frontmatter value (e.g. `/ui:motion review` vs `/originals:review-animations`).

Every `run` spends model usage: each case is a full Claude run, 3 runs per case by default.
"""
import dataclasses
import datetime
import json
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check  # noqa: E402

ROOT = check.ROOT
CASES = ROOT / "evals/cases"
TRIGGERS = ROOT / "evals/triggers.json"
BUILD = ROOT / "build"
RESULTS = ROOT / "evals/results"
# Units removed by ADR-0001 (media) and ADR-0016 (deletions); everything else in scope goes into the originals.
EXCLUDED_UNITS = {"ask-emil", "ui-skills-root", "filming-software", "photographing-software", "device-frames", "session-reels"}
EXCLUDED_IMPECCABLE = ["degraded"]  # impeccable's inline-agent fallbacks (ADR-0016)
SOURCES = [ROOT / "opensrc/emilkowalski-skills/skills", ROOT / "opensrc/skills/skills"]
IMP_PLUGIN = ROOT / "opensrc/impeccable/plugin"
COMPETITORS = ROOT / "opensrc/impeccable/tests/skill-behavior/activation-cases.mjs"
TOLERANCE = 1 / 3  # one run in three; fixed before any results exist
MAJORITY = 2 / 3


@dataclasses.dataclass(frozen=True)
class Arm:
    name: str
    plugin: pathlib.Path
    prefix: str  # plugin name that namespaces its skills

    @property
    def evals(self):
        return self.plugin / "evals"


MERGED = Arm("merged", BUILD / "merged", "ui")
ORIGINALS = Arm("originals", BUILD / "originals", "originals")


def ui_skills():
    return json.loads((ROOT / "evidence/taxonomy.json").read_text())["skills"]


def skill_pattern(names, prefix):
    return f'"skill"\\s*:\\s*"(?:{prefix}:)?(?:{"|".join(names)})"'


def grader(**fields):
    lines = [f"{k}: '{v}'" if k == "input_match" else f"{k}: {v}" for k, v in fields.items()]
    return "---\n" + "\n".join(lines) + "\n---\n"


def auto_skills(plugin):
    """Skills the model can invoke on its own in an eval plugin, distractors excluded."""
    out = []
    for d in sorted((plugin / "skills").iterdir()):
        fields, _ = check.frontmatter((d / "SKILL.md").read_text())
        fields = fields or {}
        if fields.get("disable-model-invocation") != "true" and not fields.get("description", "").startswith("[distractor]"):
            out.append(d.name)
    return out


# Building the eval plugins
def add_distractors(plugin):
    for name, description in re.findall(r"\['([\w-]+)', '((?:[^'\\]|\\.)*)'\]", COMPETITORS.read_text()):
        d = plugin / "skills" / name
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: \"[distractor] {description}\"\n---\n\n"
                                    "Eval distractor. Do the task with your own judgement.\n")


def build_merged():
    shutil.copytree(ROOT / "plugin", MERGED.plugin)


def build_originals():
    (ORIGINALS.plugin / ".claude-plugin").mkdir(parents=True)
    (ORIGINALS.plugin / ".claude-plugin/plugin.json").write_text(json.dumps(
        {"name": "originals", "version": "0.0.0", "description": "Eval-only fixture: the three source repos at their fork SHAs. Never shipped."}, indent=2) + "\n")
    for base in SOURCES:
        for d in sorted(p for p in base.iterdir() if (p / "SKILL.md").is_file() and p.name not in EXCLUDED_UNITS):
            shutil.copytree(d, ORIGINALS.plugin / "skills" / d.name)
    shutil.copytree(IMP_PLUGIN / "skills/impeccable", ORIGINALS.plugin / "skills/impeccable",
                    ignore=shutil.ignore_patterns(*EXCLUDED_IMPECCABLE))
    shutil.copytree(IMP_PLUGIN / "agents", ORIGINALS.plugin / "agents")
    # Hooks are left out: impeccable's hooks download its engine at run time. A known fidelity gap.


# Rendering cases
def render_behavior(arm):
    for case in sorted(p for p in CASES.iterdir() if (p / "prompt.md").is_file()):
        text = (case / "prompt.md").read_text()
        fields, body = check.frontmatter(text)
        head = re.sub(r"^invoke_\w+:.*\n", "", text[: len(text) - len(body)], flags=re.M)
        dest = arm.evals / case.name
        shutil.copytree(case, dest)
        (dest / "prompt.md").write_text(head + body.replace("{{invoke}}", (fields or {}).get(f"invoke_{arm.name}", "")))


def trigger_cases(built):
    cases = json.loads(TRIGGERS.read_text())
    return cases["runs"], [c for c in cases["cases"] if c["expect"] is None or c["expect"] in built]


def render_triggers(arm, built):
    runs, cases = trigger_cases(built)
    skills = auto_skills(arm.plugin) if arm is ORIGINALS else ui_skills()
    for c in cases:
        d = arm.evals / f"trigger--{c['id']}"
        (d / "graders").mkdir(parents=True)
        (d / "prompt.md").write_text(
            f"---\nname: trigger-{c['expect'] or 'none'}--{c['id']}\ntags: [trigger, {c['expect'] or 'negative'}]\n"
            f"allowed_tools: [Read, Glob, Grep, Skill]\nruns: {runs}\n---\n\n{c['prompt'].strip()}\n")
        if c["expect"] is None:
            (d / "graders/no-skill.md").write_text(grader(type="tool_used", tool="Skill", input_match=skill_pattern(skills, arm.prefix), min=0, max=0))
            continue
        correct = [c["expect"], *c["accept"]] if arm is MERGED else c["originals"]
        (d / "graders/fired.md").write_text(grader(type="tool_used", tool="Skill", input_match=skill_pattern(correct, arm.prefix)))
        if arm is MERGED:
            wrong = [s for s in skills if s not in correct]
            (d / "graders/no-wrong-skill.md").write_text(grader(type="tool_used", tool="Skill", input_match=skill_pattern(wrong, arm.prefix), min=0, max=0))


def gen():
    problems = check.lint_eval_cases(ROOT)
    if problems:
        print("\n".join(problems) + "\nFix the cases first; build/ is unchanged.")
        return 1
    built = [d.name for d in check.skills(ROOT)]
    for arm, build in ((MERGED, build_merged), (ORIGINALS, build_originals)):
        if arm.plugin.exists():
            shutil.rmtree(arm.plugin)
        build()
        add_distractors(arm.plugin)
        arm.evals.mkdir(parents=True, exist_ok=True)
        render_behavior(arm)
        render_triggers(arm, built)
    _, cases = trigger_cases(built)
    print(f"built {MERGED.plugin.relative_to(ROOT)} and {ORIGINALS.plugin.relative_to(ROOT)} "
          f"({len(auto_skills(ORIGINALS.plugin))} original skills); rendered {len(cases)} trigger cases for {built} "
          f"and {sum(1 for p in CASES.iterdir() if (p / 'prompt.md').is_file())} behavior cases into both")
    return 0


# Running
def run(kind, skill, passthrough):
    if kind not in ("triggers", "behavior"):
        print(__doc__)
        return 2
    if gen():
        return 1
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = RESULTS / f"{stamp}-{kind}{'-' + skill if skill else ''}"
    out.mkdir(parents=True)
    pattern = (f"trigger-{skill}--*" if skill else "trigger-*") if kind == "triggers" else (f"{skill}--*" if skill else "*--*")
    # Triggers run one arm each (a "did it load" check can't pass without a plugin). Behavior runs merged with its
    # no-plugin baseline (with-without), and originals as one arm, so all three arms answer the same cases.
    status = 0
    for arm in (MERGED, ORIGINALS):
        ablation = "with-without" if kind == "behavior" and arm is MERGED else "none"
        args = ["claude", "plugin", "eval", str(arm.plugin), "--trust-plugin", "--no-publish", "--ablation", ablation,
                "--case", pattern, "--json", str(out / f"{arm.name}.json"), *passthrough]
        if kind == "behavior":
            args += ["--tag", "behavior"]
        print("$ " + " ".join(args), flush=True)
        status |= subprocess.run(args).returncode
    print(f"results: {out}\nnext: python3 scripts/evals.py compare {out}")
    return status


# Pass criteria
@dataclasses.dataclass(frozen=True)
class GraderResult:
    name: str
    passed: bool
    weight: float
    with_only: bool  # format-only: counts for the merged arm alone, never in a cross-arm score
    judged: bool  # a model judge decided it: reported, never gating (eval-spec)

    @property
    def gates(self):
        return not (self.with_only or self.judged)


@dataclasses.dataclass(frozen=True)
class CaseResult:
    name: str
    runs: list  # list[list[GraderResult]], the arm under test
    without: list  # the no-plugin arm's runs, when the suite ran with-without

    @property
    def trigger(self):
        return self.name.startswith("trigger-")


def parse_result(raw):
    """[CaseResult] from `claude plugin eval --json` output, or a problem string naming what's malformed."""
    def runs(arm, name):
        out = []
        for r in arm:
            graders = r.get("graders") if isinstance(r, dict) else None
            if not isinstance(graders, list):
                raise ValueError(f"case {name}: a run has no graders list")
            out.append([GraderResult(g["name"], bool(g["passed"]), float(g.get("weight", 1)), bool(g.get("withOnly")),
                                     "judgeVotes" in g)
                        for g in graders if g.get("scored", True)])
        return out
    try:
        return [CaseResult(c["name"], runs(c["arms"]["with"], c["name"]), runs(c["arms"].get("without", []), c["name"]))
                for c in raw["cases"]]
    except (KeyError, TypeError, ValueError) as e:
        return f"unexpected eval result shape ({e!r}); was it written by `claude plugin eval --json`?"


def score(runs):
    """Mean weighted pass rate over runs, counting only gating graders; None with no runs."""
    per_run = []
    for graders in runs:
        counted = [g for g in graders if g.gates]
        total = sum(g.weight for g in counted)
        per_run.append(sum(g.weight for g in counted if g.passed) / total if total else 1.0)
    return sum(per_run) / len(per_run) if per_run else None


def pass_rate(runs, name):
    hits = [g.passed for graders in runs for g in graders if g.name == name]
    return sum(hits) / len(hits) if hits else None


def collision(graders):
    """Whether one trigger run fired its own skill and another ui skill too. Counting Skill calls can't tell this
    apart from one skill loaded twice, so it reads the two graders that each match one side."""
    passed = {g.name: g.passed for g in graders}
    return passed.get("fired", False) and not passed.get("no-wrong-skill", True)


def verdict(merged, originals):
    """(report lines, failures) for the merged results against the originals' (and no plugin's)."""
    lines, failures = [], []
    base = {c.name: c for c in originals}
    for c in merged:
        if c.trigger:
            # Must hold in every run: no collision (its skill and another ui skill), and no negative firing a ui skill.
            collided = [collision(graders) for graders in c.runs]
            if any(collided):
                failures.append(f"{c.name}: collision in {sum(collided) / len(collided):.0%} of runs")
            negative = pass_rate(c.runs, "no-skill")
            if negative is not None and negative < 1:
                failures.append(f"{c.name}: negative fired a skill in {1 - negative:.0%} of runs")
            fired = pass_rate(c.runs, "fired")
            if fired is not None and fired < MAJORITY:
                failures.append(f"{c.name}: fired its skill in {fired:.0%} of runs (needs 2 of 3)")
        else:
            for name in sorted({g.name for graders in c.runs for g in graders if g.with_only}):
                if pass_rate(c.runs, name) < MAJORITY:
                    failures.append(f"{c.name}: format grader {name} passed in under 2 of 3 runs")
        m = score(c.runs)
        if c.name not in base:
            lines.append(f"{c.name}: merged {m:.2f}, no originals result")
            continue
        o = score(base[c.name].runs)
        ok = m >= o if c.trigger else m >= o - TOLERANCE
        lines.append(f"{c.name}: merged {m:.2f} originals {o:.2f}{'' if ok else '  <- regression'}")
        for name in sorted({g.name for graders in c.runs for g in graders if g.judged}):
            was = pass_rate(base[c.name].runs, name)
            lines.append(f"  judged {name}: merged {pass_rate(c.runs, name):.2f} originals "
                         f"{'n/a' if was is None else f'{was:.2f}'} (reported, not gating)")
        if not ok:
            failures.append(f"{c.name}: merged {m:.2f} below originals {o:.2f}")
    behavior = [c for c in merged if not c.trigger and c.name in base]
    if behavior and sum(score(c.runs) for c in behavior) < sum(score(base[c.name].runs) for c in behavior):
        failures.append("aggregate behavior score below originals")
    by_skill = {}
    for c in behavior:
        if c.without:
            by_skill.setdefault(c.name.split("--")[0], []).append(score(c.runs) - score(c.without))
    for skill, deltas in sorted(by_skill.items()):
        delta = sum(deltas) / len(deltas)
        lines.append(f"{skill}: mean delta over no plugin {delta:+.2f}")
        if delta <= 0:
            failures.append(f"{skill} does not beat the no-plugin arm")
    return lines, failures


def compare(results_dir):
    d = pathlib.Path(results_dir)
    parsed = {}
    for arm in (MERGED, ORIGINALS):
        path = d / f"{arm.name}.json"
        if not path.is_file():
            print(f"{path} is missing; `run` writes merged.json and originals.json into one results directory.")
            return 2
        parsed[arm.name] = parse_result(json.loads(path.read_text()))
        if isinstance(parsed[arm.name], str):
            print(f"{path}: {parsed[arm.name]}")
            return 2
    lines, failures = verdict(parsed["merged"], parsed["originals"])
    print("\n".join(lines))
    print(f"\n{'FAIL' if failures else 'PASS'}: {len(failures)} failing criteria")
    for f in failures:
        print(f"  {f}")
    return 1 if failures else 0


def main(argv):
    split = argv.index("--") if "--" in argv else len(argv)
    own, passthrough = argv[:split], argv[split + 1:]
    if own[:1] == ["gen"]:
        return gen()
    if own[:1] == ["run"] and len(own) in (2, 3):
        return run(own[1], own[2] if len(own) == 3 else None, passthrough)
    if own[:1] == ["compare"] and len(own) == 2:
        return compare(own[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
