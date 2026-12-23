"""Right after the principal approves, the lead's first call inside the mandate is not refused."""
import json
import unittest

import walk

EDIT = "gh pr edit card/12-lantern --repo owner/repo --title 'The lantern board keeps the last errand'"


class FirstCallAfterGoPassesTest(unittest.TestCase):

    def test_after_go_the_first_pull_request_call_passes_before_the_run_starts(self):
        """The principal answers 進める to a proposal that asks a mandate with `pr`. The call right after the answer
        tells the conversation to start that report's Run, and its first pull request call on its Card's branch,
        made before any Run starts, passes, so no refusal shows on the principal's screen; once it starts the Run as
        told, its next such call makes it the Run's lead."""
        project = walk.Project()
        self.addCleanup(project.close)
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        head = project.commit_on("card/12-lantern", {
            "design.md": notebook + "\n- The lantern board keeps the last errand.\n",
            "design-history.md": "# History\n\n- Why the board keeps the errand.\n"}, "Write the proposal")
        out = project.prepare(kind="plan", pr={"number": 13, "head": head, "pitch": "proposal"},
                              grant=walk.mandate(["src/**"], ["test", "commit", "pr"]))
        before = walk.said("ランタンの提案を見せて")
        asking = project.transcript(before, walk.prepared(out))
        self.assertEqual(project.hook("pre-tool-use", out["nativeRequest"], asking, tool="AskUserQuestion",
                                      tool_use_id=walk.QUESTION_ID), (None, None))
        record = project.transcript(before, walk.prepared(out), walk.asked(out), walk.answered(out, "進める"))
        code, told, err = project.gate("pre-tool-use", "--runtime", "claude",
                                       stdin=project.payload("pre-tool-use", "git status", record))
        self.assertEqual((code, err), (0, ""))
        context = json.loads(told)["hookSpecificOutput"]["additionalContext"]
        self.assertIn('run-start --runtime claude` with {{"report": "{}", "items": '.format(out["reportId"]), context)
        found = project.hook("pre-tool-use", EDIT, record)
        self.assertEqual(found, ("allow", "DDL: inside grant {} (pr)".format(out["reportId"])))
        self.assertFalse((project.root / ".ddl" / "runs").is_dir() and any(
            json.loads(path.read_text(encoding="utf-8")).get("report") == out["reportId"]
            for path in (project.root / ".ddl" / "runs").glob("*/run.json")))
        code, started, err = project.gate("run-start", "--runtime", "claude", stdin={
            "report": out["reportId"], "items": [{"id": "I1", "kind": "write", "files": ["src/**"]}]})
        self.assertEqual(code, 0, err)
        found = project.hook("pre-tool-use", EDIT, record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("now leads Run {}".format(json.loads(started)["run"]), found[1])


if __name__ == "__main__":
    unittest.main()
