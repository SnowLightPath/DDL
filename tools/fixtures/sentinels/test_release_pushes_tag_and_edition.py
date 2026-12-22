"""Tag, and push to the public repository."""
import unittest

import walk


class ReleasePushesTagAndEditionTest(unittest.TestCase):

    def test_the_approved_release_tags_main_and_pushes_that_tag_alone(self):
        """Once the principal approves the release's one Git review (the tag, its push, the public edition and the pin),
        the tag of main's head is made and pushed without another question, and no other tag goes with it."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        review, record = project.release_reviewed(project.public_edition())
        head = project.git("rev-parse", "origin/main")
        tag = project.hook("pre-tool-use", "git tag v1 " + head, record)
        project.git("tag", "v1", head)
        push = project.hook("pre-tool-use", "git push origin refs/tags/v1", record)
        for found in (tag, push):
            self.assertEqual(found[0], "allow", found)
            self.assertIn(review["reviewId"], found[1])
        project.git("tag", "v9", head)
        found = project.hook("pre-tool-use", "git push origin refs/tags/v9", record)
        self.assertEqual(found[0], "deny", found)
        self.assertTrue(found[1].startswith("DDL Git review"), found)


if __name__ == "__main__":
    unittest.main()
