"""The page a person decides on opens beside its question, while the question waits."""
import json
import unittest

import walk

RUN = "N-0123456789ab"
PLAN = "<h1>The lantern board, step by step</h1>\n"


class PlanPageOpensBesideItsQuestionTest(unittest.TestCase):

    def test_the_lead_opens_the_plans_page_after_preparing_its_question_and_a_write_still_waits(self):
        """The lead prepares the plan's question, then opens the plan's page so the person sees it beside the
        question: the gate lets the page open with no refusal, before and after the question is asked, while a write
        still waits for the answer. Beside a pull request's pitch, one `open` shows that pull request and the page
        together, the page by its path or its `file://` URL; with another pull request among them it is refused,
        naming that one and the `open` that passes. As the lead does it before a break: two questions that hold Cards
        prepared with `queue`, both pages opened in one call from the held Card's work tree, then both asked in one
        dialog."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.write("plan.html", PLAN)
        out = project.prepare(decision="この計画で進めるか", recommendation="進める", consequence="計画のとおりに作る",
                              detail="## Plan\n\nThe lantern board, step by step.\n")
        for stage in (walk.prepared(out), walk.prepared(out) + walk.asked(out)):
            transcript = project.transcript(walk.said("計画を見せて"), stage)
            self.assertEqual(project.hook("pre-tool-use", "open plan.html", transcript), (None, None))
            found = project.hook("pre-tool-use", "touch note.txt", transcript)
            self.assertEqual(found[0], "deny", found)
            self.assertIn(out["reportId"], found[1])
        head = project.commit_on("card/12-lantern", {"src/board.py": "print('lantern')\n"}, "Build the lantern board")
        out = project.prepare(pr={"number": 13, "head": head, "pitch": "build"})
        pull, page = "https://github.com/owner/repo/pull/", str(project.root / "plan.html")
        transcript = project.transcript(walk.said("ピッチを見せて"), walk.prepared(out), walk.asked(out))
        for local in (page, "file://" + page):
            self.assertEqual(project.hook("pre-tool-use", "open {}13 {}".format(pull, local), transcript), (None, None))
        found = project.hook("pre-tool-use", "open {0}13 {0}14 {1}".format(pull, page), transcript)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("No such page: `{}14`.".format(pull), found[1])
        self.assertIn("`open {}13 {}`".format(pull, page), found[1])

        runs = project.root / ".ddl" / "runs" / RUN
        runs.mkdir(parents=True)
        (runs / "run.json").write_text(json.dumps({"id": RUN, "report": out["reportId"], "grant": None, "language": "ja",
            "items": [{"id": "C{}".format(card), "kind": "write", "files": ["**"], "after": [], "card": card}
                      for card in (12, 14)]}), encoding="utf-8")
        project.git("checkout", "-q", "main")
        project.git("worktree", "add", "-q", ".ddl/trees/card-12", "card/12-lantern")
        tree = {"cwd": str(project.root / ".ddl" / "trees" / "card-12")}
        queued = [project.prepare((None, walk.SESSION), queue=True, holds={"run": RUN, "items": [item]}, **fields)
                  for item, fields in (("C12", {"pr": {"number": 13, "head": head, "pitch": "build"}}),
                                       ("C14", {"decision": "どちらの見本にするか", "recommendation": "一つ目"}))]
        before = project.transcript(walk.said("まとめて聞いて"), *map(walk.prepared, queued))
        self.assertEqual(project.hook("pre-tool-use", "open {} {}13".format(page, pull), before, **tree), (None, None))
        found = project.hook("pre-tool-use", "open {0} {1}14".format(page, pull), before, **tree)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("No such page: `{}14`.".format(pull), found[1])
        both = {"questions": [made["nativeRequest"]["questions"][0] for made in queued]}
        self.assertEqual(project.hook("pre-tool-use", both, before, tool="AskUserQuestion",
                                      tool_use_id=walk.QUESTION_ID), (None, None))


if __name__ == "__main__":
    unittest.main()
