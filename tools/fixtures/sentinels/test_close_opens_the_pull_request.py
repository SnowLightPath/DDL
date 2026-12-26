"""Close: the finished work opens as a pull request, and the build is pitched."""
import shlex
import unittest

import walk

IDEA = "The principal sees the new idea work."
CREATE = "gh pr create --repo owner/repo --head card/12-idea --title 'The idea' --body 'Closes #12'"


class CloseOpensThePullRequestTest(unittest.TestCase):

    def test_close_opens_the_pull_request_once_nothing_is_planned_and_pitches_the_build(self):
        """While the Card's branch still marks a sentence as planned, no pull request opens on it, as a draft or not, and the
        refusal names the sentence. At Close the mark is gone: the Card's first pull request opens inside the mandate, the
        gate says that its pitch comes next, and the pitch asks one thing, to approve it or not, each answer with what
        follows it."""
        project = walk.Project()
        self.addCleanup(project.close)
        report, record = project.built_after_go("card/12-idea")
        built = (project.root / "design.md").read_text(encoding="utf-8")
        planned = built.replace("- " + IDEA, "- （構想、Card #12）" + IDEA)
        self.assertNotEqual(planned, built)
        project.commit_on("card/12-idea", {"design.md": planned, "src/app.py": "print('App')\n"}, "Build the idea")
        project.git("push", "-q", "origin", "card/12-idea")
        found = project.hook("pre-tool-use", CREATE, record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn(IDEA, found[1])
        head = project.commit_on("card/12-idea", {"design.md": built}, "Say the idea as built")
        project.git("push", "-q", "origin", "card/12-idea")
        found = project.hook("pre-tool-use", CREATE + " --draft", record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("send the same call without --draft", found[1])
        found = project.hook("pre-tool-use", CREATE, record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(report, found[1])
        project.gh_answer("pr", "create", 13)
        printed = project.gh(*shlex.split(CREATE)[1:])
        told = project.hook("post-tool-use", CREATE, record,
                            tool_response={"stdout": printed, "stderr": "", "interrupted": False, "isImage": False})[1]
        self.assertIn("Next: prepare the build pitch with pr (number 13,", told or "")
        out = project.prepare(pr={"number": 13, "head": head, "pitch": "build"})
        self.assertEqual(walk.labels(out), ["承認する", "承認しない"])
        for option in out["nativeRequest"]["questions"][0]["options"]:
            self.assertTrue(option["description"].strip(), option)


if __name__ == "__main__":
    unittest.main()
