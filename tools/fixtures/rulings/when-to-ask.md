# Ruling: when the principal is asked what waits

Work goes on beside what waits for the principal's answer. On Claude a question on the screen stops its conversation until it is answered, so asking too early stops work, and asking nobody leaves finished work waiting unseen. A conversation knows neither what the others do nor where the principal spoke last, so the gate says when to ask. It can go wrong in two ways: it can hold a turn end for a question that could have waited, which costs one reply, or let everything end with a question nobody was asked, which costs the principal a night. The second one is not to happen.

### the-gate-says-when-to-ask
- en: In every case where queued questions wait and no screen showed them since the principal began to act, the gate tells the conversation the principal speaks to after a while to answer first and then ask them all, and holds once the turn end of a conversation with no work left while the principal is here, or when no other conversation of the project has work left either.
- when: a report prepared with `queue: true` that no answer closed, of this project or another on this machine's list; `after a while` is the first line the principal types in any conversation once 30 minutes passed without a line or a click of theirs, and `here` the 30 minutes after the last one; work left is an item running or a live worker of a Run the conversation leads, on Claude also a wake of its own that is set and a command, worker or other task it left in the background less than 30 minutes ago, and for another conversation also a turn that runs and waits for no answer; Claude or Codex alike
- except: a child agent; a conversation with a question of its own on the screen; a Watch, at a turn end; a turn whose report waits for the principal, or that goes on from a Stop hook already; a Git review, which is asked alone; what goes past the principal's number of decisions a day
- then: one line that names the questions, why now, and `brief --ask` (as the principal comes for the first time in a day, their first words in a project with Cards bring it also when nothing is queued: the morning brief opens with them, and a Card may wait with no question prepared); at a turn end `decision: block` with it and a ledger line `{"kind": "ask-now", "why", "ids"}`, not again for the same questions until the principal comes back after a while. No notice is sent
- tolerable: Codex tells the gate of no background command. What runs in the background for longer than 30 minutes with no wake set is taken for a server, so its conversation may ask while it runs. What waited with no question when the day began and could not be prepared then is named again by the next `brief --ask`, not by a line of its own. A conversation interrupted in the middle of a turn counts as working for the 30 minutes it stays live

### what-is-printed-to-ask-can-be-asked-as-it-stands
- en: In every case the questions `brief --ask` prints pass the gate as they are printed, and each waiting question it leaves out is named with the reason and who does what.
- when: the waiting questions of every project on the list, in the brief's own order (what was said again first, the lower pull request before the one built on it) and within today's number of decisions, up to four at a time: on Claude in one request, on Codex one request each; of two questions of one pull request or Card the one at its present commit, then the one on a screen, then the later one
- except: GitHub cannot be read: the question is printed, and the gate looks again as it is asked
- then: left out are a pull request merged or closed and a proposal whose Card closed; one in conflict with the branch it goes into; one whose branch has newer commits than its question, a proposal's too; one on another conversation's screen, whichever project that one works in; one prepared on the other host or that can no longer be asked as it stands, with how it is prepared again here; and named with them are what the brief lists with no question, to be prepared, a project gh could not read, and how many wait past today's number. What is to be prepared keeps its place in the order and in the number, and comes before the rest is asked

### a-pull-request-in-conflict-is-not-pitched
- en: In every case where GitHub reports a pull request in conflict with the branch it goes into, preparing its pitch is refused with what to bring in, or how to take it off the list until then.
- when: `prepare-report` with `pr`, `mergeable` `CONFLICTING`
- except: GitHub has not worked it out yet, or cannot be read

### a-pull-request-may-stand-on-any-open-one
- en: In every case where a Card's branch has an open pull request of its own, another pull request may be built on it, however many stand below.
- when: `gh pr create --base card/<n>-…` inside a mandate, and `gh pr reopen` of one built so
- except: that branch has no open pull request, the default branch is not known here, or gh cannot list it: refused, saying so
- then: they go in from the lowest up, each moved onto the default branch first, whatever was answered first

| Case | Behaviour | Fixed by |
|---|---|---|
| two pitches wait; the principal types "Good morning" an hour after their last line, on Claude and on Codex | the line says to answer first, then to ask both; their next line brings nothing of it | `test_the_first_words_after_a_while_bring_everything_that_waits` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the principal spoke a minute ago; the turn ends with a pitch waiting | held once with `ask-now`; the next turn end ends | `test_a_turn_that_leaves_what_waits_unasked_is_held_once` in the same class |
| nobody spoke for three hours; another conversation's turn runs, then ends | the first one ends quietly; the last one is held once | `test_with_the_principal_away_the_last_conversation_with_work_asks_and_no_other` |
| the principal is here; the conversation's own work still runs; a Watch | must not be held; the line after a while comes all the same | `test_a_conversation_with_work_left_never_asks_and_one_that_is_done_asks_for_all` |
| the principal is here; the conversation's tests still run in the background, or a wake of its own is set; another conversation's tests run while the principal is away | must not be held; a server that has run for 31 minutes holds nothing back | `test_a_conversation_whose_own_work_goes_on_in_the_background_does_not_ask` |
| a worker; a question of the conversation's own on the screen; today's number reached | nothing is said | `test_no_worker_and_no_conversation_with_its_own_question_open_is_told_to_ask` |
| two pitches, the older one built on the other's branch, on Claude and on Codex | the lower one first; one request on Claude, two on Codex; the gate lets each on the screen | `test_what_waits_is_printed_as_it_is_asked_the_lower_one_first` |
| merged on GitHub, in conflict, moved on, prepared on the other host, on another screen, seen and not chosen | not printed as a question, each named with its reason; the other host's is asked once prepared again here | `test_what_cannot_be_decided_now_is_named_and_not_asked` |
| an older pitch, one said again, a Card that asks a choice with no question; one decision left today | said again first; the Card is named, to be prepared; past the number: how many more; the first of all with no question yet takes the one decision left; the same number in another repository is another thing | `test_what_is_asked_and_in_which_order_is_what_the_brief_lists` |
| a proposal whose Card's branch moved since; a question on the screen of a project with nothing queued | not printed, each named | `test_a_proposal_whose_card_branch_moved_since_is_not_asked`, `test_a_question_on_a_screen_of_a_project_with_nothing_queued_is_not_asked_twice` |
| nothing is queued; the principal works on past the morning time; comes after an hour; comes again after another; or comes first to a project with no Cards (or one that runs as Sonata), and a minute later speaks in one with Cards | nothing; the line brings `brief --ask`; nothing; or nothing there and `brief --ask` in the second | `test_the_first_words_of_the_day_open_the_brief_though_no_question_is_prepared` |
| #31 in conflict with main | its pitch is refused | `test_a_pull_request_in_conflict_with_main_is_not_pitched` |
| a third pull request on a branch whose pull request is itself built on another; four answered from the top down | opens; they go in from the lowest up | `test_a_pull_request_is_built_on_a_waiting_one_at_any_height`, `test_pull_requests_on_each_other_go_in_from_the_lowest_up_whatever_was_answered_first` |

A fix never makes a conversation with work left ask, and never lets the last one end while something waits that no screen showed.
