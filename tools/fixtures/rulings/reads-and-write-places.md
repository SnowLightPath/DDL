# Ruling: a command that only reads passes, and a write is placed where its variable says

The gate refuses a shell command it cannot read, because what it cannot read could write the ledger, the gate's state or its grant store, run a gate subcommand under another name, or write a Card. It goes wrong in two ways. It can let such a command through; or it can refuse ordinary work: a loop that views three Cards, a line number kept in a variable, a script written to a scratch file, a grep over the reports. Each refusal costs a call, and its advice may fit a write and not a read. So the gate reads more: it writes a loop out, follows a variable set once, and knows by one list which programs only read, whatever loops, tests and substitutions stand around them. What it still cannot read stays refused, with the reason and the next thing to type.

### a-loop-that-only-views-is-read-as-its-calls
- en: In every case where a loop over literal words holds only Card or pull request reads and other reads, the gate judges it as the same calls written out one after another.
- when: `for <name> in <literal words>; do …; done`, each command of the body `gh issue view|list`, `gh label list`, `gh pr view|list` or a command that only reads (`echo`, `printf`, `head`, `jq`), a redirect only to /dev/null or a descriptor; in a gh call the variable is a whole word and its value a number; Claude or Codex alike
- except: a body that holds a write (create, edit, comment, close, reopen, ready, merge) or any other program; words from a substitution, a glob or a variable; a loop inside a loop; more than 100 words: read as before, so refused under a mandate with the class
- then: each call gets what it would get alone (its repository, its options, its lead); a read refused for its shape is told to send one `view` for each number, or one `list`, and nothing about a body
- tolerable: a loop whose variable names a label or a repository is refused: the text gives the call that works

### a-variable-set-once-to-a-literal-path-places-every-write-after-it
- en: In every case where a command sets a variable once, outside any loop, conditional or subshell, to a literal path, the gate reads each write after it at that path.
- when: `NAME=<path>` (or `export NAME=<path>`) as a command of its own, also after a closed loop or after `cd … &&` (then for the rest of that `&&` chain); whatever else the command holds: `$(…)`, the words read, export or eval in a string or as another program's argument, a program's `-S`, `echo "S=$S"`, a function `name() { …; }` whose body leaves the variable alone, a program that a variable names, set once before it, on its own, to a plain program or a path (`export A=1; PY=python3; $PY -m pytest`)
- except: the variable set twice, in a loop, a test or a subshell, by `read`, from a substitution or from a value the gate does not know; `eval`, `source`, `.`, `trap`, `alias`, a function defined by the word `function`, a builtin that sets a variable whose name the shell builds, or, beside a word such as `export`, a command whose name the shell builds in any other way (a variable not set in the command, set twice, in a loop or a test, from a substitution, or to a builtin), anywhere in the command: any of them may set it again unseen
- then: refused where the place could be the ledger's, the state's or the store's, naming the word and why it cannot be read, and the command beside it that may set it again
- tolerable: a variable set by another call is not known to this one

### a-write-in-a-loop-or-a-group-is-read-where-its-path-is-plain
- en: In every case where a program that writes a file (`rm`, `cp`, `mv`, `sed -i`, `find -delete`) stands in a loop, a test, a group or a subshell and the command names its path plainly, the gate reads the write as it does the same command alone.
- when: behind `do`, `then`, `else`, `if`, `while`, `{`, `(`, `!`, `time`; the path literal, or held by a variable set once to a literal path; or built from the variable of a `for` over words written out, which is read with each of its words, for a redirect too
- except: a path built from the variable of any other loop (words from `$(…)`, a glob, `while read`), from one that the text sets in another way too, from a substitution or a variable the gate does not know
- then: refused where the place is the ledger's, the state's or the store's, in the words the same command gets alone
- tolerable: such a built path is not read there and passes, though it could be the ledger's: loops over files are ordinary work, and the ledger is never written by one; a redirect's built target is refused as everywhere

### a-members-reads-of-the-gates-files-pass
- en: In every case where each command of a Run member's call only reads, or writes a here-document into a file that nothing in the same call runs, the gate takes it for no gate call, though it names the gate's files.
- when: `grep`, `sed` that prints, `awk` that prints, `head`, `wc`, `diff`, `git show` and the like, in loops, tests, pipes, substitutions and `while read`; a here-document written by `cat` or `tee` with only such commands and `mkdir`, `cp`, `chmod` beside it
- except: a program that may run code in the same call (Python, a shell, a script by its path, `xargs` or `find -exec` of one, `sed`'s `e`, `awk`'s `system` or pipe) beside a body that names the gate's files; code from `-c` or a here-document that names them; both but for the Python of the next rule
- then: refused as before, `a peer runs the gate's subcommands as literal words only`
- tolerable: a check beside such a written script is refused too: the gate cannot tell what it loads; send it as the next call

