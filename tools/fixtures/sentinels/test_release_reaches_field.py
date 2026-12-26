"""It reaches where it is used."""
import json
import re
import unittest

import walk

NEXT = "next-conversation"


class ReleaseReachesFieldTest(unittest.TestCase):

    def test_the_delivered_version_and_the_ddl_version_are_recorded_where_they_are_used(self):
        """In a live Turn the lead runs the Delivery the Turn contract names without asking the principal and the gate
        records which version it delivered, at which commit, and the next conversation that starts in the project
        records the DDL version its gate runs, which `context --observe` keeps on that conversation."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.commit_on("main", {"tools/deliver.py": "print('delivered')\n"}, "Deliver the app")
        run, record = project.turn_begun()
        project.turn(run, "card", "C12", "--ref", "12")
        head = project.commit_on("card/12-fix", {"src/app.py": "print('App')\n"}, "Fix what the principal said")
        found = project.hook("pre-tool-use", "python3 tools/deliver.py", record)
        self.assertEqual(found[0], "allow", found)
        self.assertEqual(project.turn(run, "version", "1.1", "C12", *walk.served(walk.SENTENCE)),
                         {"event": "delivery", "commit": head})
        self.assertEqual([(event["version"], event["commit"]) for event in project.ledger()
                          if event["kind"] == "delivery"], [("1.1", head)])
        version = project.git("-C", str(walk.TOOLS), "rev-parse", "--short", "HEAD")
        project.started(project.kept(project.root, NEXT, walk.said("続けて")), NEXT)
        self.assertEqual([(event["session"], event.get("version")) for event in project.ledger()
                          if event["kind"] == "session-start"], [(NEXT, version)])
        code, out, err = project.gate("context", "--observe")
        self.assertEqual(code, 0, err)
        saved = re.search(r"^Saved: (.+)$", out, re.M)
        self.assertIsNotNone(saved, out)
        kept = json.loads((project.root / saved[1]).read_text(encoding="utf-8"))
        self.assertEqual([(entry["session"], entry.get("version")) for entry in kept["conversations"]],
                         [(NEXT, version)])


if __name__ == "__main__":
    unittest.main()
