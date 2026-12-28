# Ruling: who the lines of install, doctor and uninstall speak to

The principal types no command and edits no file, as the notebook's Experience says. The programs under `bin/` are run by an agent that the principal asked, and the documents say to ask one. So their lines speak to who ran them: a line names what is wrong and the step that ends it (`run install`), as short as before, and that is no request to the principal. Shortening or rewording each such line is no fix.

Three things keep the principal out of it:

| Where | What is said | Fixed by |
|---|---|---|
| doctor ends with something not OK | its last lines say to ask an agent to set it right, also where a line names something to run | `test_install_doctor_and_uninstall_cover_each_gate_file` in tools/test_ddl_setup.py |
| a file of the principal's is left or stands in the way | what an agent does with it once the principal says so; a backup comes back without what changed since being lost | `test_uninstall_of_a_project_keeps_and_names_what_is_not_as_ddl_wrote_it` |
| any text of a program that sends its reader to a terminal, or to delete, move or edit something | none, but for the facts the test names | `NoHandWorkTest` in tools/test_ddl_gate.py |

A check whose time ran out says that a run on a quieter machine tells, and promises no run.
