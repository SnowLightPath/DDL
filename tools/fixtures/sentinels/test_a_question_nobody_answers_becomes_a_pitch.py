"""A question nobody answers closes, and its Card alone goes on as a pitch: built on a guess, marked as one, up to its pull
request, and nothing of it stays when the principal turns it down."""
import unittest

import walk

SENTENCE = "The principal sees the orders of one month."
BRANCH = "card/12-months"
COMMIT = "git commit -m 'Write the orders of one month'"
PUSH = "git push origin " + BRANCH
CREATE = "gh pr create --repo owner/repo --head {} --base main --title 'The orders of one month' --body '{{}}'".format(BRANCH)
GUESS = "A guess, not agreed yet"
PITCHES = ("今日は疲れたので、ピッチ形式で進めてほしい。全DDLに通達。ピッチモードで動作して下さい。体調が回復したら声をかけます。",
           "ピッチモードが何かをわからない古いタイプのDDLはあなたがコントロールして下さい。")


class AQuestionNobodyAnswersBecomesAPitchTest(unittest.TestCase):

    def drafted(self, host, line="/draft #12 the orders of one month", **project):
        """A project whose principal typed `line` in a conversation on `host`, which showed them a sentence, holds it staged on
        the Card's branch and asks them about it: (the project, the conversation, the prepared question)."""
        project = walk.Project(**dict({"turn": True}, **project))
        self.addCleanup(project.close)
        here = walk.Conversation(project, host)
        self.assertEqual(here.gate("question-time", "10m")[0], 0)
        here.types(line if host == "claude" else line.replace("/", "$", 1))
        here.shows("Now: nothing says it.\nBecomes: {}\nDoes this fit?".format(SENTENCE))
        project.git("checkout", "-q", "-b", BRANCH)
        notebook = project.git("show", "main:design.md") + "\n"
        project.write("design.md", notebook.replace("- " + walk.SENTENCE, "- {}\n- {}".format(walk.SENTENCE, SENTENCE)))
        project.git("add", "design.md")
        return project, here, here.prepares(kind="draft", decision="Does this sentence fit?", consequence="The plan comes next",
                                            detail="## Sentence\n\n- " + SENTENCE)

    def passes(self, found):
        self.assertNotIn(found[0], ("deny", "block"), found)

    def refused(self, found, *words):
        self.assertEqual(found[0], "deny", found)
        for word in words:
            self.assertIn(word, found[1])

    def pitched(self, project, here):
        """The Card built on its guess as far as a pitch goes, its pull request opened and its question put in the list: the
        prepared question."""
        self.passes(here.runs(COMMIT, "[card/12-months 1] Write"))
        project.git("commit", "-q", "-m", "Write the orders of one month")
        self.passes(here.edits("src/app.py"))
        head = project.commit_on(BRANCH, {"src/app.py": "print('months')\n"}, "Show the orders of one month")
        self.passes(here.runs(PUSH, "pushed"))
        project.git("push", "-q", "origin", BRANCH)
        found = here.runs(CREATE.format("Closes #12"))
        self.refused(found, GUESS, SENTENCE, "The plan")
        marks = found[1].split(":\n", 1)[1]
        create = CREATE.format("Closes #12\n\n" + marks)
        project.gh_answer("pr", "create", 13)
        self.passes(here.runs(create, "https://github.com/owner/repo/pull/13\n"))
        project.gh_answer("pr", 13, {
            "number": 13, "headRefOid": head, "headRefName": BRANCH, "baseRefName": "main", "state": "OPEN", "isDraft": False,
            "title": "The orders of one month", "url": "https://github.com/owner/repo/pull/13", "body": "Closes #12\n\n" + marks,
            "files": [{"path": "design.md", "additions": 1, "deletions": 0}, {"path": "src/app.py", "additions": 1, "deletions": 1}]})
        return here.prepares(pr={"number": 13, "head": head}, queue=True, decision=SENTENCE + " Approve? " + BRANCH + " goes into main, 2 files",
                             recommendation="Approve", consequence="It goes into main")

    def closed(self, host):
        """The sentence's question closed with nobody there, and the Card pitched: (project, conversation, its question)."""
        project, here, question = self.drafted(host)
        self.refused(here.runs(COMMIT), SENTENCE)  # they take part: nothing is written before their yes
        self.passes(here.puts(question))
        self.assertIn("goes on as a pitch", here.closes(question))
        return project, here, self.pitched(project, here)

    def back(self, project, host, pitch):
        """The principal back in another conversation, with the pitch on its screen: that conversation."""
        there = walk.Conversation(project, host, "back")
        self.assertIn(pitch["reportId"], there.types("戻りました。待っているものを見せて"))
        self.passes(there.puts(pitch))
        return there

    def test_the_card_goes_on_as_a_guess_marked_as_one_and_their_approval_is_the_yes_to_it(self):
        """The question about a sentence closes with nobody there. That is no yes, and the Card goes on: the sentence is
        committed, the app is changed, the pull request opens once its body tells the guess apart, and its question, which
        tells it apart too, waits in the list, on no screen. Back in another conversation they approve it: that is the yes to
        all it shows, and nothing there is a guess any more."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, pitch = self.closed(host)
                self.assertIn(SENTENCE, walk.question(pitch).split(GUESS + ": ", 1)[1])
                self.refused(here.puts(pitch), "has been nowhere since")
                there = self.back(project, host, pitch)
                there.answers(pitch, walk.labels(pitch)[0])
                head = project.git("rev-parse", BRANCH)
                self.passes(there.runs("gh pr merge 13 --repo owner/repo --match-head-commit {} --merge".format(head)))
                again = there.prepares(pr={"number": 13, "head": head}, decision=SENTENCE + " Approve? " + BRANCH + " goes into main",
                                       recommendation="Approve", consequence="It goes into main")
                self.assertNotIn("\n" + GUESS, walk.question(again))

    def test_what_nobody_agreed_to_is_a_guess_whoever_brought_it(self):
        """They agree to a sentence and ask for pitches. One the history says was read from the code is a guess all the same, and
        is one too in the pull request of the next Card, built on this one's branch. What they agreed to is agreed in both."""
        code = "The principal finds an order by its number."
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, _ = self.drafted(host)
                here.types("いいね")
                here.types("ピッチモードで動作して下さい")
                notebook = project.git("show", "main:design.md") + "\n"
                project.write("design.md", notebook.replace("- " + walk.SENTENCE, "\n".join(
                    "- " + one for one in (walk.SENTENCE, SENTENCE, code))))
                project.write("design-history.md", "# History\n\n- Added: {} (code: src/app.py)\n".format(code))
                project.git("add", "design.md", "design-history.md")
                self.passes(here.runs(COMMIT, "[card/12-months 1] Write"))
                project.git("commit", "-q", "-m", "Write the orders of one month")
                project.git("push", "-q", "origin", BRANCH)
                lists = "Agreed:\n- {}\n{}:\n- The plan (how it is built)\n- {}".format(SENTENCE, GUESS, code)
                self.refused(here.runs(CREATE.format("Closes #12")), lists)
                upper = "card/13-sender"
                here.types("/draft #13 who sent it" if host == "claude" else "$draft #13 who sent it")
                project.git("checkout", "-q", "-b", upper)
                project.write("src/app.py", "print('sender')\n")
                project.git("add", "src/app.py")
                self.passes(here.edits("src/app.py"))
                project.git("commit", "-q", "-m", "Show who sent it")
                project.git("push", "-q", "origin", upper)
                self.refused(here.runs(CREATE.format("Closes #13").replace(BRANCH, upper)), lists)

    def test_a_plan_nobody_answers_is_the_guess_and_the_sentence_they_agreed_to_is_none(self):
        """They say yes to the sentence, and the question about its plan closes with nobody there. The app is changed on the
        Card's branch, and its pull request names the sentence as agreed and the plan as a guess."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, _ = self.drafted(host)
                project.on_card(12, "Becomes: " + SENTENCE)
                here.types("いいね")
                self.passes(here.runs(COMMIT, "[card/12-months 1] Write"))
                project.git("commit", "-q", "-m", "Write the orders of one month")
                project.git("push", "-q", "origin", BRANCH)
                question = here.prepares(kind="plan", card={"number": 12, "head": project.git("rev-parse", BRANCH)},
                                         detail="## Plan\n\nFirst the month list, then its order.",
                                         grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
                self.passes(here.puts(question))
                self.refused(here.edits("src/app.py"), "waiting for the principal's answer")
                self.assertIn("Card #12 goes on as a pitch", here.closes(question))
                self.passes(here.edits("src/app.py"))
                project.commit_on(BRANCH, {"src/app.py": "print('months')\n"}, "Show the orders of one month")
                project.git("push", "-q", "origin", BRANCH)
                found = here.runs(CREATE.format("Closes #12"))
                self.refused(found, "Agreed:\n- " + SENTENCE, GUESS + ":\n- The plan")

    def test_a_turn_that_stops_right_after_a_question_nobody_answered_goes_on_once(self):
        """Claude Code's turn hears with the question's own result that the work goes on as a pitch. Ended with nothing done, it
        is sent on once; ended after a call, it ends, and so it does once they typed."""
        for way in ("nothing", "works", "typed"):
            with self.subTest(way=way):
                _, here, question = self.drafted("claude")
                self.passes(here.puts(question))
                self.assertIn("goes on as a pitch", here.closes(question))
                if way == "works":
                    here.rows += [{"type": "assistant", "message": {"role": "assistant", "content": [
                        {"type": "tool_use", "id": "looks", "name": "Bash", "input": {"command": "git status"}}]}}]
                    self.passes(here.runs("git status", "clean"))
                elif way == "typed":
                    here.types("戻りました")
                found = here.hook("stop", last_assistant_message="It goes on as a pitch.")
                if way == "nothing":
                    self.assertEqual(found[0], "block", found)
                    self.assertIn("build it as you proposed", found[1])
                    found = here.hook("stop", last_assistant_message="It goes on as a pitch.")
                self.passes(found)

    def test_they_leave_and_no_question_comes_up_until_they_are_back(self):
        """They say that they go out and leave it to the conversation, or ask for pitches in words, on any Card. No question
        comes up, and what it asked is built as a guess. Their next line brings the Card they left back to the talk; the pitches they asked
        for go on while they type, for a conversation opened later too, until they say they are back."""
        for host in walk.HOSTS:
            for lines in (("出かける。あとやっといて",), PITCHES):
                with self.subTest(host=host, lines=len(lines)):
                    project, here, question = self.drafted(host)
                    self.refused(here.runs(COMMIT), SENTENCE)
                    for line in lines:
                        here.types(line)
                    self.refused(here.puts(question), "goes on no screen and waits for nobody")
                    self.passes(here.runs(COMMIT))
                    self.passes(here.edits("src/app.py"))
                    later = walk.Conversation(project, host, "later")
                    if lines == PITCHES:
                        self.assertIn("Pitch mode since", later.told)
                        later.types("#14 も見ておいて")
                        self.passes(here.runs(COMMIT))
                    later.types("戻りました")
                    self.assertNotIn("Pitch mode since", walk.Conversation(project, host, "last").told)
                    here.types("まだ決めていない")
                    self.refused(here.edits("src/app.py"), "the principal is talking about it")

    def test_a_question_no_screen_showed_holds_nothing(self):
        """Nobody is there, and a commit holds files outside the pitch's mandate. The refusal names those alone and the way on.
        The conversation asks about them all the same, in a Git review or a report: the question goes on no screen, and the
        work goes on behind it."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, _ = self.closed(host)
                for path in ("src/app.py", "tools/preview.py"):
                    project.write(path, "print('preview')\n")
                    project.git("add", path)
                found = here.runs("git commit -m 'Preview the months'")
                self.refused(found, "outside this pitch's mandate: `tools/preview.py`. ", "git restore --staged tools/preview.py",
                             "Name them in the pull request, and go on.")
                self.assertNotIn("Git review", found[1])
                self.assertNotIn("src/app.py", found[1])
                for question in (here.reviews("git commit --cleanup=verbatim -m 'Preview the months'"),
                                 here.prepares(kind="draft", decision="Does the preview fit too?", detail="## Sentence\n\n- The preview.")):
                    self.refused(here.puts(question), question.get("reviewId") or question["reportId"])
                    self.passes(here.runs("python3 .codex/hooks/ddl_gate.py status"))
                    self.passes(here.edits("src/app.py"))
                self.passes(here.runs("git restore --staged tools/preview.py"))
                project.git("restore", "--staged", "tools/preview.py")
                self.passes(here.runs("git commit -m 'Preview the months'"))

    def test_a_pitch_works_on_its_own_card_alone(self):
        """Nobody is there. The conversation goes on with its Card, from the Card's own work tree too, and leaves every other one
        alone: its issue, its branch and its files."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, _ = self.closed(host)
                other = "Card #99 is another one"
                for call in ("gh issue close 99 --repo owner/repo", "gh issue comment 99 --repo owner/repo --body 'Done'",
                             "gh issue edit 99 --repo owner/repo --add-label Done"):
                    self.refused(here.runs(call), other, "(#12)")
                self.passes(here.runs("gh issue comment 12 --repo owner/repo --body 'The list is built'"))
                project.commit_on("card/99-other", {"src/app.py": "print('other')\n"}, "Another Card")
                project.write("src/app.py", "print('months')\n")
                project.git("add", "src/app.py")
                for found in (here.edits("src/app.py"), here.runs("git commit -m 'Change it'"),
                              here.runs("git push origin card/99-other")):
                    self.refused(found, other)
                project.git("reset", "-q", "--hard")
                project.git("checkout", "-q", "main")
                tree = project.root / ".ddl" / "trees" / "card-12"
                project.git("worktree", "add", "-q", str(tree), BRANCH)
                project.write(str(tree / "src" / "app.py"), "print('the newest first')\n")
                project.git("-C", str(tree), "add", "src/app.py")
                commit = "git commit -m 'Show the newest first'"
                self.passes(here.runs("cd {} && {}".format(tree, commit) if host == "claude" else {"cmd": commit, "workdir": str(tree)}))

    def test_in_sonata_a_question_nobody_answers_saves_nothing_and_waits(self):
        """Sonata has no Card and no pull request to put a guess on: the closed question approved nothing, nothing is written,
        and the question is asked again once they are back."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, question = self.drafted(host, "/draft the orders of one month", turn=False, runs_as="sonata")
                self.passes(here.puts(question))
                self.assertIn({"claude": "so nothing was approved. It waits for them", "codex": "You can ask for it again"}[host],
                              here.closes(question))
                self.refused(here.runs(COMMIT))
                self.assertFalse([row for row in project.ledger() if row.get("kind") == "agreed"])
                here.types("戻りました")
                here.says_yes_to(kind="draft", decision="Does this sentence fit?", detail="## Sentence\n\n- " + SENTENCE)
                self.assertTrue([row for row in project.ledger() if row.get("kind") == "agreed"])

    def test_the_time_is_asked_once_on_a_machine_and_changed_by_a_word(self):
        """The first `/ddl` on a machine finds that nobody was asked how long a question stays. They choose 10 minutes, and no
        conversation of either host asks again; `/ddl 5m` changes it for both, and `never` leaves each question open. Claude
        Code's own settings keep the rest of what they hold."""
        project = walk.Project()
        self.addCleanup(project.close)
        settings = project.tmp / "home" / ".claude" / "settings.json"
        settings.parent.mkdir()
        settings.write_text('{\n  "model": "opus"\n}\n', encoding="utf-8")
        claude, codex = (walk.Conversation(project, host, host) for host in ("claude", "codex"))
        self.assertIn("never asked", claude.gate("question-time")[1])
        for word, held in (("10m", '{\n  "model": "opus",\n  "askUserQuestionTimeout": "10m"\n}\n'),
                           ("5m", '{\n  "model": "opus",\n  "askUserQuestionTimeout": "5m"\n}\n'),
                           ("never", '{\n  "model": "opus",\n  "askUserQuestionTimeout": "never"\n}\n')):
            with self.subTest(word=word):
                self.assertEqual(claude.gate("question-time", word)[0], 0)
                self.assertEqual(settings.read_text(encoding="utf-8"), held)
                for one in (claude, codex):
                    code, said, _ = one.gate("question-time")
                    self.assertEqual((code, "never asked" in said, "as the principal chose" in said), (0, False, True))

    def test_a_pitch_reaches_its_pull_request_and_no_further(self):
        """Built as a guess, the Card saves no change of the instruction file or of a Binding Decision, and nothing of it goes to main:
        not by a push, and not by a merge of its own pull request."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, _ = self.closed(host)
                project.git("checkout", "-q", BRANCH)
                told = project.git("show", BRANCH + ":CLAUDE.md") + "\n"
                project.write("CLAUDE.md", told + "\nNobody is asked here.\n")
                project.git("add", "CLAUDE.md")
                self.refused(here.runs("git commit -m 'Ask nobody here'"))
                project.git("checkout", "-q", BRANCH, "--", "CLAUDE.md")
                notebook = project.git("show", BRANCH + ":design.md") + "\n"
                project.write("design.md", notebook.replace(
                    "## GitHub", "## Binding Decisions\n\n- The orders are kept in a cloud store.\n\n## GitHub", 1))
                project.git("add", "design.md")
                self.refused(here.runs("git commit -m 'Keep the orders elsewhere'"), "Binding Decision")
                project.git("checkout", "-q", BRANCH, "--", "design.md")
                self.refused(here.runs("git push origin {}:main".format(BRANCH)))
                head = project.git("rev-parse", BRANCH)
                self.refused(here.runs("gh pr merge 13 --repo owner/repo --match-head-commit {} --merge".format(head)))

    def test_turned_down_nothing_of_the_guess_stays(self):
        """Back in another conversation they turn the pitch down and say no more. Its pull request closes, main holds no
        sentence of it, the conversation asks once whether to put the Card away or shape it anew, and the one that built it
        builds nothing more on the guess."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, pitch = self.closed(host)
                there = self.back(project, host, pitch)
                told = there.answers(pitch, walk.labels(pitch)[1])
                told += there.runs("git status")[1] + here.hook("pre-tool-use", "git status")[1]
                self.assertIn("none of the guess stays", told)
                self.assertIn("put the Card away, or shape it anew?", told)
                self.passes(there.runs("gh pr close 13 --repo owner/repo", "closed"))
                self.refused(here.edits("src/app.py"), "nobody said yes to a plan yet")
                self.assertEqual(here.runs(PUSH)[0], "deny")
                self.assertNotIn(SENTENCE, project.git("show", "origin/main:design.md"))

    def test_talked_about_it_is_no_guess_to_go_on_with(self):
        """They speak in the conversation of the pitch. It answers them: the pull request stays open and asks nothing, the
        branch stays as it is, and what they say yes to is corrected there with no second plan."""
        for host in walk.HOSTS:
            with self.subTest(host=host):
                project, here, pitch = self.closed(host)
                told = here.types("なぜ新しい順ではないの？")
                self.assertIn("(#13), so this Card is no guess to go on with", told)
                self.refused(here.edits("src/app.py"), "the principal is talking about it")
                self.refused(here.runs("gh pr close 13 --repo owner/repo"))
                self.assertNotIn(pitch["reportId"], walk.Conversation(project, host, "other").types("待っているものを見せて"))
                here.shows("Because nothing says it. It could read: The principal sees the orders of one month, the newest first.")
                here.types("いいね")
                self.passes(here.edits("src/app.py"))
                self.passes(here.runs(PUSH))


if __name__ == "__main__":
    unittest.main()
