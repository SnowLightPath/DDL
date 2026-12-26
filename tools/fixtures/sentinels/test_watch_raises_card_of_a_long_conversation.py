"""Watch raises a Card of a conversation that ran on above its seam."""
import json
import re
import shlex
import unittest

import walk

ORCHARD = "orchard-conversation"
TITLE = "A conversation kept running above the size where its seam happens"


def answered_at(tokens, turns):
    """The conversation's replies in `turns` requests, each of `tokens` tokens."""
    return [{"type": "assistant", "message": {
        "id": "reply-{}".format(turn), "role": "assistant", "model": "claude-opus-5-6",
        "content": [{"type": "text", "text": "Row {} is planted.".format(turn)}],
        "usage": {"input_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": tokens,
                  "output_tokens": 1}}} for turn in range(turns)]


class WatchRaisesCardOfALongConversationTest(unittest.TestCase):

    def test_a_conversation_that_kept_running_above_its_seam_becomes_a_card_of_ddl(self):
        """When a conversation in a project Watch reads goes on above the size where the host should have replaced it by
        its summary, Watch's scan names that finding with counts and the project under a made-up name, and the Card Watch
        raises for it in its own repository passes and is recorded as raised from that project."""
        project = walk.Project(github="owner/ddl")
        self.addCleanup(project.close)
        orchard = project.beside("orchard", "owner/grove")
        record = project.kept(orchard, ORCHARD, walk.said("Plant the rows"))
        project.started(record, ORCHARD, orchard)  # as it happens: the host starts, then the model answers
        record = project.kept(orchard, ORCHARD, walk.said("Plant the rows"), answered_at(420000, 9))
        watch = project.watch_opened(orchard)
        code, out, err = project.gate("watch", "scan", session=walk.SESSION)
        self.assertEqual(code, 0, err)
        found = "conversations kept running above the size where their seam happens: at most 9 requests in a row, 420k tokens"
        self.assertIn("[ddl] kept-above-seam: {} (1 times, 1 projects: project A)".format(found), out.splitlines())
        mark = "<!-- ddl-watch key=kept-above-seam project={} -->".format(re.search(r"project=([0-9a-f]{16})\)", out)[1])
        card = project.card_call("owner/ddl", TITLE, "In project A, {}.\n\n{}\n".format(found, mark))
        decision = project.hook("pre-tool-use", card, watch)
        self.assertEqual(decision[0], "allow", decision)
        project.gh_answer("issue", "create", 8)
        printed = project.gh(*shlex.split(card)[1:])
        project.hook("post-tool-use", card, watch,
                     tool_response={"stdout": printed, "stderr": "", "interrupted": False, "isImage": False})
        rows = [json.loads(line) for line in
                (project.tmp / "grants" / "watch" / "cards.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(row["card"], row["repo"], row["project"], row["key"]) for row in rows],
                         [(8, "owner/ddl", str(orchard), "kept-above-seam")])


if __name__ == "__main__":
    unittest.main()
