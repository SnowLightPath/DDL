"""The morning brief counts the night's collisions in one line under the decisions, and none on a quiet night."""
import unittest

import walk

HOLD = "gh issue comment {} --repo owner/repo --body 'Owner: Stage · Claude \"{}\"'"
COUNTED = ("Collisions overnight: overlaps 1 (told before conflict 1), main brought in 1, asked again 0, stopped by "
           "another 0, left over 0, relayed not measured. Choose 0.")


class CollisionsCountedTest(unittest.TestCase):

    def brief(self, project):
        code, out, err = project.gate("brief", "--language", "en")
        self.assertEqual((code, err), (0, ""), out)
        return out.splitlines()

    def test_a_night_with_an_overlap_and_main_brought_in_is_one_line_and_a_quiet_night_none(self):
        """On a quiet night the brief says nothing of collisions. Then two conversations change different lines of
        one file on their Cards' branches: both are told before Git finds a conflict, and one brings main into its
        branch. The next brief says it in one line right under the decisions, relayed not measured."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.started(project.transcript(walk.said("おはよう")))
        project.gh_answer("pr", "list", [])
        project.gh_answer("issue", "list", [])
        self.assertFalse([line for line in self.brief(project) if line.startswith("Collisions overnight")])
        project.commit_on("main", {"src/app.py": "print('a')\nb = 1\nc = 2\nd = 3\ne = 4\nprint('f')\n"}, "Lines")
        records = {}
        for card, session, name in ((12, "saving", "save"), (14, "loading", "load")):
            records[session] = project.transcript(walk.said("続けて"))
            project.hook("pre-tool-use", HOLD.format(card, name), records[session], session_id=session)
        project.commit_on("card/12-save", {"src/app.py": "print('A')\nb = 1\nc = 2\nd = 3\ne = 4\nprint('f')\n"},
                          "Save")
        project.commit_on("card/14-load", {"src/app.py": "print('a')\nb = 1\nc = 2\nd = 3\ne = 4\nprint('F')\n"},
                          "Load")
        project.git("checkout", "-q", "main")
        told = project.hook("user-prompt-submit", None, records["saving"], session_id="saving", prompt="続けて")[1]
        self.assertIn("Git merges them cleanly now.", told or "")
        project.commit_on("main", {"docs/notes.md": "Notes\n"}, "Notes")
        project.git("checkout", "-q", "card/12-save")
        project.git("merge", "-q", "--no-ff", "-m", "Bring main in", "main")
        project.hook("post-tool-use", "git merge main", records["saving"], session_id="saving",
                     tool_response={"stdout": "Merge made by the 'ort' strategy.\n", "stderr": "",
                                    "interrupted": False, "isImage": False})
        project.git("checkout", "-q", "main")
        lines = self.brief(project)
        self.assertIn(COUNTED, lines)
        self.assertEqual(lines[lines.index(COUNTED) - 1], "Nothing waits for your decision")


if __name__ == "__main__":
    unittest.main()
