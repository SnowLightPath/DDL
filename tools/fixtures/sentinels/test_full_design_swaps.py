"""A design with no room left still takes in what a Close learned: something goes out for it, and nothing is lost."""
import unittest

import walk

LEARNED = "A finished errand sinks to the foot of the board."
DECIDED = "The board is made of paper"
WORDS = '"Paper, please. I look at screens all day." (2026-05-01), "' + "Paper all the way. " * 30 + '" (2026-05-02)'
LIMIT = 72000
NOTEBOOK = ("# App\n\n## Intent\n\n1. The person decides.\n2. {}\n\n## Experience\n\n### E1 The lantern board\n\n"
            "1. **The board opens on the errands of the day.**\n{}\n## Binding Decisions\n\n"
            "| Decision | Why it binds | Source |\n|---|---|---|\n| " + DECIDED + " | A liking | {} |\n")
ENTRY = "\n## 2026-06-01 Close\n\n| Out | Carried by |\n|---|---|\n| {} | {} |\n"
SOURCE = "\n- Added: " + LEARNED + " (said 2026-06-01: \"The done ones are in my way.\")\n"
SWAPPED = "2026-05-01, 2026-05-02, words in the history's 2026-06-01 Close"


class FullDesignSwapsTest(unittest.TestCase):

    def setUp(self):
        self.project = walk.Project()
        self.addCleanup(self.project.close)
        padding = LIMIT - 40 - len(NOTEBOOK.format("", "", WORDS))
        self.intent = "Words come first" + "." * (padding - len("Words come first"))
        self.write(self.intent, "", WORDS, "")
        self.project.git("add", "-A")
        self.project.git("commit", "-q", "-m", "The design is full")

    def write(self, intent, learned, words, entry):
        self.project.write("design.md", NOTEBOOK.format(intent, learned, words))
        self.project.write("design-history.md", "# History\n" + entry)

    def swap(self):
        code, out, err = self.project.gate("context", "--swap")
        self.assertEqual(err, "", out)
        return code, out.splitlines()

    def test_what_a_close_learned_goes_in_and_what_goes_out_is_whole_in_the_history_beside_its_carrier(self):
        """The design stands 40 bytes under its limit. What the Close learned does not fit beside the rest; it goes in
        when the words behind a decision go out, whole in the history beside the decision that carries them, and the
        report says what went in and who said it, what went out and the sentence that carries it."""
        learned = "2. **" + LEARNED + "**\n"
        self.write(self.intent, learned, WORDS, "")
        code, lines = self.swap()
        self.assertEqual((code, lines[0]), (1, "SWAP_FAILED"))
        self.assertIn("over its 72,000", lines[1])

        self.write(self.intent, learned, SWAPPED, ENTRY.format(WORDS, DECIDED) + SOURCE)
        code, lines = self.swap()
        self.assertEqual((code, lines[0]), (0, "SWAP_OK"), lines)
        self.assertEqual(lines[1:5], ["In (1):", "- **" + LEARNED + "**", "Added by the reflect (1):",
                                      "- " + SOURCE.strip().partition("Added: ")[2]])
        out = lines[lines.index("Out (1):") + 1]
        self.assertTrue(out.startswith('- "Paper, please.') and out.endswith("→ " + DECIDED), out)

    def test_nothing_goes_out_without_a_whole_copy_and_a_sentence_that_carries_it(self):
        """Words that leave with no copy, with a copy cut short, or beside a carrier the design does not hold are
        named, and so is a sentence of the Intent carried by anything else."""
        for entry, said in (("", "no whole copy"), (ENTRY.format(WORDS[:40], DECIDED), "no whole copy"),
                            ("\n" + WORDS + "\n", "no row | Out | Carried by |"),
                            (ENTRY.format(WORDS, "The board is nice"), "its carrier is no whole sentence")):
            with self.subTest(said=said):
                self.write(self.intent, "", SWAPPED, entry)
                code, lines = self.swap()
                self.assertEqual((code, lines[0]), (1, "SWAP_FAILED"))
                self.assertIn(said, lines[1])
        self.write("Screens come first", "", WORDS, ENTRY.format(self.intent, DECIDED))
        code, lines = self.swap()
        self.assertEqual(code, 1)
        self.assertIn("goes out only into another of the Intent", lines[1])


if __name__ == "__main__":
    unittest.main()
