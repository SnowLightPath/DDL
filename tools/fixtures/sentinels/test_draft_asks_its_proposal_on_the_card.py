"""A new experience is told to Draft and agreed in words, it goes on its Card, and its plan is asked there."""
import unittest

import walk

IDEA = "The principal sees the new idea work."
SHOWN = "Now: nothing says it.\nBecomes: {}\nFirst it works for one month, then for all.\nDoes this fit?".format(IDEA)
CREATE = "gh pr create --draft --repo owner/repo --head card/12-idea --title 'A new idea' --body 'The proposal'"


class DraftAsksItsProposalOnTheCardTest(unittest.TestCase):

    def test_draft_records_what_was_agreed_on_the_card_and_the_plan_is_asked_there(self):
        """The principal types /draft and reads the sentence and what comes first. Until they say OK, the notebook's
        commit is refused, naming the sentence. Their OK lets that conversation commit the notebook and its history on
        the Card branch, push that branch and write the sentences on the Card, and nothing more; it is asked no question.
        A draft pull request is refused, and so is a question with no Card, each saying what to do on the Card. When
        they say "build it", the plan is asked on the Card."""
        project = walk.Project()
        self.addCleanup(project.close)
        read = [walk.command("draft", "#12"), walk.wrote(SHOWN)]
        record = project.transcript(*read)
        project.started(record)
        self.assertEqual(project.hook("user-prompt-submit", None, record, prompt="/draft #12")[0], None)
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        project.git("checkout", "-q", "-b", "card/12-idea")
        project.write("design.md", notebook.replace("- " + walk.SENTENCE, "- {}\n- {}".format(walk.SENTENCE, IDEA)))
        project.write("design-history.md", "# History\n\n- Why the new idea.\n")
        project.write("src/app.py", "print('App')\n")
        project.git("add", "design.md", "design-history.md", "src/app.py")
        commit = "git commit -m 'Write the proposal'"
        self.assertEqual(project.hook("pre-tool-use", commit, record)[0], "deny")
        project.git("reset", "-q", "src/app.py")
        refused = project.hook("pre-tool-use", commit, record)
        self.assertEqual(refused[0], "deny", refused)
        self.assertIn(IDEA, refused[1])
        self.assertEqual(project.hook("user-prompt-submit", None, record, prompt="OK")[0], None)
        record = project.transcript(*read, walk.said("OK"))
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
        with self.assertRaisesRegex(AssertionError, "a draft is kept on its Card, and its plan is asked there"):
            project.prepare(here)
        project.git("push", "-q", "origin", "card/12-idea")
        project.on_card(12, "Becomes: " + IDEA)
        self.assertEqual(project.hook("user-prompt-submit", None, project.transcript(
            *read, walk.said("OK"), walk.said("作って")), prompt="作って")[0], None)
        out = project.prepare(here, kind="plan", card={"number": 12, "head": project.git("rev-parse", "card/12-idea")},
                              grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
        self.assertEqual(walk.labels(out), ["いいね", "修正", "見送り", "保留"])


if __name__ == "__main__":
    unittest.main()
