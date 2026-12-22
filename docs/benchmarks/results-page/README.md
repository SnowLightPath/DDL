# Model results

Works from: Codex gpt-6-luna (Aria) at xhigh, gpt-6.3-astra at xhigh, Claude Opus 5.5 at xhigh.

- Aria: floor gpt-6-luna xhigh holds
- Sonata: floor gpt-6.1-terra xhigh does not hold (stopped at step 3: This step took longer than its time limit.)
- Symphony: floor gpt-6.3-astra xhigh holds

```mermaid
quadrantChart
    x-axis Fewer tokens (log) --> More tokens (log)
    y-axis Lower quality --> Higher quality
    luna_aria_xhigh: [0.854, 0.800]
    astra_xhigh: [1.000, 0.800]
    opus_xhigh: [0.000, 0.920]
```

| Model | Lowest working effort | Quality | Tokens | Time | Corrections | Principal lines | Stops working at | Run |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| gpt-6-luna | — | — | — | not measured | — | — | xhigh | — |
| Codex gpt-6-luna (Aria) | xhigh | 80 | 5031340 | 12 min | 0 | 4 | not measured below | [run](runs/codex-gpt-6-luna-xhigh-aria/) |
| gpt-6.2-sol | — | — | — | not measured | — | — | xhigh | [run](runs/codex-gpt-6.2-sol-xhigh/) |
| gpt-6.3-astra | xhigh | 80 | 7827200 | 13 min | 0 | 0 | not measured below | [run](runs/codex-gpt-6.3-astra-xhigh/) |
| Codex gpt-6.3-astra (Aria) | — | — | — | not measured | — | — | not observed | [run](runs/codex-gpt-6.3-astra-xhigh-aria/) |
| Codex gpt-6.3-astra (Sonata) | — | — | — | not measured | — | — | not observed | [run](runs/codex-gpt-6.3-astra-xhigh-sonata/) |
| gpt-6.1-terra | — | — | — | not measured | — | — | high | [run](runs/codex-gpt-6.1-terra-high/) |
| Codex gpt-6.1-terra (Sonata) | — | — | — | not measured | — | — | xhigh | [run](runs/codex-gpt-6.1-terra-xhigh-sonata/) |
| haiku | — | — | — | not measured | — | — | not observed | — |
| sonnet | — | — | — | not measured | — | — | not observed | — |
| Claude Opus 5.5 | xhigh | 92 | 380000 | 45 min | 3 | — | not measured below | — |

† recorded before the grader was kept apart: its tokens and time may include the grader's. In a chart, its name holds _withgrader.

## Pages the models built

Each page is shown as the model built it, broken or not.

- Codex gpt-6-luna (Aria) xhigh (passed): [page](runs/codex-gpt-6-luna-xhigh-aria/index.html)
- gpt-6.1-terra high (stopped at step 5): [page](runs/codex-gpt-6.1-terra-high/index.html)
- Codex gpt-6.1-terra (Sonata) xhigh (stopped at step 3): [page](runs/codex-gpt-6.1-terra-xhigh-sonata/index.html)
- gpt-6.2-sol xhigh (stopped at step 3): [page](runs/codex-gpt-6.2-sol-xhigh/index.html)
- gpt-6.3-astra xhigh (passed): [page](runs/codex-gpt-6.3-astra-xhigh/index.html)
- Codex gpt-6.3-astra (Aria) xhigh (stopped at step 3): [page](runs/codex-gpt-6.3-astra-xhigh-aria/index.html)
- Codex gpt-6.3-astra (Sonata) xhigh (stopped at step 5): [page](runs/codex-gpt-6.3-astra-xhigh-sonata/index.html)

[Results page](index.html)

[日本語](README.ja.md)

