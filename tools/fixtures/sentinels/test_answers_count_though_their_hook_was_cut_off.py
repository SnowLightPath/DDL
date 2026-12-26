"""The principal approves three pull requests in one dialog though the host cut off the hook before it: all three merge."""
import json
import os
import unittest

import walk

MERGE = "gh pr merge {} --repo owner/repo --match-head-commit {} --merge"
SLOW = """#!/bin/sh
sleep 0.3
exec {} "$@"
"""


def together(outs, answers=None):
    """The conversation asking the prepared questions `outs` in one call and, with `answers`, the principal submitting
    them all."""
    rows = [{"type": "assistant", "timestamp": walk.now_stamp(), "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": walk.QUESTION_ID, "name": "AskUserQuestion",
         "input": {"questions": [out["nativeRequest"]["questions"][0] for out in outs]}}]}}]
    if answers:
        rows.append(dict(walk.answered(outs[0], answers[0])[0], timestamp=walk.now_stamp(), toolUseResult={
            "questions": [], "answers": {walk.question(out): answer for out, answer in zip(outs, answers)},
            "annotations": {}}))
    return rows


class AnswersCountThoughTheirHookWasCutOffTest(unittest.TestCase):

    def fix(self, project, number):
        """A fix on its own branch as pull request `number`, pitched to be asked with others: (its head, the question)."""
        path = "src/part{}.py".format(number)
        head = project.commit_on("card/{}-fix".format(number), {path: "print({})\n".format(number)}, "Fix {}".format(number))
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", number, {
            "number": number, "headRefOid": head, "headRefName": "card/{}-fix".format(number), "baseRefName": "main",
            "state": "OPEN", "files": [{"path": path, "additions": 1, "deletions": 0}], "body": ""})
        return head, project.prepare(queue=True, decision="#{} をどうするか".format(number),
                                     pr={"number": number, "head": head, "pitch": "build"})

    def test_three_merges_answered_in_one_dialog_go_through_without_asking_again(self):
        """On a crowded machine the host cancels the gate's hook before a dialog that asks for three approvals, and shows
        it. The principal gives all three. The lead reads what it needs, and each pull request merges on the answer
        given; nobody asks again. Later the principal answers another dialog by typing instead of choosing: that merges
        nothing, and the lead can still read why."""
        project = walk.Project()
        self.addCleanup(project.close)
        fixes = {number: self.fix(project, number) for number in (21, 22, 23)}
        project.gh_answer("pr", "list", [{"number": number, "headRefName": "card/{}-fix".format(number),
                                          "baseRefName": "main", "isDraft": False} for number in fixes])
        os.rename(project.bin / "gh", project.bin / "gh-real")  # GitHub answers slowly that day
        (project.bin / "gh").write_text(SLOW.format(project.bin / "gh-real"), encoding="utf-8")
        (project.bin / "gh").chmod(0o755)
        outs = [out for _, out in fixes.values()]
        morning = [walk.said("朝のピッチを見せて")] + [walk.prepared(out) for out in outs]
        # The hook before the question never answered: the gate noted nothing, and the host showed the dialog.
        self.assertEqual([line for line in project.ledger() if line["kind"] == "asked"], [])
        record = project.transcript(*morning, together(outs, ["承認する"] * 3))
        look = project.hook("pre-tool-use", "for n in 21 22 23; do git log -1 card/$n-fix; done", record)
        self.assertNotEqual(look[0], "deny", look)
        for number, (head, _) in fixes.items():
            found = project.hook("pre-tool-use", MERGE.format(number, head), record)
            self.assertEqual(found[0], "allow", found)
        for kind in ("asked", "answered", "pr-answered"):
            self.assertEqual([line["id"] for line in project.ledger() if line["kind"] == kind],
                             [out["reportId"] for out in outs], kind)
        self.assertEqual([line for line in project.ledger() if line["kind"] == "late"], [])

        head, out = self.fix(project, 24)
        typed = project.transcript(*morning, together(outs, ["承認する"] * 3), walk.prepared(out), together([out]),
                                   walk.said("OK、マージして"))
        found = project.hook("pre-tool-use", MERGE.format(24, head), typed)
        self.assertNotEqual(found[0], "allow", found)
        self.assertEqual([line for line in project.ledger() if line.get("id") == out["reportId"]
                          and line["kind"] in ("asked", "answered")], [])
        look = project.hook("pre-tool-use", "grep -c answers {}; echo $?".format(typed), typed)
        self.assertNotEqual(look[0], "deny", look)

    def test_a_question_the_host_showed_yesterday_is_not_counted_as_todays(self):
        """An answer to a question prepared before the principal's last message counts for nothing, hook or no hook."""
        project = walk.Project()
        self.addCleanup(project.close)
        head, out = self.fix(project, 21)
        begun = walk.said("朝のピッチを見せて")
        stale = project.transcript(begun, walk.prepared(out))
        code, _, err = project.gate("user-prompt-submit", "--runtime", "claude", stdin=dict(project.payload(
            "user-prompt-submit", None, stale), prompt="別の話"))
        self.assertEqual((code, err), (0, ""))
        moved = float((project.tmp / "state" / (walk.SESSION + ".git-epoch")).read_text())
        prepared = json.loads((project.tmp / "state" / "reports" / out["reportId"][2:] / "report.json").read_text())
        self.assertGreater(moved, prepared["createdAt"])
        record = project.transcript(begun, walk.prepared(out), walk.asked(out), walk.answered(out, "承認する"))
        found = project.hook("pre-tool-use", MERGE.format(21, head), record)
        self.assertNotEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
