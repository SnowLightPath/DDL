# Ruling: what a merged Card's branch took from main is main's

A Card's branch is stacked on another, and the lower one has brought main in. When the merge of the lower branch stops at a conflict, the commit that ends it stages main's files too, outside the mandate. The gate can go wrong there in two ways. It can count main's files as the lead's changes and refuse; it did, and its advice to unstage them would have recorded the merge without main's fixes, which a later merge into main then undoes. Or it can let a file through that somebody changed outside the mandate. Both cost work that nobody sees being lost, so the gate compares contents: a file passes only where it is exactly what main holds.

### a-merged-card-branch-brings-mains-files
- en: In every case where a commit inside a mandate ends the merge of a Card's branch, each file staged with exactly the content the default branch gives it, at the newest commit of the default branch that the merged branch holds, counts as no change.
- when: `git commit -m`, `-F` or `--no-edit` on a Card's branch, MERGE_HEAD the tip of another Card's branch, under a grant with `commit`; the default branch may have moved on since; Claude or Codex alike
- except: a file whose content differs from it, by the resolution or by the merged branch's own change; a file a `git add` in the same call stages after the gate's look
- then: refused where such a file lies outside the mandate, and named; the refusal says not to unstage it, and to run `git merge --abort`
- tolerable: a branch that changed a file outside its mandate after a Git review keeps the branch above from ending a conflicting merge: it waits for the lower pull request

| Case | Behaviour | Fixed by |
|---|---|---|
| the lower branch took main's change of `pages/home.html` in, the conflict lies in a file of the mandate | allowed, and `pages/home.html` goes in as main has it | `test_what_a_merged_cards_branch_took_from_main_is_no_change_of_its_own` in `CommitGrantTest`, tools/test_ddl_gate.py |
| the same after main changed the file again | allowed | the same test |
| the resolution changes `pages/home.html` | must be refused, the file named, nobody sent to unstage it | the same test |
| the local main was left behind, and the resolution puts `pages/home.html` back as that one has it | must be refused: only the newest main in the merged branch counts, and its change would be undone | the same test |
| the merged branch changed a file outside the mandate itself | must be refused, the file named; put back as main has it, allowed, and the look after the commit warns of nothing | `test_a_resolved_merge_of_another_cards_branch_ends_inside_the_mandate` |
