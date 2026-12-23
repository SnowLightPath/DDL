"""A scene's sentence that says where its body is stays in the notebook's outline wherever the lead moves it."""
import json
import unittest

import walk

POINTER = 'Built already; the body is in the history under "the Quillmark close".'
PARAGRAPH = POINTER + " The board is the first thing anyone sees."
ITEMS = ("1. **The lantern board opens on the errands of the day.** " + "The errands of the day stand first. " * 12
         + "\n2. **A finished errand sinks to the foot of the board.** " + "It sinks with the hour it was done. " * 12)
NOTEBOOK = "# App\n\n## Experience\n\n### E1 The lantern board\n\n{}\n\n## GitHub\n\n- Repository: owner/repo\n"
ASKED = "Make room in the notebook"


class MovedSentenceStaysInTheOutlineTest(unittest.TestCase):

    def test_a_sentence_moved_below_the_items_stays_in_the_outline_with_its_line(self):
        """Above the items the paragraph that says where the scene's body is stands whole in the outline. The lead
        moves it below the items to make room; at the next prompt the outline still shows its sentence, with the
        line the notebook has it on, and Codex starts from the same."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.write("design.md", NOTEBOOK.format(PARAGRAPH + "\n\n" + ITEMS))
        transcript = project.transcript(walk.said(ASKED))
        project.started(transcript)
        kept = project.root / ".ddl" / "outline" / "design.md"
        self.assertIn("\n" + PARAGRAPH + "\n", kept.read_text(encoding="utf-8"))

        project.write("design.md", NOTEBOOK.format(ITEMS + "\n\n" + PARAGRAPH))
        project.hook("user-prompt-submit", None, transcript, prompt=ASKED)
        line = (project.root / "design.md").read_text(encoding="utf-8").split("\n").index(PARAGRAPH) + 1
        shown = "{} (L{})".format(POINTER, line)
        outline = kept.read_text(encoding="utf-8")
        self.assertIn("\n" + shown + "\n", outline)
        self.assertLess(outline.index("2. A finished errand"), outline.index(shown))  # in the notebook's order

        payload = {"session_id": "codex-conversation", "transcript_path": transcript, "cwd": str(project.root),
                   "hook_event_name": "SessionStart", "source": "startup"}
        code, out, err = project.gate("session-start", "--runtime", "codex", stdin=payload)
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("\n" + shown + "\n", json.loads(out)["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
