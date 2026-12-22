"""The release replies to the field notes it fixed, and the person who sent one hears it from the version."""
import json
import shlex
import unittest

import walk

PUBLIC = "SnowLightPath/DDL"
REPLY = "Fixed in v2. To update: git pull, then bash bin/install.sh. If it happens again, say so here."
NOTE = shlex.join(["gh", "issue", "create", "--repo", PUBLIC, "--title",
                   "The plan and its mandate are asked again after they were approved", "--body",
                   "### What happened\n\nThe plan and its mandate were asked again after they were approved.\n\n"
                   "<!-- ddl-note key=realize/question v=v1 -->"])


class ReleaseRepliesToFieldNotesTest(unittest.TestCase):

    def test_the_release_lists_the_closing_reply_and_the_updated_install_says_the_fix_once(self):
        """The person sent field note #12. DDL's main then lists #12 fixed in tools/field_notes.json, which the last
        release v1 did not: the release's one confirmation lists the reply that closes #12 word for word, and none for
        the issue v1 had fixed already. Once the person installs v2, whose list holds #12, the next conversation's
        start says in one line that the fix is in, and the start after it says nothing of it."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        sent = project.git_review(json.dumps({"language": "en", "operations": [
            {"cwd": str(project.root), "command": NOTE}]}))
        record = project.transcript(walk.said("見せて"), walk.git_reviewed(sent, sent["question"]["options"][0]))
        self.assertEqual(project.hook("pre-tool-use", NOTE, record)[0], "allow")
        project.gh_answer("issue", "create", 12)
        project.hook("post-tool-use", NOTE, record, tool_response={
            "stdout": project.gh(*shlex.split(NOTE)[1:]), "stderr": "", "interrupted": False, "isImage": False})
        environment = project.public_edition(PUBLIC)
        edition = json.loads((project.root / ".public-edition" / "edition.json").read_text(encoding="utf-8"))
        project.commit_on("main", {".public-edition/edition.json": json.dumps(dict(
            edition, target="https://github.com/{}.git".format(PUBLIC))),
            "tools/field_notes.json": json.dumps({"fixed": [3], "declined": []})}, "Release to DDL's public home")
        project.git("tag", "v1", "main")
        project.commit_on("main", {"tools/field_notes.json": json.dumps({"fixed": [3, 12], "declined": []})},
                          "Ask the plan once")
        project.git("push", "-q", "origin", "main")
        project.gh_answer("issue", 3, {"number": 3, "state": "CLOSED"})
        review, _ = project.release_reviewed(environment)
        shown = review["question"]["title"]
        self.assertIn("{} #12".format(PUBLIC), shown)
        self.assertIn("\n" + REPLY + "\n", shown + "\n")
        self.assertNotIn("#3", shown)
        project.install(json.loads(project.git("show", "main:tools/field_notes.json")), "v2")
        for told in (True, False):
            found = project.hook("session-start", None, project.transcript(walk.said("続けて")),
                                 session_id="after-update-{}".format(told), source="startup")
            said = [part for part in (found[1] or "").split("\n\n") if "field note #12" in part.casefold()]
            self.assertEqual([("v2" in part) for part in said], [True] if told else [], found)


if __name__ == "__main__":
    unittest.main()
