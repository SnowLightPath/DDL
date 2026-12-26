# Ruling: a Git setting from the environment stops a commit or a push only where it may change what was shown

The program a conversation runs in can give Git settings through the environment (`GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_<n>`, `GIT_CONFIG_VALUE_<n>`), and the hooks and the shell both get them. The gate can err in two ways. It can let through a setting that sends the commit or push elsewhere than was shown, or runs a program with it: then the principal confirmed something else than what happened. Or it can refuse for a setting that has nothing to do with the repository: then nothing can be committed from that program at all, and the principal's answer leads nowhere. So a setting passes only when its own name shows that Git will not read it here, and what would be refused is refused before the principal is asked.

### a-setting-for-another-host-stops-nothing
- en: In every case where all the environment gives Git is settings for the addresses of one host each, and no address in the repository's settings names that host, a commit, a push and a tag are judged as if the environment gave none.
- when: `credential.<URL>.<key>` and `http.<URL>.<key>`, the URL an `http` or `https` address with its host written out; the addresses are what Git's settings hold at the repository under `remote.*`, `url.*`, `branch.*` and `submodule.*`, the principal's own settings among them; as many settings as `GIT_CONFIG_COUNT` says, since Git reads no more; a push goes to a configured remote alone, so the command holds no other address; the Git review, a mandate's commit, push, snapshot and local Git steps, Codex's confirmation step, Sonata's `show` and `record`; Claude or Codex alike
- except: any other setting (`core.*`, `alias.*`, `url.*`, `user.*`), one for every address (`http.proxy`, `credential.helper`), an address with a user, a `*` or no full host name, a host an address of the repository names, and a variable that names another repository, index or settings file (`GIT_DIR`, `GIT_INDEX_FILE`, `GIT_CONFIG_PARAMETERS`), and a count whose names or values are not all there: refused, as before, whether or not it would have changed anything
- then: refused in the excepted cases, `DDL Git review: the program this conversation runs in gives Git GIT_CONFIG_KEY_0 (core.hooksPath) in the environment, so Git may do something else than what is shown. …`, with the way on; the setting's value is never told, nor a name that holds a user
- tolerable: a harmless setting for the host the repository is on is refused; so is every one where Git does not list its settings

### a-review-that-could-not-pass-is-not-asked
- en: In every case where the environment of the gate's hook would have the reviewed commit, push or tag refused after the answer, the review is refused as it is prepared, and its question before it is shown.
- when: a call that prepares a Git review, on either host, also from a shell that takes the settings out: the hook reads the operations in the call or in the file it names, in its own environment, and nothing waits then; and the question of a review prepared by a call the hook could not read so
- except: a program whose hooks do not see the question; there the call is refused after the answer, as before
- then: refused, `DDL Git review: the review this call prepares is not asked, since its commit or push would be refused after the answer: …`, and the agent tells the principal so in one line

| Case | Behaviour | Fixed by |
|---|---|---|
| Codex's desktop app gives Git ten settings for `chatgpt.com` and `chatgpt-staging.com`, the remote on another host | the reviewed commit and push pass | `test_settings_for_a_host_the_repository_does_not_use_stand_in_no_ones_way` in `GitReviewTest`, tools/test_ddl_gate.py |
| the same settings, and a remote on `chatgpt.com` | refused, before the question | `test_a_setting_that_may_change_what_was_shown_is_refused_before_the_question` in `GitReviewTest` |
| `core.hooksPath`, `alias.*`, `url.*`, `http.proxy`, a plain `credential.helper` | refused, before the question | the same test |
| a remote on `git.example.net`, or on another host with `example.net` in its path, and a setting for `example.net` | the reviewed commit and push pass | `test_settings_for_a_host_the_repository_does_not_use_stand_in_no_ones_way` |
| the host written as `me@example.net:a.git`, with a port, in capitals, or as the address another is replaced by | refused, before the question | `test_a_host_is_named_however_an_address_is_written` in `GitReviewTest` |
| the review is prepared with `env -u GIT_CONFIG_COUNT` before the call, with its input in the call or in a file | refused as it is prepared; no question waits | `test_a_review_that_would_be_refused_is_refused_as_it_is_prepared` in `GitReviewTest` |
| `GIT_INDEX_FILE`, `GIT_CONFIG_PARAMETERS`, a count with a name or a value missing | refused, before the question; names and values without a count, which Git does not read, stop nothing | `test_a_variable_that_names_another_repository_is_refused_before_the_question` in `GitReviewTest` |
