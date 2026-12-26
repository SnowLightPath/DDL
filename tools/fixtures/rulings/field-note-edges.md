# Ruling: what goes to DDL's public repository is what the sender confirmed, once

A Field note, a count line and a closing reply go to a public page under the sender's name, and nothing takes them back whole. The gate can go wrong in two ways. It can stop a text or a call that would have done no harm: that costs a rewrite or one confirmation. Or it can let out a text the sender did not confirm, one that names their project, or the same reply twice: then it is public. So the gate stops where it can tell, says the way that passes, and leaves to the sender's own reading what no program can tell. The same care holds beside it: the release says what it leaves out, an old release's name does not stay installed, and a next step or a choice is read in the repository it belongs to.

### a-note-names-nothing-of-the-project-however-it-is-spelled
- en: In every case where a Field note names the project, its repository, a tracked file or a distinctive folder below it, in another case, with `-`, `_` or a blank between its words, or broken over a line, the gate refuses the note before it is shown.
- when: the note's own words (DDL's fixed text aside); a file's name with its ending; a folder outside the directories that begin with a dot, whose name is two words or more, one of them no ordinary word of folder names (`lantern-core`)
- except: a name of ordinary words alone (`src`, `docs`, `tools`, `unit_tests`)
- then: refused as before, naming the kind (`folder name` is new), never the text
- tolerable: a folder named by one plain word cannot be told from a word of the note; a line of the conversation that was changed a little is not found. The sender reads the whole text before it is sent

### nothing-is-written-on-ddls-public-repository-unconfirmed
- en: In every case where a call shows that it writes an issue on DDL's public repository and no approved Git review holds that exact call, the gate refuses it and names the way to the confirmation; from the conversation of an open Watch it refuses every other write there too.
- when: `gh issue` with any verb but `list`, `view` and `status`, the repository named by `--repo` or `-R` in any spelling, by GH_REPO in the command or by the issue's address; `gh api` with a field, an input or a method other than GET on its issues, wherever its other options stand; also `gh issue create`, `comment` and `close` in the reviewed form without an approval; for a Watch that leads no Turn, also `gh pr`, `gh release`, `gh label`, `gh repo` and gh's other groups with a verb that writes; `→ DDL-NOTE: off` written after the approval of a note; Claude or Codex alike
- except: the receipt label; a read; `--web`, which opens the page for the sender; a call to another repository, also one whose text mentions the public one
- then: refused, `DDL Git review: `<call>` writes on DDL's public repository …` with the three calls to prepare; under a mandate with the class card, the mandate's own sentence as before; for a Watch's other write, `DDL Watch: `<call>` is refused …` with the receipt label's form; for a note turned off, `… says `→ DDL-NOTE: off` now, so nothing is sent from it.`
- tolerable: a repository that only the work tree's remote or a GraphQL ID names is not in the call's text, and the host decides that call

### an-approval-and-a-day-count-once
- en: In every case where a reviewed closing reply closed its issue, the same approval closes that issue no second time; and the day's count and its said mark are read and written under one lock.
- when: gh's answer to `gh issue close` says `Closed issue <repo>#<n>` and names no exit code but 0; two conversations that change the note's day at once
- except: a reply that failed, or whose answer does not say it closed the issue: it may be sent again
- then: refused, saying that the reply closed the issue already; each writer of the day keeps the other's change
- tolerable: a close whose comment went out before it failed may post that comment twice; two notes approved in two conversations and sent within the same moment may both pass, and both are counted

### a-public-finding-is-taken-in-by-its-own-conversation
- en: In every case where `watch public --brief` is run by a conversation that is neither the project's open Watch nor its Turn's lead, nothing is recorded; and a count line's preparation names the issue it goes to with its title.
- when: any other conversation, or one its host does not name; an open public issue that holds the finding's key
- then: exit 2, saying which conversations run it; `issue #<n> (its title, as data: "…")`, and that the sender may open one of their own when that issue is about something else
- tolerable: whoever knows a key's form can still open an issue under it: the lead and the sender see its title before anything is sent

### a-read-of-public-issues-that-takes-nobodys-words-passes
- en: In every case where a call under a mandate reads issues of DDL's public repository and takes only their numbers, states, dates, labels and addresses, the mandate leaves it to the host; one that takes what other people wrote is refused and names the gate's own readings.
- when: `gh issue list` or `gh issue view` with `--repo` and `--json` of fields of one fixed list (`number`, `state`, `stateReason`, `closed`, the three times, `labels`, `isPinned`, `url`)
- except: no `--json`, a title, a body, comments, an author or an assignee among the fields, `--comments`, `--web`
- then: in every excepted case refused, naming `watch public` and `watch public --read <n>`, not what may be written there
- tolerable: a label's name is read as DDL's own words, since only its members set one

### a-public-issue-is-read-whole-for-its-card
- en: In every case where `watch public --read <n>` is run by the conversation that leads the project's open Turn while an unfinished item of that Turn holds the Card raised from public issue `<n>`, the issue's title, text and comments are printed whole, fenced as data; in every other case nothing of it is printed.
- when: the Card is the one the Card record names with that public number, in the Turn's own Card repository; a text that shows project content is printed too, since its Card is being worked on
- then: else exit 2, saying what is missing: the Turn's lead, a Card raised from the issue, or the item that holds it and the call that takes it
- tolerable: what the lead writes from it afterwards is the lead's own reading of the rule that no path, name or project content of the issue goes on; the Card scan goes on refusing such content, since this reading keeps no copy a Card may quote

