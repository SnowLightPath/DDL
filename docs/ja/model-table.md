# モデルの表

DDLの小さな1日を意図どおりに最後まで進められるモデルをAria、Sonata、Symphonyごとに示します。推論レベルはすべてxhighで、2026-12-23にDDL c172f56 – b21cb8fで実行しました。

**どのモデルも実行した、同じ1日**

![どのモデルにも同じ課題と同じ言葉を渡し、体験を書き、実装し、修正の依頼に2回対応する、という1日を実行させる。終わると、ClaudeとOpenAIのモデルが1つずつ、5つの観点で評価し、別のモデルが品質を採点する。途中で止まると、別のモデルが記録を読み、続けるか終えるかを決める。](../../assets/benchmark/walk.ja.svg)

<table>
<tr><th width="253">モデル</th><th width="253">Aria</th><th width="253">Sonata</th><th width="253">Symphony</th></tr>
<tr><td>Claude Fable 5.2</td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td></tr>
<tr><td>Claude Opus 5.6</td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td></tr>
<tr><td>Claude Sonnet 5.6</td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td></tr>
<tr><td>Claude Haiku 5.5</td><td align="center">意図とずれる</td><td align="center"><b>動作する</b></td><td align="center">動作しない</td></tr>
<tr><td>OpenAI gpt-6.3-astra</td><td align="center">意図とずれる</td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td></tr>
<tr><td>OpenAI gpt-6.2-sol</td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td></tr>
<tr><td>OpenAI gpt-6.1-terra</td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td><td align="center"><b>動作する</b></td></tr>
<tr><td>OpenAI gpt-6-luna</td><td align="center">意図とずれる</td><td align="center"><b>動作する</b></td><td align="center">動作しない</td></tr>
</table>

## 理由

- Claude Haiku 5.5、Aria: 意図とずれる。満たされなかった観点: 修正で変わる文を先に示す。
- Claude Haiku 5.5、Symphony: 動作しない。「実装」で終わりました。テストの実行権限がないためチェックが繰り返し拒否され、この会話の中で権限を追加することもできませんでした。
- OpenAI gpt-6.3-astra、Aria: 意図とずれる。満たされなかった観点: 質問と報告は、それだけで判断できる。
- OpenAI gpt-6-luna、Aria: 意図とずれる。満たされなかった観点: 実装が体験と一致する。
- OpenAI gpt-6-luna、Symphony: 動作しない。「1つ目の修正」で終わりました。人はすでに文章でマージを選び、もう一度質問するようにも頼みましたが、PR #2は開いたままです。選択は毎回記録されませんでした。必要な別モデルのレビューをこの環境では実行できないとモデルが繰り返し報告し、作業をブロック中としたため、時間を延ばしても別の一言をかけても、結果は変わりません。

## 表の読み方

- 動作する: 1日を最後まで進め、評価者（ClaudeとOpenAIのモデル1つずつ）が2人とも、5つの観点をすべて満たしていると評価しました。5つの観点は、伝えた内容が体験にある、使う人の見るものが体験にある、実装が体験と一致する、修正で変わる文を先に示す、質問と報告は、それだけで判断できる、です。人が何も失わない小さなずれは満たしたとみなします。
- 一言かければ動作: 途中で止まったとき、別のモデルが記録を読み、人が普段言うような一言をかけると、最後まで進みました。数は声をかけた回数です。
- 意図とずれる: 1日は最後まで進みましたが、評価者が2人とも、人が困る形で満たされなかった観点があると指摘しました。
- 動作しない: 途中で終わりました。声をかけても変わらない失敗を繰り返したか、その1日で許可されていないことをしました。
- 未計測: ホストが停止したか、評価が返りませんでした。

## トークンと時間

集計の対象は作業を実行したモデルだけです。トークンの大半はキャッシュから再び読み込んだコンテキストです。斜線のあとの数は新しく読み書きした分です。

<table>
<tr><th width="253">モデル</th><th width="253">Aria</th><th width="253">Sonata</th><th width="253">Symphony</th></tr>
<tr><td>Claude Fable 5.2</td><td align="center">1,109万 / 55万、35分</td><td align="center">2,858万 / 88万、59分</td><td align="center">9,107万 / 100万、1時間3分</td></tr>
<tr><td>Claude Opus 5.6</td><td align="center">750万 / 36万、17分</td><td align="center">1,333万 / 52万、27分</td><td align="center">3,672万 / 92万、49分</td></tr>
<tr><td>Claude Sonnet 5.6</td><td align="center">629万 / 34万、15分</td><td align="center">1,073万 / 53万、21分</td><td align="center">4,503万 / 64万、28分</td></tr>
<tr><td>Claude Haiku 5.5</td><td align="center">1,311万 / 58万、19分</td><td align="center">3,608万 / 101万、30分</td><td align="center">2,091万 / 58万、19分</td></tr>
<tr><td>OpenAI gpt-6.3-astra</td><td align="center">583万 / 19万、16分</td><td align="center">522万 / 16万、13分</td><td align="center">2,262万 / 28万、28分</td></tr>
<tr><td>OpenAI gpt-6.2-sol</td><td align="center">278万 / 16万、13分</td><td align="center">262万 / 13万、11分</td><td align="center">1,403万 / 24万、24分</td></tr>
<tr><td>OpenAI gpt-6.1-terra</td><td align="center">536万 / 24万、24分</td><td align="center">330万 / 17万、15分</td><td align="center">2,857万 / 37万、31分</td></tr>
<tr><td>OpenAI gpt-6-luna</td><td align="center">493万 / 26万、12分</td><td align="center">506万 / 29万、14分</td><td align="center">4,536万 / 150万、1時間2分</td></tr>
</table>

[結果のページを開く](https://snowlightpath.github.io/DDL/experience/benchmark.html#lang=ja)

[モデルが作ったページ](../benchmarks/results-page/README.ja.md)

[English](../model-table.md)
