"""Code, the design and conversations stay in the private source and on this machine."""
import unittest

import walk


class PrivateSourceStaysPrivateTest(unittest.TestCase):

    def test_no_pull_request_or_card_goes_to_a_public_repository(self):
        """When the GitHub repository the design names is public, a mandate to open pull requests or write Cards there
        is refused before the principal is asked."""
        project = walk.Project(private=False)
        self.addCleanup(project.close)
        with self.assertRaisesRegex(AssertionError, "pr and card need a private repository in ## GitHub; "
                                                    "owner/repo is PUBLIC"):
            project.prepare(kind="plan", grant=walk.mandate(["src/**"], ["test", "commit", "pr", "card"]))


if __name__ == "__main__":
    unittest.main()
