# Ruling: a conversation's seam is judged by the size its host started with

Claude Code works with the `autoCompactWindow` that stood in the settings when it started. On the real host (2.1.358, 2026-12-25) a value changed while it ran did not count in the conversation that `/clear` began after the change, and a value that stood there at the start did. The gate read the files at every start of a conversation, so after `/clear` it judged by a value the host did not have. A person who wrote their own value to stop DDL's seam got the summary all the same, and without the instruction, the handover and the line. The judgement can err in two ways: it can go silent where a summary still comes, and the person's words are lost; or it can speak where the person has stopped it, which costs a few lines. The first is worse.

### a-changed-size-waits-for-the-next-start
- en: In every case the gate judges a conversation by the settings its host started with, not by the files as they are now.
- when: the notice before a summary, the instruction for it, the handover and the person's line after it, in a conversation begun by a start, by `/clear` or by `/resume` in a host that was running
- except: Codex, which has no such setting: there the files count as they are
- then: what the conversation before had kept is handed on at its end (`/clear`, `/resume`) under the host's process ID (`CLAUDE_PID`), and the next one in that process takes it
- tolerable: a host started again, also with `--resume`, is taken to read the files anew: that was not measured

### an-unknown-size-is-helped-and-said
- en: Where it cannot be told which settings the host started with, the gate helps and says that it cannot tell.
- when: a conversation begun by `/clear` to which nothing was handed on: the host names no process, or the end of the one before was not heard, or it was one of an older gate
- except: a project whose own settings give the model no value, or a model DDL sets no size for: nothing is said
- then: the instruction and the handover are given, and the person's first line after a summary says that it cannot be told and that a new start of Claude Code settles it. The notice before a summary needs a size, so it comes only where the files hold DDL's
- tolerable: a project whose value was taken out of its settings while the host ran is not told apart from one that never had any

### a-later-measure-holds-a-conversation-against-its-own-start
- en: In every case what Watch and `context --observe` measure of a conversation of Claude Code is held against the size its host started with, not against the files at the time of the measure.
- when: the requests above the size of the seam, and the week without more done again after which another size is proposed
- except: a conversation whose size at its start is in no record: it counts in neither, nor in the week before that one is compared with, and is said to be not measured. The costs from which the cheapest size is found are no such measure: every size is tried on the same requests, whatever size a conversation began with, so all of them count
- then: the ledger's `session-start` line keeps the settings the host works with (`seams`), after `/clear` those handed on, and none where they cannot be told; of several starts the latest before a request counts. The week begins with the first host that started with the size of now after the last one that started with another
- tolerable: a size the person gave the running conversation with `/autocompact`, where the project sets none, is not seen

### the-person-reads-when-a-change-counts
- en: `context --seam` and doctor say of each model whose value in force the running conversation does not have that it takes effect when Claude Code is started again.
- when: in the conversation's own shell, and in a terminal while a lead's host still runs in the project
- except: a host that is gone, a conversation that ended, a Run's worker, a conversation that started in another folder
- then: one sentence with the value the conversation still has and where it stood, or that this cannot be told. It cannot where the person's own settings changed and no value of the project's stands above them: `/autocompact` writes there and gives its conversation the value at once, as Claude Code's documentation says, and an edit of the file looks the same

| Case | Behaviour | Fixed by |
|---|---|---|
| the person's own value is written while the host runs, then `/clear`, twice | the notice, the instruction, the handover and the line come as before; after a new start none does | `test_a_conversation_begun_by_clear_is_helped_by_the_size_its_host_started_with` in `SeamOfTheHostTest`, tools/test_ddl_gate.py |
| DDL's size is written while the host runs, then `/clear` | none comes; after a new start all do | `test_ddls_size_written_while_the_host_runs_waits_for_its_next_start` in the same class |
| `/clear` with nothing handed on: no end heard, no process named, an end long ago | the instruction, the handover, and the line that says it once, in both languages | `test_where_the_size_the_host_started_with_is_not_known_the_gate_helps_and_says_so` in the same class |
| the same, where the project gives the model no value | nothing | `test_a_project_that_gives_the_model_no_size_hears_nothing_where_it_is_not_known` in the same class |
| `/resume` in the running host, `--resume` in a new one, a new start, a host whose process ID came back | the first gets what the one before had, the others read the files | `test_only_the_next_conversation_of_the_same_running_host_gets_what_the_one_before_it_had` in the same class |
| two installs of the gate answer one start | each gets it | `test_each_of_two_installs_of_the_gate_gets_it_at_the_same_start` in the same class |
| the host started without DDL's size | each tool call costs one look at a file, and a resumed conversation can hear the notice again | `test_a_conversation_whose_host_has_no_size_of_ddls_costs_each_tool_call_one_stat` in the same class |
| a value changed while the host runs, `context --seam` | one sentence per changed model, in both languages | `test_seam_says_that_a_value_changed_while_the_host_runs_takes_effect_when_it_is_started_again`, tools/test_ddl_run.py |
| the same, for a model that answered nothing in the measured days | the same sentence, until the host is started again | `test_seam_says_that_a_changed_value_waits_also_for_a_model_that_answered_nothing` in the same file |
| a host whose value is not known | the sentence says that it cannot be told | `test_seam_says_that_it_cannot_tell_which_value_the_running_host_has` in the same file |
| the value in force stops DDL's seam, and the running conversation has another one, or this cannot be told | one line, not two: what DDL gives no more once Claude Code is started again, and what that conversation has; where nothing runs with another value, that DDL's seam is stopped | the two tests above for `context --seam`, in both languages, and doctor's in the last row |
| the person's own value changed, with none of the project's above it | the same sentence; one that a value of the project's covered until it was taken away waits | `test_seam_says_that_it_cannot_tell_whether_the_persons_own_changed_value_is_in_use` in the same file |
| no host of a lead still has the value before | no sentence | `test_seam_says_nothing_of_a_changed_value_where_no_host_of_a_lead_still_has_the_one_before` in the same file |
| a value moved after a conversation began, measured by Watch | above its own size or not, by the value it began with; one without a record is counted as not measured, in the head | `test_watch_scan_holds_a_conversation_against_the_size_it_began_with_not_against_the_files`, tools/test_ddl_run.py |
| a value moved less than a week ago | no proposal to move it on, and no more done again told from the conversations before | `test_watch_scan_counts_the_week_of_a_seam_anew_when_its_value_moved` in the same file |
| the ledger's line of each start | the settings of the host's start, none for a child agent or where they cannot be told | `test_the_ledger_line_of_a_start_says_the_settings_the_host_works_with`, tools/test_ddl_gate.py |
| doctor's line for each model | says the same | `test_doctor_says_when_a_seam_value_takes_effect_that_the_running_conversation_does_not_have`, tools/test_ddl_setup.py |
