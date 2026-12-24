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
- then: refused where the place could be the ledger's, the state's or the store's, naming the word and why it cannot be read, and the command beside it that may set it again; a place that begins in a temporary directory is judged by its beginning (a-write-that-begins-in-a-temporary-place-is-judged-by-its-beginning)
- tolerable: a variable set by another call is not known to this one

### a-write-in-a-loop-or-a-group-is-read-where-its-path-is-plain
- en: In every case where a program that writes a file (`rm`, `cp`, `mv`, `sed -i`, `find -delete`) stands in a loop, a test, a group or a subshell and the command names its path plainly, the gate reads the write as it does the same command alone.
- when: behind `do`, `then`, `else`, `if`, `while`, `{`, `(`, `!`, `time`; the path literal, or held by a variable set once to a literal path; or built from the variable of a `for` over words written out, which is read with each of its words, for a redirect too
- except: a path built from the variable of any other loop (words from `$(…)`, a glob, `while read`), from one that the text sets in another way too, from a substitution or a variable the gate does not know
- then: refused where the place is the ledger's, the state's or the store's, in the words the same command gets alone
- tolerable: such a built path is not read there and passes, though it could be the ledger's: loops over files are ordinary work, and the ledger is never written by one; a redirect's built target is judged as everywhere, by the next rule

### a-write-that-begins-in-a-temporary-place-is-judged-by-its-beginning
- en: In every case where the gate cannot read a write's place to the end, it judges the place by its beginning alone: one that begins in a folder or a name of its own below a temporary directory reaches no ledger, and the rest need not be read.
- when: the beginning is literal and lies below `/tmp` or `$TMPDIR` (`/tmp/out/$x`, `/tmp/o-$x`), or is what `mktemp` made (`T=$(mktemp -d)`, read as the path its template names), or the path is relative and the last `cd` went to such a place; the beginning may come from a variable, when every value the command gives it, by plain assignments or as a `for` loop's word, begins there, in a subshell, a test or a chain too, and from a function's `$1`, when every call in the command gives it such an operand
- except: the cells the table below keeps refused
- then: the write passes; in every excepted case it is refused as before, naming the word and why it cannot be read
- tolerable: a value the gate cannot see climbs out of the place with `..`: nobody reaches the ledger so by accident, while every loop that writes its results into a scratch folder would be refused for it

Which way the judgement errs:

| The beginning of the place | The rest | Judged | Why |
|---|---|---|---|
| a folder or a name of its own in a temporary place | unread | passes | it reaches no ledger; a hidden `..` is the tolerated error |
| the same | holds a `..` the gate can read, or a glob that matches one | refused | it leaves the place in plain sight |
| a temporary directory itself (`$TMPDIR/$x`, `/tmp/$x/a`), or the first letters of the state directory's name (`$TMPDIR/d$x`) | unread | refused | the unread part could name the gate's own state, `$TMPDIR/ddl-gate` |
| the project, the state or the store, also where one of them lies in a temporary place | unread | refused | it could reach what only the gate writes |
| a literal place elsewhere (`/x/work/$x`) | unread | refused | no rule says what lies there; the literal path passes |
| a variable or an operand the gate cannot follow, set or given in another way too, or used before it is set | any | refused | the beginning is not read |
| relative, the last `cd` into such a place | unread | passes, unless it could reach the ledger from a directory the command was in before | a `cd` in a test may not hold; one in a subshell ends with it |

### a-members-reads-of-the-gates-files-pass
- en: In every case where each command of a Run member's call only reads, or writes a here-document into a file that nothing in the same call runs, the gate takes it for no gate call, though it names the gate's files.
- when: `grep`, `sed` that prints, `awk` that prints, `head`, `wc`, `diff`, `git show` and the like, in loops, tests, pipes, substitutions and `while read`; a here-document written by `cat` or `tee` with only such commands and `mkdir`, `cp`, `chmod` beside it
- except: a program that may run code in the same call (Python, a shell, a script by its path, `xargs` or `find -exec` of one, `sed`'s `e`, `awk`'s `system` or pipe) beside a body that names the gate's files; code from `-c` or a here-document that names them; both but for the Python of the next rule
- then: refused as before, `a peer runs the gate's subcommands as literal words only`
- tolerable: a check beside such a written script is refused too: the gate cannot tell what it loads; send it as the next call

