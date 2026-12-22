"""The person sends a DDL problem after reading it."""
import json
import shlex
import unittest

import walk

WAITING = "+++DDL_REPORT\n\n## Stage report\n\nThe build is ready. Awaiting your answer before the work goes on."
WRITE = "mkdir -p build/lantern-notes"
OFF = "\u2192 DDL-NOTE: off\n"


class FieldNoteSentAfterReadingTest(unittest.TestCase):

    def test_a_noted_problem_is_said_once_shown_without_the_project_and_sent_only_as_read(self):
        """The gate refuses one write three times under one rule, then lets it pass: the person's next prompt brings
        the one line that DDL noted a problem. The note DDL composes names its place in DDL and the finding's key and
        nothing of the project; after the person reads it whole and picks Send, exactly that issue goes to DDL's
        public repository, once, and a changed text does not. A project whose instruction file turns the note off
        gets none."""
        project = walk.Project(github="owner/lantern")
        self.addCleanup(project.close)
        typed = walk.command("realize")
        waiting = project.transcript(typed, walk.wrote(WAITING))
        for _ in range(3):
            found = project.hook("pre-tool-use", WRITE, waiting)
            self.assertEqual(found[0], "deny", found)
        answered = project.transcript(typed, walk.wrote(WAITING), walk.said("続けて"))
        self.assertNotEqual(project.hook("pre-tool-use", WRITE, answered)[0], "deny")
        found = project.hook("user-prompt-submit", None, answered, prompt="次も進めて")
        self.assertIn("DDL noted a problem of its own today", found[1] or "", found)
        project.gh_answer("issue", "list", [])
        code, out, err = project.gate("note", "show")
        self.assertEqual((code, err), (0, ""), out)
        call = out[out.index("gh issue create "):].rstrip("\n")
        words = shlex.split(call)
        body = words[words.index("--body") + 1]
        self.assertEqual(words[:5], ["gh", "issue", "create", "--repo", "SnowLightPath/DDL"])
        self.assertRegex(body.splitlines()[-1], r"\A<!-- ddl-note key=realize/stop v=\S+ -->\Z")
        for kept_out in ("lantern", str(project.root)):
            self.assertNotIn(kept_out, out)
        review_input = json.dumps({"language": "en", "operations": [{"cwd": str(project.root), "command": call}]})
        review = project.git_review(review_input)
        self.assertIn(body, review["question"]["title"])
        record = project.transcript(walk.said("見せて"), walk.git_reviewed(review, review["question"]["options"][0]))
        changed = list(words)
        changed[changed.index("--title") + 1] += " again"
        found = project.hook("pre-tool-use", shlex.join(changed), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("is not the reviewed one", found[1])
        self.assertEqual(project.hook("pre-tool-use", call, record)[0], "allow")
        self.assertEqual(project.hook("pre-tool-use", call, record)[0], "deny")
        project.write("CLAUDE.md", (project.root / "CLAUDE.md").read_text(encoding="utf-8") + OFF)
        for refused in (project.gate("note", "show"), project.gate("prepare-git-review", "--runtime", "claude",
                                                                   stdin=review_input)):
            self.assertEqual(refused[:2], (2, ""), refused)
            self.assertIn("says `" + OFF.strip() + "`", refused[2])


if __name__ == "__main__":
    unittest.main()
