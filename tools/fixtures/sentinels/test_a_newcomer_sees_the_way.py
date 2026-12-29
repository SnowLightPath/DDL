"""A person who types only plain words is told at each step where they are, once."""
import json
import shlex
import unittest

import walk

WAY = ("体験の文", "段取り", "計画", "作る", "使って直す", "閉じる", "承認")
BRANCH = "card/12-months"
SENTENCE = "The principal sees the orders of one month."
CREATE = "gh pr create --repo owner/repo --head card/12-months --title 'Orders by month' --body 'Closes #12'"
MERGE = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"


class Newcomer(walk.Conversation):
    """A conversation whose person reads what the host shows them: each question, and the line at a turn's end."""

    def __init__(self, project, host):
        super().__init__(project, host)
        self.read = ""

    def hook(self, event, call=None, tool="Bash", **fields):
        if isinstance(call, dict) and call.get("questions"):
            [asked] = call["questions"]
            self.read = asked.get("question") or asked.get("title")
        return super().hook(event, call, tool, **fields)

    def ends(self, text):
        """The conversation ends its turn with `text`: the line the host shows the person after it, or None."""
        self.shows(text)
        decision, told = self.hook("stop", last_assistant_message=text)
        if decision:
            raise AssertionError("the turn was held: {}".format(told))
        return told or None

    def runs(self, command, printed=""):
        """A command the gate lets through, and what the gate hears after it."""
        found = self.hook("pre-tool-use", command)
        if found[0] == "deny":
            raise AssertionError("refused: {}".format(found))
        printed = printed or self.project.gh(*shlex.split(command)[1:])
        self.hook("post-tool-use", command, tool_response={
            "stdout": printed, "stderr": "", "interrupted": False, "isImage": False})

    def begins(self, report):
        """The Run of the plan `report`, with this conversation its lead."""
        code, out, err = self.gate("run-start", "--runtime", self.host, stdin={
            "report": report, "items": [{"id": "I1", "kind": "write", "card": 12, "files": ["src/**"]},
                                        {"id": "I2", "kind": "close", "card": 12}]})
        if code:
            raise AssertionError("run-start failed: " + err.strip())
        run = json.loads(out)["run"]
        join = ["run-join", run, "--peer", "stage", "--runtime", self.host, "--lead"]
        code, out, err = self.gate(*join)
        if code:
            raise AssertionError("run-join failed: " + err.strip())
        self.hook("post-tool-use", "python3 {} {}".format(shlex.quote(walk.GATE), " ".join(join)), tool_response={
            "stdout": out, "stderr": "", "interrupted": False, "isImage": False})
        return run

    def moves(self, run, item, status):
        code, _, err = self.gate("run-item", run, item, status)
        if code:
            raise AssertionError("run-item failed: " + err.strip())


class ANewcomerSeesTheWayTest(unittest.TestCase):

    def test_plain_words_lead_from_the_sentences_to_the_merge_and_each_step_is_named_once(self):
        """The person knows no command. They say what they want; the question for their sentences shows the whole way and
        that they stand at the first step. They say いいね, 作って, and いいね to the plan; while it is built, when it is there
        to be used, while it is closed and at the approval, one line says where they are, what is theirs to decide and what
        an answer brings, and it does not come again while the step stays. After the merge it says that nothing remains and
        that they can say what they want next. So it is in Claude and in Codex."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project = walk.Project()
                self.addCleanup(project.close)
                here = Newcomer(project, host)
                here.types("注文を月ごとに見たいです")
                here.says_yes_to(kind="draft", language="ja", detail="## 体験の文\n\n- " + SENTENCE)
                self.at("体験の文", here.read.split("\n")[5], alone=True)
                card = project.proposed(BRANCH, SENTENCE)
                self.at("計画", here.ends("Cardに残しました。"), "「作って」と言うと")
                here.types("ありがとう")
                self.assertIsNone(here.ends("どういたしまして。"))

                here.types("作って")
                here.says_yes_to(kind="plan", language="ja", card=card,
                                 grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
                self.at("計画", here.read.split("\n")[5], alone=True)
                run = here.begins(self.last(project, "prepared")["id"])
                self.at("作る", here.ends("作り始めました。"), "いまは無い")
                here.types("進み具合は?")
                self.assertIsNone(here.ends("半分です。"))
                here.moves(run, "I1", "done")
                self.at("使って直す", here.ends("使える形になりました。"), "使ってみて")
                here.types("いいね")
                here.moves(run, "I2", "running")
                self.at("閉じる", here.ends("仕上げの確認をしています。"), "いまは無い")

                head = project.commit_on(BRANCH, {"src/app.py": "print('months')\n"}, "Show the orders of one month")
                project.git("push", "-q", "origin", BRANCH)
                project.gh_answer("pr", "create", 13)
                here.runs(CREATE)
                project.gh_answer("pr", 13, {
                    "number": 13, "headRefOid": head, "headRefName": BRANCH, "baseRefName": "main", "state": "OPEN",
                    "isDraft": False, "files": [{"path": "src/app.py", "additions": 1, "deletions": 0}]})
                here.says_yes_to(pr={"number": 13, "head": head, "pitch": "build"}, language="ja")
                self.at("承認", here.read.split("\n")[5], alone=True)
                here.runs(MERGE.format(head), "Merged pull request #13")
                here.runs("gh issue close 12 --repo owner/repo", "Closed issue owner/repo#12 (Orders by month)")
                here.moves(run, "I2", "done")
                self.assertEqual(here.ends("取り入れました。"), "いま: {} ▸ 【完了】 ｜ 残りは無い ｜ 次にほしいものを、そのまま"
                                                         "言葉で言えば始まる".format(" ▸ ".join(WAY)))
                here.types("助かりました")
                self.assertIsNone(here.ends("こちらこそ。"))

    def last(self, project, kind):
        return [row for row in project.ledger() if row["kind"] == kind][-1]

    def at(self, step, line, holds="", alone=False):
        """`line` shows the whole way with `step` marked, and (unless it stands `alone` in a question) what is to be decided
        and what an answer brings."""
        whole, *rest = (line or "").split(" ｜ ")
        self.assertEqual(whole, "いま: " + " ▸ ".join("【{}】".format(name) if name == step else name for name in WAY))
        self.assertEqual(len(rest), 0 if alone else 2, line)
        self.assertIn(holds, line)
        self.assertNotRegex(line, r"/[a-z]|\$[a-z]|#\d|\bN-|\bR-")


if __name__ == "__main__":
    unittest.main()