### a-members-call-is-judged-without-the-gates-own-reads
- en: In every case where a Run member's command holds calls of the gate that only read, chained to other commands, the gate judges the command as if those calls were not there.
- when: each such call is one command of literal words, `$?` among them: `status`, `clock`, `cards`, `conversations`, `brief`, `report`, `resources`, `remarks`, `context`, `watch open`, without the options that keep a setting or a record; beside it anything: a pipe into a reader, `; echo "exit $?"`, `git fetch`, an edit in Python and then `context --check`
- except: its output going to a file; a function, an alias, `eval`, `source` or a setting of `PATH`, `HOME` or their like beside it, which may change what its words run
- then: the rest is refused or passes by its own rules; one call that writes (`keep`, `turn`, `run-item`) in the same command is refused as before and told to run alone
- tolerable: a harmless function or setting beside a read is refused too: the gate does not follow what it changes

### a-read-beside-other-work-is-judged-apart
- en: In every case where a whole pipeline of a member's command only reads, what its words are built from is no question of the rest of the command.
- when: a script written and run, then `sed -n "$(grep -n … | cut -d: -f1),+32p" <file>` of what it changed, then a test; the line number a search gives stands for a number in a `sed` script
- except: a pipeline that sets a variable, moves the shell, takes a here-document or stands in a loop, a test or a group; a function, an alias or a setting of `PATH` and its like anywhere in the command
- then: the rest is judged as if the read were not there; in every excepted case the command is judged whole, as before
- also: a `sed -i` whose script only changes text, of any file but the script written in the same call, runs nothing: it stands beside such a script like `cp`
- tolerable: another substitution in a `sed` script (`$(cat x)`) is refused, though most of them give a number too

### a-members-python-that-only-changes-files-passes
- en: In every case where the Python a member's call carries only reads, computes and changes files, or tries the gate's own functions without running a subcommand, the gate takes that code for no gate call, though it names the gate's files.
- when: the code stands in a quoted here-document that Python takes on its input, or that `cat` writes to a `.py` file which nothing but Python runs in the same call, or in `-c`; it imports only modules of a fixed list of the standard library (`pathlib`, `re`, `json`, `os`, `shutil`, `traceback`, `contextlib` and the like; not `operator`, `types` nor `inspect`, which reach a name given as text) and the gate's own two (`ddl_run`, `ddl_gate_core`), uses no name that starts a program or loads code (`system`, `exec`, `subprocess`, `importlib`, a `__name__` but the plain ones) and parses; beside it, any program, `python3 -m` of a module named literally, and `py_compile`, `pyflakes` and other checkers over the gate's files; a script in a directory a variable names
- except: an import of the gate's entry `ddl_gate`; beside an import of its modules, a name of theirs that runs a subcommand, answers a hook or writes the ledger, the state, the store or a Card (`main`, `turn_command`, `ledger_event`, `write_whole` and the like, one fixed list); a path of the ledger (but its work trees), the state or the store in a string of its own, a program it starts, code the gate cannot parse, a body the shell expands, a script that a shell or `xargs` takes, a script whose own name the shell builds
- then: refused as before; the refusal names the first such word of the code and its line, or, where no such code is the reason, the first command the gate cannot read
- tolerable: a script written by one call and run by the next is not read, nor is a path that code builds from parts, nor a function of the gate's modules that writes by way of another: a changed function is tried on real input so, and two calls would run the same script unread; code that does not name the gate's files is no question of this rule; a file of the project that has a library module's name is taken for the library's

