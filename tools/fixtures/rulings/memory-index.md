# Ruling: the memory index is told to its writer and fails no Card

Claude keeps an index of what it remembers of a project outside the repository, and every conversation of the project starts with it. Any conversation writes it, and no Card changes it. While the check of the start's size failed on it, one line written by one conversation failed the checks of every Card, 17 times in six days, for whoever ran them next. It can go wrong in two ways: a Card fails for what it did not change, or the index grows and no one hears of it.

### the-writer-of-the-memory-index-hears-its-size-and-no-check-fails-for-it
- en: In every case where a write leaves a project's memory index over its limit, the conversation that wrote is told the size and the limit with that call, and the check of the start's size tells it and passes.
- when: Claude's `MEMORY.md` of a DDL project, written by an editing tool or by a shell call that names it; `context --check` in any work tree of the project
- except: the notebook, the instruction files and the skills' descriptions, which fail the check over their limits as before; an edit the gate denies, which writes nothing
- then: the limit stays 6,000 B, and `context --startup` still lists `memory` under `over`
- tolerable: an edit the host refuses after the gate read it is told all the same; a shell call that only reads the index within a minute of a write that left it over is told too; a shell call that names another `MEMORY.md` within that minute is told too; a shell write that does not name the file, or whose call runs on for a minute after it, is not told, and the check tells it later

| Case | Behaviour | Fixed by |
|---|---|---|
| Write or Edit leaves 6,000 B, or 6,001 B | nothing, or the line with the size | `test_a_write_that_leaves_the_memory_index_over_its_limit_tells_the_conversation_that_wrote`, tools/test_ddl_gate.py |
| a shell call appends to it, also one that then fails; one reads it an hour later | the line; nothing | the same test |
| the index at 6,001 B, nothing else over | `CONTEXT_OK`, `note: claude memory: 6001 of 6000 B`, exit 0 | `test_check_tells_a_memory_index_over_its_limit_and_fails_no_card_for_it`, tools/test_ddl_run.py |
| the index and the user's instruction file over | the instruction file's line, the note, exit 1 | the same test |
