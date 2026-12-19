"""Close, and pitch the build."""
import unittest

import walk


class CloseMarksReadyTest(unittest.TestCase):

    def test_close_marks_the_pull_request_ready_and_pitches_the_build(self):
        """At Close the pull request the proposal opened is marked ready for review inside the mandate, and the build
        is pitched with Merge, Revise, Pass and Hold."""
        project = walk.Project()
        self.addCleanup(project.close)
        report, record = project.built_after_go(13, "card/12-idea")
        head = project.commit_on("card/12-idea", {"src/app.py": "print('App')\n"}, "Build the idea")
        found = project.hook("pre-tool-use", "gh pr ready 13 --repo owner/repo", record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(report, found[1])
        out = project.prepare(pr={"number": 13, "head": head, "pitch": "build"})
        self.assertEqual(walk.labels(out), ["マージ", "修正", "見送り", "保留"])


if __name__ == "__main__":
    unittest.main()
