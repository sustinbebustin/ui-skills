import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import trace  # noqa: E402


class RenamedTest(unittest.TestCase):
    """Engine text quoted under the impeccable names re-anchors on the renamed engine (ADR-0014)."""

    def test_live_markers_and_attributes(self):
        self.assertEqual(trace.renamed("Sweep leftover impeccable-variants-start / impeccable-carbonize-start markers"),
                         "sweep leftover uie-variants-start / uie-carbonize-start markers")
        self.assertEqual(trace.renamed('drop every data-impeccable-* attribute'), "drop every data-uie-* attribute")

    def test_launcher_and_agent_names(self):
        self.assertEqual(trace.renamed("on Windows / impeccable.cmd write"), "on windows / uie.cmd write")
        self.assertEqual(trace.renamed("Delegate to the impeccable_manual_edit_applier subagent"),
                         "delegate to the ui:manual-edit-applier subagent")

    def test_bare_command_name_routes_to_the_design_skill(self):
        self.assertEqual(trace.renamed("build the first page with impeccable craft <what>"),
                         "build the first page with /ui:design craft <what>")

    def test_verbs_keep_the_cli_name(self):
        self.assertEqual(trace.renamed("Run npx impeccable install -y"), "run uie install -y")


class SegmentsTest(unittest.TestCase):
    def test_truncated_quote_drops_its_ellipsis(self):
        quote = "Cards sit flush against the container edge at rest, so their edges and rounded corners..."
        self.assertNotIn("...", " ".join(trace.segments(quote)))
        self.assertEqual(trace.untruncated(quote), quote[:-3])


if __name__ == "__main__":
    unittest.main()