### a-members-python-that-only-changes-files-passes
- en: In every case where the Python a member's call carries only reads, computes and changes files, the gate takes that code for no gate call, though it names the gate's files.
- when: the code stands in a quoted here-document that Python takes on its input, or that `cat` writes to a `.py` file which nothing but Python runs in the same call, or in `-c`; it imports only modules of a fixed list of the standard library (`pathlib`, `re`, `json`, `os`, `shutil` and the like), uses no name that starts a program or loads code (`system`, `exec`, `subprocess`, `importlib`, a `__name__` but the plain ones) and parses; beside it, any program, `python3 -m` of a module named literally, and `py_compile`, `pyflakes` and other checkers over the gate's files; a script in a directory a variable names
- except: an import of the gate's modules, a path of the ledger (but its work trees), the state or the store in a string of its own, a program it starts, code the gate cannot parse, a body the shell expands, a script that a shell or `xargs` takes, a script whose own name the shell builds
- then: refused as before; the refusal names the first such word of the code and its line, or, where no such code is the reason, the first command the gate cannot read
- tolerable: a script written by one call and run by the next is not read, nor is a path that code builds from parts; code that does not name the gate's files is no question of this rule; a file of the project that has a library module's name is taken for the library's

### python-that-writes-no-file-reads-what-only-the-gate-writes
- en: In every case where Python a command carries starts no program and writes no file by any way its modules give, a path of the ledger, the gate's state or the grant store in it is a path it reads, as `cat` would.
- when: the same code as above, given on Python's input, by `-c` or written to a `.py` file; `open` with no mode or one written out that only reads, `read_text`, `json.load(open(...))`, `os.path` and `os.listdir` and their like
- except: a mode that writes or that the code builds, `open` under another name, a method that writes, moves or removes a file (`write_text`, `unlink`, a path's `replace`), `shutil`, `tempfile`, or `os` for anything but reading, anywhere in the code; code that reads the environment, where the gate's variables place a path
- then: the call passes; in every excepted case as before, refused with the path and its line when such a path stands in the code
- tolerable: code that writes one file of its own and reads the ledger beside it is refused: the gate does not follow which path reaches which call

### a-variables-name-in-python-that-only-changes-files-is-text
- en: In every case where the Python a member's call carries in a here-document only reads and changes files, reads no environment variable and names neither the store nor the state directory, the names of the variables that place them are text to the gate.
- when: the code as in the rule above, in a quoted here-document that Python takes on its input or that `cat` writes to a `.py` file which nothing but Python runs; `TMPDIR`, `DDL_GATE_STATE_DIR` and their like stand in its strings or comments, as in an edit of a test or a document that speaks of them
- except: code that uses `environ`, `getenv`, `expandvars` and their like, or holds the path of the store or the state in a string; the same names anywhere else in the command, an assignment among them
- then: the command is judged without that code, as if it were not there; one that keeps such a name elsewhere is refused as before, with what passes
- tolerable: a place that code builds from parts, or takes from `tempfile`, is not read, as in the rule above; nor is a second script that such code writes and the same call then runs, which two calls could do as well: an edit of a test followed by that test is ordinary work, and nobody hides a program in a string by accident

### a-members-reads-of-the-store-and-the-state-pass
- en: In every case where each command of a member's call that names the grant store, the state directory or the variables that place them only reads, and every other command there takes nothing from it, the gate lets it name them.
- when: the same list of readers as above; an unquoted glob, options after the path, loops over words or a glob; a redirect only to /dev/null, a descriptor, or a literal place, which is then judged as any write is; before or after such reads, a plain command of any program that would pass alone
- except: a write there, `find -delete` or `-exec` of a program that is no reader, an assignment of TMPDIR, HOME, PATH, DDL_GATE_GRANT_DIR and their like, or any assignment before a program; beside such reads, another program that shares a pipe, a variable, a substitution, a loop, a group or a `cd` with them, or whose here-document names the place
- then: refused as before, with what passes
- tolerable: a file on the disk whose name holds a blank and then an option of `find` (`x -delete`), met by a loop over `$(ls …)` or a glob, is taken for one path; nobody names a file so by accident, and loops over folders are ordinary reads

### a-wait-reads-by-the-same-list
- en: In every case where a question waits and each command of a call only reads, the wait lets the call run, whatever pipes, sequences, globs, variables, loops, `~` paths and `sed` ranges it is written with.
- when: the same list of readers as above, for the conversation that asked, its workers and every other conversation the wait stops; Claude or Codex alike
- except: a substitution (`$(…)`, backticks, `<(…)`), even of a command that only reads; a redirect into a file, wherever it lies; any program that is no reader
- then: refused as before; the refusal names the first part that would not pass alone, and what passes
- tolerable: a read that needs a substitution takes two calls while the question waits; `uniq` takes no glob or variable, since its second operand is a file it writes

| Case | Behaviour | Fixed by |
|---|---|---|
| `for n in 11 12; do echo "## $n"; gh issue view $n --repo acme/app-cards --json body --jq '.body'; done` from the lead | allowed | `test_a_loop_that_only_views_cards_passes_and_a_refused_read_is_told_how_to_read` in `TurnCardTest`, tools/test_ddl_gate.py |
| the same loop with `gh issue comment`, `--repo $n`, or `$(…)` words | must stay refused | the same test |
| `S=/x/work; echo "$(date)"; grep read a.txt > $S/out` | placed at `/x/work/out` | `test_a_variable_set_once_places_every_write_after_it_and_a_refusal_says_why_not` in `GrantAnswerTest` |
| `S=.ddl; echo "$(date)"; rm $S/events.jsonl` | must stay refused, as the ledger's | the same test |
| `for d in a b; do rm .ddl/mail; done`, `{ rm .ddl/mail; }`, `! rm .ddl/mail`, `if true; then cp a .ddl/mail; fi` | must stay refused, as the ledger's | `test_a_write_in_a_loop_a_test_or_a_group_is_placed_where_its_path_is_plain` in `GrantAnswerTest` |
| `for t in a b; do cp $t /x/work/$t; done`, `(cd /x/work && rm x)` | passes | the same test |
| `for k in old new; do … > /x/work/$k.txt; done` | placed at both files | the same test |
| `for d in x mail; do rm .ddl/$d; done`: one of the words reaches the ledger | must stay refused, as the ledger's | the same test |
| `for t in $(ls); do … > /x/work/$t; done`, the variable set again in the loop | must stay refused, as not read | the same test |
| `S=/x/work; export A=1; PY=python3; $PY -m pytest; cp a $S/out` | placed at `/x/work/out` | `test_a_variable_set_once_places_every_write_after_it_and_a_refusal_says_why_not` in `GrantAnswerTest` |
| `n(){ date +%s; }; (cd $T && ls >/dev/null 2>&1)`, `cd $(…) && ls > /x/work/b` | placed where the absolute path says, whatever directory the `cd` leaves | the same test |
| the same with `PY=eval`, `PY=$(which python3)`, `for PY in …`, `[ -x a ] && PY=python3` | must stay refused, naming `$PY` | `test_a_variable_set_once_places_every_write_after_it_and_a_refusal_says_why_not` in `GrantAnswerTest` |
| `n=$(grep -n x tools/ddl_gate_core.py \| cut -d: -f1); [ -n "$n" ] && sed -n "${n},+20p" tools/ddl_gate_core.py` from a member | passes | `test_a_member_reads_the_gates_files_and_writes_a_script_it_does_not_run` in `PeerMailTest` |
| a here-document naming a gate file written and then run by `sh`, by its path, `awk`'s `system` or `xargs` in one call | must stay refused | the same test |
| an edit of a gate file in Python: `cat > $S/edit.py <<'EOF' …; python3 $S/edit.py && python3 -m unittest …`, `python3 - <<'EOF' …`, `python3 -m py_compile tools/ddl_gate_core.py; echo "$?"` | passes | `test_a_member_runs_python_that_only_changes_files_in_the_call_that_carries_it` in `PeerMailTest` |
| `python3 - <<'EOF'` with `json.load(open('.ddl/runs/…/report.json'))`, a loop over `open('.ddl/table/pairs.jsonl')`, beside a `grep` of a gate file | passes | the same test |
| the same with a mode that writes or is built, `os.replace`, `shutil`, `open` or `os` under another name | must stay refused, naming the path | the same test |
| the same with `import subprocess`, `import ddl_gate_core`, `os.system`, `exec`, `pathlib.os`, a body that does not parse | must stay refused, naming the word and its line | the same test |
| `grep -l "R-1" -r <store> --include=R-*.json`, a loop of `echo`, `ls`, `jq`, `grep` over the store | passes | `test_a_members_reads_of_the_store_pass_in_any_shape_and_its_writes_do_not` in `PeerMailTest` |
| `sleep 45; ls "$TMPDIR"`, `for d in $(ls -td "$TMPDIR"x-*); do find $d/p -name "*.jsonl" \| head; done`, `find "$D/p" -type f` | passes | `test_a_wait_and_a_find_below_a_loops_word_only_read` in `PeerMailTest` |
| `find $d -type f`, `D=$(cat a); find $D/p`, `for d in "$(cat a)"; do find $d/p; done`: the word may hold a blank or be an option of `find` | must stay refused | the same test |
| a script written and run, then `S=$(grep -n …); sed -n "$S,$((S+28))p"` on the gate's source in the same call | passes: a plain sum is a number, here as in a call of reads alone | `test_a_member_runs_python_that_only_changes_files_in_the_call_that_carries_it` in `PeerMailTest`, tools/test_ddl_gate.py |
| the same script given to `sh` | must stay refused, naming `sh /tmp/s/edit.py` | the same test |
| `T=tools/test_ddl_gate.py; python3 $T -k A`: a test's file by a variable set once to its path | passes, as the path written out does | the same test |
| `T` set twice, by `read`, from `$(…)` or in an `if`; a script named by a sum; `G=tools/ddl_gate.py; python3 $G status` | must stay refused | the same test |
| `ls -t ~/notes \| head -5; gh issue list --repo <the Cards'> …`, also beside a program that is no reader | the `~/` is read as the home directory, and each part is judged as it would be alone | `test_a_read_of_cards_beside_reads_that_have_nothing_to_do_with_it_is_judged_alone` in `TurnCardTest`, tools/test_ddl_gate.py |
| `cat ~/notes > ~/report; gh issue list --repo <the Cards'> …` | must not be allowed for the read alone: the part that writes a file is judged as any write | the same test |
| a literal `gh issue list` beside `for f in a b; do rm /tmp/$f; done` | must stay refused, naming `do rm /tmp/$f` | the same test |
| `ls <state>/x \| head; python3 -c "import json;print(1)"`: signs between quotes beside a read | passes: they are characters; `$` and a backquote between double quotes are still the shell's | the same test |
| `cat <report>; gh issue view 11 … --jq '.body, (.comments[] \| .body)'`: a `gh` call that only views, in literal words | answered as that `gh` call alone | the same test |
| `cat <report> \| tail -c +29001 \| head -c 29000`; a grep of the ledger, `D=<store>/r; wc $D/report.md`, `git log` and `shasum` in one call | passes, and is no recording or sending either | the same test |
| `grep x <store>/r/report.md; python3 - <<'EOF' …`, its body naming no such place; `ps … \| grep x; ls "$TMPDIR"x-*` | passes: each would alone | the same test |
| the same loop with `rm`, `find -delete`, or `DDL_GATE_GRANT_DIR=/x ls` | must stay refused | the same test |
| `cd <store> && python3 x.py`, `D=<store>; python3 x.py $D`, `ls <store> \| python3 x.py` | must stay refused | the same test |
| `cat > $S/edit.py <<'EOF' …; python3 $S/edit.py tree`, `python3 - <<'EOF' …`: an edit whose text speaks of `TMPDIR` and `DDL_GATE_STATE_DIR` | passes | `test_a_script_that_edits_files_may_speak_of_the_gates_variables` in `PeerMailTest` |
| the same with `os.environ["TMPDIR"]`, `from os import environ`, `os.path.expandvars("$TMPDIR/x")`, the store's path in a string, `subprocess`; with `TMPDIR=/x` before `python3` | must stay refused | the same test |
| while a question waits: `grep -rn x --include=*.py tools \| head`, `grep -n x ~/a.md \| cut -c1-900`, `sed -n '/^a/,/^b/p' x`, `git diff -U0` | passes | `test_a_command_that_only_reads_passes_while_a_question_waits_in_any_shape` in `ToolClassificationTest`, tools/test_ddl_gate.py |
| while a question waits: `grep x $(cat list)`, `sed -n '/a/,/b/p' x > y`, `for f in *.md; do rm $f; done`, `git diff -U --output=x`, `uniq *.txt` | must stay refused | the same test |

A fix acts only on what is refused for not being read: it never lets a write reach the ledger, the state or the store, and never lets a gate subcommand run in words the gate did not read.
