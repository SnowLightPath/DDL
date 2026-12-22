"""Stage builds with /realize."""
import unittest

import walk


class StageBuildsInsideMandateTest(unittest.TestCase):

    def test_the_stage_commits_and_pushes_its_card_branch_inside_the_mandate(self):
        """After Go, the Stage commits what the mandate covers and pushes its Card branch without asking the principal,
        while a commit of anything else still comes to the principal as a Git review."""
        project = walk.Project()
        self.addCleanup(project.close)
        report, record = project.built_after_go(13, "card/12-idea")
        project.write("src/app.py", "print('App')\n")
        project.git("add", "src/app.py")
        commit = project.hook("pre-tool-use", "git commit -m 'Build the idea'", record)
        project.git("commit", "-q", "-m", "Build the idea")
        push = project.hook("pre-tool-use", "git push origin card/12-idea", record)
        for found in (commit, push):
            self.assertEqual(found[0], "allow", found)
            self.assertIn(report, found[1])
        project.write("docs/notes.md", "Notes\n")
        project.git("add", "docs/notes.md")
        found = project.hook("pre-tool-use", "git commit -m 'Add notes'", record)
        self.assertEqual(found[0], "deny", found)
        self.assertTrue(found[1].startswith("DDL Git review"), found)


if __name__ == "__main__":
    unittest.main()
