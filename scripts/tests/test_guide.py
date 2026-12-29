"""Tests for scripts/guide.py. Run: python3 -m unittest discover -s scripts/tests"""
import pathlib
import subprocess
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import check  # noqa: E402
import guide  # noqa: E402
from test_check import Repo  # noqa: E402

ROUTER = ("---\nname: design\ndescription: Route.\ndisable-model-invocation: true\n---\n\n"
          "| Skill | Commands |\n|---|---|\n| `native` | `audit` `adapt` |\n")

AUDIT = """## audit

Check a native screen against the platform.

```prompt
/ui:design audit the settings screen
```

Related: adapt

### How it works

- Reads `SettingsView.swift`.

```before
<button>Save</button>
```

```after
<button class="ok">Save</button>
```
"""

ADAPT = "## adapt\n\nAdapt to another `size class`.\n\n```prompt\n/ui:design adapt for iPad\n```\n"

MENUS = """# Menus

Commands in order.

## Check a screen

When a screen feels off.

```prompt
/ui:design check the settings screen
```

1. `audit` Find what breaks the platform's rules.
2. `native:adapt` Then fit it to **iPad**.
"""


class GuideTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.write("plugin/skills/design/SKILL.md", ROUTER)
        self.r.write("plugin/skills/native/SKILL.md", "---\nname: native\ndescription: Native.\n---\n\nBody.\n")
        self.r.write("guide/start.md", "# Start\n\nType `/ui:design`.\n")
        self.r.write("guide/menus.md", MENUS)

    def tearDown(self):
        self.r.close()

    def test_start_splits_its_intro_from_its_sections(self):
        self.r.write("guide/start.md", "Type `/ui:design`.\n\n## Before you start\n\n- Run `init` once.\n")
        data, _ = guide.build(self.r.root)
        self.assertNotIn("Before you start", data["start"])
        self.assertEqual([s["title"] for s in data["startSections"]], ["Before you start"])
        self.assertIn("<code>init</code>", data["startSections"][0]["html"])

    def test_data_carries_each_commands_purpose_prompt_and_examples(self):
        self.r.write("guide/native.md", "Native app UI.\n\n" + AUDIT + "\n" + ADAPT)
        data, problems = guide.build(self.r.root)
        self.assertEqual(problems, [])
        self.assertIn("Type <code>/ui:design</code>.", data["start"])
        [native] = data["skills"]
        audit, adapt = native["commands"]
        self.assertEqual(audit["purpose"], "Check a native screen against the platform.")
        self.assertEqual(audit["prompts"], ["/ui:design audit the settings screen"])
        self.assertIn("<code>SettingsView.swift</code>", audit["body"])
        self.assertEqual(audit["related"], [{"skill": "native", "command": "adapt"}])
        self.assertEqual(audit["example"]["after"], '<button class="ok">Save</button>')
        self.assertEqual(adapt["example"], None)
        self.assertEqual(adapt["purposeHtml"], "Adapt to another <code>size class</code>.")

    def test_routed_command_without_a_section_fails(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT)
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("native adapt" in p and "no section" in p for p in problems), problems)

    def test_section_for_a_command_the_router_lacks_fails(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT + "\n" + ADAPT + "\n## wobble\n\nWobble.\n\n```prompt\nx\n```\n")
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("wobble" in p and "router" in p for p in problems), problems)

    def test_section_needs_a_purpose_and_a_prompt(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT + "\n## adapt\n\n### How it works\n\n- x\n")
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("native adapt" in p and "purpose" in p for p in problems), problems)
        self.assertTrue(any("native adapt" in p and "prompt" in p for p in problems), problems)

    def test_before_without_after_and_unknown_related_fail(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT.replace("Related: adapt", "Related: ghost")
                     .split("```after")[0] + "\n" + ADAPT)
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("native audit" in p and "after" in p for p in problems), problems)
        self.assertTrue(any("ghost" in p for p in problems), problems)

    def test_skill_without_a_guide_file_fails(self):
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("guide/native.md" in p for p in problems), problems)

    def test_menus_resolve_their_steps_in_order(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT + "\n" + ADAPT)
        data, problems = guide.build(self.r.root)
        self.assertEqual(problems, [])
        self.assertIn("Commands in order.", data["menusIntro"])
        [menu] = data["menus"]
        self.assertEqual(menu["id"], "check-a-screen")
        self.assertEqual(menu["title"], "Check a screen")
        self.assertEqual(menu["situation"], "<p>When a screen feels off.</p>")
        self.assertEqual(menu["prompts"], ["/ui:design check the settings screen"])
        self.assertEqual([(s["skill"], s["command"]) for s in menu["steps"]], [("native", "audit"), ("native", "adapt")])
        self.assertEqual(menu["steps"][1]["note"], "Then fit it to <strong>iPad</strong>.")

    def test_menu_step_naming_no_routed_command_fails(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT + "\n" + ADAPT)
        self.r.write("guide/menus.md", MENUS.replace("`audit`", "`ghost`"))
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("Check a screen" in p and "ghost" in p for p in problems), problems)

    def test_menu_without_steps_fails(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT + "\n" + ADAPT)
        self.r.write("guide/menus.md", MENUS.split("1. ")[0])
        _, problems = guide.build(self.r.root)
        self.assertTrue(any("Check a screen" in p and "steps" in p for p in problems), problems)

    def test_check_flags_stale_data_and_a_page_built_from_other_data(self):
        self.r.write("guide/native.md", "Native.\n\n" + AUDIT + "\n" + ADAPT)
        self.r.write(guide.DATA, "{}")
        self.assertTrue(any("data.json is stale" in p for p in check.check_guide(self.r.root)))
        guide.write(self.r.root)
        self.r.write(guide.OUT, '<meta name="guide-data" content="0000">')
        self.assertTrue(any("built from other content" in p for p in check.check_guide(self.r.root)))
        stamp = guide.fingerprint((self.r.root / guide.DATA).read_text())
        self.r.write(guide.OUT, f'<meta name="guide-data" content="{stamp}">')
        self.assertEqual(check.check_guide(self.r.root), [])


LAUNCHER = pathlib.Path(__file__).resolve().parents[2] / "plugin/bin/uie"


class LauncherGuideTest(unittest.TestCase):
    """`uie guide` runs from the launcher, so it works with no engine installed."""

    def setUp(self):
        self.r = Repo()
        self.bin = self.r.write("plugin/bin/uie", LAUNCHER.read_text())
        self.bin.chmod(0o755)

    def tearDown(self):
        self.r.close()

    def run_guide(self):
        env = {"PATH": "/usr/bin:/bin", "HOME": str(self.r.root), "UIE_BIN": str(self.r.root / "none")}
        return subprocess.run([str(self.bin), "guide", "--path"], capture_output=True, text=True, env=env)

    def test_prints_the_guide_path(self):
        self.r.write("plugin/guide/index.html", "<p>guide</p>")
        done = self.run_guide()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), str((self.r.root / "plugin/guide/index.html").resolve()))

    def test_missing_guide_fails_and_says_how_to_recover(self):
        done = self.run_guide()
        self.assertEqual(done.returncode, 1)
        self.assertIn("Reinstall the ui plugin", done.stderr)


if __name__ == "__main__":
    unittest.main()
