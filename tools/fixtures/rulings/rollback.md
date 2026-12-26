# Ruling: when `python3 tools/build.py --back` goes on and when it stops

A roll back can err in two directions: stop when it could have gone on, or go one version too far. A stop costs the principal one rebuild (`python3 tools/build.py`) and a second try. Going one version too far serves a wrong version of dist/ and says nothing about it, because the output is only `built … from <sha>`. So a roll back errs toward stopping: when the record dist/.build.json does not show that dist is this work tree's own build, or the ledger holds more roll back lines than the one new line of this call, it stops, prints why, and leaves dist unchanged.

| Record and ledger | Behaviour | Fixed by |
|---|---|---|
| a record of this work tree, and the gate's one new roll back line | builds from the version under the current one, and names both versions | the roll back tests in `BuildTest` in tools/test_ddl_run.py (unchanged) |
| a record of this work tree, and no new line (run directly) | the same version under the current one (unchanged) | the same tests |
| no record, a broken record, or a record of another work tree | stops (exit 2), dist unchanged | `test_back_stops_and_leaves_dist_alone_without_a_record_of_this_work_tree` |
| more than one roll back line the record did not count | stops (exit 2), dist unchanged | the stop in `write_back` in tools/build.py |
| after a stop, the rebuild it asks for, and a second try (the stopped call's line stays in the ledger) | builds from the version under the one the rebuild built, one version and no more; the gate counts one more version as rolled back, so the next Impact review reads from further back | the stop, rebuild and second try in `test_back_restores_the_version_before_the_current_one_after_the_gate_wrote_its_line` |
| a roll back that would have been right although it stopped (for example a copied dist) | may stop; not a regression | none: run `python3 tools/build.py`, then roll back again |

A fix acts only on the stopping rows; it never lets a roll back go on from a record that is missing, broken or another work tree's.
