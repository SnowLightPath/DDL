"""A proposal's mandate names the notebook and its history before the principal is asked, so its work ends unasked."""
import json
import re
import unittest

import walk


class ProposalNamesTheNotebookTest(unittest.TestCase):

    def test_a_proposal_without_the_notebook_is_told_and_with_it_the_work_and_its_notes_commit_unasked(self):
        """A conversation asks the proposal of a kite shop on its Card, with a mandate to commit and open a pull request
        that leaves the notebook out. It is told so before the principal sees a question, with the paths to add. With them
        the principal answers いいね, and in the Card's work tree the commit of the work, and then the one of the notebook
        with its history, pass without another question."""
        project = walk.Project()
        self.addCleanup(project.close)
        pitch = {"kind": "plan", "card": project.proposed("card/12-kites", "The shop shows which kites fly today.")}
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        project.git("checkout", "-q", "main")
        classes, paths = ["test", "commit", "pr"], ["src/**", "README.md"]
        with self.assertRaisesRegex(AssertionError, "names the notebook and its history") as told:
            project.prepare(grant=walk.mandate(paths, classes), **pitch)
        added = json.loads("[" + re.search(r'add (".*") to grant\.paths', str(told.exception))[1] + "]")
        self.assertEqual(added, ["design.md", "design-history.md"])
        out = project.prepare(grant=walk.mandate(paths + added, classes), **pitch)
        record = project.principal_answers(out, "いいね")
        project.lead_run(out["reportId"], record)

        tree = project.root / ".ddl" / "trees" / "card-12"
        project.git("worktree", "add", "-q", str(tree), "card/12-kites")
        for files, message in (({"src/app.py": "print('Kites')\n"}, "Show the kites that fly"),
                               ({"design.md": notebook + "\n- The kites that fly today are shown.\n",
                                 "design-history.md": "# History\n\n- The wind was asked twice a day.\n"},
                                "Close the kites")):
            for path, text in files.items():
                (tree / path).write_text(text, encoding="utf-8")
            project.git("-C", str(tree), "add", *files)
            found = project.hook("pre-tool-use", "git commit -m '{}'".format(message), record, cwd=str(tree))
            self.assertEqual(found, ("allow", "DDL: inside grant {} (commit)".format(out["reportId"])))
            project.git("-C", str(tree), "commit", "-q", "-m", message)


if __name__ == "__main__":
    unittest.main()
