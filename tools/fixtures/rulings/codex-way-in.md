# Ruling: the Codex that DDL starts goes the way the user's file names, and no other

DDL starts Codex itself in three places: a version's Impact review, a Run's worker and a call of a service. A user can choose how these calls reach the model, for example through their company's API and not through their own sign-in. The gate can err in two ways. It can start Codex the usual way after the chosen one failed: then the work is done under an account the principal ruled out, and nothing says so. Or it can stop although the usual way would have worked: that costs a line that says why, and a review is then read by the lead's own host. So the gate never goes back to the usual way.

### ddls-codex-goes-the-way-the-users-file-names
- en: In every case where DDL starts Codex and the user's file `codex` stands beside their resource table, Codex starts by the command that file names, and by nothing else.
- when: `turn … review`, `runner` and `service`; the file `$XDG_CONFIG_HOME/ddl/codex`, else `~/.config/ddl/codex`, whose first line that is no comment is a command that takes Codex's own words after its own
- except: no such file, or one with comments alone: the `codex` on PATH, as before. A Codex the user opens, and the walks of the model table, which name their own way
- then: the result and the record (a review's and a service's line in the ledger, a worker's item in its Run) name the program of that command (`through`), with `…` for its other words, which may hold a key. A command that is not on PATH and a file that cannot be read, a link to no file included, are said in one line, and so is a command that fails; a review then goes to the lead's own host, as it does whenever Codex cannot run. Where Codex is the lead's own host and cannot review in place of one that failed, the review's reason says the first failure and then why Codex could not. The file is read again right before each worker and each reviewer starts: a worker that cannot start so is not started, its item stays ready, and the reason is said; a review goes to the lead's own host, with that reason. A service whose command ends with another exit status than 0 after its answer has failed: the result says the status and holds the answer, and nothing is asked again
- tolerable: a file that names a wrong command stops these calls until it is corrected. The gate runs what the user wrote and cannot tell which account it reaches, so a command that leaves Codex on its own sign-in runs on it

| Case | Behaviour | Fixed by |
|---|---|---|
| the file names a command, and a version is reviewed | that command starts Codex; `through` names it | `test_codex_starts_the_way_the_users_file_names_and_never_falls_back_to_its_own_sign_in` in `ImpactReviewTest`, tools/test_ddl_run.py |
| the command fails, cannot start, is not on PATH, or its file cannot be read | the lead's own host reviews, and the reason names the command; Codex must not start the usual way | the same test |
| no file, or comments alone | as before; must not change | the same test |
| the command holds more words, an option or a setting | Codex gets them whole; no result and no record holds them | the same test |
| a worker starts with the file there, and again without it | the same way; its item names how it started last. A command that is not there stops the runner only after what a dead runner left is ended | `test_the_workers_start_the_way_the_users_file_names` in `FlowTest` |
| the file changes while a runner works; it cannot be read any more | the next worker starts as it says now; none starts, the item stays ready and the reason is said | `test_how_codex_starts_is_read_again_before_each_worker` in `FlowTest` |
| the file changes while a review waits for the rules check; the command it names then is not there | that command starts the reviewer, and `through` names it; the lead's own host reviews, and the reason names the command | `test_how_codex_starts_is_read_again_after_the_rules_check_of_a_review` in `ImpactReviewTest` |
| the command in the file holds a NUL character; a comment does | cannot be read, said before an item is taken; as before | `test_a_nul_in_the_command_that_starts_codex_is_refused_before_an_item_is_taken` in `FlowTest` |
| a service's command writes its answer and ends with exit status 5 | failed, with the status and the answer; must not read as answered | `test_a_command_that_fails_after_the_answer_is_no_success_and_the_answer_is_there` in `ServiceTest` |
| Codex leads, the other host's review fails, and the file cannot be read or names a command that is not there | failed, with both reasons, in the result, the report and the record | `test_a_failed_review_says_why_the_leads_own_host_could_not_review_instead` in `ImpactReviewTest` |
| a service is called with the file there | the same way; unavailable, with the reason, when the command is not there | `test_the_call_goes_the_way_the_users_file_names_or_says_that_it_cannot` in `ServiceTest` |

A fix acts only on how DDL's own calls start: it never writes Codex's settings, and never names a command of its own.
