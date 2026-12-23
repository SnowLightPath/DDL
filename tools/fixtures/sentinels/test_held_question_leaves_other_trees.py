"""A question that holds one item stops only that item's work tree: a writer of another Card goes on in its own."""
import json
import shlex
import unittest

import walk


class HeldQuestionLeavesOtherTreesTest(unittest.TestCase):

    def test_another_cards_writer_edits_and_checks_in_its_own_tree_while_a_held_question_waits(self):
        """The lead builds two Cards of one Run, each in its own work tree, both changing src/app.py. It asks the
        principal a question that holds the bell item and waits. The lamp item's writer edits src/app.py in the lamp
        tree and runs its test there naming that file, and neither is refused; the same edit in the bell tree waits
        for the answer."""
        project = walk.Project()
        self.addCleanup(project.close)
        plan = project.prepare(kind="plan", grant=walk.mandate(["src/**"], ["test"]))
        record = project.principal_answers(plan, walk.labels(plan)[0])
        items = [{"id": "lamp", "kind": "write", "files": ["src/app.py"], "card": 40},
                 {"id": "bell", "kind": "write", "files": ["src/app.py"], "card": 41}]
        code, out, err = project.gate("run-start", "--runtime", "claude",
                                      stdin={"report": plan["reportId"], "items": items})
        self.assertEqual(code, 0, err)
        run = json.loads(out)["run"]
        join = ["run-join", run, "--peer", "stage", "--runtime", "claude", "--lead"]
        code, out, err = project.gate(*join)
        self.assertEqual(code, 0, err)
        project.hook("post-tool-use", "python3 {} {}".format(shlex.quote(walk.GATE), " ".join(join)), record,
                     tool_response={"stdout": out, "stderr": "", "interrupted": False, "isImage": False})
        trees = project.root / ".ddl" / "trees"
        for name, branch in (("card-40", "card/40-lamp"), ("card-41", "card/41-bell")):
            project.git("worktree", "add", "-q", "-b", branch, str(trees / name))
            (trees / name / "src" / "test_app.py").write_text("print('ok')\n", encoding="utf-8")
        lamp, bell = trees / "card-40", trees / "card-41"

        question = project.prepare(decision="bell をこのまま進めるか", holds={"run": run, "items": ["bell"]})
        asking = project.transcript(walk.said("続けて"), walk.prepared(question))
        self.assertEqual(project.hook("pre-tool-use", question["nativeRequest"], asking, tool="AskUserQuestion",
                                      tool_use_id=walk.QUESTION_ID), (None, None))
        waiting = project.transcript(walk.said("続けて"), walk.prepared(question), walk.asked(question))
        writer = {"agent_id": "lamp-writer"}

        def edit(tree):
            return {"file_path": str(tree / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        decision, reason = project.hook("pre-tool-use", edit(lamp), waiting, tool="Edit", **writer)
        self.assertEqual(decision, "allow", reason)
        decision, reason = project.hook("pre-tool-use", "python3 src/test_app.py src/app.py", waiting,
                                        cwd=str(lamp), **writer)
        self.assertEqual(decision, "allow", reason)
        decision, reason = project.hook("pre-tool-use", edit(bell), waiting, tool="Edit", **writer)
        self.assertEqual(decision, "deny")
        self.assertTrue(reason.startswith("DDL STOP: " + question["reportId"]), reason)


if __name__ == "__main__":
    unittest.main()
