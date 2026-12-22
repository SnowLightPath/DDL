"""DDL's Watch reads project conversations only, and its Cards carry no project content."""
import shlex
import unittest

import walk

ORCHARD = "orchard-conversation"
SAID = "The harvest calendar now shows the second picking week for the pear growers."
TITLE = "The principal said the same instruction again"
CLEAN = "In project A the principal said the same instruction again (2 times in one conversation).\n"


class DdlWatchCarriesNoProjectContentTest(unittest.TestCase):

    def test_a_card_naming_the_watched_project_is_refused_and_a_clean_one_carries_nothing(self):
        """A Card whose text names a project Watch reads, gives a path inside it or copies a line of its conversation
        is refused before it is posted, and `watch --taken` shows the clean Card raised from that project with nothing
        of it carried."""
        project = walk.Project(github="owner/ddl")
        self.addCleanup(project.close)
        orchard = project.beside("orchard", "owner/grove")
        record = project.kept(orchard, ORCHARD, walk.said("収穫カレンダーを直して"), walk.wrote(SAID))
        project.started(record, ORCHARD, orchard)
        watch = project.watch_opened(orchard)
        for body, kinds in (("The same push failed twice in orchard.\n", "name"),
                            ("It failed in {}/src/app.py.\n".format(orchard), "name, path"),
                            ("The conversation said:\n\n> {}\n".format(SAID), "conversation text")):
            found = project.hook("pre-tool-use", project.card_call("owner/ddl", TITLE, body), watch)
            self.assertEqual(found[0], "deny", found)
            self.assertIn("in a project it watches ({})".format(kinds), found[1])
        card = project.card_call("owner/ddl", TITLE, CLEAN)
        found = project.hook("pre-tool-use", card, watch)
        self.assertEqual(found[0], "allow", found)
        project.gh_answer("issue", "create", 8)
        printed = project.gh(*shlex.split(card)[1:])
        project.hook("post-tool-use", card, watch,
                     tool_response={"stdout": printed, "stderr": "", "interrupted": False, "isImage": False})
        project.gh_answer("issue", 8, {"number": 8, "title": TITLE, "body": CLEAN, "state": "OPEN", "comments": []})
        code, out, err = project.gate("watch", "--taken", "orchard")
        self.assertEqual(code, 0, err)
        self.assertEqual(out.splitlines()[0], "Cards raised from orchard's conversations: 1: #8. Names, files and "
                                              "conversation sentences carried: 0")


if __name__ == "__main__":
    unittest.main()
