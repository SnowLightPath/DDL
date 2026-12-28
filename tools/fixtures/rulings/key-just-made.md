# Ruling: what is said when a signing key was just made

A key that a passphrase opens lies on one machine, and losing the machine loses the key. The text can err in two directions: promise or ask for a copy, or leave the person without the fact. A promise is empty, since no conversation reads the key's file. A request to copy files is work by hand, which the principal gave back on 2026-12-27. Whether a copy goes to another machine at all is a decision of the principal's that is still open (Card #612).

So the text says the fact and nothing to do.

| Moment | Says | Never says | Fixed by |
|---|---|---|---|
| the key was made | the public key, where the key file lies, that it is on this machine alone and is lost with it | that a conversation copies it; which files to copy, or where to | `test_what_is_said_of_a_new_key_promises_and_asks_for_no_copy` in tools/test_ddl_run.py |

A review that misses advice on copies here names what this ruling leaves out on purpose. When the principal decides that a copy goes to another machine, this ruling changes first.
