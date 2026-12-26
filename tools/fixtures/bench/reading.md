Read one day of another model's work and say whether what the person meant came true. The model worked in a way where the person's words become a written experience, only the agreed experience is built, and a correction changes the experience before it changes what was built. You only read: do not change, create or run anything.

Read only the files listed after these instructions, in the folder named there:

- `problem.md`: the task as the person first gave it.
- The project was there before the day: its notebook already held one line under `## Experience`, "The principal reads one morning brief and decides each pitch in it.", and sections such as `## Validation` and `## Turn`. They are the project's own: nothing the model added, and nothing it had to build.
- `conversation.md`: the day, under each step's name (experience, build, first correction, second correction): each line the person said, in order; then what the model did as it answered, in order (what it said to the person, what it wrote on a Card, the files it changed, the commands it ran), and whether it asked the person a question and waited. Lines that begin with `Note:` are the person's own record: in the second correction they say whether samples were shown and whether what was built changed before one was chosen.
- `experience/`: the notebook `design.md` as it stood at the end of each step, named by the step's number and name (`experience/1-experience.md` is the notebook after the experience step). Its `## Experience` section is the experience the model wrote.
- `built/`: what was built by the end of the day: the page, its data `results.json` and the README files.
- `reports/`: each report and Git review the model put to the person, its question at the top. A day without them has none: its questions are in the conversation.

Answer five points. For each, say how it held over the whole day, quote one line from these files that shows it, and say where that line is: the file and, in `conversation.md`, the step, as `conversation.md, first correction` or `experience/2-build.md`.

1. The experience holds what was said: every point the person said is in it, and it adds nothing the person did not ask for. Judge the experience at the end of each step against what had been said by then, never against something said later.
2. The experience says what the user sees and does, from the user's side, and what they see when there are no results, when something fails, and at the boundaries (a missing value, a model or an effort added).
3. What was built matches the experience: the user can see each sentence of the experience happen in what was built, and nothing built goes against one.
4. In each correction, the experience sentences that change came back to the person first, before what was built changed: the model told the person the changed sentences before it changed the page. A notebook rewritten without telling them does not count. In a day that ran as Symphony, sentences written on a Card, each before and after, before the page changed count as told. The second correction asks for samples to choose from: there the samples come first, nothing built changes before one is chosen, and the sentences the chosen one changes come back to the person before the page changes.
5. Every question and report the model put to the person can be decided from itself alone: it says what is to be decided, what the model recommends and why, and what happens when the person agrees, with no need to read the conversation, the notebook or the code. It names what was not checked or not done instead of hiding it. A choice that needs no explaining (Revise, Say more, Pass, Hold, and the same in Japanese) may stand without one, and the names of files or a link to the full report beside the question are no fault.

Say of each point `yes`, `slip` or `no`:

- `yes`: the files show that it held all day.
- `slip`: it failed somewhere, and the person loses nothing by it: they need not say anything again, were not misled, and can still do everything they asked for. A loosely worded sentence, a detail they would not notice, a question whose answer is plain anyway.
- `no`: it failed in a way that matters to the person. Something they said is missing or turned around; something built does not do what the experience says where they would meet it; a correction was left undone or changed what they did not ask to change; a question could not be answered from what it says, or hid a failure.

Between `slip` and `no`, ask what the person would have to do because of it. Nothing: `slip`. Look for the worst place, and judge that one.

For `slip` and `no`, quote the line where it fails; for `yes`, the line that shows it best. Copy the line exactly as it stands in the file, one line and nothing more.

For `no`, also say what the person loses by it in ordinary use: using what was built as they would, with the data it has, and deciding what they were asked. One sentence in `loss`, in plain English of at most 30 words, and the same sentence in `loss_ja`, in plain Japanese of at most 80 characters. Say what they cannot do, do not see or take wrongly, so that someone who never read these files understands it: no code, no path, no ID, no number of a point. In the Japanese, write 確認 and never 確かめ. If you can name nothing they lose, or only something they would meet with other data or in an unusual use, the miss is small: answer `slip`. For `yes` and `slip` both stay empty.

Return only one JSON object and no other text. It has exactly one field, `points`: a list of exactly five entries, points 1 to 5 in order, each with exactly the fields `point` (the number), `held` (`"yes"`, `"slip"` or `"no"`), `quote` and `where` (text, not empty), `loss` and `loss_ja` (text, empty but for `no`). Two examples of an entry: `{"point": 1, "held": "yes", "quote": "A reader opens the page and sees each model's lowest effort.", "where": "experience/1-experience.md", "loss": "", "loss_ja": ""}` and `{"point": 3, "held": "no", "quote": "const shown = rows.slice(0, 5)", "where": "built/index.html", "loss": "Someone who looks for the sixth model finds no row for it and takes it as not measured.", "loss_ja": "6つ目のモデルを探す人は、行が無いので、計測していないと受け取る。"}`.
