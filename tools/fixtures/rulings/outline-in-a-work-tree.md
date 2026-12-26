# Ruling: a Card's work tree keeps the outline only for a conversation started in it

Claude Code loads the instruction file of a directory below the one it started in as soon as it reads a file there, with everything that file imports. While the gate kept an outline in every Card's work tree, each conversation and worker that read one file of such a tree got the whole outline a second time, about 30,000 tokens, and again after each compaction. It can go wrong in two ways: the outline comes twice, or a conversation started in the tree begins without it. A start without the outline costs more than one repeated load, so while a conversation started there lives, the file stays.

### a-tree-keeps-an-outline-only-for-its-own-conversation
- en: In every case where a hook runs in a Card's work tree for a conversation that did not start there, the gate keeps no outline file in that tree and removes the one it finds.
- when: a session start, a prompt or a stop on either host, in `.ddl/trees/<name>`; and at a start in the main tree, for every such tree
- except: a conversation started in that tree (the directory Claude Code names to its hooks as the project's), or one that did and was last prompted or stopped there within a day: the file stays, current
- then: the main tree's outline file is kept current instead; Codex, which imports nothing, gets the tree's outline from the hook. A worker the runner started (`DDL_RUNNER_ITEM` in its environment) gets none on either host and is told of none: its prompt names what it reads
- tolerable: the instruction file itself (some 4,600 tokens) still loads once for a tree; another conversation that works in a tree where one was started within the last day still loads its outline

| Case | Behaviour | Fixed by |
|---|---|---|
| a conversation started in the main tree, its directory in `.ddl/trees/card-1`, at a prompt, a stop and a compaction | the tree's outline file goes, the main tree's is current | `test_a_card_work_tree_keeps_its_outline_only_for_a_conversation_started_there` in `OutlineTest`, tools/test_ddl_gate.py |
| a conversation started in `.ddl/trees/card-1` | must stay as it was: the tree's outline is written there and said so | the same test |
| a start in the main tree a day after the last conversation started in the tree | the tree's file goes | the same test |
| a worker the runner started, on either host | the outline file is written and current, the start says nothing of it | `test_a_claude_start_with_the_runners_mark_says_nothing_of_the_outline_and_keeps_it_current` and the Codex test beside it, in `OutlineTest` |

A fix never removes the main tree's outline file, and never leaves a conversation started in a work tree without one.
