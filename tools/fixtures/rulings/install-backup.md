# Ruling: what install does when the backup name is already taken

Before install replaces a file of the principal's (a project file, or the user settings), it keeps the old content beside it as `<name>.ddl-backup`. When something other than a backup already holds that name, install can err in two directions: go on and replace the file with no backup, or stop and say so. Stopping costs the principal one move of a stray file and one more install. Replacing without a backup loses the principal's file for good. So install errs toward stopping.

| Backup name holds | Behaviour | Fixed by |
|---|---|---|
| nothing | back up, then replace (unchanged) | `test_project_copy_backs_up_a_differing_file_once_before_replacing_it` in tools/test_ddl_setup.py |
| a regular file (the backup DDL made earlier) | keep it, replace the original (unchanged) | the same test, its later run |
| a directory | stop, nothing changed; one `stopped:` line, exit 1 | `test_project_copy_stops_when_a_backup_name_is_a_directory` |
| a broken link | stop, nothing changed; one `stopped:` line, exit 1 | `test_user_settings_stay_when_their_backup_name_is_a_broken_link` |
| any other link | stop, nothing changed; one `stopped:` line, exit 1 | the same stop, `backup_obstacle` in bin/ddl_setup.py |

A fix acts only on the stopping rows; it never changes the first two.
