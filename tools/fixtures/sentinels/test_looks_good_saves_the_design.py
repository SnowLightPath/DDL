"""The person approves the design with “Looks good”."""
import unittest

import walk

DESIGN = "## Experience\n\n- 一覧の上で月を選ぶと、その月の注文だけが出る。\n"
LOOKS_GOOD = [{"label": "いいね", "description": "この設計を保存します。"},
              {"label": "修正", "description": "保存せずに、直してほしいことを言います。"}]


class LooksGoodSavesTheDesignTest(unittest.TestCase):

    def test_in_aria_the_folder_gains_only_the_design_doc(self):
        """In Aria, the answer and the saved design pass silently in either host: the folder holds the design doc and
        its instruction files, with no history, no Git and nothing of the gate's."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        (project.root / "design.md").unlink()
        record = project.transcript(walk.command("draft", "注文一覧を月ごとに"), walk.said("いいね"))
        save = {"file_path": str(project.root / "design.md"), "content": DESIGN}
        for event, call, tool in (("post-tool-use", {"questions": []}, "AskUserQuestion"),
                                  ("pre-tool-use", save, "Write"), ("post-tool-use", save, "Write")):
            heard = project.heard(event, call, record, tool, tool_response={})
            self.assertEqual(heard, [(0, "", "")] * 2, event)
        project.write("design.md", DESIGN)
        files = sorted(str(path.relative_to(project.root)) for path in project.root.rglob("*") if path.is_file())
        self.assertEqual(files, [".claude/CLAUDE.md", "AGENTS.md", "design.md", "src/app.py"])

    def test_in_sonata_the_design_is_saved_and_the_commit_waits_for_the_end(self):
        """In Sonata, the answer lets the design doc be saved without another question; the commit comes once, at the
        end, so committing the saved design now still waits for a Git review."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        out = project.prepare(kind="draft", decision="この設計を保存するか", recommendation="保存する",
                              consequence="design.md に保存する。作るのは計画のあと", detail=DESIGN, options=LOOKS_GOOD)
        self.assertEqual(walk.labels(out), ["いいね", "修正"])
        record = project.principal_answers(out, "いいね", before=walk.command("draft", "注文一覧を月ごとに"))
        save = {"file_path": str(project.root / "design.md"), "content": DESIGN}
        self.assertEqual(project.hook("pre-tool-use", save, record, tool="Write"), (None, None))
        project.write("design.md", DESIGN)
        project.git("add", "design.md")
        found = project.hook("pre-tool-use", "git commit --cleanup=verbatim -m 'Save the design'", record)
        self.assertEqual(found[0], "deny", found)
        self.assertTrue(found[1].startswith("DDL Git review"), found)
        self.assertEqual(project.git("rev-list", "--count", "main"), "1")


if __name__ == "__main__":
    unittest.main()
