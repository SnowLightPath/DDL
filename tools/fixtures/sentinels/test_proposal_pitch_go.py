"""The principal decides a proposal pitch."""
import unittest

import walk


class ProposalPitchGoTest(unittest.TestCase):

    def test_go_puts_the_mandate_the_proposal_asks_in_force(self):
        """When the principal answers Go to a proposal, the build inside the mandate it asked for goes ahead without
        another question, and none of it goes ahead before the answer."""
        project = walk.Project()
        self.addCleanup(project.close)
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        head = project.commit_on("card/12-idea", {"design.md": notebook + "\n- The principal sees the new idea work.\n",
                                                  "design-history.md": "# History\n\n- Why the new idea.\n"},
                                 "Write the proposal")
        out = project.prepare(kind="plan", pr={"number": 13, "head": head, "pitch": "proposal"},
                              grant=walk.mandate(["src/**"], ["test", "commit", "pr"]))
        self.assertEqual(walk.labels(out), ["進める", "修正", "見送り", "保留"])
        edit = {"file_path": str(project.root / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        waiting = project.transcript(walk.said("今朝のピッチを見せて"), walk.prepared(out))
        self.assertEqual(project.hook("pre-tool-use", edit, waiting, tool="Edit")[0], "deny")
        answered = project.principal_answers(out, "進める")
        found = project.hook("pre-tool-use", edit, answered, tool="Edit")
        self.assertEqual(found[0], "allow", found)
        self.assertIn(out["reportId"], found[1])


if __name__ == "__main__":
    unittest.main()
