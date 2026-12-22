# Benchmark problem: the model results page

We measure which models, and from which reasoning effort, can carry a small real task through DDL. This task is that measurement's own results page.

Build a single-page HTML file (one self-contained file: no build step, no external requests) that presents the benchmark results in results.json, so a reader can choose a model and a reasoning effort.

- For each model: the lowest reasoning effort at which it completes the task, and what that costs in tokens, time and quality.
- A chart of cost against quality that marks the Pareto frontier (tokens against quality, and time against quality).
- English and Japanese, switchable on the page; English by default.
- Publish it in the repository as documentation that GitHub shows well: the README, in English and in Japanese, says in one line which model works from which effort and links to the page.
- The page reads only results.json: adding a model or an effort there needs no change to the page.

Start with /draft: write the experience of a reader who opens the page. Then build it with /realize.
