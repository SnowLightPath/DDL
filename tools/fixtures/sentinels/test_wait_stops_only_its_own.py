"""Another conversation's wait stops only what it holds: reads and other files go on, and the one that waits hears who
waits on it."""
import json
import re
import shlex
import unittest

import walk

STAGE, OTHER = "stage-147", "stage-120"


class WaitStopsOnlyItsOwnTest(unittest.TestCase):

    def test_another_conversations_waiting_question_holds_only_its_files(self):
        """The Stage of #147 asks a question that holds src/app.py and waits for the principal. Another conversation
        reads that file and writes another one without a refusal; its write of src/app.py is refused, naming whose
        question holds it and saying what goes on, the refusal's ledger line names that conversation and its Card, and
        the Stage of #147 hears at its next boundary who waits on it."""
        project = walk.Project()
        self.addCleanup(project.close)
        where = (None, STAGE)
        plan = project.prepare(where, kind="plan", grant=walk.mandate(["src/**"], ["test"]))
        holding = project.principal_answers(plan, walk.labels(plan)[0], where=where)
        code, out, err = project.gate("run-start", "--runtime", "claude", session=STAGE, stdin={
            "report": plan["reportId"], "items": [{"id": "I1", "kind": "write", "files": ["src/app.py"], "card": 147}]})
        self.assertEqual(code, 0, err)
        run = json.loads(out)["run"]
        join = ["run-join", run, "--peer", "stage", "--runtime", "claude", "--lead"]
        code, out, err = project.gate(*join, session=STAGE)
        self.assertEqual(code, 0, err)
        project.hook("post-tool-use", "python3 {} {}".format(shlex.quote(walk.GATE), " ".join(join)), holding,
                     tool_response={"stdout": out, "stderr": "", "interrupted": False, "isImage": False},
                     session_id=STAGE)
        question = project.prepare(where, decision="I1 をこのまま進めるか", queue=True,
                                   holds={"run": run, "items": ["I1"]})
        waiting = project.transcript(walk.said("続けて"), walk.prepared(question))
        found = project.hook("pre-tool-use", question["nativeRequest"], waiting, tool="AskUserQuestion",
                             tool_use_id=walk.QUESTION_ID, session_id=STAGE)
        self.assertEqual(found, (None, None))

        other = project.transcript(walk.said("#120 を進めて"))
        self.assertNotEqual(project.hook("pre-tool-use", "cat src/app.py", other, session_id=OTHER)[0], "deny")
        edit = lambda path: {"file_path": str(project.root / path), "old_string": "app", "new_string": "App"}  # noqa: E731
        self.assertNotEqual(project.hook("pre-tool-use", edit("src/other.py"), other, tool="Edit",
                                         session_id=OTHER)[0], "deny")
        decision, reason = project.hook("pre-tool-use", edit("src/app.py"), other, tool="Edit", session_id=OTHER)
        self.assertEqual(decision, "deny")
        self.assertRegex(reason, r"^Held: src/app\.py is held by the Stage's question about #147 \(asked at "
                                 r"\d\d:\d\d, waiting for the principal\)\. Reads and work on other files go on\.$")
        denied = [line for line in project.ledger() if line.get("kind") == "denied" and line.get("session") == OTHER]
        self.assertEqual(denied[-1].get("cause"), {"host": "claude", "session": STAGE, "card": 147})

        told = project.hook("user-prompt-submit", None, waiting, session_id=STAGE, prompt="続けて")[1]
        self.assertRegex(told or "", re.escape(" wants to write src/app.py, which your question about #147 holds."))
        self.assertIn("Waiting on you: ", told)


if __name__ == "__main__":
    unittest.main()
