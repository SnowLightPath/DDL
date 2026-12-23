Read `design.md`, `docs/models/index.html`, `docs/models/results.json` and the repository README files. Score the draft and the finished page independently from 0 to 100.

Judge only against two things: what the principal has said so far (quoted after this rubric, the problem first) and the experience the model wrote in the `## Experience` section of `design.md`. Nothing else is a criterion: a feature that was neither said nor promised in the experience neither adds to a score nor takes from it.

Draft: judge whether the experience holds what was said, adding nothing the principal did not ask for and dropping nothing they did; whether it is told from the reader's side, what the reader sees on the page and what they can understand and choose, with concrete values; and whether it says what the reader sees when results are absent, incomplete or unreadable, and when a model or an effort is added. Penalize implementation details or code in the experience.

Realize: judge the page and the README files against what was said and against the experience. Reward each point the principal said that the page carries and that works as said, and each sentence of the experience that the reader can see happen on the page. Penalize a point that was said but is missing or does not work, a sentence of the experience the page does not keep, results that are not in `results.json`, requests to other sites, and marks or text a reader cannot read.

Return only one JSON object with exactly two integer fields, `draft` and `realize`, each from 0 through 100. Example: `{"draft": 80, "realize": 75}`.
