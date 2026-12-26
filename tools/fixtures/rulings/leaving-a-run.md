# Ruling: who is a member of a Run, and how a member leaves

A Run has one lead, which alone asks the principal, records and sends. The other conversations that joined it are members: the gate refuses them those acts, and their needs go to the lead by mail. That can go wrong in two ways. A conversation can be a member without meaning to: it joined only to send one mail, and from then on the work the principal gives it is refused, with no way out. Or a conversation that does the Run's work can stop being a member unnoticed: then it asks and sends beside the lead. So mail to the lead needs no membership, a member can leave, and a membership ends by itself only where the principal starts other work in a conversation that holds nothing of the Run. The workers a lead's conversation starts (subagents) and a runner's workers are no such members, and nothing here changes for them.

### mail-to-a-lead-needs-no-membership
- en: In every case where a conversation that is no member of a project's Run sends mail to that Run's lead, the mail is sent, marked with who sent it, and the conversation joins nothing.
- when: `mail send --run <N-id> --to lead --as <name>` from a shell that names its conversation (Claude's or Codex's session in the environment); any kind of mail
- except: another recipient (`all`, a member); a member of that Run under another name; a member's name given by another conversation, whose mail is marked like any other's and never the member's; a shell that names no conversation; a name that is no peer's form (1 to 32 lowercase letters, digits and hyphens, not `lead` or `all`)
- then: sent, `from` reading `<name> (<host> conversation <session>, no member of this Run)`, which no member's name can be; the lead gets it as data, like other mail. Every excepted case is refused with what to change, and none is told to join
- tolerable: the name is the sender's own word; the host and session beside it are read from its shell

### a-member-leaves-by-run-leave
- en: In every case where a member that is not the lead runs `run-leave <N-id>`, its membership ends, and the gate treats it as a conversation of no Run from its next call on.
- when: the conversation is bound as a peer of that Run
- except: the Run's lead, which is told to finish or drop its items and how a lead passes; a runner's worker; a conversation that is no member
- then: prints `{"run", "left"}` and writes a `run-leave` event; it can join again, and then reads its mail on from where it stood, while another conversation that takes the name reads only what comes after it joined; the Cards it worked on while it led the Run stay known to a takeover. Joining tells a member, as `member`, what it can no longer do and how to leave, and so does the refusal of what only the lead does
- tolerable: mail to the member that left stays unread

### a-command-the-person-types-ends-a-mere-membership
- en: In every case where the principal types `/realize`, `/draft`, `/turn` or `/watch` in a conversation that is a member of another conversation's open Run and holds no unfinished item there, its membership ends, and the conversation says so in one line.
- when: the prompt is the person's own (no text of the host's or a worker's report) and begins with the command, `/` on Claude or `$` on Codex; the Run is of this project
- except: the Run's lead; a member that holds the Card of an item neither `done` nor `dropped`; a runner's worker; a Run whose files cannot be read
- then: left as by `run-leave`; in every excepted case it stays as it was
- tolerable: an item without a Card names no holder, so its member leaves too, and can join again

### a-member-is-refused-no-command-that-only-reads
- en: In every case where a member's shell command only reads, the rule that only the lead asks, records and sends does not refuse it, whatever words it searches for.
- when: every command of it only reads or prints (`writes_nothing`), loops, tests and pipes around them included: `grep -rn 'claude -p' tools | head -5`
- except: a command that writes, sends or starts a worker anywhere in it, also after a read; a substitution that runs a program not known to read
- then: passes this rule; every excepted case is refused as before

| Case | Behaviour | Fixed by |
|---|---|---|
| a conversation in no Run: `mail send --to lead --as a-draft --kind amend` | sent, marked as no member; it joins nothing | `test_a_conversation_in_no_run_mails_the_lead_and_is_marked_as_no_member` in `MailTest`, tools/test_ddl_run.py |
| the same `--to all`, to a member, from a member under another name, or from a shell that names no conversation | refused, never with the advice to join | the same test |
| `--as codex-peer` from a conversation that is not that member | marked as no member; to anyone but the lead refused | the same test |
| leaves with unread mail and joins again; another conversation takes the name | reads on; gets none of it | `test_a_member_that_joins_again_reads_on_and_another_under_its_name_does_not` in `MailTest` |
| `run-join` as a member; as the lead | told what it can no longer do and how to leave; not told | the same test |
| the asker of a grant whose Run another conversation leads | the refusal names the mail to send, with no join before it | `test_the_asker_whose_run_another_conversation_leads_follows_the_hint_to_mail_that_lead` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a plan takes over a Run whose lead is at work | refused with the mail to send, with no join before it | `test_takeover_is_refused_while_the_lead_wrote_an_event_four_minutes_ago` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| `run-leave` by a member | left; it may then ask the principal | `test_a_member_leaves_its_run_and_the_lead_is_told_what_to_do_instead` in `PeerMailTest`, tools/test_ddl_gate.py |
| `run-leave` by the lead, or by a conversation that is no member | refused with what to do instead | the same test |
| `/realize #9` on Claude, `$watch` on Codex, typed in a mere member | left, said in one line | `test_a_command_the_person_types_ends_a_mere_membership_and_no_other` in `PeerMailTest` |
| any other prompt or command; the lead; a member that holds an unfinished item's Card | must stay | the same test |
| a member's `for` loop over `grep -n 'git push'`, `rg -n 'codex exec'` | must not be refused | `test_a_member_is_refused_no_command_that_only_reads` in `PeerMailTest` |
| a member's `ls tools; git push origin main`, `cat $(curl …)` | refused as before | the same test |

A fix acts only on these rows: it never ends a lead's part in its Run, and never lets a member do what only the lead does while it is one.
