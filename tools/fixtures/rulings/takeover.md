# Ruling: when a new plan's Run may take over a Run whose lead stopped

A takeover (`run-start` with `takeover`) can be wrong in two ways. It can refuse a Run that could have been carried on safely; that costs the person one more step, which the refusal names. Or it can move items that are not safe to move: an item could run before the work it waits on, or an old runner could keep changing items that now belong to the new Run. Those mistakes are hard to see and hard to undo. So the takeover refuses whenever it is unsure. It writes nothing when it refuses, and it never repairs or changes the old Run itself.

| Case | Behaviour | Fixed by |
|---|---|---|
| an unfinished item that would move waits (`after`) on an item the old Run dropped; once moved, it would be free to start without that work | refused, naming both items; nothing written | `test_takeover_is_refused_when_an_item_waits_on_an_item_the_old_run_dropped` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| the old Run's runner still holds `runner.lock` (its lead may be silent while the runner keeps writing); the lock is held from the check until the old items are dropped | refused; nothing written | `test_takeover_is_refused_while_a_runner_holds_the_old_runs_lock` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| after the takeover the old lead comes back and moves an item the new Run took over; the new Run's ready copy would do the same work again | `run-item` refused, naming the Run that holds the item; nothing written | `test_the_old_lead_back_cannot_move_an_item_a_later_run_took_over` in `RunStartTakeoverTest`, tools/test_ddl_run.py |

A fix acts on these rows only by refusing. It never cuts a dependency, drops an item, or stops a runner on the person's behalf.