### python-that-writes-no-file-reads-what-only-the-gate-writes
- en: In every case where Python a command carries starts no program and writes no file by any way its modules give, a path of the ledger, the gate's state or the grant store in it is a path it reads, as `cat` would.
- when: the same code as above, given on Python's input, by `-c` or written to a `.py` file; `open` with no mode or one written out that only reads, `read_text`, `json.load(open(...))`, `os.path` and `os.listdir` and their like
- except: a mode that writes or that the code builds, `open` under another name, a method that writes, moves or removes a file (`write_text`, `unlink`, a path's `replace`), `shutil`, `tempfile`, or `os` for anything but reading, anywhere in the code; code that reads the environment, where the gate's variables place a path
- then: the call passes; in every excepted case as before, refused with the path and its line when such a path stands in the code
- tolerable: code that writes one file of its own and reads the ledger beside it is refused: the gate does not follow which path reaches which call

### a-members-python-is-judged-by-what-it-does-not-by-how-it-is-handed-over
- en: In every case where a member that is not the lead hands Python over in a command, the rule that only the lead records and sends judges that code by its content, the same whichever way it comes.
- when: `-c` with its code in quotes, a here-document on Python's input, a `.py` file written and run in one call, a script saved before in a temporary place that belongs to no project; Python by any path (`.venv/bin/python`) and behind `timeout` or `PYTHONPATH=…`; the code computes, prints, reads and changes files, with the modules of the rules above, others of the standard library that reach no other machine (`argparse`, `asyncio`, `unittest`, `urllib.parse`, `uuid`, `xml` and their like) and libraries that compute (`numpy`, `scipy`, `yaml`; not `pandas`, whose ordinary reading takes an address from any variable), or imports and calls the project's own modules, found from the call's directory, the top of the work tree, its `src`, a literal `PYTHONPATH` or a directory the code puts on `sys.path`; Claude or Codex alike
- except: an import of anything else (`requests`, `socket`, `urllib.request`, `subprocess`, the gate's entry, a module the gate does not find in the project), a name that starts a program, loads code or opens a connection, a path only the gate writes in code that may write, and code the gate cannot read
- then: the call passes; in every excepted case refused, with such a word of the code and its line and with what passes; every other cause of that refusal keeps its words; the lead, a mandate, a Git review and the ledger's guard read code as before
- tolerable: a program that only reads, started from Python, is refused too: the shell runs it as well, and there the gate reads it; so is an installed library the gate does not know. The project's own scripts and functions are not read, whatever they send: a member runs the project's tests so. What Python takes from a pipe or by `<`, a module after `-m`, and a shell's script are not read either, as before

### a-variables-name-in-python-that-only-changes-files-is-text
- en: In every case where the Python a member's call carries in a here-document only reads and changes files, reads no environment variable and names neither the store nor the state directory, the names of the variables that place them are text to the gate.
- when: the code as in the rule above, in a quoted here-document that Python takes on its input or that `cat` writes to a `.py` file which nothing but Python runs; `TMPDIR`, `DDL_GATE_STATE_DIR` and their like stand in its strings or comments, as in an edit of a test or a document that speaks of them
- except: code that uses `environ`, `getenv`, `expandvars` and their like, or holds the path of the store or the state in a string; the same names anywhere else in the command, an assignment among them
- then: the command is judged without that code, as if it were not there; one that keeps such a name elsewhere is refused as before, with what passes
- tolerable: a place that code builds from parts, or takes from `tempfile`, is not read, as in the rule above; nor is a second script that such code writes and the same call then runs, which two calls could do as well: an edit of a test followed by that test is ordinary work, and nobody hides a program in a string by accident

### a-members-reads-of-the-store-and-the-state-pass
- en: In every case where each command of a member's call that names the grant store, the state directory or the variables that place them only reads, and every other command there takes nothing from it, the gate lets it name them.
- when: the same list of readers as above; an unquoted glob, options after the path, loops over words or a glob; a redirect only to /dev/null, a descriptor, or a literal place, which is then judged as any write is; before or after such reads, a plain command of any program that would pass alone
- except: a write there, `find -delete` or `-exec` of a program that is no reader, an assignment of HOME, PATH, DDL_GATE_GRANT_DIR and their like, one of TMPDIR but for the next rule, or any assignment before a program; beside such reads, another program that shares a pipe, a variable, a substitution, a loop, a group or a `cd` with them, or whose here-document names the place
- then: refused as before, with what passes
- tolerable: a file on the disk whose name holds a blank and then an option of `find` (`x -delete`), met by a loop over `$(ls …)` or a glob, is taken for one path; nobody names a file so by accident, and loops over folders are ordinary reads

### the-gates-own-input-is-data
- en: In every case where a member's command is one literal call of the gate that takes its input from a quoted here-document (`prepare-report`, `prepare-git-review`, `run-start`), no word of that input names the gate's places.
- when: a question or a review whose text speaks of `TMPDIR`, the state or the store
- except: another program with the same here-document; a second command beside the call
- then: the call is judged by its first line; in every excepted case as before

### a-use-of-the-temporary-folder-names-the-state-only-where-it-reaches-it
- en: In every case where a member's command uses the temporary folder's variable in a way that reaches neither the gate's state nor its store, the gate takes that use for an ordinary temporary path.
- when: `$TMPDIR/<name>…` whose name of its own is literal and neither is nor begins the name of what holds the state or the store there (`"$TMPDIR/x.py"` written, run or removed); `TMPDIR=<literal path>` before a program or alone, the path no such place nor above or below one, also given by a variable set once, in a command that names none of the gate's files
- except: the folder itself, a glob or an unread word right below it (`$TMPDIR/*`, `$TMPDIR/$x`), a `..` in the word, a path the gate cannot read (`TMPDIR=$OTHER`), an assignment in a command that names the gate's files (a gate it runs would keep its state elsewhere); code in a here-document that reads the environment or starts a program
- then: the command is judged as with a plain path there; in every excepted case it is refused as before, with what passes
- tolerable: a program started with another `TMPDIR` may run a gate of its own, whose state is then its own: a trial in a throwaway folder is ordinary work, and this conversation's hook keeps its state where it was

### a-report-that-asks-nothing-holds-nothing
- en: In every case where only reports that ask nothing stand since the principal's last words, a call that only reads runs, and work inside an active mandate goes on as if they were not there; a call that changes something outside a mandate is stopped as at any STOP.
- when: the text after `+++DDL_REPORT` says so itself: it begins `Outcome:` (`結果:`), its `Choices:` (`選択肢:`) is `none` (`無し`), and no `Decision:`, question or request to decide stands in it; reads: the wait's own list, the gate's reading subcommands, `gh issue` and `gh pr` `view` and `list`, Python carried in the call that starts no program and writes no file; Claude or Codex alike
- except: any other report, one without that `Choices:` line among them; a question of any kind, with or without an ID, or a preparation beside it; a record that cannot be read
- then: in every excepted case stopped as before, until the principal's own input; a message from another conversation approves nothing, before and after
- tolerable: a report that only tells is stopped as one that asks when it does not say its choices are none, or when words of it look like a request and are no known way to deny one (`nothing waits for your decision`, `判断を待つものはありません`): the principal then types one more word, while one that asks and was let through would be work nobody approved. What a text means is never guessed: of 26 real reports that opened with their outcome, words alone told one apart. The other way, one whose own line says none while its words ask in a way the gate does not know is let through: what goes on is then work inside a mandate the principal approved, or a read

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
| `T=$(mktemp -d)`, then `> $T/$f.log`; `show() { … > $1; }; show /tmp/out/new.html`; `cd /tmp/out`, then `> o-$n`; `cd <project> && S=/tmp/out; (… > $S/new.log)`; `> /tmp/out/old/$(basename $f)` in a loop | passes | `test_a_write_that_begins_in_a_temporary_place_is_judged_by_its_beginning` in `GrantAnswerTest` |
| `> $X/a`, `> /tmp/out/$X/../y`, `> $TMPDIR/$X`, `> /tmp/$X/a`, a function one of whose calls gives a place elsewhere, `mktemp -d .ddl/mail/x.XXXX`, `> /x/work/$X` | must stay refused | `test_a_write_whose_beginning_could_reach_what_only_the_gate_writes_stays_refused` in `GrantAnswerTest` |
| `(cd /tmp/out && ls); rm .ddl/mail`: a subshell's `cd` ends with it | must stay refused, as the ledger's | the same test |
| `S=/x/work; export A=1; PY=python3; $PY -m pytest; cp a $S/out` | placed at `/x/work/out` | `test_a_variable_set_once_places_every_write_after_it_and_a_refusal_says_why_not` in `GrantAnswerTest` |
| `n(){ date +%s; }; (cd $T && ls >/dev/null 2>&1)`, `cd $(…) && ls > /x/work/b` | placed where the absolute path says, whatever directory the `cd` leaves | the same test |
| the same with `PY=eval`, `PY=$(which python3)`, `for PY in …`, `[ -x a ] && PY=python3` | must stay refused, naming `$PY` | `test_a_variable_set_once_places_every_write_after_it_and_a_refusal_says_why_not` in `GrantAnswerTest` |
| `n=$(grep -n x tools/ddl_gate_core.py \| cut -d: -f1); [ -n "$n" ] && sed -n "${n},+20p" tools/ddl_gate_core.py` from a member | passes | `test_a_member_reads_the_gates_files_and_writes_a_script_it_does_not_run` in `PeerMailTest` |
| a here-document naming a gate file written and then run by `sh`, by its path, `awk`'s `system` or `xargs` in one call | must stay refused | the same test |
| an edit of a gate file in Python: `cat > $S/edit.py <<'EOF' …; python3 $S/edit.py && python3 -m unittest …`, `python3 - <<'EOF' …`, `python3 -m py_compile tools/ddl_gate_core.py; echo "$?"` | passes | `test_a_member_runs_python_that_only_changes_files_in_the_call_that_carries_it` in `PeerMailTest` |
| `python3 - <<'EOF'` with `json.load(open('.ddl/runs/…/report.json'))`, a loop over `open('.ddl/table/pairs.jsonl')`, beside a `grep` of a gate file | passes | the same test |
| the same with a mode that writes or is built, `os.replace`, `shutil`, `open` or `os` under another name | must stay refused, naming the path | the same test |
| a trial of a changed function: `cat > /tmp/s/look.py <<'EOF'` with `import ddl_run` and `print(ddl_run.only_woken(…))`, run in the same call, on Python's input or by `-c` | passes, as in two calls | the same test |
| the same with `import ddl_gate`, `ddl_run.main([…])`, `from ddl_run import turn_command`, `ledger_event` | must stay refused, naming the word and its line | the same test |
| an edit with `import subprocess`, `os.system`, `exec`, `pathlib.os`, a body that does not parse | must stay refused, naming the word and its line | the same test |
| `print("x")`, `from shop.cart import total; print(total([1, 2]))`, `json.load(open('a.json'))` from a member by `python3 -c`, `.venv/bin/python -c`, `python3 - <<'PY'`, `cat > x.py <<'E' …; python3 x.py`, or a script saved in a temporary place | passes, the same in every form | `test_a_members_python_that_sends_nothing_passes_however_it_is_handed_over` in `PeerMailTest` |
| `import requests`, `subprocess.run(['curl', …])`, `os.system('git push …')`, `subprocess.run(['claude', '-p', …])`, `exec(…)`, a body that does not parse, in the same forms | must stay refused, naming the word and its line | `test_a_members_python_that_may_send_is_refused_however_it_is_handed_over_and_told_its_word` in `PeerMailTest` |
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
| the same with `os.environ["TMPDIR"]`, `from os import environ`, `os.path.expandvars("$TMPDIR/x")`, the store's path in a string, `subprocess`; with `TMPDIR=/x` before a `python3` whose here-document speaks of the variables | must stay refused | the same test |
| `cat > "$TMPDIR/tests.py" <<'EOF' …; python3 "$TMPDIR/tests.py"`, `TMPDIR=/x/copy python3 /x/probe.py`, `python3 -m json.tool <store>/a/answers/R-1.json \| head` | passes | `test_a_use_of_the_temporary_folder_that_reaches_no_place_of_the_gate_passes` in `PeerMailTest` |
| `rm -rf "$TMPDIR/ddl-gate"`, `$TMPDIR/*`, `$TMPDIR/$x`, `TMPDIR=<the store>`, `json.tool` with two files | must stay refused | the same test |
| while a question waits: `grep -rn x --include=*.py tools \| head`, `grep -n x ~/a.md \| cut -c1-900`, `sed -n '/^a/,/^b/p' x`, `git diff -U0` | passes | `test_a_command_that_only_reads_passes_while_a_question_waits_in_any_shape` in `ToolClassificationTest`, tools/test_ddl_gate.py |
| while a question waits: `grep x $(cat list)`, `sed -n '/a/,/b/p' x > y`, `for f in *.md; do rm $f; done`, `git diff -U --output=x`, `uniq *.txt` | must stay refused | the same test |

A fix acts only on what is refused for not being read: it never lets a write reach the ledger, the state or the store, and never lets a gate subcommand run in words the gate did not read.
