# Ruling: when a draft may prepare its question

In a project that keeps its work on GitHub, a draft is decided as its pull request's pitch. Its question therefore exists only once that pull request does. The refusal can go wrong in two ways. It can refuse a question that should have been asked: that costs the conversation one more preparation, and the refusal names the steps. Or it can let a save question through before the Card and the pull request exist: then the person decides on a draft that nothing on GitHub holds, and nothing they can open records the answer. So the gate refuses only where it can tell every condition, and lets everything else through as before.

### a-draft-asks-only-as-its-pull-requests-pitch
- en: In every case where a conversation in which the person typed `/draft` less than a day ago prepares a question without `pr`, in a project that runs as Symphony and whose notebook's `## GitHub` names a private repository, the gate refuses it and says what to do first.
- when: `prepare-report` without `pr`; the instruction file names neither `→ DDL-ARIA` nor `→ DDL-SONATA`; the notebook's `## GitHub` names a repository gh reports private; the conversation its host names (Claude or Codex alike) is one where the person's latest command, typed less than a day ago, is `/draft`
- except: that conversation belongs to an open Run (its lead, or a member that mails an amendment); the host names no conversation, or the ledger names no record of it
- then: refused, exit 2, `DDL STOP: This project keeps its work on GitHub: a draft is asked as its pull request's pitch. Next: …`; nothing is prepared

| Case | Behaviour | Fixed by |
|---|---|---|
| a `/draft` conversation on Claude or on Codex prepares its question without `pr` | refused with the steps to the pull request; nothing prepared | `test_a_draft_on_github_asks_its_question_only_as_its_pull_requests_pitch` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the same conversation prepares the pitch with `pr` (`pitch: proposal`) | prepared as before; must not be refused | `test_a_drafts_pitch_and_a_draft_in_sonata_prepare_their_questions_as_before` |
| the same question in a project that runs as Sonata | prepared as before; must not be refused | the same test |
| Aria, no `## GitHub` or a public one, a conversation whose latest command is not `/draft`, a member of an open Run | prepared as before | none: each is read before the refusal and ends it |

A fix acts only on the refused row: it never prepares a draft's question before its pull request exists, and never refuses a question that names one.
