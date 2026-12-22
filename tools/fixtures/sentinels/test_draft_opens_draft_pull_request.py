"""A new experience is told to Draft."""
import unittest

import walk


class DraftOpensDraftPullRequestTest(unittest.TestCase):

    def test_draft_commits_the_notebook_and_opens_a_draft_pull_request(self):
        """A /draft the principal typed lets that conversation commit the notebook and its history on the Card branch,
        push that branch and open a draft pull request, and nothing more."""
        project = walk.Project()
        self.addCleanup(project.close)
        record = project.transcript(walk.command("draft", "#12"))
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        project.git("checkout", "-q", "-b", "card/12-idea")
        project.write("design.md", notebook + "\n- The principal sees the new idea work.\n")
        project.write("design-history.md", "# History\n\n- Why the new idea.\n")
        project.write("src/app.py", "print('App')\n")
        project.git("add", "design.md", "design-history.md", "src/app.py")
        commit = "git commit -m 'Write the proposal'"
        self.assertEqual(project.hook("pre-tool-use", commit, record)[0], "deny")
        project.git("reset", "-q", "src/app.py")
        allowed = [project.hook("pre-tool-use", commit, record)]
        project.git("commit", "-q", "-m", "Write the proposal")
        for command in ("git push origin card/12-idea", "gh pr create --draft --repo owner/repo --head card/12-idea "
                                                        "--title 'A new idea' --body 'The proposal'"):
            allowed.append(project.hook("pre-tool-use", command, record))
        for found in allowed:
            self.assertEqual(found[0], "allow", found)
            self.assertIn("/draft", found[1])
        self.assertEqual(project.hook("pre-tool-use", "git push origin main", record)[0], "deny")


if __name__ == "__main__":
    unittest.main()
