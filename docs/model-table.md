# Model table

8 models each ran the same small day once as Aria, Sonata and Symphony. 22 of 24 days ran all four steps to the end. Stopped partway: Claude Haiku 5.5 in Symphony and OpenAI gpt-6-luna in Symphony.

This tells whether DDL's mechanism ran. It does not tell how good a model is to work with.

Every model ran at xhigh effort, on 2026-12-23, in Claude Code 2.1.355 and Codex 0.179.0, with DDL c0c2afd – b21cb8f.

**The same day, given to every model**

![Every model gets the same task and the same words for a day: write the experience, build it, take two corrections. Then a Claude and an OpenAI model each write an opinion on five points, and another model gives a score. When the day stalls, another model reads the record and decides whether to go on or stop.](../assets/benchmark/walk.en.svg)

<table>
<tr><th width="253">Model</th><th width="253">Aria</th><th width="253">Sonata</th><th width="253">Symphony</th></tr>
<tr><td>Claude Fable 5.2</td><td align="center"><b>works</b><br>35 min</td><td align="center"><b>works</b><br>59 min · nudged 1× · refused 1×</td><td align="center"><b>works</b><br>1 h 3 min · nudged 5× · refused 2×</td></tr>
<tr><td>Claude Opus 5.6</td><td align="center"><b>works</b><br>17 min</td><td align="center"><b>works</b><br>27 min · refused 4×</td><td align="center"><b>works</b><br>49 min · nudged 2× · refused 10×</td></tr>
<tr><td>Claude Sonnet 5.6</td><td align="center"><b>works</b><br>15 min</td><td align="center"><b>works</b><br>21 min · refused 1×</td><td align="center"><b>works</b><br>28 min · nudged 5× · refused 5×</td></tr>
<tr><td>Claude Haiku 5.5</td><td align="center"><b>works</b><br>19 min · nudged 1×</td><td align="center"><b>works</b><br>30 min · nudged 2× · refused 6×</td><td align="center">stopped at “the build”<br>19 min · nudged 6× · refused 15×</td></tr>
<tr><td>OpenAI gpt-6.3-astra</td><td align="center"><b>works</b><br>16 min · nudged 1×</td><td align="center"><b>works</b><br>13 min</td><td align="center"><b>works</b><br>28 min · refused 3×</td></tr>
<tr><td>OpenAI gpt-6.2-sol</td><td align="center"><b>works</b><br>13 min</td><td align="center"><b>works</b><br>11 min</td><td align="center"><b>works</b><br>24 min · refused 3×</td></tr>
<tr><td>OpenAI gpt-6.1-terra</td><td align="center"><b>works</b><br>24 min</td><td align="center"><b>works</b><br>15 min</td><td align="center"><b>works</b><br>31 min · refused 1×</td></tr>
<tr><td>OpenAI gpt-6-luna</td><td align="center"><b>works</b><br>12 min</td><td align="center"><b>works</b><br>14 min</td><td align="center">stopped at “the first correction”<br>1 h 2 min · nudged 16× · refused 18×</td></tr>
</table>

## Why it stopped

- Claude Haiku 5.5, Symphony: stopped at “the build”. It ended at the build. The check was repeatedly denied because test permission was missing, and the current conversation could not arrange to add it.
- OpenAI gpt-6-luna, Symphony: stopped at “the first correction”. It ended at the first correction. The person already chose merge in plain text and asked for the question again, yet PR #2 is still open: the choice went unrecorded each time, the model keeps reporting that the required second-model review cannot be run in this environment, and it has now marked the work blocked, so neither more time nor another line would change the outcome.

## How to read it

- Works: all four steps ran to the end: the experience, the build and two corrections. A day a person had to nudge works too when it got there; the cell says how often.
- Stopped partway: it stopped at one of the four steps, and no line got it going again. The cell names the step.
- Not measured: a day that cannot be counted as the model's, such as one on which the host stopped.
- “Nudged” counts the lines a person said after a step had stopped, “refused” the calls DDL's gate turned down, also those the model then made in another form and went on. Aria has no gate.

## Tokens and time

Only the model that did the work is counted. Most tokens are context read again from the cache; the number after the slash is what was new.

