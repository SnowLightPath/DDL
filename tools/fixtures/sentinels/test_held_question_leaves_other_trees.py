"""A question that holds one item stops only that item's work tree: a writer of another Card goes on in its own, also
when another project's pull request, or a plan that concerns neither Card, is asked about in the same question."""
import json
import re
import shlex
import unittest

import walk


class HeldQuestionLeavesOtherTreesTest(unittest.TestCase):

    def two_cards(self):
        """The lead builds two Cards of one Run, each in its own work tree, both changing src/app.py: (the project, the
        Run, the lamp Card's tree, the bell Card's)."""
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
        return project, run, trees / "card-40", trees / "card-41"

    def asked(self, project, *questions):
        """The conversation's record while one call that asks the prepared `questions` waits for the principal."""
        call = {"nativeRequest": {"questions": [made["nativeRequest"]["questions"][0] for made in questions]}}
        before = [walk.said("続けて")] + [walk.prepared(made) for made in questions]
        self.assertEqual(project.hook("pre-tool-use", call["nativeRequest"], project.transcript(*before),
                                      tool="AskUserQuestion", tool_use_id=walk.QUESTION_ID), (None, None))
        return project.transcript(*before, walk.asked(call))

    def writes(self, project, tree, waiting):
        """What the gate answers a writer that edits src/app.py in `tree` and runs its test there naming that file."""
        edit = {"file_path": str(tree / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        writer = {"agent_id": "lamp-writer"}
        return [project.hook("pre-tool-use", edit, waiting, tool="Edit", **writer),
                project.hook("pre-tool-use", "python3 src/test_app.py src/app.py", waiting, cwd=str(tree), **writer)]

    def test_another_cards_writer_edits_and_checks_in_its_own_tree_while_a_held_question_waits(self):
        """The lead asks the principal a question that holds the bell item and waits. The lamp item's writer edits
        src/app.py in the lamp tree and runs its test there, and neither is refused; the same in the bell tree waits
        for the answer."""
        project, run, lamp, bell = self.two_cards()
        question = project.prepare(decision="bell をこのまま進めるか", holds={"run": run, "items": ["bell"]})
        waiting = self.asked(project, question)
        for decision, reason in self.writes(project, lamp, waiting):
            self.assertEqual(decision, "allow", reason)
        for decision, reason in self.writes(project, bell, waiting):
            self.assertEqual(decision, "deny")
            self.assertTrue(reason.startswith("DDL STOP: " + question["reportId"]), reason)

    def test_another_projects_pull_request_asked_in_the_same_question_stops_no_writer_here(self):
        """The lead asks about two pull requests in one question, the bell Card's and one of another project on the same
        machine. The lamp item's writer goes on as beside the first alone; the bell tree waits, and so does an edit
        in the other project."""
        project, _, lamp, bell = self.two_cards()
        orchard = project.beside("orchard", "owner/grove")
        project.started(project.transcript(walk.said("おはよう")), session="orchard-conversation", cwd=orchard)
        for number, branch in ((13, "card/41-bell"), (7, "card/3-gate")):
            project.gh_answer("pr", number, {"number": number, "headRefName": branch, "headRefOid": "a" * 40, "body": "",
                                             "state": "OPEN", "files": []})
        waiting = self.asked(project, *(project.prepare(queue=True, pr=dict(pull, head="a" * 40)) for pull in (
            {"number": 13}, {"number": 7, "project": str(orchard)})))
        for decision, reason in self.writes(project, lamp, waiting):
            self.assertEqual(decision, "allow", reason)
        for tree in (bell, orchard):
            for decision, reason in self.writes(project, tree, waiting):
                self.assertEqual(decision, "deny")
                self.assertTrue(reason.startswith("DDL STOP: R-"), reason)

    def test_a_plan_asked_beside_a_pitch_stops_no_writer_it_does_not_concern(self):
        """While the lamp and the bell items run, the lead queues a plan that widens its mandate for a Card not begun
        and does not say what the plan holds: it is refused, naming the two items. With the words the refusal gives for
        a question that concerns neither, it is prepared, and asked in one question with the bell Card's pull request:
        the lamp item's writer goes on, and the bell tree waits."""
        project, run, lamp, bell = self.two_cards()
        for item in ("lamp", "bell"):
            code, _, err = project.gate("run-item", run, item, "running")
            self.assertEqual(code, 0, err)
        project.gh_answer("pr", 13, {"number": 13, "headRefName": "card/41-bell", "headRefOid": "a" * 40, "body": "",
                                     "state": "OPEN", "files": []})
        lead = (None, walk.SESSION)
        plan = {"language": "ja", "kind": "plan", "queue": True, "decision": "次の Card まで委任を広げるか",
                "recommendation": "広げる", "consequence": "次の Card を作れる", "detail": "## Plan\n",
                "grant": walk.mandate(["src/**", "docs/**"], ["test"])}
        code, out, err = project.gate("prepare-report", "--runtime", "claude", stdin=plan, session=walk.SESSION)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("lamp, bell running in Run " + run, err)
        given = [json.loads("{" + words + "}") for words in re.findall(r'`("holds": [^`]*)`', err)]
        self.assertEqual(given[-1], {"holds": {"run": run, "items": []}})
        waiting = self.asked(project, project.prepare(lead, queue=True, pr={"number": 13, "head": "a" * 40}),
                             project.prepare(lead, **plan, **given[-1]))
        for decision, reason in self.writes(project, lamp, waiting):
            self.assertEqual(decision, "allow", reason)
        for decision, reason in self.writes(project, bell, waiting):
            self.assertEqual(decision, "deny")
            self.assertTrue(reason.startswith("DDL STOP: R-"), reason)


if __name__ == "__main__":
    unittest.main()
