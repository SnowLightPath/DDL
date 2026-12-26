# Ruling: a mandate's minutes come with the measured times they add up from

A plan's mandate had to name minutes, and most plans named a round number nobody had measured. The gate enforces only the expiry, so the number changed nothing but what the principal read: an estimate shown as if it were a limit. So the minutes are optional, and minutes given name their basis, which the question and the report show beside them.

### minutes-name-the-measured-times-they-add-up-from
- en: In every preparation whose `grant.budget` holds `minutes`, `basis` names in one line the measured times they add up from, and both are shown; without minutes, only the fix attempts are shown.
- when: `prepare-report` with a `grant`, on Claude or Codex, in either language; the Turn mandate the gate builds from the notebook's contract
- except: a grant recorded, or a report prepared, before the basis was asked: it is read, shown and used as it was written, with its minutes and no basis
- then: minutes without `basis`, a `basis` that is no printable line, or a `basis` without minutes is refused and nothing is prepared: `DDL STOP: … leave the minutes out, or give in `basis` the measured times they add up from …`. With both, the question's mandate line and the report's `Budget:` (`予算:`) line read `53 minutes (walk 33 + 20 min)`; without, the fix attempts alone. A Turn mandate holds no minutes: its expiry says how long it lasts
- tolerable: a program cannot judge whether the basis is true, or whether its times add up to the minutes: it is shown so that the principal can. In the question a long basis is cut with an ellipsis, so that the expiry after it stays inside the line's limit; the report holds it whole. A stale queued question whose minutes had no basis, asked again with `replaces`, needs its basis or no minutes

| Case | Behaviour | Fixed by |
|---|---|---|
| minutes without `basis`; an empty, blank or two-line `basis`; `basis` without minutes | refused, saying to leave the minutes out or give the measured times | `test_minutes_need_the_measured_times_they_add_up_from_and_both_are_shown` in `GrantReportTest`, tools/test_ddl_gate.py |
| minutes with `basis` | shown in the question's mandate line and the report's budget line, in both languages | the same test, `test_grant_is_stored_hashed_and_rendered` |
| a `basis` longer than the question's line | cut there, the expiry kept; whole in the report | the same test |
| a grant without minutes | shown with the fix attempts alone; approved, its Run starts and reports | `test_a_mandate_without_minutes_is_approved_and_its_run_starts_and_reports` in `GrantFlowTest` |
| a report prepared or a grant recorded earlier, with minutes and no basis | must keep loading and answering | the first test; the grant records of the other tests |
| a Turn mandate | holds and shows no minutes | `test_a_contract_prepares_the_turn_grant_and_its_lines` |

A fix acts only on what a preparation takes and shows: the expiry stays the one limit of time the gate enforces.