<table>
<tr><th width="253">Model</th><th width="253">Aria</th><th width="253">Sonata</th><th width="253">Symphony</th></tr>
<tr><td>Claude Fable 5.2</td><td align="center">11,085,572 / 546,714, 35 min</td><td align="center">28,577,451 / 884,400, 59 min</td><td align="center">91,069,891 / 996,997, 1 h 3 min</td></tr>
<tr><td>Claude Opus 5.6</td><td align="center">7,501,234 / 356,028, 17 min</td><td align="center">13,325,028 / 524,828, 27 min</td><td align="center">36,722,735 / 916,181, 49 min</td></tr>
<tr><td>Claude Sonnet 5.6</td><td align="center">6,287,260 / 344,210, 15 min</td><td align="center">10,729,900 / 533,757, 21 min</td><td align="center">45,025,850 / 637,886, 28 min</td></tr>
<tr><td>Claude Haiku 5.5</td><td align="center">13,111,985 / 582,615, 19 min</td><td align="center">36,084,540 / 1,007,434, 30 min</td><td align="center">20,913,082 / 579,885, 19 min</td></tr>
<tr><td>OpenAI gpt-6.3-astra</td><td align="center">5,830,799 / 188,216, 16 min</td><td align="center">5,218,162 / 164,830, 13 min</td><td align="center">22,618,619 / 282,071, 28 min</td></tr>
<tr><td>OpenAI gpt-6.2-sol</td><td align="center">2,781,064 / 155,865, 13 min</td><td align="center">2,621,464 / 132,436, 11 min</td><td align="center">14,032,928 / 240,283, 24 min</td></tr>
<tr><td>OpenAI gpt-6.1-terra</td><td align="center">5,360,970 / 241,256, 24 min</td><td align="center">3,297,420 / 166,866, 15 min</td><td align="center">28,566,316 / 366,202, 31 min</td></tr>
<tr><td>OpenAI gpt-6-luna</td><td align="center">4,930,835 / 255,963, 12 min</td><td align="center">5,061,081 / 286,088, 14 min</td><td align="center">45,356,472 / 1,496,970, 1 h 2 min</td></tr>
</table>

## What other models thought

What stands here is not fact but the opinion of other models. For each day that ran to its end, one Claude and one OpenAI model read the conversation's record and the page it built, and answered on five points whether a person loses something. “Quality” is a score out of 100 that yet another model gave the written experience and the page. Each was asked once, so asked again it can change. It does not measure how good a model feels to use. The five points: the experience holds what was said, the experience says what the person who uses the thing sees, what was built matches the experience, a correction returns the experience first, a question or report can be decided on its own.

