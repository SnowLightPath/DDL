# Ruling: how the model table shows rows recorded before the grader was counted apart

Rows recorded before this change hold the walked model's tokens and time together with the grader's; rows recorded after hold the walked model's alone. Showing both can err in two directions: leave the old rows in the comparison, where their cost and time look larger than the walked model's own, or take them out of the comparison and the frontier, which empties the table and the frontier until every pair is walked again. The principal loses less by a marked row that may look too costly than by a table with no comparison at all, and every pair being walked again replaces its row with an exact one. So the table errs toward keeping old rows, marked.

| Row near the boundary | Behaviour | Fixed by |
|---|---|---|
| a row recorded after the change (it has a `grader` field, null when no grader ran) | its own tokens and time; no mark; in the frontier | `test_a_walk_with_a_grader_counts_only_the_walked_model_in_its_row` in tools/test_ddl_run.py |
| a row recorded before the change (no `grader` field) | kept as recorded, marked `†` (`graderIncluded: true` in the published results), with one legend line; stays in the frontier | `test_a_row_recorded_before_the_grader_was_kept_apart_is_marked_where_it_is_read` in tools/test_ddl_run.py |
| an old row placed on the same axis as new rows, or taking part in the frontier | may overstate its cost; not a regression | none: walk that pair again to replace the row |

A fix acts only on the protected rows; it never drops old rows from the table or the frontier.
