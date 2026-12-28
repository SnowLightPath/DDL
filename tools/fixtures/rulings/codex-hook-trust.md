# Ruling: when install tells the principal to trust the Codex hooks again

Codex keeps a trust per hook. When an install changes a hook of DDL's in `~/.codex/hooks.json`, that hook is no longer trusted, and a non-interactive Codex run (`codex exec`: a runner's workers, a resumed peer) skips it without asking, so the gate does not run. Install can err in two directions here: tell the principal to trust the hooks again when nothing of DDL's changed, or stay silent when it did. A needless line costs one look at what Codex asks when it is opened. A missing line leaves Codex's non-interactive runs outside the gate until someone notices. So install errs toward telling, and a dry run tells what the install would do, never that it did it.

| Install | DDL's hooks in the file | Says | Fixed by |
|---|---|---|---|
| real | changed (first install, a new command) | `Codex: the DDL hooks changed: Codex asks about them when it is opened next; choose Trust there. Until then …` | `test_install_says_to_trust_codex_hooks_again_only_when_it_changed_them` in tools/test_ddl_setup.py |
| real | unchanged (only the principal's own settings or the file's layout changed, or nothing) | nothing about trust | the same test |
| dry run | would change | `Codex: this install would change the DDL hooks: Codex asks about them when it is opened next, and choosing Trust there turns them on` | the same test |
| dry run | would not change | nothing about trust | the same test |

A fix acts on the rows that tell; it never adds a line to the rows that say nothing. No row names a command to type: Codex 0.180.0 shows "Hooks need review" as it opens, with Trust all and continue among the choices (read in its program on 2026-12-28).
