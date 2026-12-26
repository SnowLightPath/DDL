# Ruling: a question asked in prose leaves no choice on record, and the next prompt says so

The protocol asks a decision by the host's choice, never by a list in prose. Where a conversation does it anyway, what the principal says next can be read as an answer it is not: they ask back, list the ways again, or give a number that counts something else (the tabs on their screen, not the list in the message). Real use showed both: work the principal had stopped went on, and a form they meant to leave for later was sent. The gate cannot tell a plain instruction from such a reply. It can err by saying a line too many, which costs a glance, or by holding a plain instruction back, which stops a principal who was clear. So it says one line and holds nothing.

| Case | Behaviour | Fixed by |
|---|---|---|
| a turn whose last message closes by asking in prose, then the principal's prompt, on either host | the prompt brings one line: no choice is on record, and what to do when the prompt does not plainly say one | `test_what_is_said_after_a_question_in_prose_brings_one_line_and_refuses_nothing` in `MarkerTest`, tools/test_ddl_gate.py |
| the prompt after that | nothing | the same test |
| calls after such a turn | judged as before: nothing waits for an answer | the same test |
| an open question prose may ask ("What experience do you want?") | the line comes too, and says to do what the prompt plainly says | tolerated |
| a command the principal types, a decision report's own question, a question quoted in code, a worker's last message | nothing | `test_a_command_a_report_a_worker_or_a_quoted_question_brings_no_line` in the same class |
| a worker's notice between the question and the principal's prompt, also when the conversation takes a turn on it | the line waits for the principal's; a decision report asked meanwhile takes the question's place | `test_a_question_in_prose_outlives_what_no_person_said` in the same class |
| the principal chose in a prepared question meanwhile, in a turn a notice began | the line still comes with their next prompt | tolerated: it costs a glance |
| a question that does not close the message, or one asked without a question mark or its Japanese ending | nothing | tolerated: only the message's end is read |
| a send through a browser or another tool | the gate does not see what a click sends; the protocol asks it first, each thing by its name | none: an instruction |
