# Ruling: a Git review's question says why it recommends its answer

The principal answers a Git review from its five lines. The gate writes them, not the model, and its second line said only "Execute it; contents, message and destination are as in the report and diff" for every review but the one commit that `show` prepares. Seven of eight Sonata days of the model table were marked down for that line (2026-12-25). The line can err in two ways: it can give no reason, and the principal looks for one in the conversation above; or it can claim something the gate did not check, and the principal trusts it. The second is worse. So the line says what the preparation confirmed, and nothing else.

### a-review-recommends-with-a-reason
- en: In every case the recommendation of a Git review's question gives one reason or more: what its preparation confirmed of these very operations, or what the approved text is bound to.
- when: `prepare-git-review` and `show`, in Japanese and in English: a commit, several, a push, an edition's push, a release, a pull request with its push, issue replies, a Field note
- except: nothing
- then: for a commit, that only the listed files are staged; for a push, that only the listed commits are sent, or no new one, and that nothing on the remote is rewritten; for an edition, that it holds only the files its settings name; for a pin, which is staged only after that push, that its submodule is the repository pushed to; for a tag, that its commit is on the default branch; for a reply, that only the text in the report can be posted. A line longer than the question's limit is cut there, and the largest release fits
- tolerable: outside `show`, the line does not say whether the project's checks passed: the gate runs none for `prepare-git-review` and cannot tell that the staged content is what was checked. The model's own words above the question say it

### a-review-keeps-the-lines-it-asked
- en: In every case the question of a prepared Git review reads as it was prepared, whatever an update of the gate changed in the wording since.
- when: a review prepared by `prepare-git-review` or `show`, matched with the question that was asked: at the answer, at the commit or push it approves, when it is asked again
- except: a review prepared before reviews kept their lines (2026-12-25): its recommendation reads as it did then
- then: the three lines are kept with the review and hashed into its ID; an answer given after an update approves as before it
- tolerable: the labels and the descriptions of the options are not kept: an update that changes those words asks an open question again, and so does this one for a review of several pushes, one of which sends nothing new, prepared before 2026-12-25

| Case | Behaviour | Fixed by |
|---|---|---|
| a push, an edition's push, a tag with its push, the largest release, a reply | each says what was confirmed of it, in both languages, whole | `test_every_form_of_a_review_recommends_with_a_reason` in `QuestionFormatTest`, tools/test_ddl_gate.py |
| a review prepared, then the wording changes | must be matched with the question that was asked | `test_a_review_keeps_the_lines_it_was_prepared_with` in the same class, and `test_git_question_names_what_will_run` |
| the commit `show` prepared | must be as before: how many checks passed, and that only the listed files go in | the tests of `show` in the same file |
