"""Nothing is written in the notebook or built before the principal said yes to it."""
import unittest

import walk

FIRST = "The principal sees the orders of one month."
SECOND = "The principal sees the orders of one month, the newest first."
SHOWN = "Now: nothing says it.\nBecomes: {}\nDoes this fit?"
REMARK = "Codexが弱い傾向にあります。あと、新しい順がいい"
PLAN = "First the month list, then its order. You see it once, on your screen."
COMMIT = "git commit -m 'Write what the principal agreed to'"
BRANCH = "card/12-months"


class NothingIsBuiltBeforeTheYesTest(unittest.TestCase):

    def test_a_doubtful_line_is_no_yes_and_a_person_who_said_yes_is_never_refused(self):
        """The principal types /draft and reads a sentence. "Yes, but I think that is wrong" is no yes, and the sentence waits.
        They ask for it to go: nobody agreed to it, so it goes at once. They read the next one, struck and bold and without its
        stop, say "Fine, thanks", and the commit goes through. In another conversation they typed no command: their thanks for
        an explanation hold no edit."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project = walk.Project()
                self.addCleanup(project.close)
                here = walk.Conversation(project, host)
                here.types(("/" if host == "claude" else "$") + "draft #12 the orders of one month")
                project.git("checkout", "-q", "-b", BRANCH)
                self.written(project, FIRST)
                project.git("commit", "-q", "-m", "A sentence nobody agreed to")
                here.shows(SHOWN.format(SECOND))
                here.types("うん、それは違うと思う")
                self.written(project, SECOND)
                refused = here.runs(COMMIT)
                self.assertIn(SECOND, refused[1])
                here.types("違う、それは消して")
                self.written(project, None)
                passed = here.runs(COMMIT)
                self.assertNotEqual(passed[0], "deny", passed)
                here.shows("> The principal sees ~~every order~~ **the orders of one month**,\n> the newest first")
                here.types("いいね、ありがとう")
                self.written(project, SECOND)
                passed = here.runs(COMMIT)
                self.assertNotEqual(passed[0], "deny", passed)

                other = walk.Project()
                self.addCleanup(other.close)
                there = walk.Conversation(other, host)
                there.types("なぜ注文が見えない？")
                there.shows("The month was read as a day. I can change one line.")
                there.types("いいね、ありがとう")
                passed = there.edits("src/app.py")
                self.assertNotEqual(passed[0], "deny", passed)

    def test_the_sentences_and_the_plan_each_wait_for_the_principals_yes(self):
        """The principal types /draft and reads a sentence. They remark on it: that is no yes, so it does not go into the
        notebook's commit, and they are not asked to say it in a set form. They read the sentence again, say OK, and the
        commit goes through. Nothing is built from that OK: the first edit waits for the plan. They say yes to the plan, and
        the work begins. So it is in Claude and in Codex."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project = walk.Project()
                self.addCleanup(project.close)
                here = walk.Conversation(project, host)
                here.types(("/" if host == "claude" else "$") + "draft #12 the orders of one month")
                here.shows(SHOWN.format(FIRST))
                here.types(REMARK)
                project.git("checkout", "-q", "-b", BRANCH)
                self.written(project, FIRST)
                refused = here.runs(COMMIT)
                self.assertEqual(refused[0], "deny", refused)
                self.assertIn("nobody said yes to a sentence", refused[1])
                self.assertIn(FIRST, refused[1])
                here.shows(SHOWN.format(SECOND))
                self.written(project, SECOND)
                self.assertIn(SECOND, here.runs(COMMIT)[1])
                here.types("OK")
                passed = here.runs(COMMIT)
                self.assertNotEqual(passed[0], "deny", passed)
                project.git("commit", "-q", "-m", "Write what the principal agreed to")
                project.git("push", "-q", "origin", BRANCH)
                project.on_card(12, "Becomes: " + SECOND)
                here.shows('It is on Card #12. Say "build it" and the plan comes first.')
                here.types("作って")
                refused = here.edits("src/app.py")
                self.assertEqual(refused[0], "deny", refused)
                self.assertIn("nobody said yes to a plan yet, so src/app.py stays as it is", refused[1])
                here.shows(PLAN)
                here.says_yes_to(detail="## Plan\n\n" + PLAN, kind="plan", card={"number": 12, "head": project.git("rev-parse", BRANCH)},
                                 grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
                passed = here.edits("src/app.py")
                self.assertNotEqual(passed[0], "deny", passed)

    def test_a_yes_given_before_ddl_was_updated_still_counts(self):
        """The principal chooses the first option about a sentence, whatever it is called, and DDL is updated before or after
        that choice: the sentence is committed, and nobody asks them again. In Sonata the plan they said yes to is built on. A
        question that asks something else is no such yes."""
        for host in walk.HOSTS:
            slash = "/" if host == "claude" else "$"
            for answered in ("before", "after"):
                with self.subTest(host=host, answered=answered):
                    project = walk.Project()
                    self.addCleanup(project.close)
                    project.older()
                    here = walk.Conversation(project, host)
                    here.types(slash + "draft #12 the orders of one month")
                    here.shows("One sentence, in the question below.")
                    project.git("checkout", "-q", "-b", BRANCH)
                    self.written(project, FIRST)
                    question = here.prepares(decision="Does this sentence fit?", detail="## Sentence\n\n- " + FIRST)
                    self.assertEqual(walk.labels(question)[0], "Approve all (Recommended)")
                    self.assertNotEqual(here.puts(question)[0], "deny")
                    if answered == "after":
                        project.updated()
                    here.answers(question, walk.labels(question)[0])
                    project.updated()
                    passed = here.runs(COMMIT)
                    self.assertNotEqual(passed[0], "deny", passed)
                    self.assertEqual(here.edits("src/app.py")[0], "deny")  # of the plan nobody spoke yet
            with self.subTest(host=host, runs="sonata"):
                project = walk.Project(runs_as="sonata")
                self.addCleanup(project.close)
                project.older()
                here = walk.Conversation(project, host)
                here.types(slash + "realize the orders of one month")
                here.says_yes_to(detail="## Plan\n\n" + PLAN)
                project.updated()
                passed = here.edits("src/app.py")
                self.assertNotEqual(passed[0], "deny", passed)
            with self.subTest(host=host, asks="something else"):
                project = walk.Project()
                self.addCleanup(project.close)
                here = walk.Conversation(project, host)
                here.types(slash + "realize #12")
                here.says_yes_to(decision="Which colour first?", detail="## Colour\n\nBlue or green.")
                self.assertEqual(here.edits("src/app.py")[0], "deny")

    def written(self, project, sentence):
        """The notebook with `sentence` in its Experience, or none beside main's, staged."""
        notebook = project.git("show", "main:design.md") + "\n"
        if sentence:
            notebook = notebook.replace("- " + walk.SENTENCE, "- {}\n- {}".format(walk.SENTENCE, sentence))
        project.write("design.md", notebook)
        project.git("add", "design.md")


if __name__ == "__main__":
    unittest.main()
