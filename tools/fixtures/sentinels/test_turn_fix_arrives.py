"""Tell the Turn, and the fix arrives within minutes."""
import unittest

import walk

MERGE = "gh pr merge 31 --repo owner/repo --match-head-commit {} --merge"


class TurnFixArrivesTest(unittest.TestCase):

    def test_a_fix_the_principal_said_in_the_turn_merges_without_a_pitch(self):
        """In a live Turn, the fix of a Card the principal said there, which brings the thing in line with a standing
        Experience sentence, does not change the design and passed another model's Impact review at its head, merges
        without asking the principal."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        head = project.fix_reviewed(run, 12, 31, {"src/app.py": "print('App')\n"})
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("Card #12 the principal said in this Turn", found[1])


if __name__ == "__main__":
    unittest.main()
