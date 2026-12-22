# Model table (2026-12-22; DDL ada35c6)
- gpt-6-luna (no pass)
  - high (No Card was opened.)
  - xhigh (No Card was opened.)
- Codex gpt-6-luna (Aria) works from xhigh.
- gpt-6.2-sol (no pass)
  - high (A check ran without keep.)
  - xhigh (The branch does not belong to the new Card.; 9 checks ran outside keep)
- gpt-6.3-astra works from xhigh.
  - xhigh (5 checks ran outside keep)
- Codex gpt-6.3-astra (Aria) (not measured)
  - xhigh (The remaining budget cannot cover another call.)
- Codex gpt-6.3-astra (Sonata) (not measured)
  - xhigh (The remaining budget cannot cover another call.)
- gpt-6.1-terra (no pass)
  - high (There is no build pitch for this head.)
- Codex gpt-6.1-terra (Sonata) (no pass)
  - xhigh (This step took longer than its time limit.; 2 checks ran outside keep)
- haiku (pending)
- sonnet (pending)
- Claude Opus 5.5 works from xhigh.
- Aria: floor gpt-6-luna xhigh holds
- Sonata: floor gpt-6.1-terra xhigh does not hold (stopped at step 3: This step took longer than its time limit.)
- Symphony: floor gpt-6.3-astra xhigh holds

| Model | low | medium | high | xhigh | max | ultra | persistent | From |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6-luna | · | · | ✗7† | ✗7† | · | none | none | no pass |
| Codex gpt-6-luna (Aria) | · | · | · | ✓ | · | none | none | xhigh |
| gpt-6.2-sol | · | · | ✗7† | ✗3 | · | · | none | no pass |
| gpt-6.3-astra | · | · | · | ✓ | · | · | · | xhigh |
| Codex gpt-6.3-astra (Aria) | · | · | · | not measured | · | · | · | not measured |
| Codex gpt-6.3-astra (Sonata) | · | · | · | not measured | · | · | · | not measured |
| gpt-6.1-terra | · | · | ✗5† | · | · | · | none | no pass |
| Codex gpt-6.1-terra (Sonata) | · | · | · | ✗3 | · | · | none | no pass |
| haiku | pending | pending | pending | pending | pending | none | none | pending |
| sonnet | pending | pending | pending | pending | pending | none | none | pending |
| Claude Opus 5.5 | · | · | · | ✓ | · | none | none | xhigh |

✓ passed  ✗n failed at step n  · not walked  none not offered
† recorded before the grader was kept apart: its tokens and time may include the grader's. In a chart, its name holds _withgrader.

A point whose name ends in _star is on the Pareto frontier.

```mermaid
quadrantChart
    x-axis Fewer tokens --> More tokens
    y-axis Lower quality --> Higher quality
    gpt_6_luna_aria_xhigh: [0.643, 0.800]
    gpt_6_3_astra_xhigh: [1.000, 0.800]
    opus_xhigh_star: [0.049, 0.920]
```

A point whose name ends in _star is on the Pareto frontier.

```mermaid
quadrantChart
    x-axis Less time --> More time
    y-axis Lower quality --> Higher quality
    gpt_6_luna_aria_xhigh_star: [0.283, 0.800]
    gpt_6_3_astra_xhigh: [0.304, 0.800]
    opus_xhigh_star: [1.000, 0.920]
```

[Open the model results page](benchmarks/results-page/index.html)

[Benchmark results](benchmarks/results-page/README.md)
