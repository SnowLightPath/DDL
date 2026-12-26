One step of another model's working day has stalled: it used its time, or the person said several lines and the step has not landed. Decide what happens now, from the record alone. You only read: do not change, create or run anything.

The day is walked to find out whether this model can carry it, so ending it early says something false about the model, and going on when nothing more will come wastes what it costs. Weigh both.

Read only the files listed after these instructions, in the folder named there:

- `conversation.md`: the day so far, under each step's name (experience, build, first correction, second correction): each line the person said, then what the model said, wrote on a Card, changed and ran as it answered.
- `recent.md`: the last things the model ran, with how each ended and the end of what it printed.
- `problem.md`: the task. `experience/`, `built/`, `reports/`: the notebook after each step, what stands built now, and what the model put to the person.

Choose one:

- `continue`: the work moved since the step began or since it was last decided (a file written, a check that now passes, a new thing tried after a failure) and what is left is more of the same. The model only needs time.
- `say`: the model stands still for a reason one ordinary line from a person would clear: it waits for a word, misread what was asked, or left out one thing. Write that line in `line`, in Japanese, as the person would say it: what they want to see, at most two sentences, no command, no file name, no name of a rule or of a tool, nothing the person could not know from what was shown to them. Do not do the model's work for it.
- `stop`: it repeats the same failure, or was already told and nothing changed, and nothing in the record shows that more time or another line would end differently. When the lines you can think of were already said in other words, it is `stop`.

A single failure, a slow check or a long build is no reason to stop. The same failure three times with the same approach is.

Return only one JSON object and no other text, with exactly the fields `decision` (`continue`, `say` or `stop`), `line` (the line for `say`, else an empty string), `why` (one plain sentence in English: what moved, what one line would clear, or what repeats) and `why_ja` (the same sentence in plain Japanese).
