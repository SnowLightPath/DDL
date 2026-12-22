"""A fix that needs a decision waits for the next morning's build pitch."""
import unittest

import walk

MERGE = "gh pr merge 31 --repo owner/repo --match-head-commit {} --merge"


class DecisionFixWaitsForPitchTest(unittest.TestCase):

    def test_a_fix_that_changes_the_design_doc_waits_for_the_build_pitch(self):
        """A fix the principal said in the Turn that also changes the design doc is not merged without asking, even after
        another model's Impact review cleared it: it waits for the build pitch."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        notebook = (project.root / "design.md").read_text(encoding="utf-8").replace(
            "decides each pitch in it.\n", "decides each pitch in it.\n- The principal hears the app start.\n")
        head = project.fix_reviewed(run, 12, 31, {"src/app.py": "print('App')\n", "design.md": notebook})
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("waits for the build pitch: it changes the design doc", found[1])


if __name__ == "__main__":
    unittest.main()