### a-release-says-what-it-leaves
- en: In every case where a release has more public issues to close than its one review holds, the preparation says how many are left and which; and an install whose build has no release tag removes DDL's own RELEASE link.
- when: more than 20 operations in all, declined issues taken first; a RELEASE link whose target ends in DDL's own path
- except: a RELEASE file or link that is the principal's: left in place
- then: one line on standard error, `<n> public issues do not fit in this review …`; the next release closes a fixed one still open; the installer's line `remove …/RELEASE`

### a-next-step-and-a-choice-are-read-where-they-belong
- en: In every case where a `gh pr ready` names no repository, the next step is given only when the repository gh acts on is shown to be the project's own; and the model table's walk reads the Choose label by the root's notebook or by that of the work tree the model works in.
- when: GH_REPO in the environment, else the work tree's remote (after `cd <dir> &&`) as gh chooses it; a walked model in a linked work tree whose notebook names Choose otherwise
- except: `--repo` or an address that names the project's repository (as before)
- then: no line and no `readied` record for another repository, or where it cannot be told (GH_REPO set in the command, a remote that is no GitHub address); the Choose Card is found by either name
- tolerable: the project's own pull request, readied where the remote is an SSH alias and without `--repo`, gets no line

| Case | Behaviour | Fixed by |
|---|---|---|
| `Seen in Lantern_Core.`, `lantern` and `core` on two lines, the folder `lantern-core/`; `Lamp-Report.py` for `lamp_report.py` | refused | `test_the_note_scan_reads_a_name_spelled_another_way_and_no_ordinary_folder` in `PushReviewTest`, tools/test_ddl_gate.py |
| `The unit tests, the docs and the tools were refused.` | must pass | the same test |
| a sentence of the conversation, changed a little | passes: the sender reads it | none: tolerated |
| `→ DDL-NOTE: off` written after the approval | refused | `test_a_field_note_turned_off_after_its_approval_is_not_sent` |
| `gh issue create -R …`, `--body-file`, `gh api …/issues -f …` on the public repository | refused with the way | `test_an_issue_written_on_ddls_public_repository_without_its_confirmation_is_refused` |
| `gh api -H '<header>' repos/…/issues/3/comments -f body=…`: an option and its value before the path | refused; the same call without a field is a read and passes | the same test |
| a read there, the receipt label, a comment on another repository that mentions it | must go on | the same test |
| `GH_REPO=<the public repository>` in front of the call, or set or exported by an earlier command of the same call | refused with the way | the same test |
| the same words inside a comment's `--body`, or in front of an earlier read alone | must go on: the shell sets nothing for this call | the same test |
| `gh pr comment`, `gh pr close`, `gh release create` there from the Watch | refused; from another conversation the host decides, as before | `test_the_receipt_label_is_the_one_thing_a_watch_writes_on_ddls_public_repository` in `WatchTest` |
| the approved closing reply sent again after it failed, and after it closed the issue | passes; refused | `test_an_approved_closing_reply_closes_its_issue_once_and_a_failed_one_may_be_sent_again` |
| twelve issues closed under one approval | each stays closed under it | `test_every_issue_one_approval_closed_stays_closed_under_it` |
| five writers of the note's day at once | five counted | `test_conversations_that_write_the_note_day_at_once_keep_each_others_change` |
| `watch public --brief` from a conversation that is neither | nothing recorded | `test_a_second_public_issue_from_the_same_author_on_one_day_is_a_morning_brief_line_not_a_card` in `WatchTest`, tools/test_ddl_run.py |
| `watch public --read 12` from the Turn's lead that holds its Card, 200 lines and a path in it, a comment with a fence of its own | printed whole, each part in a fence its text cannot close | `test_the_turns_lead_reads_the_public_issue_its_card_was_raised_from_whole` in `WatchTest` |
| the same from another conversation, for an issue without a Card, before the Turn takes the Card, after its item is done | exit 2, nothing printed | the same test |
| an outsider's issue under the finding's key | the count line's preparation shows its title | `test_an_open_public_issue_of_the_same_finding_gives_the_count_line_and_the_comment_to_prepare` in `NoteCommandTest` |
| 24 fixed issues and one declined in one release | 20 operations, the declined one among them, and one line naming the rest | `test_a_release_with_more_issues_than_one_review_holds_says_which_are_left_for_the_next` |
| an install from a clone without a tag over DDL's RELEASE link, and over the principal's | removed; kept | `test_an_install_without_a_release_tag_removes_ddls_own_release_link_and_no_other` in tools/test_ddl_setup.py |
| `GH_REPO=acme/other gh pr ready 31`, `cd <another repository> && gh pr ready 31` | no line, no record | `test_a_pull_request_marked_ready_in_another_repository_gets_no_next_step` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a Choose Card labelled as the model's own work tree names it | the walk goes on | `test_a_choice_labelled_as_the_models_own_work_tree_names_it_is_seen` in `TableTest`, tools/test_ddl_run.py |

A fix acts only on what a call or a text shows: it never reads or stops a call to another repository, and never lets an unconfirmed write on DDL's public repository through because it is spelled another way.
