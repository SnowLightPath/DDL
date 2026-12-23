"""The Watch writes what it saw on a Card, and the Turn moves the Card."""
import unittest

import walk

RELABEL = "gh issue edit 12 --repo owner/repo --add-label choose"
LINE = "gh issue comment 12 --repo owner/repo --body 'Seen again after the fix: the list comes back empty.'"


class WatchLeavesTheLabelToTheTurnTest(unittest.TestCase):

    def test_the_watch_is_refused_a_relabel_and_the_turn_makes_it(self):
        """The Watch sees a fixed Card's trouble again and tries to move the Card to Choose (the label the Turn
        contract names `choose`): the gate refuses it and says to write the finding as a line on the Card, for its holder or the
        Turn to relabel. The Watch writes the line, and the Turn's lead moves the Card."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        record = project.turn_begun()[1]
        watch = project.watch_opened(project.root, where=(None, "watching"))
        found = project.hook("pre-tool-use", RELABEL, watch, session_id="watching")
        self.assertEqual(found[0], "deny", found)
        self.assertIn("this call changes a Card's role label", found[1])
        self.assertNotIn(RELABEL, found[1])
        self.assertIn("Write what you found as a line on the Card", found[1])
        self.assertIn("its holder, or the Turn, relabels it", found[1])
        found = project.hook("pre-tool-use", LINE, watch, session_id="watching")
        self.assertEqual(found[0], "allow", found)
        found = project.hook("pre-tool-use", RELABEL, record)
        self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
