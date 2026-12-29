# Ruling: a refusal says the next step as it is typed, and one that helped nobody is counted

A conversation that is refused reads one text and goes on by it. The gate can go wrong there in two ways. The text can leave out what to do, or name a command its reader cannot send: a bare file name, the other host's sign, a subcommand without its path. Then the conversation tries shape after shape or gives up, and the principal waits for work that nobody does. Or the text can say more than its reader needs: that costs a line. The first costs more, so every refusal names a step that works as it stands. And where a refusal for the form of a call kept someone from the work all the same, DDL notes it as its own trouble and says so once. What a refusal holds back on purpose is no trouble. A project that never chose DDL hears nothing from it.

### a-text-names-a-command-as-its-reader-types-it
- en: In every case where a text of the gate or of its subcommands names a call of the gate or one of DDL's commands, the name can be typed as it stands on the host whose conversation reads it.
- when: a refusal, a notice or a printed line on Claude or Codex; the gate installed for the user (`"$HOME/.claude/hooks/ddl_gate.py"`, `"$HOME/.codex/hooks/ddl_gate.py"`) or lying anywhere else (its own path)
- except: a usage line, which begins `usage:` and gives the words after the path just typed; the bare name of a subcommand or of DDL's command where nothing is to be typed; what a field of the text holds, which is the principal's or another tool's
- then: a gate call stands in backquotes, whole, from `python3` on, and the hook reads it as one call of the gate; DDL's commands begin with `/` on Claude and `$` on Codex; what the reader fills stands in `<…>`
- tolerable: a subcommand run in a shell that names no conversation speaks as on Claude

### a-refusal-names-a-next-step
- en: In every case where the gate refuses a call or tells a conversation something, its text says what to do next.
- when: every constant and table of refusals and notices, each text by itself; a step is a clause that begins with a verb of one list (send, ask, run, wait, leave, …), or hands the need on by a worker's `Needs` line; where it sends its reader to the gate's own calls, it names the call
- except: a text of the short list `NO_STEP` in the test, each with its reason: why a call passed, the head of a list, the answer to a question; a part that goes after another text; a text whose filled part says the step, every such part checked by itself
- then: a new text without a step, or one with a command nobody can type, fails the tests
- tolerable: the tests cannot tell whether a step helps, only that one is named and that its command is read

### a-command-named-in-the-text-of-show-is-not-run
- en: In every case where the text of `show` names a command in a way the shell would run, the gate refuses the call before it runs and gives the form to send.
- when: a call of the gate's `show` on Claude or Codex, with a backtick or `$(` after `show`, outside single quotes and not behind a backslash
- except: a here-document that a quoted word begins, which is text; `$NAME`, which runs nothing; in OpenCode the plugin quotes the text itself
- then: nothing starts, and the refusal says to put each text in single quotes, with the call as it is typed
- tolerable: a document that begins a line with the whole call, or holds it behind a `;` or `&&`, is read as the call, and is refused once

### a-newer-ddl-hands-the-principal-no-command
- en: In every case where a conversation runs rules older than those installed, the line it adds for the principal names no command, no key and no new chat; the conversation reads the rules again itself.
- when: the principal's words on Claude, in Codex's app or its terminal; the conversation a Turn, a Watch, a Stage or none; when the protocol, a command or a host's implementation changed: read again at each such version, said to the principal at most once a day
- except: what they asked needs what a host reads only at a start (its instruction file, settings, agents): the reply says first that a restart is needed, and leaves the line out
- then: the reply answers first and ends with the one line that a newer DDL is installed and this conversation goes on; the version told counts as the one it read, so the brief and the Watch name it no more
- tolerable: whether the conversation reads them again is not checked

### a-form-refused-until-the-end-is-one-trouble
- en: In every case where the gate refuses calls of one shape under one rule three times or more for their form alone and none of that shape passes before the turn ends, or the conversation does, one trouble is noted and the principal is told of it in the same line as of any other.
- when: the refusal's text says that the gate reads another form of the same thing: a Card or pull request call, a commit or a push in another shape, a write whose place cannot be read, a gh call built by the shell; the conversation's own refusals at the end of its turn, its workers' too at its end
- except: a refusal that may have done its work: a STOP or a queued question that waits for the principal, an exit without its review, a held Card or file, what only the lead or the principal does, what lies outside a mandate, a write into the ledger, `gh api` (its refusal holds back what may write too); a turn the gate holds at its end, which goes on
- then: one `trouble` ledger line {what: gave-up, rule, shape, count}, no path and no text; noted once, until a call of that shape passed and it is refused so often anew
- tolerable: a trouble under a rule left out stays unnoted: when the gate cannot tell the two apart, it does not count. Codex tells no end of a conversation, so a turn cut off there is not counted

