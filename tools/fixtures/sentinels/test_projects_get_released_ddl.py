"""A project's conversations get only released DDL."""
import shlex
import unittest

import walk


class ProjectsGetReleasedDdlTest(unittest.TestCase):

    def test_the_pin_moves_only_to_an_edition_the_public_main_has(self):
        """The personal environment's pin moves to the released edition only once the public edition's main has it;
        before that push, the pin is refused."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        environment = project.public_edition()
        review, record = project.release_reviewed(environment)
        edition = project.edition_commit(project.git("rev-parse", "origin/main"),
                                         project.git("rev-parse", "public-edition/main"), "Release v1")
        project.git("branch", "public", edition)
        project.git("-C", str(environment / "ddl"), "fetch", "-q", str(project.root), "public")
        project.git("-C", str(environment / "ddl"), "checkout", "-q", edition)
        project.git("-C", str(environment), "add", "ddl")
        pin = "git -C {} commit --cleanup=verbatim -m 'Pin ddl to v1'".format(shlex.quote(str(environment)))
        found = project.hook("pre-tool-use", pin, record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("is not on public-edition's main", found[1])
        project.git("push", "-q", "public-edition", "public:refs/heads/main")
        found = project.hook("pre-tool-use", pin, record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(review["reviewId"], found[1])


if __name__ == "__main__":
    unittest.main()
