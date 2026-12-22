"""/watch opens the Watch with one question."""
import unittest

import walk

ORCHARD = "orchard-conversation"


class WatchOpensWithOneQuestionTest(unittest.TestCase):

    def watch_open(self, project):
        """`watch open` over the project named orchard, as /watch runs it in the principal's conversation."""
        return project.gate("watch", "open", "--projects", "orchard", "--language", "ja", session=walk.SESSION)

    def test_watch_opens_after_its_one_question_and_starts_no_run(self):
        """In the conversation where the principal typed /watch, the Watch does not open before the principal answers its one
        question (what it reads, the Cards it writes, for 7 days); after the first answer it opens over the named
        project with no Run, and the conversation is the Watch."""
        project = walk.Project(github="owner/ddl")
        self.addCleanup(project.close)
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
        self.assertTrue(lines[0].startswith("Watch を開きました: 1 つのプロジェクトの会話の記録を読みます（期限 "), lines)
        self.assertEqual(lines[1:], ["読むプロジェクト: orchard"])
        self.assertEqual([line for line in project.ledger() if line.get("kind") in ("run-start", "run-join")], [])
        self.assertFalse((project.root / ".ddl" / "runs").exists())
        code, out, err = project.gate("conversations", "--session", "nobody", "--language", "ja")
        self.assertEqual(out.splitlines()[0], "いま動いている会話: Watch", err)


if __name__ == "__main__":
    unittest.main()
