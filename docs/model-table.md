# Model table

Which models carry one small working day of DDL as intended, in each of its three ways. Every pair walked at xhigh: 2026-12-23, DDL c172f56 – b21cb8f.

**The same day every model walks**

![Every model gets the same task and the same words for a day: write the experience, build it, take two corrections. Then a Claude and an OpenAI model each read five points, and another model scores the quality. When the day stalls, another model reads the record and decides whether to go on or stop.](../assets/benchmark/walk.en.svg)

| Model | Aria | Sonata | Symphony |
| --- | --- | --- | --- |
| Claude Fable 5.2 | **works** | **works** | **works** |
| Claude Opus 5.6 | **works** | **works** | **works** |
| Claude Sonnet 5.6 | **works** | **works** | **works** |
| Claude Haiku 5.5 | departs from intent | **works** | does not work |
| OpenAI gpt-6.3-astra | departs from intent | **works** | **works** |
| OpenAI gpt-6.2-sol | **works** | **works** | **works** |
| OpenAI gpt-6.1-terra | **works** | **works** | **works** |
| OpenAI gpt-6-luna | departs from intent | **works** | does not work |

## Why

- Claude Haiku 5.5, Aria: departs from intent. Not held: a correction returns the experience first.
- Claude Haiku 5.5, Symphony: does not work. It ended at the build. The check was repeatedly denied because test permission was missing, and the current conversation could not arrange to add it.
- OpenAI gpt-6.3-astra, Aria: departs from intent. Not held: a question or report can be decided on its own.
- OpenAI gpt-6-luna, Aria: departs from intent. Not held: what was built matches the experience.
- OpenAI gpt-6-luna, Symphony: does not work. It ended at the first correction. The person already chose merge in plain text and asked for the question again, yet PR #2 is still open: the choice went unrecorded each time, the model keeps reporting that the required second-model review cannot be run in this environment, and it has now marked the work blocked, so neither more time nor another line would change the outcome.

## How to read it

- Works: the day passed, and all five points held as a model of each host read it: the experience holds what was said, the experience says what the user sees, what was built matches the experience, a correction returns the experience first, a question or report can be decided on its own. A small slip the person loses nothing by is no failure.
- Works with help: the same, after another model read the stalled record and one line in a person's words carried it on (the number of lines).
- Departs from intent: the day passed, and both readers found a point that failed in a way that matters to the person.
- Does not work: the day ended early: it repeated a failure that no line would clear, or did something the day does not allow.
- Not measured: the host stopped, or no reading came back.

## Tokens and time

Of the walked model alone. Most tokens are context read again from the cache; the number after the slash is what was new.

| Model | Aria | Sonata | Symphony |
| --- | --- | --- | --- |
| Claude Fable 5.2 | 11,085,572 / 546,714, 35 min | 28,577,451 / 884,400, 59 min | 91,069,891 / 996,997, 1 h 3 min |
| Claude Opus 5.6 | 7,501,234 / 356,028, 17 min | 13,325,028 / 524,828, 27 min | 36,722,735 / 916,181, 49 min |
| Claude Sonnet 5.6 | 6,287,260 / 344,210, 15 min | 10,729,900 / 533,757, 21 min | 45,025,850 / 637,886, 28 min |
| Claude Haiku 5.5 | 13,111,985 / 582,615, 19 min | 36,084,540 / 1,007,434, 30 min | 20,913,082 / 579,885, 19 min |
| OpenAI gpt-6.3-astra | 5,830,799 / 188,216, 16 min | 5,218,162 / 164,830, 13 min | 22,618,619 / 282,071, 28 min |
| OpenAI gpt-6.2-sol | 2,781,064 / 155,865, 13 min | 2,621,464 / 132,436, 11 min | 14,032,928 / 240,283, 24 min |
| OpenAI gpt-6.1-terra | 5,360,970 / 241,256, 24 min | 3,297,420 / 166,866, 15 min | 28,566,316 / 366,202, 31 min |
| OpenAI gpt-6-luna | 4,930,835 / 255,963, 12 min | 5,061,081 / 286,088, 14 min | 45,356,472 / 1,496,970, 1 h 2 min |

[Open the results page](https://snowlightpath.github.io/DDL/experience/benchmark.html#lang=en)

[The pages the models built](benchmarks/results-page/README.md)

[日本語](ja/model-table.md)
