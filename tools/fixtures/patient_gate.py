"""Starts the gate as the tests start it, with more time than a host gives its hook:
`python3 -I patient_gate.py <the gate's entry> <gate arguments>`.

A hook answers by itself 8 seconds after its process began (tools/fixtures/rulings/hook-time.md). On a busy machine a test
about something else would fail for that alone. So this file runs the entry it is given as the host runs it, under the
entry's own path and with no other module loaded, and lengthens the times of the loaded gate in this one process. The gate
itself has no switch for it: it reads its times from no variable or file, its one argument for them (`--within`) says what
the host gives that hook, no build copies this file, and what a host starts is the entry, never this file."""
import os
import sys

SECONDS = 120


def lengthen(core):
    """The loaded gate `core`, with SECONDS for its answer and nearly as many for the Git review it reads within them."""
    core.ANSWER_SECONDS, core.GIT_REVIEW_BUDGET_SECONDS = SECONDS, SECONDS - 10
    return core


if __name__ == "__main__":
    entry = sys.argv.pop(1)
    if not sys.flags.isolated:  # the interpreter looks for modules in the entry's own directory first
        sys.path[0] = os.path.dirname(os.path.realpath(entry))
    with open(entry, encoding="utf-8") as source:
        code = compile(source.read(), entry, "exec")
    gate = {"__name__": "ddl_gate", "__file__": entry}
    exec(code, gate)  # windows_like.py, given in the entry's place, lengthens the times itself and ends here
    load = gate["load_core"]
    gate["load_core"] = lambda: lengthen(load())
    sys.exit(gate["main"](sys.argv[1:]))
