"""The page a person decides on opens beside its question, while the question waits."""
import unittest

import walk

PLAN = "<h1>The lantern board, step by step</h1>\n"


class PlanPageOpensBesideItsQuestionTest(unittest.TestCase):

    def test_the_lead_opens_the_plans_page_after_preparing_its_question_and_a_write_still_waits(self):
        """The lead prepares the plan's question, then opens the plan's page so the person sees it beside the
        question: the gate lets the page open with no refusal, before and after the question is asked, while a write
        still waits for the answer."""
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


if __name__ == "__main__":
    unittest.main()
