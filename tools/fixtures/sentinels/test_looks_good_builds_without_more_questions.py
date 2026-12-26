"""The person says “Looks good” to the plan, and it is built."""
import unittest

import walk

LOOKS_GOOD = [{"label": "いいね", "description": "このまま進めます。"},
              {"label": "修正", "description": "進めずに、直してほしいことを言います。"}]


class LooksGoodBuildsWithoutMoreQuestionsTest(unittest.TestCase):

    def test_in_aria_the_lead_builds_and_runs_it_once_in_silence(self):
        """In Aria, the lead edits the files and runs the result once: in either host the gate says nothing at any
        call, and Git is never touched."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        record = project.transcript(walk.command("realize"), walk.said("いいね"))
        edit = {"file_path": str(project.root / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        ran = {"stdout": "App\n", "stderr": "", "interrupted": False, "isImage": False}
        for event, call, tool, fields in (("pre-tool-use", edit, "Edit", {}), ("post-tool-use", edit, "Edit", {}),
                                          ("pre-tool-use", "python3 src/app.py", "Bash", {}),
                                          ("post-tool-use", "python3 src/app.py", "Bash", {"tool_response": ran})):
            self.assertEqual(project.heard(event, call, record, tool, **fields), [(0, "", "")] * 2, event)
        asked = project.payload("permission-request", "python3 src/app.py", record)  # Codex asks before it runs
        self.assertEqual(project.gate("permission-request", "--runtime", "codex", stdin=asked), (0, "", ""))
        project.write("src/app.py", "print('App')\n")
        self.assertFalse((project.root / ".ddl").exists() or (project.root / ".git").exists())
        self.assertEqual([path.name for path in (project.tmp / "state").iterdir()], [walk.SESSION + ".project"])

    def test_in_sonata_the_build_asks_nothing_after_the_two_questions(self):
        """In Sonata, after the design's save and the plan, the lead edits and runs the checks inside the plan without
        another question; those two are the only questions asked, and nothing is committed along the way."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        draft = project.prepare(kind="draft", decision="このデザインを保存するか", recommendation="保存する",
                                consequence="design.md に保存する", detail="## Experience\n\n- 月を選ぶ。\n",
                                options=LOOKS_GOOD)
        project.principal_answers(draft, "いいね", before=walk.command("draft", "注文一覧を月ごとに"))
        plan = project.prepare(kind="plan", grant=walk.mandate(["src/**", "design.md"], ["test"]),
                               decision="この計画で作るか", recommendation="作る", consequence="コミット 1 つで終わる",
                               options=LOOKS_GOOD)
        self.assertEqual(walk.labels(plan), ["いいね", "修正"])
        record = project.principal_answers(plan, "いいね", before=walk.command("realize"))
        project.lead_run(plan["reportId"], record, ("src/**", "design.md"))
        edit = {"file_path": str(project.root / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        for call, tool in ((edit, "Edit"), ("python3 -m unittest", "Bash")):
            found = project.hook("pre-tool-use", call, record, tool=tool)
            self.assertEqual(found[0], "allow", found)
            self.assertIn(plan["reportId"], found[1])
        project.write("src/app.py", "print('App')\n")
        project.git("add", "-A")
        self.assertEqual(project.hook("pre-tool-use", "git commit --cleanup=verbatim -m 'Part'", record)[0], "deny")
        asked = [line["id"] for line in project.ledger() if line["kind"] == "asked"]
        self.assertEqual(asked, [draft["reportId"], plan["reportId"]])


if __name__ == "__main__":
    unittest.main()
