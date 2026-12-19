"""Watch raises a Card."""
import json
import re
import shlex
import unittest

import walk

ORCHARD = "orchard-conversation"
PUSH = "git push origin main"
TITLE = "The Git review refused the same push twice"


class WatchRaisesCardTest(unittest.TestCase):

    def test_a_refusal_seen_twice_in_a_watched_project_becomes_a_card_of_ddl(self):
        """When the gate refuses the same call twice in a project Watch reads, Watch's scan names that finding with the
        project under a made-up name, and the Card Watch raises for it in its own repository passes and is recorded as
        raised from that project."""
        project = walk.Project(github="owner/ddl")
        self.addCleanup(project.close)
        orchard = project.beside("orchard", "owner/grove")
        record = project.kept(orchard, ORCHARD, walk.said("main に出して"))
        project.started(record, ORCHARD, orchard)
        seen = []
        for call in ("push-1", "push-2"):
            found = project.hook("pre-tool-use", PUSH, record, session_id=ORCHARD, cwd=str(orchard))
            self.assertEqual(found[0], "deny", found)
            seen += walk.refused(PUSH, found[1], call)
        project.kept(orchard, ORCHARD, walk.said("main に出して"), seen)
        watch = project.watch_opened(orchard)
        code, out, err = project.gate("watch", "scan", session=walk.SESSION)
        self.assertEqual(code, 0, err)
        self.assertIn("[ddl] denied-git-review: the gate refused calls by its rule git-review "
                      "(2 times, 1 projects: project A)", out.splitlines())
        mark = "<!-- ddl-watch key=denied-git-review project={} -->".format(
            re.search(r"project=([0-9a-f]{16})\)", out)[1])
        card = project.card_call("owner/ddl", TITLE, "The Git review refused the same push twice in project A.\n\n"
                                                     + mark + "\n")
        found = project.hook("pre-tool-use", card, watch)
        self.assertEqual(found[0], "allow", found)
        project.gh_answer("issue", "create", 7)
        printed = project.gh(*shlex.split(card)[1:])
        project.hook("post-tool-use", card, watch,
                     tool_response={"stdout": printed, "stderr": "", "interrupted": False, "isImage": False})
        rows = [json.loads(line) for line in
                (project.tmp / "grants" / "watch" / "cards.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(row["card"], row["repo"], row["project"], row["key"]) for row in rows],
                         [(7, "owner/ddl", str(orchard), "denied-git-review")])


if __name__ == "__main__":
    unittest.main()