### an-answered-pitch-asked-again-is-one-trouble
- en: In every case where a pitch is asked whose Card or pull request, head and words are those of a pitch the principal answered, one asked-again trouble is noted, naming the question answered.
- when: answered in the same conversation, or in any of the project's while that answer lasts; asked on Claude or Codex, alone or in a batch
- except: another head, other words, another mandate or other options; an answer Hold, after which the principal may ask to see it again; an older version's Revise on a pull request, which is pitched again; the same trouble noted already
- then: the `trouble` line carries the answered report's ID as `id`; the question is asked all the same
- tolerable: a report that is gone from the state directory cannot be compared

### a-gate-that-cannot-run-says-so-only-where-ddl-was-chosen
- en: In every case where only an older Python runs the gate or its code cannot be loaded, a hook's notice appears in a DDL project alone, and the call goes on.
- when: from the event's working directory up to the repository's root or the home directory an instruction file holds the line `→ DDL-PROTOCOL` (`->` too), as the gate itself reads it; read with what an old Python can run, without loading the gate
- except: an Aria folder met first; no such line; a directory that cannot be told; the moment before the host's summary, where nothing is printed, since the host would take a notice as an instruction for the summary; a subcommand a person typed, which says it anywhere and exits 2
- then: the notice as before; elsewhere nothing is printed and nothing is noted
- tolerable: a project whose hook process is given no directory hears nothing of a broken gate

| Case | Behaviour | Fixed by |
|---|---|---|
| a newer DDL is installed; the principal speaks in a Stage, a Watch or a plain conversation on Claude, in Codex's app and its terminal | the line names nothing to type; the conversation is told to read the rules again | `test_the_notice_of_a_newer_version_has_nothing_typed_on_either_host_and_in_any_work` |
| every constant, table and string written in a function of both modules, on both hosts, the gate installed and not | each gate call is one the hook reads, each option and verb in that subcommand's usage; no subcommand without its path | `test_every_command_a_text_names_can_be_typed_as_it_stands_on_the_host_that_reads_it` in `SaidTextsTest`, tools/test_ddl_gate.py |
| a function that says such a text without giving it the host's form | fails | `test_a_text_that_names_a_command_is_said_in_the_form_of_the_host_that_reads_it` |
| a refusal without a next step; one that stands in the list although it names one | fails | `test_every_refusal_says_the_next_step` |
| a field that holds `/realize #3` or a gate's file name | must stay as it is | `test_a_texts_form_is_the_hosts_whatever_stands_in_its_fields` |
| a member's refused commit, on Claude and on Codex | the mail and the leaving it names run word for word | `test_the_calls_a_members_refusal_names_run_as_they_stand` in `PeerMailTest` |
| two refusals; three; four more in the next turn | none; one trouble, told at the next prompt; still one | `test_a_conversation_that_gave_up_on_a_refused_form_notes_one_trouble_and_the_person_is_told` in `LedgerTest` |
| the form passes in a later turn; is refused three times again | no second trouble; counted anew | `test_a_form_that_passed_after_it_gave_up_is_no_second_trouble` |
| three pushes without a review, three edits while a question waits, then the end | must note nothing | `test_a_refusal_that_did_its_work_is_no_trouble_when_the_conversation_stops_asking` |
| a conversation closed in its turn; a worker's refusals | counted at the end of the conversation, whose `session-end` stays its last line | `test_the_end_of_a_conversation_counts_what_its_turn_and_its_workers_gave_up` |
| a turn end the gate holds | noted once the turn really ends | `test_a_turn_that_is_held_at_its_end_gave_up_nothing_yet` |
| a pitch answered Approve and asked again, here and in another conversation; another head, other words, after an older version's Hold or Revise | one trouble; none | `test_an_answered_pitch_asked_again_with_the_same_content_is_one_trouble` in `TurnPullRequestTest` |
| no gate code or an old Python in a DDL project, below one, in a project without the line, in an Aria folder, under the home directory's own file, with no directory named | said; said; silent; silent; silent; silent; no call blocked | `test_a_gate_that_cannot_run_says_so_in_a_ddl_project_alone` in `LayoutTest`, tools/test_ddl_run.py |
| no gate code just before the host's summary, in a DDL project | nothing printed; at a turn's end there it is said | `test_a_gate_whose_code_cannot_be_loaded_says_nothing` in `PreCompactTest`, tools/test_ddl_gate.py |
| the launcher's lines and file names beside the gate's | the same | `test_the_launcher_reads_the_same_lines_and_files_as_the_gate` |

A fix acts only on what is said and counted: no call is refused or allowed that was not before.
