"""Trigger and behavior evals for the ui plugin, scored against a no-plugin baseline.

Usage:
  python3 scripts/evals.py gen                         build the eval plugin and render its cases
  python3 scripts/evals.py run triggers [skill] [-- <claude plugin eval flags>]
  python3 scripts/evals.py run behavior [skill] [-- <claude plugin eval flags>]
  python3 scripts/evals.py compare <results-dir>       apply the pass criteria to a run's JSON results

Sources of truth: evals/triggers.json and evals/cases/<skill>--<case>/. `gen` copies plugin/ to build/plugin and adds
the distractor skills in evals/distractors.json, so near-miss prompts meet a realistic skill list.

Every `run` spends model usage: each case is a full Claude run, 3 runs per case by default.
"""
import dataclasses
import datetime
import json
import pathlib
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check  # noqa: E402

ROOT = check.ROOT
CASES = ROOT / "evals/cases"
TRIGGERS = ROOT / "evals/triggers.json"
DISTRACTORS = ROOT / "evals/distractors.json"
PLUGIN = ROOT / "build/plugin"
EVALS = PLUGIN / "evals"
RESULTS = ROOT / "evals/results"
RESULT_FILE = "results.json"
PREFIX = "ui"  # the plugin name that namespaces its skills
MAJORITY = 2 / 3


def ui_skills():
    """The skills a trigger case can expect: a user-only skill (the /ui:design router) never fires on its own."""
    return [d.name for d in check.model_skills(ROOT)]


def skill_pattern(names):
    return f'"skill"\\s*:\\s*"(?:{PREFIX}:)?(?:{"|".join(names)})"'


def grader(**fields):
    lines = [f"{k}: '{v}'" if k == "input_match" else f"{k}: {v}" for k, v in fields.items()]
    return "---\n" + "\n".join(lines) + "\n---\n"


# Building the eval plugin
def add_distractors():
    for s in json.loads(DISTRACTORS.read_text())["skills"]:
        d = PLUGIN / "skills" / s["name"]
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(f"---\nname: {s['name']}\ndescription: {json.dumps('[distractor] ' + s['description'])}\n---\n\n"
                                    "Eval distractor. Do the task with your own judgement.\n")


def render_behavior():
    for case in sorted(p for p in CASES.iterdir() if (p / "prompt.md").is_file()):
        shutil.copytree(case, EVALS / case.name)


def trigger_cases(built):
    cases = json.loads(TRIGGERS.read_text())
    return cases["runs"], [c for c in cases["cases"] if c["expect"] is None or c["expect"] in built]


def render_triggers(built):
    runs, cases = trigger_cases(built)
    for c in cases:
        d = EVALS / f"trigger--{c['id']}"
        (d / "graders").mkdir(parents=True)
        (d / "prompt.md").write_text(
            f"---\nname: trigger-{c['expect'] or 'none'}--{c['id']}\ntags: [trigger, {c['expect'] or 'negative'}]\n"
            f"allowed_tools: [Read, Glob, Grep, Skill]\nruns: {runs}\n---\n\n{c['prompt'].strip()}\n")
        if c["expect"] is None:
            (d / "graders/no-skill.md").write_text(grader(type="tool_used", tool="Skill", input_match=skill_pattern(built), min=0, max=0))
            continue
        correct = [c["expect"], *c["accept"]]
        wrong = [s for s in built if s not in correct]
        (d / "graders/fired.md").write_text(grader(type="tool_used", tool="Skill", input_match=skill_pattern(correct)))
        (d / "graders/no-wrong-skill.md").write_text(grader(type="tool_used", tool="Skill", input_match=skill_pattern(wrong), min=0, max=0))


def gen():
    problems = check.lint_eval_cases(ROOT)
    if problems:
        print("\n".join(problems) + "\nFix the cases first; build/ is unchanged.")
        return 1
    built = ui_skills()
    if PLUGIN.exists():
        shutil.rmtree(PLUGIN)
    shutil.copytree(ROOT / "plugin", PLUGIN)
    add_distractors()
    EVALS.mkdir(parents=True, exist_ok=True)
    render_behavior()
    render_triggers(built)
    _, cases = trigger_cases(built)
    print(f"built {PLUGIN.relative_to(ROOT)}; rendered {len(cases)} trigger cases for {built} "
          f"and {sum(1 for p in CASES.iterdir() if (p / 'prompt.md').is_file())} behavior cases")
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
    # Behavior runs each case with the plugin and without it (with-without). Triggers run with the plugin only:
    # a "did it load" check can't pass without one.
    args = ["claude", "plugin", "eval", str(PLUGIN), "--trust-plugin", "--no-publish",
            "--ablation", "with-without" if kind == "behavior" else "none",
            "--case", pattern, "--json", str(out / RESULT_FILE), *passthrough]
    if kind == "behavior":
        args += ["--tag", "behavior"]
    print("$ " + " ".join(args), flush=True)
    status = subprocess.run(args).returncode
    print(f"results: {out}\nnext: python3 scripts/evals.py compare {out}")
    return status


# Pass criteria
@dataclasses.dataclass(frozen=True)
class GraderResult:
    name: str
    passed: bool
    weight: float
    with_only: bool  # format-only: the no-plugin arm can't follow it, so it never counts in the score
    judged: bool  # a model judge decided it: reported, never gating

    @property
    def gates(self):
        return not (self.with_only or self.judged)


@dataclasses.dataclass(frozen=True)
class CaseResult:
    name: str
    runs: list  # list[list[GraderResult]], with the plugin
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


def verdict(cases):
    """(report lines, failures) for one run's results."""
    lines, failures = [], []
    for c in cases:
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
            lines.append(f"{c.name}: {score(c.runs):.2f}")
            continue
        for name in sorted({g.name for graders in c.runs for g in graders if g.with_only}):
            if pass_rate(c.runs, name) < MAJORITY:
                failures.append(f"{c.name}: format grader {name} passed in under 2 of 3 runs")
        without = score(c.without)
        lines.append(f"{c.name}: with {score(c.runs):.2f} without {'n/a' if without is None else f'{without:.2f}'}")
        for name in sorted({g.name for graders in c.runs for g in graders if g.judged}):
            lines.append(f"  judged {name}: {pass_rate(c.runs, name):.2f} (reported, not gating)")
    by_skill = {}
    for c in cases:
        if not c.trigger and c.without:
            by_skill.setdefault(c.name.split("--")[0], []).append(score(c.runs) - score(c.without))
    for skill, deltas in sorted(by_skill.items()):
        delta = sum(deltas) / len(deltas)
        lines.append(f"{skill}: mean delta over no plugin {delta:+.2f}")
        if delta <= 0:
            failures.append(f"{skill} does not beat the no-plugin arm")
    return lines, failures


def compare(results_dir):
    path = pathlib.Path(results_dir) / RESULT_FILE
    if not path.is_file():
        print(f"{path} is missing; `run` writes {RESULT_FILE} into its results directory.")
        return 2
    parsed = parse_result(json.loads(path.read_text()))
    if isinstance(parsed, str):
        print(f"{path}: {parsed}")
        return 2
    lines, failures = verdict(parsed)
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
