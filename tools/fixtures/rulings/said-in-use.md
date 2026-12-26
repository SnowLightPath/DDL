# Ruling: what counts as said from use

The numbers the principal reads begin with what they said from use: the fixes said again, the conditions to confirm in use, the Verdicts. No score is made of them. The count can err in two ways. It can call a Card said again that Watch, main or a rebuilt pull request brought back: then the first number tells the principal of a complaint they never made. Or it can leave one out that nobody can explain: then it is quietly too good. The first is worse. So only a coming back that a line shows to be the principal's own counts as theirs, Watch's stand beside it, and one that no line explains is shown as such.

### said-again-is-the-principals-own
- en: In every case a Card counts as said again only where the principal said it again: an `again` with no reopening by Watch before it, or a reopening on GitHub that no conversation made.
- when: the first line of a Turn's report, over that Turn's time, and the morning brief's line for each project that runs as Symphony with a Turn, over the last 7 days
- except: nothing
- then: one coming back runs from its first `reopen` or `again` line to the Card's next `done` item, `closed` line or, in the brief, merge GitHub's list tells, however many lines lie between, and a Card counts once, by its last time; what comes after that is judged alone. A reopening by a conversation while it has its project's Watch, neither closed nor taken over, is a recurrence Watch found, also when the Turn's `again` follows it. A reopening by the Card's own holder or its Run's lead, or of a Card never delivered, is not counted. Any other is shown as reopened for a reason not known. The brief puts a Card first in its questions, as said again, by this same judgement. The line of a reopening is written before gh runs: when the call failed, a second line names it, and neither counts. Projects that share a Card repository are read together, in the order of time, whichever ledger holds a line, and a Card counts in the line of the project that delivered it last before it was said again
- tolerable: a Card the principal reopened on GitHub counts in the brief as long as it is open, also when that was more than 7 days ago, since GitHub's list gives no day of it; the Turn's report, which does not ask GitHub, leaves it out. A Card whose last delivery is of a project without such a line counts in none. A Watch that ran out unclosed still reads as open. A Run's lead whom another has replaced since is no longer known as its lead: its own reopening then reads as one of an unknown reason. A reopening that failed still counts where nothing shows the failure: a command after it ended well, gh's words went elsewhere before another command of the call failed, or the call never ran because it was declined at the host's own prompt

### a-time-without-use-is-no-0
- en: In every case a time without a record of use reads `not used`, never a 0.
- when: the same two lines
- except: nothing
- then: used means that in that time a file of the Field record changed, or a fix was said again, given a Verdict or a condition confirmed; and, where the contract's Watch command reads the conversations themselves (`context --observe`), that a DDL project's conversation was seen. What is still open to confirm, and what Watch or a conversation reopened, is said all the same, each only where there is any
- tolerable: the Field record and the list of projects keep only their latest change, so a time long past can read `not used` where later use has written over its trace

### a-share-is-of-what-was-delivered
- en: In every case a share is given only where every fix said again was itself delivered in that time; where one was delivered earlier, the line says in its place how many were.
- when: the same two lines
- except: nothing
- then: delivered means an item with a Card that became done in that time, each once, and a Card said again whose close alone shows that it was delivered then. A Card is judged by its last delivery before it was said again, whichever way that was said: the newest of its item's `done`, its `closed` line and a merge GitHub's list tells, in whichever project. One delivered last week, said again and delivered once more this week was delivered earlier, since nobody said its new fix again. The number said again stands in every case. With none said again and none delivered, the line says that none was in that time, or none yet
- tolerable: a Card the principal reopened on GitHub, whose delivery no ledger and no merge shows, reads as delivered earlier; so does, in the Turn's report, which does not ask GitHub, one whose merge no ledger holds. One reopened there before its latest delivery and never closed reads as said again after it, since GitHub's list gives no day of the reopening

### a-condition-stays-open-until-confirmed
- en: In every case a condition to confirm in use (`- human:` under `## Acceptance Gates`) stays open until it has its pass mark, however long nobody speaks of it.
- when: the same two lines, in a project that has such conditions; the part is left out in any other
- except: nothing
- then: confirmed are those with a pass mark of a day in that time, in the notebook or its history, outside a code block. The oldest open one's day is the day its line was written, as Git tells it
- tolerable: a condition put in other words counts from that day. Without Git, or when Git does not answer in time, the line goes without the day

