# Ruling: a `/reflect` leaves code that left the experience as work, in a Card where Cards are kept

`/reflect` corrects the design where the words are old and never rewrites code. Where the code has left the experience, the place stays as the next work: a Queued Card, one per place, made by the gate's `queue`. That call passes unasked in a project with a valid Turn contract. A project may keep its Cards in the repository of `## GitHub` and have no Turn, and there the gate can err in two ways. It can ask before a Card the principal's own `/reflect` calls for: a question in the middle of work they already ordered. Or it can let any conversation put Cards there unasked, where the principal agreed to no Turn that takes them. So the typed `/reflect` alone opens that one call, for that one repository, and it opens nothing else: no edit of code, no commit, no pull request.

### a-typed-reflect-queues-a-card-without-a-turn
- en: In every case where the principal's latest typed command in the conversation is a `/reflect` in force and the notebook has no `## Turn` and names a repository in `## GitHub`, the gate lets that conversation's own `queue` through, and the Card goes to that repository labeled Queued.
- when: the gate's `queue` alone in its command in literal words, its body file in the project and unprotected or in the temporary directory; `/reflect` typed less than a day ago in that same project (Codex: `$reflect`, typed in the project the conversation started in; a record that does not say where counts as another's); the project runs as Symphony; gh reports the repository private, or internal where the notebook's own line chose it; Claude or Codex alike
- except: a child agent; another command typed since; a summary or a result that quotes `/reflect`; a notebook whose `## Turn` is there and not valid (the contract is mended first); a project that runs as Aria or Sonata, which keeps no Card (its report says the place in a line)
- then: allowed, as where a Turn contract stands; in each exception but the child agent's, which is refused, the host decides as before
- tolerable: in Codex, where a call that reaches GitHub has to leave the sandbox, the host's own permission step still asks for it, as for every `queue`; `/reflect` typed yesterday, or before another command, makes the host ask once; a Card made for a place another open Card holds under other words is closed by hand, since the gate cannot tell two places apart and `/reflect` itself reads the open Cards first

| Case | Behaviour | Fixed by |
|---|---|---|
| `queue --title … --body-file card.md` after a typed `/reflect`, the notebook naming a repository in `## GitHub` and no `## Turn`, Claude or Codex | allowed | `test_a_typed_reflect_queues_a_card_where_the_notebook_has_no_turn` in `QueueCallTest`, tools/test_ddl_gate.py |
| the same with a valid `## Turn`, after `/reflect` or any other command | allowed, as before | the same test |
| the same without `/reflect`, a day later, or after `/draft` or `/validate` was typed | the host decides, as before | the same test |
| the same after a `/reflect` typed in another project, its call sent here by `--cwd` or `cd` | the host decides, as before | the same test |
| the same from a child agent | must be refused | the same test |
| the same with a `## Turn` that is not valid, or no `## GitHub`; in a project that runs as Sonata | the host decides, as before | the same test |
| an edit of code, `git commit`, `gh pr create` after a typed `/reflect` | as before: `/reflect` opens none of them | the same test |
| the Card itself, without `## Turn` | made in the `## GitHub` repository, labeled Queued, that label made first where the repository has none; none where the repository is public or none is named. The conversation that made it takes it back there also after a `## Turn` naming another repository or another label was added; of one number in both repositories the one it made itself is meant, the present repository's first | `test_queue_without_a_turn_goes_to_the_github_repository` in `CommandsStartWorkTest`, tools/test_ddl_run.py |
| the words that part the three groups, name the Card a place already has and say that no record of use is kept | stand in `/reflect` as each host reads it | `ReflectCommandTest` in tools/test_protocol.py |
| a day of `/reflect`: the design corrected, the code left alone and queued, the same place pointed to | walked | `test_reflect_leaves_code_as_work.py` in tools/fixtures/sentinels/ |
