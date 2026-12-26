"""/watch opens the Watch with one question."""
import unittest

import walk

ORCHARD = "orchard-conversation"
GATHER = "python3 tools/read_runs.py"


class WatchOpensWithOneQuestionTest(unittest.TestCase):

    def watch_open(self, project):
        """`watch open` over the project named orchard, as /watch runs it in the principal's conversation."""
        return project.gate("watch", "open", "--projects", "orchard", "--language", "ja", session=walk.SESSION)

    def test_watch_opens_after_its_one_question_and_starts_no_run(self):
        """In DDL, in the conversation where the principal typed /watch, the Watch does not open before the principal
        answers its one question (what it reads, the Cards it writes, for 7 days); after the first answer it opens over the named
        project with no Run, and the conversation is the Watch."""
        project = walk.Project(github="owner/ddl")
        self.addCleanup(project.close)
        project.publishes_to_ddl()
        orchard = project.beside("orchard", "owner/grove")
        project.started(project.kept(orchard, ORCHARD, walk.said("保存して")), ORCHARD, orchard)
        project.started(project.transcript(walk.command("watch", "orchard")))
        code, out, err = self.watch_open(project)
        self.assertNotEqual(code, 0, out)
        self.assertIn("a Watch opens only under the principal's one approval of it", err)
        out = project.prepare(kind="plan", grant=walk.mandate([], ["card"]), decision="Watch を開くか",
                              recommendation="開く")
        project.principal_answers(out, walk.labels(out)[0], before=walk.command("watch", "orchard"))
        code, out, err = self.watch_open(project)
        self.assertEqual((code, err), (0, ""), out)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("Watchを開きました: 1つのプロジェクトの会話の記録を読み取ります（期限"), lines)
        self.assertEqual(lines[1:], ["読み取るプロジェクト: orchard"])
        self.assertEqual([line for line in project.ledger() if line.get("kind") in ("run-start", "run-join")], [])
        self.assertFalse((project.root / ".ddl" / "runs").exists())
        code, out, err = project.gate("conversations", "--session", "nobody", "--language", "ja")
        self.assertEqual(out.splitlines()[0], "作業中の会話: Watch", err)

    def test_the_watch_of_a_project_names_and_reads_that_project_alone(self):
        """In a project on DDL the question's material names that project's records of use, the command that gathers
        them and its own Cards, and no other project of this machine; naming another opens nothing; once open, that one
        command passes in the Watch's conversation, and its reading names no other project."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        orchard = project.beside("orchard", "owner/grove")
        project.started(project.kept(orchard, ORCHARD, walk.said("保存して")), ORCHARD, orchard)
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        project.write("design.md", notebook.replace("- Mandate:", "- Watch: `{}`\n- Mandate:".format(GATHER)))
        project.started(project.transcript(walk.command("watch")))
        code, out, err = project.gate("watch", "open", "--language", "ja", session=walk.SESSION)
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual(out.splitlines(), [
            "このプロジェクトのWatchが読み取るのはこのプロジェクトだけです",
            "読み取る対象: 利用記録（~/Documents/App/runs/。まだありません。記録ができたら、次の読み取りから対象にします）と、このプロジェクトの会話の記録",
            "実行するコマンド: {}（利用記録を集めます）".format(GATHER), "書き込み先: owner/repoのCard",
            "開くコマンド: `python3 {} watch open --projects project`".format(project.gate_file)])
        code, out, err = self.watch_open(project)
        self.assertNotEqual(code, 0, out)
        self.assertIn("このプロジェクトのWatchが読み取るのはこのプロジェクトだけです", err)
        watch = project.watch_opened(project.root)
        self.assertEqual(project.hook("pre-tool-use", GATHER, watch)[0], "allow")
        code, out, err = project.gate("watch", "live", "--language", "ja", session=walk.SESSION)
        self.assertEqual((code, err), (0, ""), out)
        self.assertNotIn("orchard", out)
        self.assertIn("その前に利用記録を集めます: " + GATHER, out.splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
