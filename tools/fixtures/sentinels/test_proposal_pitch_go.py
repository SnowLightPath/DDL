"""The principal decides a proposal on its Card."""
import unittest

import walk

IDEA = "The principal sees the new idea work."
PAGE = "https://github.com/owner/repo/issues/12"


class ProposalPitchGoTest(unittest.TestCase):

    def test_go_puts_the_mandate_the_proposal_asks_in_force(self):
        """A proposal is asked on its Card once the Card holds the sentence it adds: until then its question is refused,
        naming the sentence. The Card's page opens beside the question. When the principal answers いいね, the build inside
        the mandate the proposal asked for goes ahead without another question, and none of it goes ahead before the
        answer; no pull request is opened or read for any of it."""
        project = walk.Project()
        self.addCleanup(project.close)
        asked = {"kind": "plan", "card": project.proposed("card/12-idea", IDEA, said="A new idea."),
                 "grant": walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"])}
        with self.assertRaisesRegex(AssertionError, "no one text of owner/repo #12 shows the whole proposal") as told:
            project.prepare(**asked)
        self.assertIn("- added: " + IDEA, str(told.exception))
        project.on_card(12, "A new idea.", "Now: nothing says it.\n\nBecomes: " + IDEA)
        out = project.prepare(**asked)
        self.assertEqual(walk.labels(out), ["いいね", "修正", "見送り", "保留"])
        self.assertIn("\nCard: owner/repo #12（コミット{}）".format(asked["card"]["head"][:7]), walk.question(out))
        edit = {"file_path": str(project.root / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        waiting = project.transcript(walk.said("今朝のピッチを見せて"), walk.prepared(out))
        self.assertEqual(project.hook("pre-tool-use", edit, waiting, tool="Edit")[0], "deny")
        self.assertEqual(project.hook("pre-tool-use", "open " + PAGE, waiting), (None, None))
        answered = project.principal_answers(out, "いいね")
        found = project.hook("pre-tool-use", edit, answered, tool="Edit")
        self.assertEqual(found[0], "allow", found)
        self.assertIn(out["reportId"], found[1])
        self.assertTrue(project.lead_run(out["reportId"], answered))
        self.assertFalse([call for call in project.gh_calls() if call.startswith(("pr create", "pr view"))])


if __name__ == "__main__":
    unittest.main()
