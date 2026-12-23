"""A worker tries something out in a throwaway repository in its scratch folder: its commits there ask nothing, and
the project's own commit still comes to the principal as a Git review."""
import shlex
import subprocess
import unittest

import walk


class ScratchRepositoryCommitAsksNoReviewTest(unittest.TestCase):

    def test_a_commit_in_a_scratch_repository_passes_and_the_projects_own_commit_still_asks(self):
        """The worker makes a repository in a scratch folder outside the project and commits there, by `git -C` and
        after a `cd`: each host's gate says nothing, as outside a DDL project, so no refusal comes back. A push from
        that repository, and a commit in the project itself, still need a Git review."""
        project = walk.Project()
        self.addCleanup(project.close)
        record = project.transcript(walk.said("使い捨てのリポジトリで、やかんの記録の読み方を確かめておいて"))
        scratch = project.tmp / "scratchpad" / "kettle-probe"
        scratch.mkdir(parents=True)
        where = shlex.quote(str(scratch))

        def git(*args):
            subprocess.run(["git", "-C", str(scratch), *args], env=project.env, check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        (scratch / "kettle.md").write_text("The kettle hums at noon.\n", encoding="utf-8")
        git("add", "kettle.md")
        first = "git -C {} commit -q -m 'First hum'".format(where)
        self.assertEqual(project.heard("pre-tool-use", first, record), [(0, "", "")] * 2)
        git("commit", "-q", "-m", "First hum")
        (scratch / "kettle.md").write_text("The kettle hums at noon and at dusk.\n", encoding="utf-8")
        second = "cd {} && git add kettle.md && git commit -q -m 'Second hum'".format(where)
        self.assertEqual(project.heard("pre-tool-use", second, record), [(0, "", "")] * 2)
        git("add", "kettle.md")
        git("commit", "-q", "-m", "Second hum")

        push = project.hook("pre-tool-use", "git -C {} push origin main".format(where), record)
        project.write("src/app.py", "print('Kettle')\n")
        project.git("add", "src/app.py")
        own = project.hook("pre-tool-use", "git commit -m 'Warm the kettle'", record)
        for found in (push, own):
            self.assertEqual(found[0], "deny", found)
            self.assertTrue(found[1].startswith("DDL Git review"), found)


if __name__ == "__main__":
    unittest.main()
