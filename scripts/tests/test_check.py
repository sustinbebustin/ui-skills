"""Tests for scripts/check.py. Run: python3 -m unittest discover -s scripts/tests"""
import json
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import check  # noqa: E402

HEADER = "<!-- Derived from pbakaus/impeccable@c28cabf, modified -->"


def raw_row(rid, fate="keep", target="motion", fate_target=None, quote="q", repo="emilkowalski-skills", unit="animate",
            path="opensrc/emilkowalski-skills/skills/animate/SKILL.md"):
    return {"id": rid, "fate": fate, "target": target, "fate_target": fate_target, "fate_reason": "", "quote": quote,
            "repo": repo, "unit": unit, "path": path, "line": 1, "directive": "d"}


def row(rid, **kw):
    parsed = check.Row.parse(raw_row(rid, **kw))
    assert isinstance(parsed, check.Row), parsed
    return parsed


def entry(rid, line, anchor, file="plugin/skills/motion/SKILL.md"):
    return {"id": rid, "file": file, "line": line, "anchor": anchor}


class Repo:
    """A throwaway repo root with a plugin and trace files."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return p

    def skill(self, name="motion", description="Animate UI.", body="Body line.\n", extra=""):
        return self.write(f"plugin/skills/{name}/SKILL.md", f"---\nname: {name}\ndescription: {description}\n{extra}---\n\n{body}")

    def trace(self, skill, entries):
        self.write(f"trace/{skill}.jsonl", "".join(json.dumps(e) + "\n" for e in entries))

    def close(self):
        self._tmp.cleanup()


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.skill(body="Use ease-out for entrances.\n")

    def tearDown(self):
        self.r.close()

    def test_complete_trace_passes(self):
        self.r.trace("motion", [entry("EMIL-a-1", 6, "ease-out for entrances")])
        self.assertEqual(check.check_trace(self.r.root, [row("EMIL-a-1")], ["motion"]), [])

    def test_untraced_keep_row_fails(self):
        self.r.trace("motion", [])
        problems = check.check_trace(self.r.root, [row("EMIL-a-1")], ["motion"])
        self.assertTrue(any("EMIL-a-1" in p and "untraced" in p for p in problems), problems)

    def test_merge_row_needs_traced_target(self):
        self.r.trace("motion", [])
        rows = [row("EMIL-a-1"), row("IMP-b-1", fate="merge", fate_target="EMIL-a-1")]
        problems = check.check_trace(self.r.root, rows, ["motion"])
        self.assertTrue(any("IMP-b-1" in p and "EMIL-a-1" in p for p in problems), problems)

    def test_merge_chain_resolves_to_its_kept_row(self):
        self.r.trace("motion", [entry("EMIL-a-1", 6, "ease-out for entrances")])
        rows = [row("EMIL-a-1"), row("EMIL-b-1", fate="merge", fate_target="EMIL-c-1"),
                row("EMIL-c-1", fate="merge", fate_target="EMIL-a-1")]
        self.assertEqual(check.check_trace(self.r.root, rows, ["motion"]), [])

    def test_dropped_row_in_trace_fails(self):
        self.r.trace("motion", [entry("EMIL-a-2", 6, "ease-out")])
        problems = check.check_trace(self.r.root, [row("EMIL-a-2", fate="drop", target="")], ["motion"])
        self.assertTrue(any("EMIL-a-2" in p and "drop" in p for p in problems), problems)

    def test_dropped_text_reappearing_fails(self):
        self.r.skill(body="Always ask the user which build path they want before you start.\n")
        self.r.trace("motion", [])
        problems = check.check_trace(self.r.root, [row("IMP-c-1", fate="drop", target="",
                                                       quote="ask the user which **build path** they want before you start")], ["motion"])
        self.assertTrue(any("IMP-c-1" in p and "reappears" in p for p in problems), problems)

    def test_dropped_text_also_said_by_surviving_row_passes(self):
        q = "ask the user which build path they want before you start"
        self.r.skill(body=f"Always {q}.\n")
        self.r.trace("motion", [entry("EMIL-k-1", 6, q)])
        rows = [row("IMP-c-1", fate="drop", target="", quote=q), row("EMIL-k-1", quote=q)]
        self.assertEqual(check.check_trace(self.r.root, rows, ["motion"]), [])

    def test_line_out_of_range_or_blank_fails(self):
        self.r.trace("motion", [entry("EMIL-a-1", 99, "x"), entry("EMIL-a-3", 5, "x")])
        problems = check.check_trace(self.r.root, [row("EMIL-a-1"), row("EMIL-a-3")], ["motion"])
        self.assertTrue(any("EMIL-a-1" in p for p in problems), problems)
        self.assertTrue(any("EMIL-a-3" in p and "blank" in p for p in problems), problems)

    def test_anchor_not_on_cited_line_fails(self):
        self.r.trace("motion", [entry("EMIL-a-1", 6, "spring")])
        problems = check.check_trace(self.r.root, [row("EMIL-a-1")], ["motion"])
        self.assertTrue(any("anchor" in p for p in problems), problems)

    def test_unbuilt_skill_is_not_required(self):
        problems = check.check_trace(self.r.root, [row("IMP-x-1", target="design")], ["motion"])
        self.assertEqual(problems, [])

    def test_engine_row_waits_for_the_engine(self):
        engine_row = row("IMP-engine:context-1", repo="impeccable", unit="engine:context",
                         path="opensrc/impeccable/crates/cli/src/context.rs")
        self.r.trace("motion", [])
        self.assertEqual(check.check_trace(self.r.root, [engine_row], ["motion"]), [])
        self.r.write("engine/crates/cli/src/context.rs", "// Read DESIGN.md before you start.\n")
        problems = check.check_trace(self.r.root, [engine_row], ["motion"])
        self.assertTrue(any("IMP-engine:context-1" in p and "untraced" in p for p in problems), problems)
        self.r.trace("motion", [entry("IMP-engine:context-1", 1, "Read DESIGN.md", "engine/crates/cli/src/context.rs")])
        self.assertEqual(check.check_trace(self.r.root, [engine_row], ["motion"]), [])

    def test_malformed_entry_fails(self):
        self.r.trace("motion", [{"id": "EMIL-a-1", "file": "plugin/skills/motion/SKILL.md"}])
        problems = check.check_trace(self.r.root, [row("EMIL-a-1")], ["motion"])
        self.assertTrue(any("trace/motion.jsonl" in p and "line" in p for p in problems), problems)


class MatrixTest(unittest.TestCase):
    def test_unclassified_row_fails(self):
        rows, problems = check.parse_rows([raw_row("EMIL-a-1"), raw_row("EMIL-a-2", fate=None)])
        self.assertEqual([r.id for r in rows], ["EMIL-a-1"])
        self.assertTrue(any("EMIL-a-2" in p and "unclassified" in p for p in problems), problems)


class TokensTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()

    def tearDown(self):
        self.r.close()

    COSTS = [{"repo": "emilkowalski-skills", "unit": "animate", "always": 60, "on_invoke": 500, "on_demand_refs": 300},
             {"repo": "impeccable", "unit": "ref:animate", "always": 0, "on_invoke": 0, "on_demand_refs": 200}]

    def command(self, ref_chars, rows, description="Animate UI."):
        self.r.skill(body="Core.\n", description=description)
        self.r.write("plugin/skills/motion/reference/animate.md", "rule\n" + "r" * ref_chars)
        self.r.trace("motion", [entry(r.id, 1, "rule", "plugin/skills/motion/reference/animate.md") for r in rows])
        return check.check_tokens(self.r.root, rows, self.COSTS)

    def test_long_description_fails(self):
        self.r.skill(description="x" * 900)
        problems = check.check_tokens(self.r.root, [], [])
        self.assertTrue(any("description" in p for p in problems), problems)

    def test_command_load_over_originals_fails(self):
        problems = self.command(4000, [row("EMIL-a-1")])
        self.assertTrue(any("animate" in p and "originals" in p for p in problems), problems)

    def test_command_load_within_originals_passes(self):
        self.assertEqual(self.command(1600, [row("EMIL-a-1")]), [])

    def test_originals_add_refs_only_when_a_ref_file_row_is_traced(self):
        recipes = row("EMIL-a-2", path="opensrc/emilkowalski-skills/skills/animate/RECIPES.md")
        self.assertTrue(self.command(2800, [row("EMIL-a-1")]))
        self.assertEqual(self.command(2800, [row("EMIL-a-1"), recipes]), [])

    def test_always_on_total_over_originals_fails(self):
        self.assertEqual(self.command(100, [row("EMIL-a-1")], description="x" * 200), [])
        problems = self.command(100, [row("EMIL-a-1")], description="x" * 300)
        self.assertTrue(any("always-on" in p and "60" in p for p in problems), problems)

    def test_always_on_counts_agent_descriptions(self):
        self.r.write("plugin/agents/motion-reviewer.md", "---\nname: motion-reviewer\ndescription: " + "y" * 120 + "\n---\n")
        problems = self.command(100, [row("EMIL-a-1")], description="x" * 200)
        self.assertTrue(any("always-on" in p for p in problems), problems)

    def test_units_from_several_repos_add_up(self):
        imp = row("IMP-animate-1", repo="impeccable", unit="animate", path="opensrc/impeccable/skill/reference/animate.md")
        self.assertTrue(self.command(2400, [row("EMIL-a-1")]))
        self.assertEqual(self.command(2400, [row("EMIL-a-1"), imp]), [])


class LicenseTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.write("plugin/THIRD_PARTY_NOTICES.md", "emilkowalski/skills ibelick/skills pbakaus/impeccable ehmo/platform-design-skills NOTICE")
        for name in check.LICENSE_FILES:
            self.r.write(f"plugin/licenses/{name}", "text")

    def tearDown(self):
        self.r.close()

    def test_impeccable_derived_file_needs_header(self):
        self.r.skill(body="Line.\n")
        self.r.trace("motion", [entry("IMP-animate-1", 6, "Line.")])
        problems = check.check_license(self.r.root)
        self.assertTrue(any("Derived from" in p for p in problems), problems)

    def test_header_present_passes(self):
        self.r.skill(body=f"{HEADER}\nLine.\n")
        self.r.trace("motion", [entry("IMP-animate-1", 7, "Line.")])
        self.assertEqual(check.check_license(self.r.root), [])

    def test_trademark_in_user_facing_name_fails(self):
        self.r.write("plugin/agents/impeccable-motion-reviewer.md", "---\nname: impeccable-motion-reviewer\ndescription: x\n---\n")
        self.r.write("plugin/hooks/hooks.json", '{"env": {"IMPECCABLE_HOOK_HARNESS": "x"}}')
        problems = check.check_license(self.r.root)
        self.assertTrue(any("impeccable-motion-reviewer" in p for p in problems), problems)
        self.assertTrue(any("IMPECCABLE_HOOK_HARNESS" in p for p in problems), problems)

    def test_every_engine_source_file_needs_the_header(self):
        self.r.write("engine/Cargo.toml", "[workspace]\n")
        self.r.write("engine/browser-bundle/10-rules.js", "export {};\n")
        self.r.write("engine/tests/fixtures/page.html", "<p>fixture</p>\n")
        self.r.write("engine/skill/scripts/modern-screenshot.umd.js", "/* third party */\n")
        self.r.write("engine/target/debug/x.rs", "fn main() {}\n")
        problems = check.check_license(self.r.root)
        flagged = {p.split()[1] for p in problems}
        self.assertEqual(flagged, {"engine/Cargo.toml", "engine/browser-bundle/10-rules.js"}, problems)

    def test_trademark_in_plugin_prose_fails_outside_the_header(self):
        self.r.skill(body=f"{HEADER}\nRepair this project's Impeccable artifacts.\n")
        problems = check.check_license(self.r.root)
        self.assertEqual(len([p for p in problems if "SKILL.md:7" in p]), 1, problems)

    def test_trademark_in_origin_files_passes(self):
        self.r.skill(body=f"{HEADER}\nLine.\n")
        self.assertEqual(check.check_license(self.r.root), [])


class LintTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()

    def tearDown(self):
        self.r.close()

    def test_name_must_match_dir(self):
        self.r.write("plugin/skills/motion/SKILL.md", "---\nname: animate\ndescription: x\n---\nBody\n")
        self.assertTrue(any("doesn't match" in p for p in check.check_lint(self.r.root)))

    def test_broken_reference_link_fails(self):
        self.r.skill(body="Read [animate](reference/animate.md) and `reference/missing.md`.\n")
        self.r.write("plugin/skills/motion/reference/animate.md", "ok")
        problems = check.check_lint(self.r.root)
        self.assertEqual(len([p for p in problems if "missing.md" in p]), 1, problems)
        self.assertFalse(any("animate.md" in p for p in problems), problems)

    def test_easing_token_drift_fails(self):
        self.r.skill(body="--ease-out: cubic-bezier(0.2, 1, 0.3, 1);\n")
        self.assertTrue(any("--ease-out" in p for p in check.check_lint(self.r.root)))

    def test_trigger_case_with_unknown_skill_fails(self):
        self.r.skill()
        self.r.write("evidence/taxonomy.json", json.dumps({"skills": ["motion", "design"]}))
        self.r.write("evals/triggers.json", json.dumps({"runs": 3, "cases": [
            {"id": "a", "expect": "animate", "accept": [], "originals": ["animate"], "prompt": "x"},
            {"id": "a", "expect": None, "accept": [], "originals": [], "prompt": "y"}]}))
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("unknown skill animate" in p for p in problems), problems)
        self.assertTrue(any("duplicate id a" in p for p in problems), problems)

    def test_eval_case_with_only_judged_or_format_graders_fails(self):
        self.r.skill()
        self.r.write("evals/cases/motion--x/prompt.md", "---\nname: motion--x\n---\nhi\n")
        self.r.write("evals/cases/motion--x/graders/feel.md", "---\ntype: llm\ncriteria: x\n---\n")
        self.r.write("evals/cases/motion--x/graders/table.md", "---\ntype: regex\npattern: x\narm: with-only\n---\n")
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("motion--x" in p and "gating" in p for p in problems), problems)
        self.r.write("evals/cases/motion--x/graders/code.md", "---\ntype: regex\npattern: y\n---\n")
        self.assertFalse(any("gating" in p for p in check.check_lint(self.r.root)))

    def test_eval_case_without_graders_fails(self):
        self.r.skill()
        self.r.write("evals/motion--x/prompt.md", "---\nname: motion--x\n---\nhi\n")
        self.assertTrue(any("no graders" in p for p in check.check_lint(self.r.root)))


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()

    def tearDown(self):
        self.r.close()

    def test_service_host_fails(self):
        self.r.write("engine/crates/x/src/lib.rs", 'const U: &str = "https://api.impeccable.style/v1";')
        self.r.write("engine/crates/account/Cargo.toml", "")
        problems = check.check_service(self.r.root)
        self.assertTrue(any("impeccable.style" in p for p in problems), problems)
        self.assertTrue(any("account" in p for p in problems), problems)


class CanonTest(unittest.TestCase):
    """The detector must pass the motion skill's canonical examples and still flag a real bounce (ADR-0008, 0009)."""

    BOUNCE = re.search(r"cubic-bezier\([^)]*\)", check.BOUNCE_PROBE).group(0)

    def setUp(self):
        self.r = Repo()
        self.r.write("engine/Cargo.toml", "")
        self.r.write("plugin/skills/motion/reference/animate.md",
                     "Prose.\n\n```css\n.a { transition: transform 200ms cubic-bezier(0.23, 1, 0.32, 1); }\n```\n\n"
                     "```jsx\n<div style={{ opacity: 1 }} />\n```\n\n```sh\nnpm i motion\n```\n")

    def tearDown(self):
        self.r.close()

    def fake_detector(self, flags_canon):
        """A stand-in `uie`: reports bounce-easing for any scanned file containing the bounce curve, and for every
        canon file too when `flags_canon` is set."""
        script = f"""#!/bin/sh
target=$(eval echo \\${{$#}})
python3 - "$target" <<'EOF'
import json, pathlib, sys
out = []
for p in sorted(pathlib.Path(sys.argv[1]).rglob('*')):
    if p.is_file() and ({flags_canon!r} or {self.BOUNCE!r} in p.read_text()):
        out.append({{"antipattern": "bounce-easing", "file": str(p), "line": 1, "snippet": "x"}})
print(json.dumps(out))
EOF
"""
        p = self.r.write("bin/uie", script)
        p.chmod(0o755)
        return p

    def test_examples_are_the_code_blocks_a_detector_can_read(self):
        examples = check.canon_examples(self.r.root)
        self.assertEqual(sorted(e.suffix for e in examples), [".css", ".jsx"])

    def test_clean_canon_passes(self):
        self.assertEqual(check.check_canon(self.r.root, self.fake_detector(flags_canon=False)), [])

    def test_finding_on_canon_fails_naming_the_rule_and_source(self):
        problems = check.check_canon(self.r.root, self.fake_detector(flags_canon=True))
        self.assertTrue(problems)
        self.assertTrue(all("bounce-easing" in p and "animate.md" in p for p in problems), problems)

    def detector_printing(self, stdout, code=0):
        p = self.r.write("bin/uie", f"#!/bin/sh\nprintf '%s' '{stdout}'\necho 'boom' >&2\nexit {code}\n")
        p.chmod(0o755)
        return p

    def test_output_that_is_not_a_findings_list_is_a_problem_not_a_crash(self):
        for stdout in ('{"findings": 1}', '[1, 2]', '[{"file": "x"}]', "not json"):
            problems = check.check_canon(self.r.root, self.detector_printing(stdout, code=2))
            self.assertTrue(problems, stdout)
            self.assertTrue(all("exit 2" in p and "boom" in p for p in problems), problems)

    def test_missing_binary_fails_with_the_build_command(self):
        problems = check.check_canon(self.r.root, self.r.root / "nope/uie")
        self.assertEqual(len(problems), 1)
        self.assertIn("cargo build", problems[0])

    def test_no_engine_skips(self):
        (self.r.root / "engine/Cargo.toml").unlink()
        (self.r.root / "engine").rmdir()
        self.assertEqual(check.check_canon(self.r.root, self.r.root / "nope/uie"), [])


if __name__ == "__main__":
    unittest.main()
