"""A new experience is told to Draft, and its proposal is asked on its Card."""
import unittest

import walk

IDEA = "The principal sees the new idea work."
CREATE = "gh pr create --draft --repo owner/repo --head card/12-idea --title 'A new idea' --body 'The proposal'"


class DraftAsksItsProposalOnTheCardTest(unittest.TestCase):

    def test_draft_commits_the_notebook_and_asks_on_the_card_with_no_pull_request(self):
        """A /draft the principal typed lets that conversation commit the notebook and its history on the Card branch,
        push that branch and write the sentences on the Card, and nothing more. A draft pull request is refused, and so
        is a question with no Card, each saying to ask on the Card; with the Card the question is prepared."""
        project = walk.Project()
        self.addCleanup(project.close)
        record = project.transcript(walk.command("draft", "#12"))
        project.started(record)
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        project.git("checkout", "-q", "-b", "card/12-idea")
        project.write("design.md", notebook.replace("- " + walk.SENTENCE, "- {}\n- {}".format(walk.SENTENCE, IDEA)))
        project.write("design-history.md", "# History\n\n- Why the new idea.\n")
        project.write("src/app.py", "print('App')\n")
        project.git("add", "design.md", "design-history.md", "src/app.py")
        commit = "git commit -m 'Write the proposal'"
        self.assertEqual(project.hook("pre-tool-use", commit, record)[0], "deny")
        project.git("reset", "-q", "src/app.py")
        allowed = [project.hook("pre-tool-use", commit, record)]
        project.git("commit", "-q", "-m", "Write the proposal")
        for command in ("git push origin card/12-idea",
                        "gh issue comment 12 --repo owner/repo --body 'Becomes: {}'".format(IDEA)):
            allowed.append(project.hook("pre-tool-use", command, record))
        for found in allowed:
            self.assertEqual(found[0], "allow", found)
            self.assertIn("/draft", found[1])
        self.assertEqual(project.hook("pre-tool-use", "git push origin main", record)[0], "deny")
        refused = project.hook("pre-tool-use", CREATE, record)
        self.assertEqual(refused[0], "deny", refused)
        self.assertIn("A proposal is asked on its Card", refused[1])
        self.assertIn("then prepare the question with card (number, head)", refused[1])
        here = (None, walk.SESSION)
        with self.assertRaisesRegex(AssertionError, "a draft is asked on its Card"):
            project.prepare(here)
        project.git("push", "-q", "origin", "card/12-idea")
        project.on_card(12, "Becomes: " + IDEA)
        out = project.prepare(here, kind="plan", card={"number": 12, "head": project.git("rev-parse", "card/12-idea")},
                              grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
        self.assertEqual(walk.labels(out), ["進める", "修正", "見送り", "保留"])


if __name__ == "__main__":
    unittest.main()
