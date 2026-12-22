# モデル結果

動作するモデル: Codex gpt-6-luna (Aria) は xhigh から、gpt-6.3-astra は xhigh から、Claude Opus 5.5 は xhigh から。

- Aria: 下限 gpt-6-luna xhigh は保たれています
- Sonata: 下限 gpt-6.1-terra xhigh は保たれていません（ステップ 3 で止まった: This step took longer than its time limit.）
- Symphony: 下限 gpt-6.3-astra xhigh は保たれています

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

† 採点したモデルを分ける前の記録で、トークンと時間にその分が入っていることがあります。図では名前に _withgrader が付きます。

## モデルが作ったページ

どれも作られたままで、表示が壊れていても載せています。

- Codex gpt-6-luna (Aria) xhigh（通った）: [ページ](runs/codex-gpt-6-luna-xhigh-aria/index.html)
- gpt-6.1-terra high（ステップ 5 で止まった）: [ページ](runs/codex-gpt-6.1-terra-high/index.html)
- Codex gpt-6.1-terra (Sonata) xhigh（ステップ 3 で止まった）: [ページ](runs/codex-gpt-6.1-terra-xhigh-sonata/index.html)
- gpt-6.2-sol xhigh（ステップ 3 で止まった）: [ページ](runs/codex-gpt-6.2-sol-xhigh/index.html)
- gpt-6.3-astra xhigh（通った）: [ページ](runs/codex-gpt-6.3-astra-xhigh/index.html)
- Codex gpt-6.3-astra (Aria) xhigh（ステップ 3 で止まった）: [ページ](runs/codex-gpt-6.3-astra-xhigh-aria/index.html)
- Codex gpt-6.3-astra (Sonata) xhigh（ステップ 5 で止まった）: [ページ](runs/codex-gpt-6.3-astra-xhigh-sonata/index.html)

[結果ページ](index.html)

[English](README.md)

