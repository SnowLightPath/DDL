"""The principal says "release it"."""
import unittest

import walk


class ReleaseOneConfirmationTest(unittest.TestCase):

    def test_release_says_the_tag_where_it_goes_and_what_changed_in_one_line(self):
        """Asked to release, the gate gives the one confirmation in one line: the next tag in the Turn contract's
        form, the head of main it goes on, where the release goes, and what changed since the last release."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.git("tag", "v1", "main")
        for n in (1, 2):
            head = project.commit_on("main", {"src/app.py": "print('app {}')\n".format(n)}, "Change {}".format(n))
        project.git("push", "-q", "origin", "main")
        project.gh_answer("issue", "closed", [{"number": 12, "closedAt": walk.now_stamp()},
                                            {"number": 3, "closedAt": "2020-01-01T00:00:00Z"}])
        code, out, err = project.gate("release", "--language", "ja")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.splitlines(), ["リリース v2: main {} にタグ → 公開版 → 個人環境のピン。前のリリースから 2 件"
                                            "（閉じた Card 1 枚）".format(head[:7])])


if __name__ == "__main__":
    unittest.main()
