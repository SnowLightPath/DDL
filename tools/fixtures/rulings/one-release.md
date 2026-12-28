# Ruling: which conversation prepares a release

Two conversations of one project once prepared the same release at the same moment: one was told to release, the other to repair what only a release repairs. Both ran every check at once, which made checks fail, and the principal was about to be asked the same question twice. A guard can err in two ways: let both go on, or hold a release back for a conversation that has given it up. The first costs a second question, and its answer changes nothing, since the tag is there already; the second costs the release until someone finds out why. So the guard names the conversation it waits for and how it is freed, and it lets go by itself.

### a-release-is-said-once
- en: In every case where the principal says "release" to a conversation while another leads the project's open Turn, their word reaches that lead with nothing said again.
- when: `release --prepare` from a conversation a host names; the lead hears it at its next step, and the conversation wakes a resting one where its host has a message tool
- except: `release` alone, which only reads and hands nothing over
- then: the lead prepares the release and asks its one confirmation; the word is no answer to it
- tolerable: run twice, it is handed over twice, and the lead's one preparation holds. A lead that is replaced before its next step leaves the word in its own box: the principal says it again to the new one

### one-conversation-prepares-a-release
- en: In every case where another conversation of the project prepares the same release, or leads the project's open Turn, `release --prepare` and a Git review that holds the release's tag are refused in one line that names that conversation; `release` alone still prints the release, with that line after it.
- when: a call from a conversation of the same project, in any of its work trees
- except: the conversation that prepares it, which may prepare it again (a question of it already asked goes on waiting); the open Turn's lead, while no other conversation prepares it. A Turn is open here while its lead made a call in the last 30 minutes, or, on Codex, its record changed in that time, as `turn open` counts it: after that `/turn` in another conversation takes the Turn over. The open Turn's lead waits for no question older than 30 minutes, such as the one the lead before it left on a screen: whichever is answered first makes the tag, and the other then finds it made
- then: a preparation holds its tag for 30 minutes from its last step (the preparation, the question, its answer), and for 12 hours at most while any question of it waits: one the principal has neither answered nor typed past in that conversation, however often it was prepared again since; it ends when the conversation closes or runs `release --withdraw`. A preparation that failed holds nothing. Of two at the same moment, the second is refused
- tolerable: a conversation whose program was killed tells no one, so its preparation holds the release until those times have passed. A conversation that runs the checks by hand and prepares nothing is not seen. A person who runs `release --prepare` in a plain terminal holds nothing, since no host names a conversation there

| Case | Behaviour | Fixed by |
|---|---|---|
| two conversations run `release --prepare` one after the other | the second refused, naming the first | `test_one_conversation_prepares_a_release_and_another_is_told_which` in `SideBySideTest`, tools/test_ddl_run.py |
| the first closed, ran `--withdraw`, or did nothing for 30 minutes | the second prepares it | the same test |
| the first asked its question an hour ago and nobody answered | the second refused; after 12 hours, not | the same test |
| a Turn is open in another conversation | `release` says how to hand the principal's word over; `release --prepare` hands it to the Turn's lead as one line and says where the question comes | the same test |
| the open Turn's lead, while another conversation's question has waited for more than 30 minutes | prepares it | the same test |
| a Git review with `git tag <tag> <commit>` written by hand | the same answers | `test_a_releases_tag_is_asked_by_one_conversation` in tools/test_ddl_gate.py |
