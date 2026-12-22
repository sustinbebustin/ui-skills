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

    def derived(self, *paths):
        self.write("scripts/derived-files.txt", "# comment\n" + "".join(f"{p}\n" for p in paths))

    def close(self):
        self._tmp.cleanup()


class TokensTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()

    def tearDown(self):
        self.r.close()

    def test_long_description_fails(self):
        self.r.skill(description="x" * 900)
        problems = check.check_tokens(self.r.root)
        self.assertTrue(any("description" in p for p in problems), problems)

    def test_long_body_fails(self):
        self.r.skill(body="x" * 13000)
        problems = check.check_tokens(self.r.root)
        self.assertTrue(any("body" in p for p in problems), problems)

    def test_descriptions_over_the_total_cap_fail(self):
        for i in range(7):
            self.r.skill(name=f"s{i}", description="x" * 760)
        problems = check.check_tokens(self.r.root)
        self.assertTrue(any("total" in p for p in problems), problems)

    def test_within_caps_passes(self):
        self.r.skill()
        self.assertEqual(check.check_tokens(self.r.root), [])


class LicenseTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.write("plugin/THIRD_PARTY_NOTICES.md", "emilkowalski/skills ibelick/skills pbakaus/impeccable ehmo/platform-design-skills NOTICE")
        for name in check.LICENSE_FILES:
            self.r.write(f"plugin/licenses/{name}", "text")

    def tearDown(self):
        self.r.close()

    def test_listed_derived_file_needs_header(self):
        self.r.skill(body="Line.\n")
        self.r.derived("plugin/skills/motion/SKILL.md")
        problems = check.check_license(self.r.root)
        self.assertTrue(any("Derived from" in p for p in problems), problems)

    def test_header_present_passes(self):
        self.r.skill(body=f"{HEADER}\nLine.\n")
        self.r.derived("plugin/skills/motion/SKILL.md")
        self.assertEqual(check.check_license(self.r.root), [])

    def test_listed_file_that_no_longer_exists_fails(self):
        self.r.derived("plugin/skills/motion/reference/gone.md")
        problems = check.check_license(self.r.root)
        self.assertTrue(any("gone.md" in p and "derived-files.txt" in p for p in problems), problems)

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
        self.r.write("evals/triggers.json", json.dumps({"runs": 3, "cases": [
            {"id": "a", "expect": "animate", "accept": [], "prompt": "x"},
            {"id": "a", "expect": None, "accept": [], "prompt": "y"}]}))
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("names animate, which isn't a model-invoked skill" in p for p in problems), problems)
        self.assertTrue(any("duplicate id a" in p for p in problems), problems)

    def test_trigger_case_expecting_a_user_only_skill_fails(self):
        self.r.skill()
        self.r.skill(name="design", extra="disable-model-invocation: true\n")
        self.r.write("evals/triggers.json", json.dumps({"runs": 3, "cases": [
            {"id": "a", "expect": "design", "accept": ["motion"], "prompt": "x"}]}))
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("names design, which isn't a model-invoked skill" in p for p in problems), problems)

    def test_router_command_without_a_reference_fails(self):
        self.r.skill()
        self.r.write("plugin/skills/motion/reference/animate.md", "ok")
        self.r.skill(name="design", extra="disable-model-invocation: true\n",
                     body="| Skill | Commands |\n|---|---|\n| `motion` | `animate` `wobble` |\n| `ghost` | `boo` |\n")
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("wobble" in p and "motion" in p for p in problems), problems)
        self.assertTrue(any("unknown skill ghost" in p for p in problems), problems)
        self.assertFalse(any("animate" in p for p in problems), problems)

    def test_argument_hint_command_without_a_reference_fails(self):
        self.r.write("plugin/skills/motion/reference/animate.md", "ok")
        self.r.skill(extra='argument-hint: "[animate · wobble] [target]"\n')
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("argument-hint" in p and "wobble" in p for p in problems), problems)
        self.assertFalse(any("animate" in p for p in problems), problems)

    def test_router_argument_hint_command_outside_its_table_fails(self):
        self.r.skill()
        self.r.write("plugin/skills/motion/reference/animate.md", "ok")
        self.r.skill(name="design", extra='disable-model-invocation: true\nargument-hint: "[animate|wobble] [target] | [request]"\n',
                     body="| Skill | Commands |\n|---|---|\n| `motion` | `animate` |\n")
        problems = check.check_lint(self.r.root)
        self.assertTrue(any("argument-hint" in p and "wobble" in p for p in problems), problems)
        self.assertFalse(any("animate" in p for p in problems), problems)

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