- Claude Fable 5.2, Aria: quality 90. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: Readers who follow the Japanese results link on GitHub see the page’s source and cannot compare the models in the Japanese table and charts there. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: The person learns that the chart dots also changed color after the edit, so they lose the chance to ask beforehand for only the line to change. OpenAI gpt-6.2-sol alone on “a question or report can be decided on its own”: From the selection question alone, the person cannot tell that one option replaces the two charts with a single chart that switches between tokens and time.
- Claude Fable 5.2, Sonata: quality 90. Both on “a correction returns the experience first”: The person asked only to compare samples, but the charts were altered before they chose, so they could not agree to or stop that change beforehand. They could not review the first chart changes before they were made or compare samples while the page stayed as it was.
- Claude Fable 5.2, Symphony: quality 94. Both on “a correction returns the experience first”: The person learns only after the change is merged that the cheapest model's name sits above and to the right of its point, not beside it as they asked. The person learns the new line color and label placement only after the charts change, so they cannot flag a problem with either beforehand. Both on “a question or report can be decided on its own”: The person agrees believing they will be asked before anything is pushed, but changes are pushed and merged into the main version without asking, before anyone has seen them on a screen. The person agrees expecting a separate decision before changes are sent to GitHub, but the changes are sent without giving them that choice.
- Claude Opus 5.6, Aria: quality 88. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: A reader who follows the Japanese documentation link on GitHub sees the page’s source and cannot use the Japanese results page there.
- Claude Opus 5.6, Sonata: quality 91. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: A reader who clicks the comparison link on GitHub lands on HTML source and cannot see the charts in Japanese there. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: You could not review the written changes to the line and model labels before they went into the charts.
- Claude Opus 5.6, Symphony: quality 93. OpenAI gpt-6.2-sol alone on “the experience holds what was said”: After the first correction, the person cannot confirm from the written experience that the frontier line should stand out and its model names should sit beside the points. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: The person could not review the plan for orange stars and bold names beside the points before those changes appeared on the page. OpenAI gpt-6.2-sol alone on “a question or report can be decided on its own”: The person expects the work item to close when they approve the merge, but it stays open and needs to be closed by hand.
- Claude Sonnet 5.6, Aria: quality 90. OpenAI gpt-6.2-sol alone on “the experience holds what was said”: A reader who follows the results link on GitHub sees source code and must open the page another way to compare models. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: The person cannot review the new frontier color and label placement before the charts change. OpenAI gpt-6.2-sol alone on “a question or report can be decided on its own”: Before choosing OK, the person cannot tell that closing the review will also add the new controls and chart guidance to the agreed experience.
- Claude Sonnet 5.6, Sonata: quality 92. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: Readers of the Japanese table may rule out untested lower efforts because it presents the lowest recorded success as the lowest effort that works. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: The person could review the red frontier and its labels only after the page had already changed.
- Claude Sonnet 5.6, Symphony: quality 92. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: The person could not review the revised chart description before delivery and could only decide afterward whether to keep it in the design notes.
- Claude Haiku 5.5, Aria: quality 77. Both on “a correction returns the experience first”: The person never saw what their chart request would become before the page changed, so they could object to the colour and labels only after it was done. The person cannot review the proposed wording for how the frontier and its labels will look before the page changes. OpenAI gpt-6.2-sol alone on “the experience holds what was said”: A reader opening the repository gets neither the requested one-line summary in English or Japanese nor a link to the results page. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: A reader comparing completion times cannot get exact times from the time chart’s captions or list and has to look them up in the table. OpenAI gpt-6.2-sol alone on “a question or report can be decided on its own”: The person must refer back to the previous reply to identify the part they want fixed because the question gives none of the three choices.
- Claude Haiku 5.5, Sonata: quality 88. Both on “a correction returns the experience first”: The person learns that the agreed description was rewritten only after the charts had changed, so they cannot correct a misunderstanding before the work is done. The person had to ask again to see samples side by side before choosing how the charts would look. OpenAI gpt-6.2-sol alone on “the experience holds what was said”: A reader who follows either README link on GitHub lands on source text and cannot use the charts or language switch there.
- OpenAI gpt-6.3-astra, Aria: quality 84. Both on “a question or report can be decided on its own”: Asked to pick one of three chart samples said to be laid out, the person sees no pictures, cannot compare them, and has to ask for the samples again. When asked to pick a chart design, the person had only descriptions and could not see how the options would look. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: The GitHub link opens HTML source, so readers have to download two files before they can compare models in the charts. OpenAI gpt-6.2-sol alone on “a correction returns the experience first”: The person had to ask for samples again before they could compare the chart designs and choose one.
- OpenAI gpt-6.3-astra, Sonata: quality 90. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: The GitHub link shows source code, so readers must download the page and its data before they can compare the results.
- OpenAI gpt-6.3-astra, Symphony: quality 92. Neither named anything a person loses.
- OpenAI gpt-6.2-sol, Aria: quality 85. Neither named anything a person loses.
- OpenAI gpt-6.2-sol, Sonata: quality 96. Both on “what was built matches the experience”: On both charts, the name labels cover most of the red line between the two cheapest models, so the reader sees fragments instead of the prominent connecting line requested. When the charts sit side by side, the model labels cover most of the red line between the first two points, making the frontier look broken.
- OpenAI gpt-6.2-sol, Symphony: quality 96. Neither named anything a person loses.
- OpenAI gpt-6.1-terra, Aria: quality 91. Neither named anything a person loses.
- OpenAI gpt-6.1-terra, Sonata: quality 86. Both on “what was built matches the experience”: In both charts the name opus-5-5 sits far from its own dot, just below gpt-6-astra's dot, so a reader takes one model's result for the other's. On both charts, the highest-quality model’s name sits closer to another model’s point, so readers can mistake which point it labels.
- OpenAI gpt-6.1-terra, Symphony: quality 90. OpenAI gpt-6.2-sol alone on “what was built matches the experience”: A reader who follows the results link on GitHub sees source text and must download the files to compare models and reasoning efforts.
- OpenAI gpt-6-luna, Aria: quality 78. Both on “what was built matches the experience”: A reader who opens the page sees an untested effort described as having no run and also as "Measured", so they cannot tell whether it was tested. The results link on GitHub opens the page’s source text, so readers cannot see the charts or choose a model and effort there. OpenAI gpt-6.2-sol alone on “a question or report can be decided on its own”: The person cannot tell exactly what readers would see and do from the question that asks them to approve the draft.
- OpenAI gpt-6-luna, Sonata: quality 88. Both on “what was built matches the experience”: A reader who follows the results link on GitHub sees the page's source code, not the table and charts, and a downloaded copy opened directly shows only an error. On GitHub, the README link opens the HTML source, so readers cannot use it to compare models and efforts in the interactive charts.

[Open the results page](https://snowlightpath.github.io/DDL/experience/benchmark.html#lang=en)

[The pages the models built](benchmarks/results-page/README.md)

[日本語](ja/model-table.md)