| Case | Behaviour | Fixed by |
|---|---|---|
| said again, once or several times before it is done once more, reopened before or after | must count once as said again | `test_only_a_card_the_principal_said_again_counts_as_said_again` in `SaidInUseTest`, tools/test_ddl_run.py |
| Watch reopened it, with or without an `again` after | must not count as said again; one of Watch's recurrences | the same test |
| Watch reopened it, it was fixed or its pull request merged, then the principal said it again | both | the same test |
| its holder or its Run's lead reopened it, it was never delivered, or the number is another repository's Card | must not count at all | the same test |
| another conversation reopened it, or one whose Watch had closed or been taken over, and no line says why | must be shown as not known, not as said again | the same test |
| a conversation reopened it, the principal said it again, and that conversation opened a Watch later | must stay said again | the same test |
| Watch reopened it in the ledger of another project that shares the Cards, before the `again`; after it | one of Watch's recurrences; said again; each in the line of the project that delivered it, in the brief and in the report | `test_projects_that_share_a_card_repository_tell_together_who_brought_a_card_back` in `BriefTest`, tools/test_ddl_run.py |
| the same, and that project has no `## GitHub`: with a whole `## Turn`; with a part of one, as a copy made for a test | the same; its ledger is not read | the same test |
| delivered earlier, then once more in that time, in a ledger or by a merge GitHub alone tells, and said again after it in a Turn or by reopening on GitHub | one of those delivered in that time, in the line of the project that delivered it then | `test_a_fix_said_again_is_judged_by_its_last_delivery_wherever_that_stands` in the same class |
| said again twice, and another project delivered it between | counts once, in that project's line | the same test |
| reopened on GitHub, and gh cannot read the pull requests of the project that delivered it | counts there all the same, when a project that shares the Cards could read them | the same test |
| Watch reopened it, it was closed without a merge or its item done, then the principal reopened it on GitHub | must count as said again, and the brief asks about it | `test_what_comes_after_a_card_was_closed_or_its_fix_done_is_judged_alone` in the same class |
| the principal said it again, it was closed, then Watch alone reopened it | the brief must not ask about it as said again | the same test |
| the principal reopened it on GitHub; the same Card said again nine days ago and still open | counts in the brief; does not | `test_what_was_said_from_use_comes_after_the_decisions_and_before_every_count` in the same class |
| still open: Watch reopened it before the Turn's `again`; after it; a conversation without a Watch before it | the brief's questions must not put it first as said again, and the count calls it Watch's; both call it said again; the same | `test_the_brief_asks_first_for_the_cards_its_count_calls_said_again_and_for_no_other` in the same class |
| a reopening failed, by Watch or another conversation; the principal said it again after that, in the Turn or on GitHub | must not count at all; must count as said again, and the brief asks about it | `test_a_reopening_that_failed_is_no_coming_back` in `SaidInUseTest`; the test before this one |
| Watch reopened it, and another try, before or after, or of another conversation or repository, failed | must stay one of Watch's recurrences | `test_a_reopening_that_failed_is_no_coming_back` in `SaidInUseTest` |
| the call failed: GitHub was not reached; a later command failed after gh said that it reopened the Card, or with gh's words sent elsewhere | must leave the second line; must leave none. Who holds the Card is read as before in each | `test_a_reopening_that_failed_leaves_a_line_that_says_so_and_who_holds_the_card_is_read_as_before` in `TurnCardTest`, tools/test_ddl_gate.py |
| no record of use in that time, a Turn only just opened, Watch or a conversation reopened something | must read `not used`, with no 0 in the line | `test_a_time_without_a_record_of_use_reads_not_used_and_never_a_0` in `SaidInUseTest` |
| a record of use, nothing said again | 0 | the same test |
| the contract's Watch reads conversations, and one was seen; the same in any other project | used; not used | `test_where_watch_reads_the_conversations_one_seen_is_a_record_of_use` in the same class |
| nothing delivered yet, nothing in that time | must say so instead of a share | `test_the_share_is_of_the_fixes_delivered_in_the_time_and_says_so_when_there_are_none` in the same class |
| one said again was delivered before that time, however many were delivered in it, also when it was delivered once more in it | must say how many were delivered earlier, without a share | `test_the_share_is_of_the_fixes_delivered_in_the_time_and_says_so_when_there_are_none` in the same class |
| conditions open, confirmed in that time, confirmed before, not in Git yet, Git too slow | counted, dated by the oldest line, or without a day | `test_the_conditions_to_confirm_in_use_are_counted_and_the_oldest_open_one_is_dated` in the same class |
| a condition written as an example in a code block, with a pass mark | must not count | the same test |
| a Turn whose mandate has ended | counts from its start to that end | `test_a_turns_report_counts_its_own_time` in the same class |
| a project without a whole `## Turn`, one that went back to Sonata and kept it, or a copy another project speaks for | must have no line in the brief | `test_what_was_said_from_use_comes_after_the_decisions_and_before_every_count` in `BriefTest` |
