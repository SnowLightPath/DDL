"""Again, in the same shape."""
import unittest

import walk

MERGE = "gh pr merge 31 --repo owner/repo --match-head-commit {} --merge"


class SaidAgainReopensTest(unittest.TestCase):

    def test_a_card_said_again_opens_again_and_waits_for_the_build_pitch(self):
        """When the principal says a fixed Card again, the Card opens again, and its fix no longer merges without asking:
        it waits for the build pitch."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        head = project.fix_reviewed(run, 12, 31, {"src/app.py": "print('App')\n"})
        code, out, err = project.gate("run-item", run, "C12", "done")
        self.assertEqual(code, 0, err)
        self.assertEqual(project.turn(run, "again", "C12")["status"], "ready")
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("waits for the build pitch: the principal said Card #12 again", found[1])


if __name__ == "__main__":
    unittest.main()
