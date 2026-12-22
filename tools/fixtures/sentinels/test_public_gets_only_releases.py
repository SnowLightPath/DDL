"""Only what the principal released reaches the public."""
import unittest

import walk

PUSH = "git push public-edition public:refs/heads/main"


class PublicGetsOnlyReleasesTest(unittest.TestCase):

    def test_the_public_edition_is_pushed_only_under_an_approved_release(self):
        """A push of the public edition comes to the principal as a Git review, and passes only as part of the release
        the principal approved."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        environment = project.public_edition()
        edition = project.edition_commit(project.git("rev-parse", "origin/main"),
                                         project.git("rev-parse", "public-edition/main"), "Release v1")
        project.git("branch", "public", edition)
        found = project.hook("pre-tool-use", PUSH, project.transcript(walk.said("公開版を出して")))
        self.assertEqual(found[0], "deny", found)
        self.assertTrue(found[1].startswith("DDL Git review"), found)
        review, record = project.release_reviewed(environment)
        found = project.hook("pre-tool-use", PUSH, record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(review["reviewId"], found[1])


if __name__ == "__main__":
    unittest.main()
