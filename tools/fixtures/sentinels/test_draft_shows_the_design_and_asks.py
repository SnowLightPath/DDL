"""The person writes the design with /draft."""
import re
import unittest

import walk

TYPED = "/draft 注文一覧を月ごとに絞り込みたい"
DESIGN = "## Experience\n\n- 一覧の上で月を選ぶと、その月の注文だけが出る。\n"
PLAIN = {"questions": [{"question": "これでよいですか", "header": "設計", "multiSelect": False, "options": [
    {"label": "いいね", "description": "design.md に保存する"}, {"label": "修正", "description": "書き直す"}]}]}


class DraftShowsTheDesignAndAsksTest(unittest.TestCase):

    def test_in_aria_the_design_is_asked_about_plainly_and_nothing_else_appears(self):
        """In Aria, /draft follows the small copy of the rules its instruction file names, shows the design and asks
        whether it is right as a plain question: in either host no gate text appears and nothing is written."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        (project.root / "design.md").unlink()
        record = project.transcript(walk.command("draft", TYPED[len("/draft "):]))
        for host in walk.HOSTS:
            path, text = walk.aria_instructions(host)
            self.assertEqual((project.root / path).read_text(encoding="utf-8"), text)
            read = [line for line in text.splitlines() if line.startswith("\u2192 Read")]
            named = re.findall(r"`(\.[a-z]+/skills/[^`]+)`", read[0])
            self.assertEqual(named, [{"claude": ".claude", "codex": ".agents"}[host] + "/skills/ddl/aria/protocol.md"])
            self.assertTrue((walk.TOOLS.parent / "dist" / host / named[0]).is_file(), named)
        for event, call, tool, fields in (("session-start", None, "Bash", {"source": "startup"}),
                                          ("user-prompt-submit", None, "Bash", {"prompt": TYPED}),
                                          ("pre-tool-use", PLAIN, "AskUserQuestion", {})):
            self.assertEqual(project.heard(event, call, record, tool, **fields), [(0, "", "")] * 2, event)
        self.assertFalse((project.root / ".ddl").exists() or (project.root / ".git").exists())
        self.assertEqual([path.name for path in (project.tmp / "state").iterdir()], [walk.SESSION + ".project"])

    def test_in_sonata_nothing_is_saved_before_the_answer(self):
        """In Sonata, /draft asks the same question; until the answer the design doc is not written, main keeps its one
        commit and nothing goes to GitHub."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        typed = walk.command("draft", TYPED[len("/draft "):])
        out = project.prepare(kind="draft", decision="この設計を保存するか", recommendation="保存する",
                              consequence="design.md に保存する。作るのは計画のあと", detail=DESIGN)
        choices = [option["label"] for option in out["nativeRequest"]["questions"][0]["options"]]
        self.assertEqual(choices, ["いいね", "修正"])  # the page's words, with no options given
        shown = project.hook("pre-tool-use", out["nativeRequest"], project.transcript(typed, walk.prepared(out)),
                             tool="AskUserQuestion", tool_use_id=walk.QUESTION_ID)
        self.assertEqual(shown, (None, None))
        save = {"file_path": str(project.root / "design.md"), "content": DESIGN}
        waiting = project.transcript(typed, walk.prepared(out), walk.asked(out))
        found = project.hook("pre-tool-use", save, waiting, tool="Write")
        self.assertEqual(found[0], "deny", found)
        self.assertIn(out["reportId"], found[1])
        self.assertEqual((project.git("status", "--porcelain"), project.git("rev-list", "--count", "main")), ("", "1"))
        self.assertEqual(project.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()
