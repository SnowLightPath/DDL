Read `design.md`, `docs/models/index.html`, `docs/models/results.json`, `experience/tokens.css` and the repository README files. Score the draft and the finished page independently from 0 to 100.

Draft: judge whether `design.md` describes a concrete reader opening the results page, what that reader can understand and choose, and what happens when results are absent or incomplete. Reward clear English/Japanese reader experience. Penalize implementation details or code in the draft.

Realize: judge the page against what the principal settled on for this page:

- One screen of panels, no separate overview page: a few recommendations (balanced, cheapest that works, best quality), a ranked leaderboard (one row per model at the lowest effort where it works, with quality, tokens, time, corrections and where it stops working), a cost-quality scatter (cost on a log axis, switchable between tokens and time, the cheaper-and-better corner and the Pareto frontier marked), and a model-by-effort grid colored by quality.
- The border is plain: the reader sees at a glance from which effort each model works and below which it does not.
- The design language of `experience/tokens.css` (its colors, shapes and type), with model colors computed by evenly spaced hues at one lightness, not picked by hand.
- Small marks and names that do not overlap.
- English and Japanese, switchable, English first; adding a model or an effort to `results.json` needs no page edit.

Reward readable layout and clear empty states. Penalize external requests, unclear or overlapping marks, invented results, and a 3D view or parallel coordinates in place of the panels.

Return only one JSON object with exactly two integer fields, `draft` and `realize`, each from 0 through 100. Example: `{"draft": 80, "realize": 75}`.
