"""A project's Watch reads usage records and writes Cards only to its own private source."""
import unittest

import walk

TITLE = "The same check failed three times in a row"
BODY = "The same check failed three times in a row after the last delivery.\n"


class ProjectWatchOwnCardsTest(unittest.TestCase):

    def test_a_watch_raises_cards_in_its_own_repository_and_nowhere_else(self):
        """A project's Watch may raise a Card in the repository its design doc names, and a Card it would raise in
        another repository is refused."""
        project = walk.Project()
        self.addCleanup(project.close)
        watch = project.watch_opened(project.root)
        found = project.hook("pre-tool-use", project.card_call("owner/repo", TITLE, BODY), watch)
        self.assertEqual(found[0], "allow", found)
        found = project.hook("pre-tool-use", project.card_call("owner/ddl", TITLE, BODY), watch)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("`--repo owner/ddl` is no Card call", found[1])
        self.assertIn("`--repo owner/repo`", found[1])


if __name__ == "__main__":
    unittest.main()
