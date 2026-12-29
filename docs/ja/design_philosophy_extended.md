# Design-Doc Loop: 詳細ガイド

Design-Doc Loop（DDL）は人間とAIが一緒に、より良い体験を形づくっていくための方法です。コアは1つのループであり、体験したいことを言葉にして先に書き（Draft）、言葉から形にし（Realize）、使って分かったことと形が語ることを言葉に戻します（Reflect）。これを繰り返して、体験を育てていきます。AIのコーディングツールは独自のメモリを持つようになりましたが、ツールが記憶した内容は人間が合意した内容とは限りません。DDLでは合意した体験だけを共有のデザインに残し、次の会話もそこから始めます。このガイドではこの考え方の背景にある研究、それぞれとの違い、実現する仕組み、プロジェクトでの使い方を説明します。

![6つの流れを行に、1960年代から2026年までの年代を列にして、文献を配置した地図。流れは上から、改善の仕方を改善する、記憶を外に置く、作る前に書く、人間に確認する、並列に進める、AIに開発を任せる。改善の仕方を改善する流れは1962年のEngelbartから、並列に進める流れは1966年のGrahamから始まり、AIに開発を任せる流れの文献は2025年からの2年間に集中している。右端の列はDDLがそれぞれの流れから受け継いだ考え方を示す。](../../assets/philosophy/map.ja.svg)

行は研究の6つの流れ、列は年代で、右端の列はその流れからDDLが受け継いだ考え方です。

ブラウザで開く[DDLの考え方のページ](https://snowlightpath.github.io/DDL/experience/philosophy.html#lang=ja)では、図を操作しながら§1〜§6の主な内容を読めます。状態モデル、デザインとコードの整合性、1日の流れとTurnの詳しい説明は、このガイドにあります。

日々の利用は[基本ガイド](./design_philosophy.md)、または[Claude](../../hosts/claude/README.md)と[Codex](../../hosts/codex/README.md)の導入ガイドから始めてください。

[English](../en/design_philosophy_extended.md) · **日本語**

## 読み方

最初から順に読むと、1つのつながった説明として理解できます。まず研究の地図でDDLの位置づけを示し（§1）、6つの流れを1つずつ原典の言葉で紹介し（§2）、GitHubが提供する類似の仕組みと比べます（§3）。続いて、考え方がルールと仕組みになるまで（§4）、全体が1つのシステムとしてどう働くか（§5）、根拠の強さ（§6）を説明します。最後に、使い方、採用の判断、効果の測定、実装、成果物を取り上げます（§7〜§11）。どのセクションも単独で読めるので、次の表から必要な箇所を探すこともできます。

| 知りたいこと | セクション |
|---|---|
| DDLは研究の中でどこに位置づけられるか | [§1 60年の研究の中のDDL](#1-60年の研究の中のddl) |
| 改善の仕方を改善するという考え方はどこから来たか | [2.1 改善の仕方を改善する](#21-改善の仕方を改善する) |
| デザインがなぜ共有の記憶になるか | [2.2 記憶を外に置く](#22-記憶を外に置く) |
| 仕様、契約、テスト、提案、ピッチとは何が違うか | [2.3 作る前に書く](#23-作る前に書く) |
| いつ人間に確認し、いつ確認しないか | [2.4 人間に確認する](#24-人間に確認する) |
| ワーカーをいくつ並列で動かし、誰が検証するか | [2.5 並列に進める](#25-並列に進める) |
| 仕様駆動開発、AI-DLC、ハーネスエンジニアリングとは何が違うか | [2.6 AIに開発を任せる](#26-aiに開発を任せる) |
| モデルが何をいつ読み込むか | [2.6 コンテキストエンジニアリング](#コンテキストエンジニアリング) |
| ハーネスがどのルールを強制するか | [2.6 指示と仕組み](#指示と仕組み) |
| Spec KitやCopilotとはどこが共通し、どこが違うか | [§3 GitHubが提供するものとDDL](#3-githubが提供するものとddl) |
| 1つの考え方がどのルール、仕組み、指標になるか | [4.1 8つの考え方](#41-8つの考え方) |
| 状態とチェックの体系、避けるべき進め方 | [§4 考え方から仕組みへ](#4-考え方から仕組みへ) |
| プロジェクトの1日はどう進むか | [5.4 1日とTurn](#54-1日とturn) |
| 根拠はどの程度強いか | [§6 根拠の限界](#6-根拠の限界) |
| 具体例を見る | [§7 実践例](#7-実践例) |
| 導入するかどうかを決める | [§8 導入の判断基準](#8-導入の判断基準) |
| 効果を測る | [§9 指標](#9-指標) |
| 実装の方法を選ぶ | [§10 実装の選択肢](#10-実装の選択肢) |
| 成果物とそのライフサイクルを知る | [§11 成果物とライフサイクル](#11-成果物とライフサイクル) |

研究の引用は日本語訳、原文、出典の順に示します。引用文と数値は2026年12月23日に原典と照合し、原典を確認できなかったものはその旨を記しています。文献は§2の各セクションの末尾にある「この流れの文献」に、主張、DDLが受け継いだ点、根拠の種類、確認日とあわせてまとめています。

## §1 60年の研究の中のDDL

DDLを構成する要素の多くはDDLより前からあるものです。記憶を外に置く考え方は認知の理論から、作る前に書く習慣はソフトウェア開発の方法論から、質問を減らす工夫は人間と自動化の研究から、並列に進める方法は計算機科学から来ています。2025年からの2年間でAIに開発を任せる方法が数多く登場しました。そして、改善の仕方そのものを改善するという考え方は1962年のEngelbartにさかのぼります。

DDLはこの6つの流れが合流するところにあり、それぞれから1つずつ考え方を受け継いでいます。

DDLの進め方は3つあります。Ariaで使うのはデザインだけで、Gitもゲートも使いません。Sonataでは履歴ファイルとゲートを使い、記録は1つのコミットです。Card、PR、ピッチ、Turn、Watchを使うのはSymphonyです。特に断りがない限り、このガイドで紹介する仕組みはSymphonyのものです。

### 1.1 研究の地図

冒頭の地図は文献を6つの流れと年代に沿って配置したものです。各文献の主張とDDLとの違いは次の表からリンクしている各セクションで説明します。

| 流れ | 扱う研究 | DDLが受け継いだ考え方 | セクション |
|---|---|---|---|
| 改善の仕方を改善する | ブートストラップ、自己改善 | DDL自体をDDLで開発し、フィールドでの使われ方をもとに自身のワークフローを修正する | [2.1](#21-改善の仕方を改善する) |
| 記憶を外に置く | 認知の理論 | デザインを、人間が是認した共有の記憶にする | [2.2](#22-記憶を外に置く) |
| 作る前に書く | 説明、契約、テスト、提案、ピッチ | 体験を先に書いてCardで提案し、できあがってからPRで承認を求める | [2.3](#23-作る前に書く) |
| 人間に確認する | 期待効用、自動化の水準、割り込み | Principalが決めることだけを聞けるように、操作の種類ごとに確認の方法を決める。人間の注意深さには頼らない | [2.4](#24-人間に確認する) |
| 並列に進める | スケジューリング、エージェントのチーム | Principalが戻ったときに使えるものを用意しておくために、逐次処理の部分を減らし、実装担当を少数に保ち、検証を実装担当から切り離す | [2.5](#25-並列に進める) |
| AIに開発を任せる | 仕様、ハーネス、コンテキスト | 人間が合意した内容だけを次のセッションに引き継ぐ | [2.6](#26-aiに開発を任せる) |

### 1.2 現在の主な方法との違い

2025年から2026年にかけて、場当たり的になりやすいAIコーディングに構造を与える方法が3つの分野から登場しました。プロダクト開発からは仕様駆動開発（SDD）、エンタープライズ開発からはAI-DLC、モデルを取り巻く環境を整える分野からはハーネスエンジニアリングです。どれもセッションが終わったあとに何かを残しますが、残すものが違います。

**セッションをまたいで残るものと、それを書く人**

![4つの方法がセッションをまたいで残すもの。仕様駆動開発は仕様を残し、エージェントがドラフトを書いて人間が見直す。AI-DLCは意図、ストーリー、設計、テスト計画を残し、AIが作って人間が検証する。ハーネスエンジニアリングは進捗ファイル、機能リスト、Gitの履歴を残し、エージェントが書く。DDLは人間が合意したデザインだけを残す。](../../assets/philosophy/sessions.ja.svg)

どの方法もセッションが終わったあとに何かを残しますが、誰が書き、誰が承認したかが違います。共有のデザインに残すのは人間が合意した内容だけで、どの会話もそこから始まります。

ハーネスのメモリとデザインは互いに補い合うもので、どちらかがもう一方の代わりになるわけではありません。エージェントの進捗はデザインに書かず、確定事項をエージェントのメモリだけに残すこともしません。

3つの方法が何を残し、誰が書き、作ったあとどう扱うかは、[2.6](#26-aiに開発を任せる)でくわしく比べます。

## §2 6つの流れ

ここからは流れを1つずつ見ていきます。各セクションでは研究の主張を原典の言葉で引用し、DDLでの取り入れ方と実現する仕組みを並べます。そのうえでDDLとの違いと限界を述べ、最後に文献の表を載せます。

### 2.1 改善の仕方を改善する

#### Engelbartのブートストラップ

Douglas Engelbartはマウスを考案した人として知られています。最初の試作機は1964年の秋に作られ、特許（X-Y position indicator for a display system）は1967年に出願され、1970年に成立しました。ただし、マウスは彼の研究計画から生まれたツールの1つにすぎません。計画の主題は人間の知性の拡張で、それを進める方法がブートストラップでした。

1962年の報告書は知性の拡張を次のように定義しています。

> 「人間の知性を拡張する」とは、人間が複雑な問題状況に取り組み、自分の必要に応じた理解を得て、問題の解決策を導き出す能力を高めることである。
>
> By "augmenting human intellect" we mean increasing the capability of a man to approach a complex problem situation, to gain comprehension to suit his particular needs, and to derive solutions to problems.
>
> （[Engelbart, Augmenting Human Intellect: A Conceptual Framework, 1962](https://dougengelbart.org/content/view/138/)）

拡張の対象はツールではなく、言語、ツール、方法を使い、その使い方を身につけた人間というシステム全体です。彼はこのシステムをH-LAM/T（Human using Language, Artifacts, Methodology, in which he is Trained）と呼びました。さらに、研究の成果を自分たちの仕事の手段に戻すという性質を研究計画そのものに組み込みました。

> 優れた研究成果をフィードバックし、研究者自身が仕事を進めるための手段を改善する。
>
> the feeding back of positive research results to improve the means by which the researchers themselves can pursue their work
>
> （[Engelbart, Augmenting Human Intellect: A Conceptual Framework, 1962](https://dougengelbart.org/content/view/138/)）

1968年、彼の研究室はこの役割を担うグループを「bootstrap」グループと呼びました。研究するグループがそのまま実験の対象でもありました。

> この「bootstrap」グループには、自分たちの任務をより効果的に果たすためのツールと技法を開発するという、興味深い（再帰的な）任務がある。
>
> This "bootstrap" group has the interesting (recursive) assignment of developing tools and techniques to make it more effective at carrying out its assignment.
>
> （[Engelbart & English, A Research Center for Augmenting Human Intellect, 1968](https://dougengelbart.org/content/view/140/)）

1990年代に入ると、彼はこの考え方を組織に広げ、仕事を3つの活動に分けました。Aは製品の研究開発、製造、販売などの中核の仕事、BはAを改善する仕事、CはBを改善する仕事です。

> Bの能力を高める投資は、その後Aの能力が向上する速度を高める。Cの能力を高める投資は、改善の速度そのものが向上する速度を高める。
>
> An investment that boosts the B Capability boosts the subsequent rate by which the A Capability increases. And an investment that boosts the C Capability boosts the rate at which the rate of improvement can increase.
>
> （[Engelbart, Toward High-Performance Organizations: A Strategic Role for Groupware, 1992](https://dougengelbart.org/content/view/116)）

BとCの成果の一部は対象となる活動だけでなく自分たちの活動にも役立つ、と彼は想定しました。Cが生み出す知識労働の能力はA、B、そしてC自身も高めます。そのため、彼はここを最もてこの効果が大きいところと考え、ブートストラップという言葉が自分の枠組みにしっかりと結びついたのはここだと書いています。

**Engelbartの3つの活動と、DDLでの対応**

![左はEngelbartの3つの活動。Aは中核の仕事、BはAを改善する仕事、CはBを改善する仕事。CがBを、BがAを高め、BとCの成果の一部は自分たちの活動にも役立つと想定されている。右はDDLでの対応。Aはプロジェクトが製品を作り、使いながら修正する仕事、Bはプロジェクトの進め方が良くなること、CはDDLが進め方を修正する方法そのものを修正すること。フィールドの会話の記録とField noteがCに戻り、DDLはDDLで開発する。](../../assets/philosophy/activities.ja.svg)

左は1992年の論文の図に沿ったもので、右はそれをDDLに当てはめたものです。Engelbartの図になくDDLにあるのはフィールドから戻る線で、DDLのCの活動は実際に使われた記録を読むことから始まります。

#### Engelbartの言葉とDDLでの取り入れ方

DDLではEngelbartの考え方を次のように取り入れています。「実現する仕組み」には、仕組みと、指示として守るルールを書きました。

| Engelbartの言葉 | DDLでの取り入れ方 | 実現する仕組み |
|---|---|---|
| 作る人が、最初のユーザーである<br>Thus the research group is also the subject group in the experiment.（1968） | DDLはDDLで開発し、その開発もDDLで動くプロジェクトの1つです | このリポジトリのコマンドは自身のソースからビルドしたコピーで動作します。反映した時点で、修正はまずDDL自身に適用されます |
| Cの活動は、組織の最初の試験拠点として機能すべきである<br>The C Activity should operate as the first pilot outpost of the organization（1991） | 修正はまずDDL自身が使い、その後、リリースを通じてすべてのプロジェクトに提供します | リリースはPrincipalの指示で始まる1回の確認です。DDLを開発しているマシン以外では、プロジェクトの会話が受け取るDDLはリリース済みのバージョンだけです |
| 組織がCの水準で集まると、扱うのは基本的で共通の課題になる<br>The C Activity of each would be much less involved in proprietary issues, and much more in basic, generic matters.（1992） | DDLのWatchはこのマシン上の指定されたDDLプロジェクトの会話（オプトアウトの行があるものを除く）と公開のIssueを読み、DDLのルールか仕組みに結び付けられる不具合だけをCardにします。ユーザーはField noteを送れます | DDLのWatchがCardを作成する前に、対象としているほかのプロジェクトの名前、リポジトリ、決まった形式のパス、会話の長い一節と一致する内容が含まれていないかをゲートがスキャンし、見つかれば拒否します。プロジェクトの内容をすべて検出できると保証するものではありません |
| 学んだことを、知識の成果物に統合し続ける<br>Lessons learned, as well as intelligence and dialog, must be constantly analyzed, digested, and integrated into the knowledge products throughout the life cycle of the project.（1992） | 実装で分かったことは作業を完了するときにデザインに反映します。修正した問題は作業を完了するときにSentinelで検証できるようにし、逆方向の指摘が続いた箇所にはRulingを書きます | 作業はCloseの各ステップ（reflect、ICE、docs、resonate、validate）を経て完了します。Sentinelはバージョンを反映する前のTurn gateのチェックに含め、毎回実行するルールです |
| 人間の側とツールの側を、ともに進化させる<br>we need to give explicit attention to the co-evolution of the Tool System and the Human System.（1992） | ルールは指示に書き、機械的にチェックできる部分は仕組みが強制します。方法と言葉（プロトコル、コマンド、DDLの用語）とツール（ゲート、チェック）は切り離さずに育てます | 同じソースツリーから1回のビルドでルールの本文とゲートを両方のホストの配置に出力し、同じバージョンとして提供します |
| 成果物は「改善の仕事をより良くする方法」のハンドブックで、その顧客はBとC自身である<br>dynamic electronic handbooks on "how to be better at your improvement tasks,"（1992） | DDLが配布するのはプロトコルとコマンドで、受け取るのはDDLで動くプロジェクトとDDL自身です | 公開版でプロトコル、コマンド、ゲートをまとめて提供します |

#### DDLとの違い

EngelbartのCの活動は組織の仕事で、人が集まって続ける取り組みでした。DDLのCの活動はDDL自身がフィールドでの使われ方をもとに繰り返すループです。Watchが会話の記録を読み、Cardを作成し、修正が新しいバージョンとして戻ります。ただし、このループが人間の判断を省略することはありません。Principalが伝えた小さな修正を除き、どの変更もPrincipalが判断するピッチを経てmainに入ります。

自分自身を書き換える仕組みはほかにもあります。Darwin Gödel Machineは自身のコードを書き換え、変更のたびにコーディングのベンチマークで検証します。論文はサンドボックスと人間による監督を安全策として挙げていますが、変更ごとに人間が判断するとは書いていません。DDLが書き換えるのはワークフローで、根拠はベンチマークではなく実際の使用です。RustのCraterはエコシステムの多数のクレートをビルドしてテストを実行し、2つのバージョンのコンパイラで結果を比べます。一方、DDLのWatchが読むのはコードやテストではなく、人間とAIの会話の記録です。

「ブートストラップ」は自己改善なら何にでも使える言葉ではありません。Engelbartの研究所によれば、そう呼べるのは自分たちが作ったもので自分たちの仕事を良くできるチームだけです。DDLが作っているのは、より良い体験を形づくっていくための方法です。そしてDDL自身もその方法で作られ、改善されています。この意味で、DDLの取り組みはブートストラップと呼べます。

#### DDL独自の2つの考え方

1つ目は同じ構成が2つの階層で重なっていることです。どのプロジェクトにもPrincipal、会話、非公開のソースリポジトリ、公開版、フィールドがあり、自分のフィールドで分かったことをもとに製品を修正します。DDLもその1つで、DDLのフィールドはDDLで動くプロジェクトの会話とユーザーが選んで送るField noteです。2つ目はDDLが結果だけでなく進め方も修正することです。上の階層での指摘によって変わるのは問題が現れた1つの成果物ではなく、すべてのプロジェクトが受け取るルールやゲートです。

進め方の修正はいつも同じ3つの形のどれかになります。修正した問題は作業を完了するときにSentinelで検証できるようにします。同じ指摘がまたあれば、同じCardを再オープンします。2回続けてImpact reviewが同じ箇所で逆方向の指摘をした場合は、欠けていた基準をRulingとして書きます。多くのプロジェクトでうまく働かないルールはDDL自身のCardになります（[5.4](#54-1日とturn)）。

<details>
<summary>この流れの文献</summary>

<!-- works: boot -->

<table>
<tr><th width="263">研究</th><th width="314">主張</th><th width="303">DDLが受け継いだ点、DDLとの違い</th><th width="132">根拠の種類、確認日</th></tr>
<tr><td><b>Engelbart</b> 1962<br><a href="https://dougengelbart.org/content/view/138/">Engelbart, D. C. (1962). Augmenting Human Intellect: A Conceptual Framework. SRI Summary Report AFOSR-3223.</a></td><td>知性の拡張とは、複雑な問題に取り組み、理解し、解決策を導く人間の能力を高めることである。拡張の対象は言語、ツール、方法を使い、その使い方の訓練を受けた人間というシステム（H-LAM/T）の全体である。研究の成果は研究者自身が仕事を進める手段に還元する。</td><td>人間、design.md、AIを1つのシステムとしてデザインする。DDLが生み出したものはまずDDL自身の開発に生かす。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Engelbart &amp; English</b> 1968<br><a href="https://dougengelbart.org/content/view/140/">Engelbart, D. C., &amp; English, W. K. (1968). A Research Center for Augmenting Human Intellect. AFIPS Fall Joint Computer Conference.</a></td><td>自分たちの仕事をより効果的にするツールや手法を自ら開発するグループを「bootstrap」グループと呼んだ。研究するグループ自身が実験の対象でもある。</td><td>DDLはDDLで開発する。このリポジトリのコマンドはリポジトリ自身のソースからビルドしたコピーで動作する。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Engelbart &amp; Engelbart</b> 1991<br><a href="http://dougengelbart.org/pubs/augment-132803-Bootstrapping.html">Engelbart, D. C., &amp; Engelbart, C. (1991). Bootstrapping Organizations Into the 21st Century: A Strategic Framework. Bootstrap Institute.</a></td><td>基礎的な知識労働の能力を高めると、仕事をする能力と改善する能力が同時に高まる。これをブートストラップのレバレッジと呼んだ。Cの活動は組織の最初の前哨として機能すべきである。</td><td>修正はまずDDL自身が使い、その後、リリースを通じてすべてのプロジェクトに提供される。<br><b>DDLとの違い:</b> EngelbartのCの活動は組織が行う仕事だが、DDLではツール自身がフィールドを対象に繰り返すループである。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Engelbart</b> 1992<br><a href="https://dougengelbart.org/content/view/116">Engelbart, D. C. (1992). Toward High-Performance Organizations: A Strategic Role for Groupware. GroupWare '92 Proceedings, Morgan Kaufmann.</a></td><td>仕事を中核の仕事（A）、Aを改善する仕事（B）、Bを改善する仕事（C）に分ける。Bに投資するとAの能力が高まるペースが上がり、Cに投資すると改善が加速する度合いが高まる。BとCの成果の一部は自分の活動にも生かせると想定する。人間の側とツールの側はともに進化させる。多くの組織がCのレベルで集まれば、個別の課題ではなく、共通の基本的な課題に取り組める。</td><td>DDLのWatchはこのマシンにある指定したDDLのプロジェクトの会話（除外を指定する行があるものを除く）と公開のIssueを読み、ワークフロー自体を修正するCardを作成する。ルール（指示）と仕組み（ゲート）は同じバージョンで一緒に変更する。DDLのCardにプロジェクトの内容を書かないことはルールで定め、ゲートのスキャンで補助する。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Crater（Rust）</b><br><a href="https://github.com/rust-lang/crater">Crater. rust-lang/crater. The Rust project.</a></td><td>Rustのエコシステムにある多数のクレートをビルドしてテストを実行し、2つのバージョンのコンパイラで結果を比較する。ツールの側から利用者の状況を広く見る。</td><td>DDLのWatchも1つのプロジェクトの外まで見る。<br><b>DDLとの違い:</b> 読むのはコードとテストではなく、人とAIの会話の記録である。DDLのWatchが作成するCardにプロジェクトの内容を書かないことはルールで定め、ゲートのスキャンで補助する。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Zhang et al.</b> 2025<br><a href="https://arxiv.org/abs/2505.22954">Zhang, Hu, Lu, Lange &amp; Clune (2025). Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents. arXiv:2505.22954.</a></td><td>自分のコードを書き換え、変更のたびにコーディングのベンチマークで評価し、作成したエージェントをアーカイブに残す。論文は安全策としてサンドボックスと人間による監視を挙げているが、変更ごとに人間が判断するとは書いていない。</td><td>DDLも自分自身を書き換える。<br><b>DDLとの違い:</b> 書き換えるのはワークフローで、根拠はベンチマークではなく実際の使用である。Principalが伝えた小さな修正を除き、どの変更もPrincipalが判断するピッチを通る。</td><td>査読前の論文<br>2026-12-23</td></tr>
<tr><td><b>Dreaming、学習する自動化</b> 2026<br><a href="https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-dreaming">GitHub Docs. About GitHub Copilot Dreaming.</a><br><a href="https://github.blog/changelog/2026-10-28-copilot-automations-now-learn-from-outcomes-and-self-improve">GitHub (2026). Copilot automations now learn from outcomes and self-improve. GitHub Changelog.</a></td><td>Dreamingは記憶を承認なしで整理し、指示やスキルのファイルへの変更はPRとして提案する。自動化は結果から学習して自分のプロンプトの改善を提案し、どの変更も人間が確認してから適用される。</td><td>Principalが伝えた小さな修正を除き、ワークフローのどの変更もPrincipalが判断するピッチを通る。<br><b>DDLとの違い:</b> 読み取るのは1人、または1つのリポジトリでの使われ方である。DDLのWatchはこのマシンにある指定したDDLのプロジェクトの会話（除外を指定する行があるものを除く）と公開のIssueを読み、DDL自身のCardにする。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.2 記憶を外に置く

DDLがデザインを「共有の記憶」と呼ぶ背景には3つの理論があります。心は外部のツールにまで広がりうるという哲学の議論、暗黙知と言葉にした知識が相互に変換されるという経営学のモデル、そして、認知の単位を個人から、チームとツールからなるシステムへ移した認知科学の研究です。

#### Ottoのノート

1998年、ClarkとChalmersは環境が認知プロセスで能動的な役割を果たすという立場（active externalism）を提唱しました。人間が外部のものと双方向に結びつくと、全体が1つの認知システムになるという主張です。

> 人間という有機体が外部の存在と双方向の相互作用で結びつき、それ自体を認知システムと見なせる、結合したシステムを作り出す。
>
> the human organism is linked with an external entity in a two-way interaction, creating a coupled system that can be seen as a cognitive system in its own right.
>
> （[Clark & Chalmers, The Extended Mind, 1998](https://consc.net/papers/extended.html)）

論文の中心は2人の人物が登場する思考実験です。Ingaは美術館の展覧会の話を聞き、美術館が53丁目にあることを思い出して、歩いて向かいます。アルツハイマー病のOttoは新しく知ったことをノートに書いており、ノートで調べて、同じ場所へ歩いて向かいます。2人の違いは情報が頭の中にあるか、ノートにあるかだけです。

> Ottoにとって、ノートは、通常は生物学的な記憶が果たす役割を担っている。
>
> For Otto, his notebook plays the role usually played by a biological memory.
>
> （[Clark & Chalmers, The Extended Mind, 1998](https://consc.net/papers/extended.html)）

論文によれば、ノートがOttoの信念の一部と見なされるのは4つの特徴がそろっているときです。DDLではこの4つを共有のデザインが満たすべき要件と捉えています。

**Ottoのノートの4つの特徴と、デザイン、ハーネスのメモリ**

<table>
<tr><th width="204">論文が挙げる特徴</th><th width="202">Ottoのノート</th><th width="202">デザイン</th><th width="202">デザインでそれを支える仕組み</th><th width="202">ハーネスのメモリ</th></tr>
<tr><td>1　生活の中に常にある<br>the notebook is a constant in Otto's life</td><td>必要な場面でノートを見ずに行動することはほとんどありません</td><td>デザインのセクションに関わる作業の前に、そのセクションを原文で読みます</td><td>各セクションの行番号を示すアウトラインを会話の開始時から読み込みます</td><td>セッション開始時に読み込まれるので、当てはまります</td></tr>
<tr><td>2　手間なく直接使える<br>directly available without difficulty</td><td>いつも持ち歩いていて、すぐに調べられます</td><td>リポジトリにあり、どのセッション、どのエージェント、どのハーネスからも同じファイルとして読めます</td><td>起動時に、ゲートがデザインから作成したアウトラインをClaude Codeでは指示ファイルの1行で、Codexではフックで読み込みます</td><td>そのハーネスの中では当てはまります。同じ会社の製品間で共有されるものもありますが、他社のハーネスからは参照できません</td></tr>
<tr><td>3　取り出した情報を自動的に是認する<br>he automatically endorses it</td><td>書いてある内容をそのまま受け入れます</td><td>確定事項に従って実装します。コマンドの引数が確定事項と食い違う場合は、デザインを優先します</td><td>食い違いを見つけたコマンドは停止し、人間に選択を求めます</td><td>エージェントにとっては当てはまります</td></tr>
<tr><td>4　過去に意識的に是認していて、その結果としてそこにある<br>consciously endorsed at some point in the past, and indeed is there as a consequence of this endorsement</td><td>自分で確認し、自分で書いたものです</td><td>人間が合意した内容だけがあります。ドラフトがmainのデザインに入るのは、人間が全文を見て合意したあとです。非公開のGitHubリポジトリを使う場合、ドラフトはCardのブランチに置き、合意した体験の文をCardに残します</td><td>承認の証明になるのは見せた内容と人間自身の言葉や選択で、AIが書いた文章は承認になりません</td><td>書くのはエージェントなので、人間にとっては多くの場合当てはまりません。保存時に承認を求める製品もありますが、求めない場面が残ります</td></tr>
</table>

4つ目の特徴は信念の基準として議論の余地がある、と論文自身も述べています。Clarkは2008年の著書で基準を3つ挙げました。基準としては強すぎるように見えるものの、外すと傾向的な信念が際限なく増えてしまうとして、4つ目の過去の是認については判断を保留しています（二次資料による）。DDLはこの4つ目を最も重視します。エージェントが書いた記録を人間が合意した内容として扱えるのは、人間が是認した場合だけだからです。これは論文の結論ではなく、DDLの主張です。

論文は心が他者にまで広がる場合にも触れ、そこで重要なのは高い信頼、依存、利用しやすさだと述べています。DDLが扱うのはその先の、人間とLLMが1つの文書を共有する場合で、論文はそこまでは論じていません。

#### design.mdと履歴ファイル

`design.md`はデザインです。作るものを使う人が何を見て、何をして、どうなるかをここに書き、体験と切り離せない決定だけを添えます。ここにあるのは人間が合意したことだけであり、どの会話もここから始まります。検討を重ねて確定した現在の内容だけを現在形で書き、どの会話も質問し直さずに従うので、上の4つの特徴を満たすのはdesign.mdです。`design-history.md`は履歴ファイルです。Principalの発言の原文、段階とその結果、採用しなかった案、測定値を過去形で記録し、理由や根拠が必要なときに参照します。AriaはGitを使わずに1つの会話で進めるシンプルなDDLで、使うのはdesign.mdだけです。SonataとSymphonyでは両方を使います。以前の修正を元に戻す方向に直すとき、立ち返る先としてPrincipalの発言の原文が必要になるからです。

mainにあるのは実装した内容だけです。作業を非公開のGitHubリポジトリに置くSymphonyのプロジェクトでは、合意したドラフトはCardのブランチに置いて、合意した体験の文をCardに残し、実装した作業がマージされたときに初めてドラフトがmainに入ります（[5.4](#54-1日とturn)）。Cardは議論の記録で、PRはデザインとコードをmainに反映する手段です。どちらもデザインの代わりにはなりません。どの会話でもmainのデザインを参照するので、エージェントが従うのは判断を経て実装されたデザインです。話し合っている途中のドラフトも、Principalが関われないあいだに見込みで作ったものも、合意済みのデザインとして読まれることはありません。

デザインを介して、人間とLLMは1つの認知システムになります。

```
Traditional: Brain -> Thinking -> Action

DDL:  Human Brain <-> design.md <-> LLM
                  |
          One cognitive system
```

各セクションを誰が書き、いつ履歴ファイルへ移すかのルールは、プロトコルの[Notebookの操作](../../protocol/notebook.md)にあります。

#### セッションが途切れる問題

セッションが途切れるときにDDLが扱うのは、モデルが忘れるという問題ではありません。コーディングのハーネスは指示ファイル、自動メモリ、長い会話のコンパクション（会話の圧縮）といった独自のメモリをすでに備えています。問題は次の3つです。

- **合意したとは限らない**: ハーネスが記憶した内容は、人間が合意した内容とは限らない。
- **引き継がれない**: 記憶した内容は、同じ会社の製品間で共有されることはあっても、他社のハーネスには引き継がれない。
- **限りがある**: コンテキストが増えるほど、モデルはその内容を思い出しにくくなる（Anthropic, 2025）。

人間が合意した内容だけを書いたデザインをすべてのセッションが同じファイルとして読むことで、この3つに対処します。

並列で動くワーカーにも同じ問題があります。ワーカーがリードの会話を引き継ぐかどうかは実行環境と起動方法によって異なるため、DDLは引き継ぎを前提にしません。リードがデザインをもとに各ワーカーのプロンプトを作成するので、並列で動く5つのワーカーに必要なのはプロンプトに書かれた内容とそこで指定されたファイルだけです（[2.5](#25-並列に進める)）。

#### 知識のスパイラル

野中のモデルは暗黙知と、言葉にした知識（形式知）の間で起こる4つの変換として知識の創造を説明します。2000年の論文の定義によると、共同化は経験の共有を通じて暗黙知を暗黙知へ、表出化は暗黙知を言葉にして形式知へ、連結化は形式知をより複雑で体系的な形式知へ、内面化は形式知を身につけて暗黙知へ変えるプロセスです。

> 知識変換の4つのモードを経る動きは、円ではなく、スパイラルを描く。
>
> the movement through the four modes of knowledge conversion forms a spiral, not a circle.
>
> （[Nonaka, Toyama & Konno, SECI, Ba and Leadership, 2000](https://www.sciencedirect.com/science/article/abs/pii/S0024630199001156)）

**4つの変換と、DDLの1サイクル**

![野中の4つの変換を2行2列に並べ、DDLの1サイクルを重ねた図。共同化は対話で感覚を共有すること、表出化は体験を言葉にしてドラフトを書くこと、連結化はデザインに織り込んで原則や決定と結びつけること、内面化は次のセッションでエージェントがデザインを読んで作業に使うこと。矢印は外側へ広がるスパイラルを描く。](../../assets/philosophy/spiral.ja.svg)

それぞれの枠の上の行は論文の定義、下の行はDDLでの解釈です。この解釈には無理のある箇所が2つあります。共同化は対面での経験の共有を前提としていて、LLMとの文字での対話がそれに当たるとは論文からは言えません。内面化は知識を身につけることを指しますが、LLMがデザインを読み直すことがそれに当たるとも示されていません。DDLが確実に行っているのは右上と右下の2つです。

このモデルには批判もあります。Gourlay（2006）は4つのモードのうち3つはもっともらしいものの、より単純な説明ができない証拠に裏付けられたものは1つもないと書きました。DDLはこのモデルを証明の土台とはせず、何を言葉にして残すかを考えるための枠組みとして使います。

#### 分散認知

1995年の著書で、Hutchinsは認知を分析する単位を個人の外へ広げました。対象は軍艦の航海チームで、以下の手順はこの本を取り上げたBazermanの1996年の書評に基づきます（二次資料）。2人が陸上の目標物の方位を測り、測定値はインターホンで記録係に伝わります。記録係はそれを記録簿に書いて復唱し、作図係が海図に3本の方位線を引いて船の位置を求めます。通常は3分ごとに最大10人のチームでこれを繰り返します。

> 認知の分析単位の境界を、個人の皮膚の外へ移し、航海チームを、認知と計算を行う1つのシステムとして扱う。
>
> I will move the boundaries of the cognitive unit of analysis out beyond the skin of the individual person and treat the navigation team as a cognitive and computational system.
>
> （[Hutchins, Cognition in the Wild, 1995](https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/)）

Hutchinsのモデルでいう計算とは、表現された状態が頭の中と外のさまざまな媒体を伝わっていくことです。メンバー1人ひとりの性質が分かっていても、チームの認知的な性質は予測できません。また、人やコミュニケーションを増やせば単純に良くなるわけでもないとHutchinsは書いています。

> コミュニケーションは、多ければ良いとは限らない。
>
> more communication is not always better.
>
> （[Hutchins, Cognition in the Wild, 1995](https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/)）

**状態が媒体を伝わる経路: 航海チームとDDL**

![上は航海チーム。目標物の方位、インターホン、記録係の記録簿、海図の方位線、船の位置の順に状態が伝わる。下はDDL。Principalの発言、Card、デザイン、ワーカーのプロンプト、コード、実際に使われた記録の順に伝わり、記録から次の発言へ戻る。](../../assets/philosophy/media.ja.svg)

上の段は航海チームの手順で、Hutchinsの著書を取り上げたBazermanの書評（1996）に基づきます（二次資料による）。下の段はDDLの構成で、何をどの媒体で誰に渡すかをあらかじめ決めています。ワーカーに渡すのはリードがデザインをもとに作成したプロンプトだけです。

DDLのコアは1つのループです。ループの言葉がどこに残り、何をどこに任せるかを先に決めておくので、会話が替わってもループは続きます。この分散した構造はそのためにあります。

<table>
<tr><th width="334">人間</th><th width="344">デザイン</th><th width="334">LLM</th></tr>
<tr><td>直感、長期的なコンテキスト、価値観</td><td>セッションが終わっても残る共有の記憶</td><td>パターン認識、網羅的な探索、技術知識</td></tr>
</table>

#### 人間とLLMの補完関係

人間の問題発見は限定合理性、満足化、不確実性の回避に制約されていて、LLMは探索の幅を広げ、その制約を超える助けになる、とSabbah & Li（2025）は論じました。DDLではこの3つの制約をループのどこで補うかに対応づけています。

<table>
<tr><th width="202">人間の制約</th><th width="405">LLMが補うもの</th><th width="405">DDLで補う場面</th></tr>
<tr><td>限定合理性</td><td>網羅的な探索</td><td>Draftで選択肢を広げます</td></tr>
<tr><td>満足化</td><td>最初に見つかった十分な案で止まらず、ほかの案も検討すること</td><td>Realizeで原則と照らし合わせます</td></tr>
<tr><td>不確実性の回避</td><td>リスクの洗い出し</td><td>対話の中で検討します</td></tr>
</table>

左の列は論文が挙げる制約で、中央と右の列は論文が示した結果ではなくDDLでの解釈です。LLMは人間を補うもので、人間の判断の代わりにはならないという点は論文も述べていて、DDLはこの補完関係をループの形にしています。

#### 研究の言葉とDDLでの取り入れ方

| 研究の言葉 | DDLでの取り入れ方 | 実現する仕組み |
|---|---|---|
| ノートの内容が信念と見なされるのは、常に手元にあり、すぐに使え、取り出したときに疑わず、過去に是認しているときである<br>Clark & Chalmers, 1998 | デザインは人間が合意した内容の記憶です。ハーネスのメモリとは互いに補い合うもので、どちらかがもう一方の代わりになるわけではありません | ゲートがデザインからアウトラインを作成し、起動時にClaude Codeでは指示ファイルの1行で、Codexではフックで読み込みます。自動メモリにしかない決定はデザインに記録されるまで提案として扱います |
| 暗黙知を言葉にし、体系的な形にする<br>Nonaka, Toyama & Konno, 2000 | 体験を先に言葉で書き、合意したドラフトをデザインの各セクションに織り込みます。人間の発言は全文を履歴ファイルに残します | ドラフトがmainのデザインに入るのは、人間が全文を見て合意したあとです。織り込みはセクションごとに決まったルールに従います |
| 認知の単位は、人とツールからなるシステムである<br>Hutchins, 1995 | 何をどこに任せるかをあらかじめ決めます。人間は直感、長期的なコンテキスト、価値観を、デザインは合意した内容を、LLMは網羅的な探索と技術知識を受け持ちます | 計画にはタスク、各タスクが担当するファイル、依存関係を1ページにまとめ、ゲートがRunの記録に書き込みます |
| コミュニケーションは、多ければ良いとは限らない<br>Hutchins, 1995 | ワーカーどうしは直接やり取りせず、決まった形式の引き継ぎをリードだけに返します。別々の作業をする会話どうしも直接やり取りせず、CardとPRを通じて連携します | ワーカーがワーカーを起動することはClaude Codeでは設定で禁止し、Codexでは指示として守ります。引き継ぎの形式はプロトコルで決めています |
| 2人のプログラマーのシステムには、過去の計画についての共有の記憶と、目標と計画の共有があった<br>Flor & Hutchins, 1991（二次資料による） | 承認された計画はデザインに1行で残ります。その後のセッションや要約後の会話はそれをもとにワーカーのプロンプトを改めて作成します | 要約に書かれていることだけでは、承認されたことにはなりません。会話はアウトライン、Runの記録、合格の印、Gitから現在の状態を復元します |
| LLMは探索の幅を広げ、別の見方を示せるが、人間の判断の代わりにはならない<br>Sabbah & Li, 2025 | LLMが提案し、人間が決めます。選択を任されたとき、LLMは2つか3つの案をそれぞれの長所と短所とともに示します | 任された選択は人間が選ぶまで確定事項の表には入らず、表の下に未決として記載されます |

#### DDLとの違いと限界

「拡張された心」の議論には有力な反論があります。あるプロセスが認知プロセスと因果的に結びついていることから、それが認知プロセスの一部だと結論づけるのは誤りだ、とAdamsとAizawaは論じました。ツールは認知に利用されているだけだと見るほうが穏当だ、とRupertは論じました。どちらの論文も原典を確認できなかったため、ここでは二次資料の要約に基づいています。DDLはこの論争でどちらかの立場を取る必要はありません。DDLが論文から取り入れているのは外部の記録が信念と見なされるための条件と、共有のデザインがその条件を満たすように作るという要件です。

Sabbah & Liの論文は問題を発見する段階を扱った概念的な論文で、実験ではありません。Flor & Hutchinsの研究は2人のプログラマーの1組を記録した事例です。原典を確認できなかったため、ここでは二次資料に基づいています。

<details>
<summary>この流れの文献</summary>

<!-- works: cog -->

<table>
<tr><th width="263">研究</th><th width="314">主張</th><th width="303">DDLが受け継いだ点、DDLとの違い</th><th width="132">根拠の種類、確認日</th></tr>
<tr><td><b>Flor &amp; Hutchins</b> 1991<br>Flor, N. V., &amp; Hutchins, E. (1991). Analyzing Distributed Cognition in Software Teams. Empirical Studies of Programmers: Fourth Workshop.</td><td>既存のプログラムに機能を追加する2人のプロのプログラマーを録画して分析し、システム全体としての性質を挙げた。目標と計画の共有、過去の計画の共有記憶、より広い選択肢の探索、分業などである（原典を読めず、二次資料に基づく）。</td><td>承認された計画をdesign.mdに残し、後のセッションでエージェントがそれをもとにワーカーのプロンプトを作り直す。</td><td>査読済みの実証研究<br>原典を読めず、二次資料に基づいています<br>2026-12-23</td></tr>
<tr><td><b>Hutchins</b> 1995<br><a href="https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/">Hutchins, E. (1995). Cognition in the Wild. MIT Press.</a></td><td>認知を分析する単位を個人の外へ広げ、認知し計算する1つのシステムとして航海チームを扱う。計算とは、表現された状態がさまざまな媒体を伝わっていくことである。コミュニケーションは多いほど良いとは限らない。</td><td>何をどの媒体で誰に渡すかをあらかじめ決めておき、ワーカーどうしは会話せず、リードにだけ引き継ぐ。別々の作業を担当する会話はCardとPRを通じてつながる。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Nonaka &amp; Takeuchi</b> 1995<br><a href="https://global.oup.com/academic/product/the-knowledge-creating-company-9780195092691">Nonaka, I., &amp; Takeuchi, H. (1995). The Knowledge-Creating Company. Oxford University Press.</a></td><td>知識は暗黙知と形式知のあいだの4つの変換（共同化、表出化、連結化、内面化）を通じて創造される。</td><td>まず体験を言葉にし、合意したドラフトをdesign.mdの各節に組み込む。</td><td>理論と枠組み<br>原典を読めず、二次資料に基づいています<br>2026-12-23</td></tr>
<tr><td><b>Clark &amp; Chalmers</b> 1998<br><a href="https://consc.net/papers/extended.html">Clark, A., &amp; Chalmers, D. (1998). The Extended Mind. Analysis, 58(1).</a></td><td>人間が外部のものと双方向に結びつくと、全体が1つの認知システムになる。Ottoのノートは生活の中に常にあり、苦労なく直接使え、取り出した情報が自動的に是認され、過去に意識的に是認されているとき、記憶の役割を果たす。4つ目には議論の余地があると論文自身が断っている。</td><td>design.mdはこの4つの特徴を満たすようにしている。人間が合意した内容だけを書き、会話の開始時にアウトラインを読み込む。<br><b>DDLとの違い:</b> DDLは論文が議論の余地があるとした4つ目を最も重視する。ハーネスのメモリはエージェントが書くもので、人間がその内容を是認したとは限らないからである。これはDDL独自の主張である。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Nonaka et al.</b> 2000<br><a href="https://www.sciencedirect.com/science/article/abs/pii/S0024630199001156">Nonaka, I., Toyama, R., &amp; Konno, N. (2000). SECI, Ba and Leadership. Long Range Planning, 33(1), 5-34.</a></td><td>4つの変換をたどる動きは円ではなくらせんを描く。変換は知識が共有され、創造され、活用される共有の文脈、「場」（ba）の中で起こる。</td><td>使って分かったことが次の対話の出発点になる。<br><b>DDLとの違い:</b> 共同化は対面での経験の共有を前提としていて、LLMとの対話がこれに当たるとは論文からは言えない。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Gourlay</b> 2006<br><a href="https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-6486.2006.00637.x">Gourlay, S. (2006). Conceptualizing Knowledge Creation: A Critique of Nonaka's Theory. Journal of Management Studies, 43(7), 1415-1436.</a></td><td>4つの様式のうち3つはもっともらしいが、より単純に説明できない証拠に裏付けられたものは1つもない。</td><td>SECIを証明の根拠とはせず、何を言葉にして残すかを考えるための枠組みとして使う。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Clark</b> 2008<br><a href="https://global.oup.com/academic/product/supersizing-the-mind-9780195333213">Clark, A. (2008). Supersizing the Mind. Oxford University Press.</a></td><td>外部の資源が心の一部とみなされる基準を3つ挙げた。確実に利用でき、ふだんから使われていること、取り出した情報がほぼ自動的に是認されること、必要なときにすぐ使えることである。過去の是認は3つの基準に含まれないが、除外することにも問題があるとしている（二次資料に基づく）。</td><td>design.mdは3つの基準を満たす。<br><b>DDLとの違い:</b> DDLはClarkが結論を出さなかった過去の是認を最も重要な点として残す。</td><td>理論と枠組み<br>原典を読めず、二次資料に基づいています<br>2026-12-23</td></tr>
<tr><td><b>Sabbah &amp; Li</b> 2025<br><a href="https://doi.org/10.1080/14479338.2025.2504428">Sabbah, J., &amp; Li, F. (2025). When Humans and Large Language Models Collaborate, Problem-Finding Illuminates. Innovation: Organization and Management.</a></td><td>人間の問題発見は限定合理性、満足化、不確実性の回避に制約される。LLMは探索の幅を広げ、問題の別の捉え方を示すことで、その制約を越える助けになるが、人間の判断に代わるものではない。概念論文であり、実験ではない。</td><td>LLMが提案し、人間が決める。LLMに任された選択では、2つか3つの案を長所と短所を添えて示す。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Chopin</b> 2026<br><a href="https://githubnext.com/projects/chopin/">GitHub Next (2026). Chopin.</a><br><a href="https://github.com/githubnext/chopin/blob/main/docs/decisions.md">GitHub Next. githubnext/chopin, docs/decisions.md.</a></td><td>人間とエージェントが同じ計画の文書を書く研究用の試作である。文書とすべての決定は人間に属し、各決定は誰が、いつ、なぜ選んだかの記録として本文とは別に残す。未確定の決定があっても、実装は止まらない。</td><td>この決定をしたのはエージェントか、人間か、という問題意識は同じである。<br><b>DDLとの違い:</b> Chopinでは、権限を持つエージェントも決定を確定できる。DDLでは決定の作成と変更は人間だけが行うというルールを指示として守り、承認は見せた文と、それに対する人間の言葉や選択で証明する。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.3 作る前に書く

#### 説明、契約、テスト、提案、ピッチ

40年の間に、作る前に書くものは人間に向けた説明、契約、テスト、提案、決定の記録、ピッチ、そして仕様へと変わってきました。どれも先に書く点は同じですが、作ったあとの文書の扱いが違います。この違いを見ると、DDLの位置づけが分かります。

1984年、Knuthはプログラムを書くときの考え方を変えるよう呼びかけました。

> 私たちの主な仕事は、コンピューターに何をすべきかを指示することだと考えるのをやめ、コンピューターに何をさせたいのかを人間に説明することに集中しよう。
>
> Instead of imagining that our main task is to instruct a computer what to do, let us concentrate rather on explaining to human beings what we want a computer to do.
>
> （[Knuth, Literate Programming, 1984](https://academic.oup.com/comjnl/article/27/2/97/343244)）

Knuthの方法では説明とプログラムを1つのソース（WEB）にまとめて書き、そこから文書と実行可能なプログラムの両方を作ります。同じソースから作るので、2つが食い違うことはありません。1992年、Meyerは呼び出す側と呼び出される側の取り決めを契約としてコードに書きました。契約は事前条件、事後条件、クラス不変条件の3種類の表明からなり、文書はコードのより抽象的な部分としてコードから抽出します。実行時に検証するかどうかはコンパイル時に選べます。

> 一方の当事者にとっての義務は、通常、もう一方にとっての利益である。
>
> what is an obligation for one party is usually a benefit for the other.
>
> （[Meyer, Applying "Design by Contract", 1992](https://ieeexplore.ieee.org/document/161279/)）

1999年、Beckは自動テストで実証できない機能は存在しないと書き、2002年には、失敗する小さなテストを書き、それを通し、重複を取り除くというサイクルを示しました。Pythonでは2000年から新機能を設計文書（PEP）として提案しています。PEPには機能の簡潔な技術仕様と根拠を書き、承認されたあとに参照実装が入ります。決着したPEPの扱いはPEP 1に明記されています。

> 決着したPEPは、生きた仕様ではなく、歴史的な文書とみなされる。期待される動作の正式な文書は、別の場所で管理すべきである。
>
> Once resolution is reached, a PEP is considered a historical document rather than a living specification. Formal documentation of the expected behavior should be maintained elsewhere
>
> （[PEP 1 – PEP Purpose and Guidelines](https://peps.python.org/pep-0001/)）

Amazonではリリース時に必要な文書（プレスリリースとFAQ）から書き始め、実装に近い文書へと進みます。順番はプレスリリース、FAQ、顧客体験の定義、ユーザーマニュアルです（Vogels, 2006）。2011年、Nygardは構造に影響する決定をコンテキスト、決定、ステータス、結果の短い記録として残す形式を示しました。覆した決定も削除せず、置き換え済みと記して残します。Shape Upでは問題、かけてよい時間、解決策、落とし穴、やらないことの5つを書いたピッチをベッティングテーブルに出し、賭けると決めたものだけを次の6週間で作ります。

> 計画を検証したり承認を得たりする「ステップ2」はない。そして、あとからほかの誰かが割り込んで、予定した作業を妨げたり中断させたりすることもできない。
>
> There's no "step two" to validate the plan or get approval. And nobody else can jump in afterward to interfere or interrupt the scheduled work.
>
> （[Singer, Shape Up, ch. 8 "The Betting Table"](https://basecamp.com/shapeup)）

**先に書くものと、作ったあとの扱い**

| 方法 | 先に書くもの | 作ったあとの扱い | 信頼できる情報源 |
|---|---|---|---|
| Literate Programming（Knuth, 1984） | 人間に向けた説明とプログラムを1つのソースにまとめて書く | ソースから文書とプログラムの両方を作り続ける | 説明とプログラムを含む1つのソース |
| Design by Contract（Meyer, 1992） | 事前条件、事後条件、クラス不変条件 | コードの一部として残り、文書はコードから抽出する | コードに書いた契約 |
| テスト駆動開発（Beck, 1999、2002） | 失敗する小さなテスト | 残り、実行され続ける | テストと、重複のないコード |
| PEP（2000〜）、Rust RFC | 仕様と根拠を書いた提案 | PEPは決着すると歴史的な文書になり、動作の文書は別の場所で管理する。Rust RFCは承認後、大きくは書き換えない | 実装と、別の場所で管理する文書 |
| Working Backwards（Vogels, 2006） | プレスリリース、FAQ、顧客体験、ユーザーマニュアル | 記事に記載なし | 記事に記載なし |
| ADR（Nygard, 2011） | コンテキスト、決定、ステータス、結果を書いた決定の記録 | 覆しても削除せず、置き換え済みと記す | 積み重ねた記録 |
| Shape Up（Singer） | 問題、かけてよい時間、解決策、落とし穴、やらないことを書いたピッチ | 賭けると決めたら次のサイクルで作り、賭けなければ手放す | 本に記載なし |
| 仕様駆動開発（2025） | 仕様 | 方式によって、捨てる、維持し続ける、仕様だけを編集する | 方式や人によって、仕様かコード |
| DDL | 使う側の体験、体験と切り離せない決定、完了の条件 | 実装済みの体験は見出しの文を残して本文を履歴ファイルに移せる。人間の発言も履歴ファイルに残す | 文書でもコードでもなく、使う体験 |

DDLも先に書く点でこの系譜に連なりますが、最後の2列が違います。完了した段階と条件は履歴ファイルに移し、実装し終えた体験は見出しの文を残して本文を履歴ファイルに移せます。design.mdに残るのは現在の体験、確定事項、まだ実装していないデザイン、継続して使う検証です。決着したPEPが歴史的な文書になるのに近く、DDLではこれを同じリポジトリの履歴ファイルで行います。

#### 提案が判断を経てコードになるまで

作る前に提案を書くことには長い歴史があります。PEPはコードを書く前に仕様と根拠について合意することの利点を認めたうえで、試作の実装を提案と並行して作ることを勧めています。Rustでは、一貫して管理された手続きであるRFCを通して大きな変更を進めます。DDLもこの順序を受け継いでいて、何も実装しないうちに、デザインそのもの、つまり体験の文とそれに伴って変更が必要な確定事項に合意し、続いて計画に合意します。違うのはその先で、ドラフトが承認済みの文書として残るわけではありません。同じブランチに実装を追加し、できあがってからPRを立てて、実装のピッチとして承認を求めます。そのデザインは作業がマージされたときに初めてmainのデザインになります。

**提案が判断を経てコードになるまで: PEP、Shape Up、DDL**

![3つの流れを並べた図。PEPはドラフトをPRで出し、議論し、承認され、参照実装が入り、Finalになる。Shape Upは形を整え、ピッチを書き、ベッティングテーブルで賭け、6週間で作り、クールダウンに入る。DDLは体験の話し合い、体験の文と見通し、計画、同じブランチでの実装、できあがってから立てるPR、実装のピッチ、mainの順に進み、人間は体験の文と見通し、計画、実装のピッチで判断する。人間が関われないあいだは、見込みでPRまで作り、実装のピッチで判断する。](../../assets/philosophy/proposals.ja.svg)

色付きの部分は人間が判断する場面です。`/draft`で始める作業では、Principalが判断する場面は3つあります。体験の文と見通しを見る場面、計画を見る場面、できあがったものをPRで見る場面です。まだ決まっていないものには、まとめて答えられます。ただし実装するものがない変更（文言だけの修正）では、できあがったPRを1回だけ見て判断します。計画への「いいね」は委任の承認を兼ね、「承認する」という判断でそのCardは完了します。

合意と承認では、見る場所が違います。体験の文と計画には会話の中で合意してCardに残し、PRはできあがってから、承認を求めるためだけに立てます。GitHubには作業中であることを示すドラフトPRがあり、レビュー可能にするまでマージできません（GitHub, 2019）。DDLはこれを使わないので、PRの一覧に並ぶのは承認を待つものだけです。

#### 研究と実践の言葉とDDLでの取り入れ方

| 研究と実践の言葉 | DDLでの取り入れ方 | 実現する仕組み |
|---|---|---|
| コンピューターへの指示ではなく、人間への説明を書く<br>Knuth, 1984 | 実装の前に、使う人が何を見て、何をして、どうなるかを言葉で書きます。失敗したとき、まだ何も無いとき、境目のときも同じように書きます | 体験を書くコマンド（draft）は実装のコードを書きません。ドラフトがmainのデザインに入るのは、人間が全文を見て合意したあとです。非公開のGitHubリポジトリを使う場合、ドラフトはCardのブランチに置き、合意した体験の文をCardに残します |
| 契約は明示し、実行時に検証するかどうかは選べる<br>Meyer, 1992 | ルールは指示として1か所に明示し、機械的にチェックできる部分だけを仕組みが強制します | ゲートが強制しないルールも同じ文面が指示として働きます |
| 自動テストで実証できない機能は存在しない<br>Software features that can't be demonstrated by automated tests simply don't exist.（Beck, 1999） | 完了の条件を先に書きます。機械的な条件はコマンドと期待する結果で、人間が判断する条件は何を見るかで書きます | 機械的な条件は`/validate`が検証し、人間が判断する条件は人間が確認します。合格した条件の印は`/realize`が書きます。印がないものを合格と推測することはありません |
| 決着した提案は、歴史的な文書になる<br>PEP 1 | design.mdには現在のデザインだけを現在形で書きます。完了した段階とその結果、人間の発言の全文は、履歴ファイルに過去形で残します | 作業を完了するステップ（Close）で、完了した段階と条件を履歴ファイルに移します。実装し終えた体験の本文も移せます |
| 覆した決定も残し、置き換え済みと記す<br>If a decision is reversed, we will keep the old one around, but mark it as superseded.（Nygard, 2011） | 体験と切り離せない技術的な決定は、決定、切り離せない理由、出典を1行で書きます。決定を加えるのも変えるのも人間だけ、というルールです（指示として守ります） | 決定に反する実装が見つかると、コマンドは停止し、人間に選択を求めます。断りなく行を書き換えることはありません |
| 賭けたあとに、2回目の承認はない<br>Singer, Shape Up | Principalが計画に合意したあと、リードは確認せずに作業を進めます。実装方法やテスト、文言の細部については確認を求めず、リードが選んだ内容をCardに1行で残します | Principalが関われるあいだ、合意の前に実装を始める操作はゲートが拒否します。合意はPrincipalの言葉や選択と見せた文に、実装のピッチへの回答はPRとその先頭のコミットに結び付けて記録します。回答のあとに内容が変わったPRのマージはゲートが拒否します |
| ドラフトPRはマージできない<br>Merging is blocked in draft pull requests.（GitHub, 2019） | 作っている間はPRを立てず、できあがってから承認を求めるために立てます。mainのデザインには実装してマージした内容だけがあります | 提案の段階や実装の途中でPRを作成する操作は、ゲートが拒否します。作業の状態はCardのラベルが示します |

#### 4つの方法との比較

文書駆動開発（DocDD）、ADR、テスト駆動開発（TDD）、契約による設計（DbC）は、DDLとの違いをよく質問される方法です。次の表で観点ごとに比べます。TDDはBeckがXPの中核の実践として示し、DbCはMeyerがEiffel上で形にしたものです。DocDDは文書を先に書き、コードをそれに合わせる進め方の呼び名です。決まった1つの原典がないため、DocDDの行はDDLの解釈です。

<table>
<tr><th width="100">方法</th><th width="142">観点</th><th width="385">その方法</th><th width="385">DDL</th></tr>
<tr><td>DocDD</td><td>方向</td><td>文書からコードへ進みます</td><td>文書とコードの間を双方向に行き来します</td></tr>
<tr><td>DocDD</td><td>目的</td><td>仕様を確定します</td><td>人間とAIが一緒に、より良い体験を形づくっていきます</td></tr>
<tr><td>DocDD</td><td>文書の寿命</td><td>文書は成果物です</td><td>現在の体験と確定事項は残ります。完了した段階と条件は履歴ファイルに移します</td></tr>
<tr><td>ADR</td><td>更新</td><td>覆した決定も残し、置き換え済みと記します</td><td><code>design.md</code>は書き換え、履歴ファイル（<code>design-history.md</code>）には追記します</td></tr>
<tr><td>ADR</td><td>粒度</td><td>構造に影響する決定を1つずつ書きます</td><td>体験と切り離せない決定を概念から実装まで1つのデザインに書きます</td></tr>
<tr><td>TDD</td><td>先に定義するもの</td><td>テスト</td><td>使う人が見るもの、すること、起きること</td></tr>
<tr><td>TDD</td><td>フィードバックループ</td><td>Red→Green→Refactor</td><td>Draft→Realize→Reflect</td></tr>
<tr><td>DbC</td><td>レベル</td><td>実行可能なコード</td><td>使う人の体験と、体験と切り離せない決定を書いた言葉</td></tr>
<tr><td>DbC</td><td>強制の方法</td><td>実行時のチェックで、有効にするかどうかはコンパイル時に選べます</td><td>規律と対話。アダプターが対応している環境では、機械的な部分をハーネスが強制します（<a href="#指示と仕組み">指示と仕組み</a>）</td></tr>
</table>

DDLはこれらの方法と組み合わせて使えます。デザインが安定した時点でdesign.mdの決定をADRに移すのは妥当な進め方です。TDDとDDLは互いに独立していて共存でき、Draft、テスト、実装の順に進めるのが自然です。

#### DDLとの違い

Shape Upの賭けでは、1サイクル分の作業を一度に決めます。判断を待つピッチのうち、DDLのPrincipalは自分で決めた1日の件数分を判断します。Principalは自分の速さで判断し、そのあいだにリードが合意した体験を形にするからです。PEPは試作の実装を提案と並行して作ることを勧めますが、DDLでは何も実装しないうちにデザインに合意します。合意の前に見込みで作るのは、Principalが関われないあいだだけです。ADRは決定ごとに記録を積み重ねますが、DDLのdesign.mdには現在の決定だけを書き、経緯は履歴ファイルに移します。

人間が判断するPRをソフトウェアが作成することはすでに行われています。DependabotやRenovateは依存関係を更新するPRを作成し、GitHub Copilotのクラウドエージェントは割り当てられたIssueからPRを作成します。DDLのTurnも同じようにCardからPRまで作業を進めます。CardのもとになるのはPrincipalの発言、Watchが実際の使用から見つけた問題、ICEがプロジェクトの依存先と照合して影響を確認した脆弱性の情報です。

Dependabotは依存関係を更新するPRを作成し、人間がテストとリリースノートを確認してからマージします。プロジェクトがautomergeを有効にしていれば、Renovateはチェックに合格したPRを自動でマージします。日中のTurnが確認なしでマージするのはPrincipalが伝えた修正のうち、デザイン、指示ファイル、ゲートのルールのどれも変更せず、体験の文に無い形で体験を変えることもなく、チェックと、別のホストのモデルによるレビューに合格したものだけです。これはチェックの完了を待つautomergeに近い形です。夜間は何もマージせず、どのPRも1つの朝のブリーフを待ちます（[5.4](#54-1日とturn)）。

<details>
<summary>この流れの文献</summary>

<!-- works: write -->

<table>
<tr><th width="263">研究</th><th width="314">主張</th><th width="303">DDLが受け継いだ点、DDLとの違い</th><th width="132">根拠の種類、確認日</th></tr>
<tr><td><b>Knuth</b> 1984<br><a href="https://academic.oup.com/comjnl/article/27/2/97/343244">Knuth, D. (1984). Literate Programming. The Computer Journal, 27(2), 97-111.</a></td><td>コンピューターに何をすべきかを指示するのではなく、コンピューターに何をさせたいのかを人間に説明する。説明とプログラムを1つのソースに書き、そこから文書と実行可能なプログラムの両方を生成する。</td><td>実装の前に、使う側の体験を人間の言葉で書く。<br><b>DDLとの違い:</b> Knuthの方法では説明とプログラムが同じソースに残り続けるが、DDLでは実装し終えた体験の本文を履歴ファイルに移せる。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Meyer</b> 1992<br><a href="https://ieeexplore.ieee.org/document/161279/">Meyer, B. (1992). Applying "Design by Contract". IEEE Computer, 25(10), 40-51.</a></td><td>呼び出す側と呼び出される側の義務と利益を事前条件、事後条件、クラスの不変条件としてコードに書く。ドキュメントはコードの抽象的な部分であり、コードから抽出する。実行時にチェックするかどうかは選択できる。</td><td>ルールを指示として1か所に明示し、機械的にチェックできる部分だけを仕組みで強制する。<br><b>DDLとの違い:</b> 契約の対象はコードではなく、人間とLLMの仕事の進め方である。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Beck</b> 1999<br><a href="https://www.oreilly.com/library/view/extreme-programming-explained/0201616416/">Beck, K. (1999). Extreme Programming Explained. Addison-Wesley.</a></td><td>自動テストで示せない機能は存在しない。2002年の著書では、失敗する小さなテストを書き、それを通し、重複を取り除くというサイクルを示した。</td><td>完了の条件を先に書く。修正した問題は作業の完了時に1つずつSentinelになる。これをTurn gateのチェックに加え、バージョンを反映する前に毎回実行するルールである。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>PEP 1</b> 2000<br><a href="https://peps.python.org/pep-0001/">Warsaw, Hylton, Goodger &amp; Coghlan (2000). PEP 1 – PEP Purpose and Guidelines. Python Enhancement Proposals.</a><br><a href="https://github.com/rust-lang/rfcs">Rust RFCs. rust-lang/rfcs. The Rust project.</a></td><td>PEPは新しい機能の簡潔な技術仕様とその根拠を示す設計文書である。決着したPEPは生きた仕様ではなく歴史的な文書とみなされ、動作の説明はほかの場所で維持する。Rustも大きな変更をRFCという一貫した手続きで進め、受理したRFCを大幅に書き換えることはない。</td><td>何も実装しないうちに、体験の文章とそれによって変わる確定事項を見せて合意する。design.mdは現在形で書き、決着した内容は履歴に過去形で残す。<br><b>DDLとの違い:</b> PEPは提案と並行して試作の実装を作ることを勧めている。DDLでは体験の文と計画に合意してから実装し、できあがってからPRで承認を求める。合意の前に作るのはPrincipalが関われないあいだだけで、合意していない見込みと明記する。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Vogels</b> 2006<br><a href="https://www.allthingsdistributed.com/2006/11/working_backwards.html">Vogels, W. (2006). Working Backwards. All Things Distributed.</a></td><td>顧客を起点に逆算して進める。公開時に必要な文書（プレスリリースとFAQ）を先に書き、続いて実装に近い文書（顧客体験の定義、ユーザーマニュアル）に進む。</td><td>使う人が見るもの、すること、起きることを、失敗、空、境目の場合まで含めて先に書く。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Nygard</b> 2011<br><a href="https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions">Nygard, M. (2011). Documenting Architecture Decisions. Cognitect Blog.</a></td><td>構造に影響する決定をタイトル、コンテキスト、決定、ステータス、影響からなる短い記録として残す（ADR）。覆した決定も削除せず、置き換え済みの印を付けて残す。</td><td>体験と切り離せない技術的な決定を、決定、確定事項とする理由、出典の1行にまとめる。決定の作成と変更は人間だけが行うルールである（指示として守る）。<br><b>DDLとの違い:</b> ADRでは、決定ごとに記録が積み重なる。DDLのdesign.mdには現在の決定だけを書き、経緯は履歴に移す。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>GitHub</b> 2019<br><a href="https://github.blog/news-insights/product-news/introducing-draft-pull-requests/">GitHub (2019). Introducing draft pull requests. The GitHub Blog.</a><br><a href="https://cli.github.com/manual/gh_pr_ready">GitHub CLI. gh pr ready. GitHub CLI manual.</a></td><td>レビュー可能にするまで、ドラフトPRはマージできない。</td><td>途中の作業をmainに入れない点は同じである。<br><b>DDLとの違い:</b> ドラフトPRは使わない。PRはできあがってから、承認を求めるためだけに立てる。それまでの状態はCardのラベルが示す。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
<tr><td><b>Singer, Shape Up</b><br><a href="https://basecamp.com/shapeup">Singer, R. Shape Up, ch. 6 "Write the Pitch" and ch. 8 "The Betting Table". Basecamp.</a></td><td>問題、かけてよい時間、解決策、落とし穴、やらないことの5つを書いたピッチをベッティングテーブルに出す。賭けたものは次の6週間で実装し、賭けたあとに計画を検証する第2段階はない。賭けなかったものは手放す。</td><td>Principalが計画に合意したあと、リードは確認を求めずに進める。<br><b>DDLとの違い:</b> /draftで始めた作業では、体験の文と見通し、計画、できあがったものの3つを判断する。Principalはサイクル分をまとめて決めるのではなく、待っているピッチのうち、自分で決めた1日の件数だけを判断する。「承認する」の判断でそのCardはクローズされる。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Dependabot、Renovate</b><br><a href="https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates">GitHub Docs. About Dependabot version updates.</a><br><a href="https://docs.renovatebot.com/key-concepts/automerge/">Renovate Docs. Automerge.</a></td><td>ソフトウェアが依存関係を更新するPRを作成し、人がテストとリリースノートを確認してマージする。設定すれば、Renovateはチェックが通ったあとに自動でマージする。</td><td>TurnもCardを取り、PRの作成まで進める。<br><b>DDLとの違い:</b> ICEが見つけた修正のピッチには、修正版で普段の操作を試した結果が載る。マージするかどうかはPrincipalが決める。確認なしでマージするのはPrincipalが伝えた修正のうち、design.md、指示ファイル、ゲートのルールのどれも変えず、体験の文に無い形で体験を変えることもなく、チェックと、別のホストのモデルによるレビューを通ったものだけである。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Copilot cloud agent</b> 2025<br><a href="https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations">GitHub Docs. Risks and mitigations for GitHub Copilot cloud agent.</a><br><a href="https://github.blog/changelog/2025-05-19-github-copilot-coding-agent-in-public-preview/">GitHub (2025). GitHub Copilot coding agent in public preview. GitHub Changelog.</a></td><td>Issueを割り当てると必ずPRを作成し、自分用の1本のブランチにだけプッシュする。自分のPRをレビュー可能にすることも、承認やマージをすることもできず、依頼した人はそのPRを承認できない。計画は依頼すれば作成する。</td><td>Card 1枚、ブランチ1本、PR 1本という構成は同じである。<br><b>DDLとの違い:</b> /draftで始めた作業は実装の前に体験の文と計画に合意し、Turnに伝えた不具合の修正は確認なしで実装する。夜間は何もマージせず、どのPRも1つの朝のブリーフを待つ。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
<tr><td><b>PDD Kit</b> 2026<br><a href="https://githubnext.com/projects/pdd-kit/">GitHub Next &amp; Microsoft Research (2026). PDD Kit.</a><br><a href="https://github.com/githubnext/pdd-kit">GitHub Next. githubnext/pdd-kit.</a></td><td>証明駆動開発。計画全体への承認をチームに求め、計画を形式的な仕様にして、コードが仕様を満たすことを検証器でチェックする。人間のレビューの対象をコードの行から意図に移す。</td><td>人間が見るのは意図である、という方向性は同じである。<br><b>DDLとの違い:</b> DDLは証明を使わず、チェックと、別のモデルによる検証に頼っている。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.4 人間に確認する

#### 期待効用と自動化の水準

エージェントに仕事を任せるときに最も難しいのはいつ人間に確認するかです。確認が多すぎると1つひとつの判断が形だけになり、確認しなければ、取り返しのつかないことが起こります。この問題には25年の研究の蓄積があります。

1999年、Horvitzは期待効用を使って、支援ソフトウェアが自律的に動作すべき条件を示しました。ユーザーがある目的を持っている可能性の高さに応じて、何もしない、質問する、行動するの3つから期待効用が最も高いものを選びます。

> 自律的な行動は、何もしないよりもユーザーにとっての期待価値が高いとエージェントが信じる場合にのみ、取るべきである。
>
> Autonomous actions should be taken only when an agent believes that they will have greater expected value than inaction for the user
>
> （[Horvitz, Principles of Mixed-Initiative User Interfaces, 1999](https://erichorvitz.com/chi99horvitz.pdf)）

**何もしない、質問する、行動するが切り替わるしきい値（Horvitz, 1999）と、DDLの4種類の操作**

![左はHorvitzの図。横軸はユーザーの目的の確からしさ、縦軸は期待効用。何もしないの線は右下がり、行動するの線は右上がり、質問するの線はその間にあり、2つのしきい値で最適な選択が変わる。右はDDLの4種類の操作。先に決める、委任の範囲内、暫定で進める、Exit gate。](../../assets/philosophy/threshold.ja.svg)

左は論文の図と同じ形です。3本の線が交わる2つのしきい値で最適な選択が変わり、横軸はユーザーの目的の確からしさを表します。右はDDLでの解釈です。確からしさを1回ごとに見積もる代わりに、間違っていたときに元に戻せるかどうかと外部に出るかどうかで操作を4つに分けます。この分類は論文のものではなく、DDL独自のものです。

2000年、Parasuraman、Sheridan、Wickensは自動化を1つの尺度で測るのをやめました。自動化は情報の取得、情報の分析、決定と行動の選択、行動の実行という4つの機能にそれぞれ異なる水準で適用できます。決定と行動の選択については10段階の水準の表が示されています。

**決定と行動の選択の10段階（Parasuraman, Sheridan & Wickens, 2000）と、DDLが使う水準**

| 水準 | コンピューターが行うこと | DDLでの扱い |
|---|---|---|
| 10 | すべてを決定し、人間を無視して自律的に行動する | 使いません |
| 9 | 知らせるとコンピューターが決めた場合にだけ、人間に知らせる | 使いません |
| 8 | 求められた場合にだけ、人間に知らせる | 使いません |
| 7 | 自動で実行し、必ず人間に知らせる | 委任の範囲内の作業です。確認せずに実行し、コミットと拒否を記録して、最後の報告で件数を示します |
| 6 | 人間が拒否できる時間を限って与え、過ぎたら自動で実行する | 承認には使いません。未回答は承認になりません。体験の文や計画の質問が時間切れになると、見込みで作業を進めますが、PRで止めてPrincipalが判断します |
| 5 | 人間が承認した場合に、その提案を実行する | 体験の文と見通し、計画と委任、ピッチ、リリースです |
| 4 | 案を1つ提案する | 報告の形式で、推奨案を1つ示します |
| 3 | 選択肢を少数に絞り込む | 報告の形式で、両立する選択肢を重要なリスクが分かる短い一覧にまとめます |
| 2 | 決定と行動の選択肢を、すべて示す | 使いません |
| 1 | 何も支援しない。人間がすべての決定と行動を行う | 使いません |

左の2列は論文の表で、文言は原典ではなく、表を転載した後年の論文（[Shneiderman, 2020](https://arxiv.org/abs/2002.04087)）で確認しました（二次資料による）。右の列はDDLでの解釈です。この枠組みは特定の水準を定める処方として扱うべきではない、と論文は述べています。DDLが取り入れているのはシステム全体に1つの水準を決めるのではなく、機能ごとに決めるという考え方です。暫定で進める選択はどの水準にも当てはまりません。実行はしますが、回答があるまではスナップショットから元に戻せる状態で、外部には出ません。

#### 回答がない場合と、割り込みのコスト

質問に回答がない場合についても研究されています。2002年、Scerri、Pynadath、Tambeは判断を人間に渡す、エージェントが決める、期限を延ばすといった手段を条件付きの順序としてあらかじめ決めておく方式を示しました。この研究の環境では人間に渡して待つだけの方式も、一定時間後に判断を機械に戻すだけの方式も、損失の大きい失敗を招きました。DDLでも、時間切れは回答にならず、そのあとの進め方はあらかじめ決まっています。体験の文や計画の質問が時間切れになったCardは、まだ合意していない見込みと明記してPRまで作り、判断をPrincipalに返します。ほかの質問は回答を待ちます。待たせるタスクを明記するので、残りの作業は進みます。

人間側のコストも測定されています。27人を2週間記録した研究ではアラートで切り替えた先の作業に10分近くを費やし、集中した作業に戻るまでにさらに10分から15分かかっていました（Iqbal & Horvitz, 2007）。86人のプログラマーの1万セッションでは、中断後1分以内に編集を再開できたのは10%でした（Parnin & Rugaber, 2011）。通知を作業の区切りまで遅らせると、いら立ちと反応時間は減りましたが、再開までの時間に差はありませんでした（Iqbal & Bailey, 2008）。通知を1日3回にまとめると幸福感の指標が改善しましたが、1時間ごとでは改善しませんでした（Fitz et al., 2019）。

また、注意するよう伝えるだけでは十分ではありません。

> 自動化バイアスは、初心者にも熟練者にも生じ、訓練や指示では防ぐことができず、個人の意思決定にもチームの意思決定にも影響しうる。
>
> Automation bias occurs in both naive and expert participants, cannot be prevented by training or instructions, and can affect decision making in individuals as well as in teams.
>
> （[Parasuraman & Manzey, Complacency and Bias in Human Use of Automation, 2010](https://pubmed.ncbi.nlm.nih.gov/21077562/)）

**承認と待ち時間に関する数値と、その条件**

| 数値 | 内容 | 条件と限界 |
|---|---|---|
| 91.6% | コーディングエージェントのセッションの経過時間のうち、次のユーザーの発言までの時間が占める割合（TraceLab） | Claude CodeとCodexの公開された記録に基づき、休憩や夜間も含みます。1回の間隔を1時間で打ち切ると、64.3%になります |
| 93% | 手動で回答する権限の確認のうち、ユーザーが許可する割合（Hughes, 2026） | ベンダー自身の報告で、標本も期間も記載されていません |
| 84% | サンドボックスで範囲を限定したときに、権限の確認が減った割合（Dworken, 2025） | ベンダーの社内利用での数値です。仕組みはファイルとネットワークの分離で、DDLの委任とは別のものです |
| 2.6倍 | 変更に外部の承認を必要とする組織がパフォーマンスの低いグループに入る可能性（DORA, 2019） | 自己申告の調査で、正式な承認プロセスが変更の失敗率を下げるという証拠は見つかりませんでした |
| 10% | 中断後1分以内に編集を再開できたセッションの割合（Parnin & Rugaber, 2011） | 86人のプログラマーの1万セッションの記録です |

どの数値もDDLを測定したものではなく、DDLが参考にしているのは数値が示す方向性です。人間が回答するまでの時間が長く、質問のほとんどは承認され、承認を厳しくしても失敗が減らないのなら、質問が少なくなるようにデザインし、残った質問は判断できる形にすべきだと考えています。

#### 研究の言葉とDDLでの取り入れ方

| 研究の言葉 | DDLでの取り入れ方 | 実現する仕組み |
|---|---|---|
| 行動するのは、何もしないより期待価値が高いときだけ<br>Horvitz, 1999 | 推奨案があり、誤っていても元に戻せて、外部への操作を伴わない場合は、暫定で進めます。それ以外は回答を待ちます。ただし、Principalが関われないあいだ、Cardの体験の文と計画は見込みで作ります | 暫定で進める前に、リードがゲートのスナップショットを作成します。回答があるまで、外部に出る操作は実行できません。判断が覆ったら、スナップショットから元に戻してやり直します |
| 自動化の水準は、機能ごとに決める<br>Parasuraman, Sheridan & Wickens, 2000 | 承認の方法を作業の段階ではなく操作の種類で決めます。先に決める、委任の範囲内、暫定で進める、Exit gateの4つです | ゲートは呼び出しを種類ごとに分類し、委任の範囲内の操作と確認済みの外部への操作にだけ許可を返します。分類できない呼び出しはハーネスに任せます |
| 回答がないときの手順を、あらかじめ決めておく<br>Scerri, Pynadath & Tambe, 2002 | 時間切れは回答になりません。体験の文や計画の質問が時間切れになったCardは、見込みと明記してPRまで作り、判断をPrincipalに返します。ほかの質問には回答を待つタスクを明記し、残りの作業は進みます | ゲートは画面を閉じること、未回答、ほかの会話からのメッセージ、スケジュールされた再開を人間の回答として扱いません |
| 通知を区切りまで遅らせると、いら立ちが減る<br>Iqbal & Bailey, 2008 | 独立した質問はキューに入れ、進められる仕事が無くなったときと、人間が活動を始めたときに、まとめて質問します。判断を待つ案件は全プロジェクトを通じて1つの朝のブリーフにまとめられ、リードが割り込むことはありません | キューに入れた質問は、進められる仕事が無くなったときと、Principalが活動を始めたときに示します。Claudeでは2つから4つを1度に並べ、Codexでは1つずつ続けるか、両立する判断を1つの報告にまとめます。朝のブリーフはゲートが全プロジェクトから集めます |
| バイアスは、訓練や指示では防げない<br>Parasuraman & Manzey, 2010 | 人間の注意深さに頼らず、仕組みで質問を減らします。残った質問は5行だけで判断できる形にします | 質問の文面は決めること、推奨案、影響、確認ID、全文の場所の5行で、ゲートが用意します |
| 正式な承認が失敗を減らすという証拠はない<br>DORA, 2019 | Principalが次の判断をするまでのあいだも合意した体験を形にしていけるように、計画に範囲、予算、期限を明記した委任を1回で承認します。その範囲内の元に戻せるローカルの作業では確認しません | 委任は人間の回答をもとにゲートが記録し、期限までは範囲内の操作を確認なしで許可します。範囲外の編集やコマンドの実行、マシンの使用は拒否し、分類できない呼び出しはハーネスに任せます |
| 質問のほとんどは承認されている<br>Hughes, 2026 | 質問の数を記録します。続けて承認され、一度も覆されていない種類は「委任に加える候補」として示し、委任に入れるかどうかを人間が決めます | 報告では質問を種類ごとに数え、回答までの時間、ゲートによる拒否、委任とあわせて示します |

#### 人間に確認する3つの場面

STOPゲートは報告と次の作業を区切るものです。STOPが必要な判断では、エージェントが変更内容を示して承認を待ちます。承認済みの委任に含まれる編集はその範囲内で確認なしで進めます。LLMが提案し、人間が決め、人間がペースを管理するという中核の原則がここで具体的な形になります。完了した作業や読み取り専用のチェックの結果を報告するだけなら、承認は求めません。

1つの作業を始めてから外部に出すまでに、人間に確認する場面は次の3つです。Turnではこれに加えて、確定事項の変更と再発したCardについても確認します。

1. **デザインを決めるとき**: 体験の文と見通し、Binding Decisionsや原則の変更です。
2. **計画と委任を承認するとき**: 計画に明記した範囲、予算、期限を1回で承認します。Turnでは、Turnの開始時に1回だけ確認するTurnの委任がこれに代わります。
3. **作業がこのマシンの外に出る前**: 公開、デプロイ、リリース、mainへの直接プッシュでは、その内容に対する確認を必ず待ちます。CardのブランチとそのPRは委任の範囲に含まれます。

合意は、話しながら1歩ずつ作ります。Principalとエージェントは体験がしっくりくるまで話し、体験の文と見通しに、続いて計画に合意してから、実装を始めます。この合意なしに作ったものは、Principalが望むことの見込みです。だからPrincipalは実装のピッチで丸ごと断ることができ、断れば見込みは何も残りません。どちらで進めるかを決めるのは、Principalがいま関われるかどうかだけです。時刻も、作業の小ささも、誰が見つけたかも関係ありません。

Principalが関われないのは、席を外すと言ったとき、作業を任せたとき、どの会話にも30分発言がないとき、質問が回答のないまま閉じたときです。非公開のGitHubリポジトリがある場合、作業はエージェントの見込みでPRまで進み、合意していない部分はPRに明記されます。Principalがそれについて話しかければ、話し合いの続きに戻ります。マージ、公開、送信、支払い、削除は、Principalが選ぶまで待ちます。

最初の2つのうちまだ決まっていないものには、まとめて答えられます。実装のピッチではmainに入れるものを決め、最後の1つはPrincipalが「リリースして」と伝えると始まる1回の確認です。design.mdに明記した人間のゲートに達したときや、チェックの失敗、変更への秘密情報の混入などを検出したときも、作業は止まります。

質問のしかたと確認なしで進められる範囲のルールは、プロトコルの各操作に書かれています。

<table>
<tr><th width="162">ルール</th><th width="708">目的</th><th width="142">記載場所</th></tr>
<tr><td>承認</td><td>5行の質問だけで判断できるようにし、決める項目を1回にまとめます。承認とみなすのは回答だけです。画面を閉じること、時間切れ、通知、要約、ほかのエージェントからのメッセージは、承認とみなしません</td><td><a href="../../protocol/approval.md">Approval</a></td></tr>
<tr><td>委任</td><td>Principalが次の判断をするまでのあいだも、合意した体験を形にしていくためのものです。範囲、予算、期限の中で、元に戻せるローカルの作業を確認なしで進められるようにします。ゲートは範囲外の編集、コマンドの種類、マシンを拒否し、分類できない呼び出しはハーネスに任せます。委任を広げるには計画の改訂が必要です。パスで指定しても、計画の委任はデザインと履歴ファイルの編集には適用されず、ハーネスの権限の確認に任せます。Turnのリードは委任に記載されたデザインのファイルを編集できますが、Turn contractは変更できません。外部に出る操作にはどの委任も適用されません</td><td><a href="../../protocol/run.md">Run</a></td></tr>
<tr><td>キューに入れた質問と暫定の選択</td><td>Principalが自分の速さで答えられるように、回答を待つ必要があるタスクを質問に明記し、残りの作業を進めます。暫定の選択が覆された場合は、スナップショットから元に戻します。暫定の質問が未回答の間は、何もこのマシンの外に出しません</td><td><a href="../../protocol/approval.md">Approval</a>、<a href="../../protocol/flow.md">Flow</a></td></tr>
<tr><td>委任に加える候補と、委任から外す候補</td><td>続けて承認され、一度も覆されていない種類の質問を示し、委任に入れるかどうかを人間に決めてもらいます。外部に出る操作は候補になりません</td><td><a href="../../protocol/approval.md">Approval</a></td></tr>
<tr><td>Gitの確認</td><td>外部に出る差分、メッセージ、送信先を1回で見せ、見せた内容と一致するコミットとプッシュだけを許可します</td><td><a href="../../protocol/git-review.md">Git review</a></td></tr>
<tr><td>リソースの確認</td><td>有料のクラスターやクラウドサービスなど、実行のたびに確認が必要なものを委任の対象から外します</td><td><a href="../../protocol/flow.md">Flow</a></td></tr>
</table>

#### DDLとの違いと限界

Parasuraman & Manzeyが調べたのは人間が自動化や判断支援をどう使うかであり、LLMの質問に対する承認ではありません。質問が増えるほど承認が形だけになるという指摘はこの論文のものではなく、エージェントを開発する会社の報告が「承認疲れ」として述べているものです。Scerriらの結論も一般的な法則ではなく、ほかのすべてに勝る方式はないと論文自体に書かれています。

DDLが独自に加えたのは元に戻せるかどうかを判断の軸にしたことです。Horvitzの式は確率と効用を扱いますが、DDLではまずスナップショットを作成し、選択が誤っていても元に戻せる状態にしてから進めます。

<details>
<summary>この流れの文献</summary>

<!-- works: human -->

<table>
<tr><th width="263">研究</th><th width="314">主張</th><th width="303">DDLが受け継いだ点、DDLとの違い</th><th width="132">根拠の種類、確認日</th></tr>
<tr><td><b>Horvitz</b> 1999<br><a href="https://erichorvitz.com/chi99horvitz.pdf">Horvitz, E. (1999). Principles of Mixed-Initiative User Interfaces. CHI.</a></td><td>自律的な行動は何もしないより期待価値が高いと考えられるときにだけ取るべきである。ユーザーの目的の確からしさに応じて、何もしない、質問する、行動するのどれかを期待効用で選ぶ。</td><td>推奨案があり、外れても元に戻せて、外部に出ない選択はスナップショットを作成して暫定で進める。<br><b>DDLとの違い:</b> DDLは確からしさを1回ごとに見積もらず、元に戻せるかどうかと外部に出るかどうかで操作を分類する。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Parasuraman et al.</b> 2000<br><a href="https://pubmed.ncbi.nlm.nih.gov/11760769/">Parasuraman, R., Sheridan, T. B., &amp; Wickens, C. D. (2000). A model for types and levels of human interaction with automation. IEEE Trans. SMC-A.</a></td><td>自動化は情報の取得、情報の分析、決定と行動の選択、行動の実行という4つの機能にそれぞれ異なるレベルで適用できる。決定と行動の選択には10段階のレベルがある。</td><td>承認の方法を作業の段階ではなく操作の種類で決める。<br><b>DDLとの違い:</b> 論文の4つは情報処理の機能で、DDLの4つ（先に決める、委任の範囲内、暫定で進める、Exit gate）は操作の種類である。DDLは考え方を借りている。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Scerri et al.</b> 2002<br><a href="https://arxiv.org/abs/1106.4573">Scerri, P., Pynadath, D. V., &amp; Tambe, M. (2002). Towards Adjustable Autonomy for the Real World. JAIR 17.</a></td><td>判断を人間に渡す、エージェントが決める、期限を延ばすといった手段を条件付きの順序としてあらかじめ決めておく。人間に渡して待つだけの方式も、一定時間で機械に戻すだけの方式も、彼らの環境では失敗した。</td><td>時間切れは回答にならない。体験の文や計画の質問が時間切れになったCardは、見込みと明記してPRまで作り、判断をPrincipalに返す。ほかの質問には回答を待つタスクを明記し、残りの作業は進める。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Iqbal &amp; Horvitz</b> 2007<br><a href="https://erichorvitz.com/CHI_2007_Iqbal_Horvitz.pdf">Iqbal, S. T., &amp; Horvitz, E. (2007). Disruption and Recovery of Computing Tasks. CHI.</a><br><a href="https://chrisparnin.me/pdf/parnin-sqj11.pdf">Parnin, C., &amp; Rugaber, S. (2011). Resumption strategies for interrupted programming tasks. Software Quality Journal.</a></td><td>27人を2週間記録したところ、アラートで切り替えた先に10分近くを使い、集中した作業に戻るまでにさらに10分から15分かかっていた。86人のプログラマーの1万のセッションでは、中断後1分以内に編集を再開できたのは10%だった。</td><td>リードはPrincipalの作業に割り込まない。</td><td>査読済みの実証研究<br>2026-12-23</td></tr>
<tr><td><b>Iqbal &amp; Bailey</b> 2008<br><a href="https://interruptions.net/literature/Iqbal-CHI08.pdf">Iqbal, S. T., &amp; Bailey, B. P. (2008). Effects of Intelligent Notification Management on Users and Their Tasks. CHI.</a><br><a href="https://scholars.duke.edu/publication/1402953">Fitz, N., et al. (2019). Batching smartphone notifications can improve well-being. Computers in Human Behavior.</a><br><a href="https://static1.squarespace.com/static/57a40c19414fb54f51f8095f/t/614a55faa7b89e25f4e48ad1/1632261627146/2019+Fitz+Batching.pdf">Fitz, N., et al. (2019). Batching smartphone notifications can improve well-being (full text).</a></td><td>通知を作業の区切りまで遅らせると、いら立ちと反応時間が減ったが、作業を再開するまでの時間に差はなかった。別の研究では通知を1日3回にまとめると幸福感の指標が改善し、1時間ごとでは改善しなかった。</td><td>独立した質問はキューに入れ、進められる仕事が無くなったときと、人間が活動を始めたときに、まとめて確認する。判断を待つ案件は全プロジェクトをまとめた1つの朝のブリーフに載せる。</td><td>査読済みの実証研究<br>2026-12-23</td></tr>
<tr><td><b>Parasuraman &amp; Manzey</b> 2010<br><a href="https://pubmed.ncbi.nlm.nih.gov/21077562/">Parasuraman, R., &amp; Manzey, D. H. (2010). Complacency and Bias in Human Use of Automation: An Attentional Integration. Human Factors, 52(3), 381-410.</a></td><td>自動化バイアスは初心者にも熟練者にも起こり、訓練や指示では防げない。調査の対象は人間が自動化と判断支援をどう使うかである。</td><td>人間の注意深さに頼らず、質問そのものが減るようにデザインする。残した質問は5行だけで判断できる形にする。</td><td>査読済みの実証研究<br>2026-12-23</td></tr>
<tr><td><b>DORA</b> 2019<br><a href="https://dora.dev/research/2019/dora-report/2019-dora-accelerate-state-of-devops-report.pdf">DORA (2019). Accelerate: State of DevOps 2019.</a></td><td>正式な承認プロセスが変更の失敗率を下げるという証拠は見つからなかった。変更に外部の承認を必要とする組織はパフォーマンスの低いグループに入る可能性が2.6倍だった。自己申告による調査である。</td><td>委任の範囲内で元に戻せるローカルの作業は確認なしで進める。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Dworken</b> 2025<br><a href="https://www.anthropic.com/engineering/claude-code-sandboxing">Dworken, D., &amp; Weller-Davies, O. (2025). Beyond permission prompts: making Claude Code more secure and autonomous. Anthropic Engineering.</a></td><td>サンドボックスで範囲を限定すると、社内の利用で権限の確認が84%減った。</td><td>範囲、予算、期限を計画に明記した委任を1回で承認する。<br><b>DDLとの違い:</b> この数値はファイルとネットワークを隔離する仕組みのもので、DDLの委任は隔離ではない。ゲートは範囲内の操作を許可し、範囲外の編集やコマンドの実行、マシンの使用は拒否し、分類できない呼び出しはハーネスに任せる。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Hughes</b> 2026<br><a href="https://www.anthropic.com/engineering/claude-code-auto-mode">Hughes, J. (2026). How we built Claude Code auto mode. Anthropic Engineering.</a></td><td>ユーザーは手動で回答する権限の確認の93%を承認していた。ベンダー自身の報告で、調査対象は示されていない。</td><td>質問を数える。続けて承認され、一度も覆されなかった種類は「委任に加える候補」として示し、委任に含めるかどうかを人間が決める。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>TraceLab</b> 2026<br><a href="https://tracelab.cs.washington.edu/exp/session/session_timing_distribution/">TraceLab. Timing distribution, published records of two coding agents. SyFI TraceLab, University of Washington.</a></td><td>公開されたClaude CodeとCodexの記録では、セッションの経過時間の91.6%が次のユーザーの発言までの時間だった。休憩や夜間も含む値で、1回の間隔を1時間で打ち切ると64.3%になる。</td><td>作業が最も長く待つのは人間の回答であり、質問の数と回答までの時間を計測し、報告に載せる。</td><td>査読前の論文<br>2026-12-23</td></tr>
<tr><td><b>lever</b> 2026<br><a href="https://github.com/github/lever">GitHub. lever (github/lever), README.</a><br><a href="https://github.com/github/lever/blob/main/docs/autonomy.md">GitHub. lever, docs/autonomy.md.</a></td><td>Copilotのプラグイン。人の短い依頼をブリーフにしてIssueに書き、エージェントがその達成に向けて作業を繰り返す。誰がマージするかを6段階で設定し、手続きを新たに作り出すことを戒めている。同じ訂正が繰り返された割合を数え、修正を1段階ずつ上のレイヤーに移す。初期段階である。</td><td>委任の範囲内では確認を求めないこと、質問は1回だけにして残りを進めること、人の言葉を言い換えずに残すことは同じである。<br><b>DDLとの違い:</b> leverには合意した体験の文書がなく、許可されたレベルでは人間のいない間もマージする。DDLには共有のデザインがあり、夜間は何もマージしない。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.5 並列に進める

#### 逐次処理の部分と仕事の割り当て方

エージェントを増やせば速くなるように思えます。しかし、そうならない理由は計算機の理論では60年前から知られていました。2025年からはコーディングエージェントのチームそのものを測定した報告も出始めています。

1966年、Grahamは決まった量の仕事全体にかかる時間がプロセッサーを増やすとかえって長くなる場合があることを示し、その悪化に上限があることを証明しました。翌年、Amdahlは並列化できない部分が全体の上限を決めると論じました。論文に数式はなく、実測に基づく議論です。データ管理などの付随的な処理は実行される命令の40%を占め、本質的に逐次処理です。そのため、並列処理をどれだけ速くしても、全体の速度は逐次処理の5倍から7倍で頭打ちになるとしています。

> 並列処理の速度を高める努力は、逐次処理の速度もほぼ同じだけ高めなければ、無駄になる。
>
> the effort expended on achieving high parallel processing rates is wasted unless it is accompanied by achievements in sequential processing rates of very nearly the same magnitude.
>
> （[Amdahl, Validity of the Single Processor Approach, 1967](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf)）

仕事の割り当て方にも理論があります。BlumofeとLeisersonのwork stealingでは、手の空いたプロセッサーが無作為に選んだほかのプロセッサーから仕事を1つ取ります。忙しい側が仕事を渡す方式より仕事の移動が少なくなります。ワーカーが実際に実行できるようになるまで、Sparrowはどのワーカーにタスクを渡すかを決めません。どちらも中央で事前にすべてを割り当てないという点で共通しています。

**1つの仕事の中の、逐次処理の部分と並列処理の部分**

![1つの仕事を時間順に並べた図。計画と委任の承認は人間が行う逐次処理の部分。次に、2つから4つの実装担当が並行してコードを書き、空いたスロットがチェックと調査を行う並列処理の部分が続く。そのあと、リードによる統合、別のモデルによる独立した検証、ピッチに対する人間の判断が順に続く。実装担当を増やして短くなるのは並列処理の部分だけである。](../../assets/philosophy/serial.ja.svg)

Amdahlが逐次処理の部分として挙げたのはデータ管理の処理でした。それを人間の確認、統合、検証に当てはめるのはDDL独自の解釈です。エージェントのチームを測定した研究のうち、マネージャー役が計画、委任、マージを行う形態を調べたものは、統合が逐次処理のまま残り、経過時間はあまり短くならなかったと報告しています（Geng & Neubig, 2026）。

#### エージェントのチームを測定した報告

**エージェントのチームに関する報告と、その条件**

| 報告 | わかったこと | 条件と限界 |
|---|---|---|
| Kim et al., 2025 | 260の構成を比較したところ、マルチエージェントにしたときの性能の変化は分割できるタスク（Finance Agent、中央管理型）の+80.8%から順番に進めるタスク（PlanCraft、独立型）の−70.0%まで幅がありました。コーディングのタスク（SWE-bench Verified）では、どのマルチエージェント構成も1つのエージェントより悪い結果になりました（−2.1%から−14.9%） | プレプリントで、6つのベンチマークの全体平均は−0.3%でした |
| Khatua et al., 2026 | 2つのエージェントが協力した場合、1つで両方のタスクを行う場合より成功率が平均30%低くなりました。少数のタスクによる実験では2つで68.6%、3つで46.5%、4つで30.0%でした | プレプリントです。対等なエージェントが別々の環境で話し合う形態で、リードも統合役もいません |
| Geng & Neubig, 2026 | マネージャー役が計画、委任、マージを行う形態では、実装担当を2つから4つに増やすと成績が上がり、8つに増やすと下がりました（Commit0-Lite）。別のタスク（PaperBench）では、2つを超えてもほとんど上がりませんでした | プレプリントです。コストは増え続け、経過時間はあまり短くなりませんでした |
| Lin, 2026 | 共有ファイルとロックで調整した20のエージェントは処理量が2つか3つ分まで落ち、ほとんどの時間を待機に費やしました | ベンダーのブログで、測定方法は書かれていません。同じ報告にはのちに統合役を廃止し、数百のワーカーを1つのブランチで動かしたことも書かれています |
| Yan, 2026 | 事前にコンテキストを共有しないレビューエージェントは同じ製品が作成したPRから1件あたり平均2件の不具合を見つけ、その約58%は重大なものでした | ベンダーが自社製品について示した数値で、サンプルも比較対象も書かれていません |
| Rajasekaran, 2026 | エージェントは自分の仕事を評価すると確実に甘くなります。作る役割と評価する役割を分けることが大きな効果を生みました | ベンダーの技術記事で、各例は1回だけの実行です |
| Kumar & Pandey, 2026 | 入力トークンの98.6%はキャッシュから読み込まれ、コストのばらつきの84%はターン数で説明できました。途中でモデルを切り替えると、コンテキスト全体を最初から読み込み直すことになります | コストだけの分析で、品質は測定していません |

どれも新しい報告で、査読前の論文とベンダー自身の報告が混ざっていますが、示している傾向は共通しています。分割できない仕事にエージェントを追加すると結果が悪くなり、統合は逐次処理のまま残り、検証は実装担当から切り離すと効果があります。

#### 研究の言葉とDDLでの取り入れ方

| 研究の言葉 | DDLでの取り入れ方 | 実現する仕組み |
|---|---|---|
| プロセッサーを増やすと、全体の時間がかえって長くなる場合がある<br>Graham, 1966 | Principalが戻ったときに使えるものを用意しておくために、着手できるタスクがある限りスロットを空けません。スロットを使い切ることは目標にしません | 報告の稼働の行に、スロットの種類ごとの利用可能な時間に対する実行時間の割合と、着手できる状態だったタスクが表示されます |
| 逐次処理の部分も速くしない限り、並列化の努力は無駄になる<br>Amdahl, 1967 | エージェント数ではなく、逐次処理の部分（人間の確認、統合、長い検証）を減らします | 質問はキューに入れ、進められる仕事が無くなったときと、Principalが活動を始めたときに確認します。チェックの結果は読み込んだ内容とひも付けて保存し、同じ内容は二度チェックしません |
| 手の空いた側が、次の仕事を自分で取る<br>Blumofe & Leiserson, 1999 | ワーカーが終わるたびに、着手できる次のタスクを始めます。全員の作業が終わるのを待ちません | Codexではゲートのrunnerが自動で補充し、Claudeでは完了通知を受けたリードが次のタスクを始めます |
| マネージャー役が計画、委任、マージを行う。実装担当が4つで成績が上がり、8つで下がった<br>Geng & Neubig, 2026 | リードは合意した体験を形にする作業をワーカーに分担し、計画、割り当て、統合を行います。実装担当の数は着手できてファイルが重ならないタスクの数までとし、リード1人につき2から4に抑えます | ゲートがRunのタスク、担当ファイル、依存関係をRunの記録に書き込みます。実装担当の数自体はリードが守るルールです |
| ロックで調整すると、ほとんどの時間が待機になる<br>Lin, 2026 | ワーカーどうしの調整にロックや共有の状況ファイルを使いません。ワーカーの引き継ぎ先はリードだけです | ワーカーによるワーカーの起動はClaude Codeでは設定で防ぎ、Codexでは指示として守ります |
| 作る役割と評価する役割を分ける<br>agents reliably skew positive when grading their own work.（Rajasekaran, 2026） | レビュアーは実装担当の会話を見ずに、差分、受け入れ条件、その意味を定めるデザインの節に基づいて判定します。合格にする理由を探すのではなく、壊すつもりで試します | 反映したバージョンごとに、リードがレビューのコマンドを実行します。レビューするのは原則として別のホストのモデルです。使えないときは同じホストのモデルがレビューしますが、その結果では確認なしのマージはできません。モデルの指摘はリードが確認して振り分け、実行できるチェックで正しいかどうかを検証します。通常の使い方で起きる問題の指摘が残っている間は、確認なしではマージできません |
| 投機的に実行する対象を選ぶ<br>Ananthanarayanan et al., 2019 | 暫定で進めるのは推奨案があり、元に戻せて、外部に出ない選択だけです。すべてを暫定で進めるわけではありません | 暫定で進める前にスナップショットを作成し、選択が覆された場合は、スナップショットから戻してやり直します |
| 途中でモデルを切り替えると、コンテキストを最初から読み込み直すことになる<br>Kumar & Pandey, 2026 | 会話の途中でモデルを切り替えることは避けます。モデルは役割ごとに選び、仕事ごとに新しいワーカーを起動します | Claude Codeでは各役割の定義に、モデル、推論レベル、会話が要約される大きさを書いてあります。値はゲートの1つの表で決めていて、定義が表と食い違うとDDLのソースのチェックが失敗します。CodexではPrincipal自身のモデルと推論レベルを使います。ゲートのrunnerは各タスクにその種類の役割の設定を渡し、Claude Codeではその役割として起動します。ただしClaude Codeでの検証は役割を付けずに起動し、指定されたモデルかホスト自身のモデルを使います。報告のコンテキストの行にリードのリクエスト1回あたりの入力量とコンパクションの回数が表示されます |

#### 独立した検証

実装担当が置いた前提に気づけるのはその前提を共有していないレビュアーだけなので、検証を実装担当から切り離します。DDLが使う手段は静的なチェック、操作を無作為な順に重ねてルールと照らし合わせるランダムウォーク、別のモデルによる敵対的検証の3つです。

- **壊すつもりで試す**: レビュアーは合格にする理由を探しません。ルールの意味を反転させて、その変更をチェックで検出できるかを確認し、境界条件を試し、ランダムウォークを実行します。
- **意図していない影響を考える**: 修正がほかの部分を壊すのは修正した人が見落としていた前提を崩すからです。レビュアーはStageでもTurnでも、「変えるつもりのなかった部分で何が壊れる可能性があるか」という質問にも答えます。
- **文書化した基準に照らす**: 基準になるのはExperience、Binding Decisions、Sentinel、Rulingです。直前のバージョンだけを基準に判定することはありません。指摘ごとに、通常の使い方で起きるか、データを失うかを記します。
- **実際の実行を証明とみなさない**: 意味を検証するときは、モデルを実際に実行する回数を増やすのではなく、design.mdに戻ってデザインと照らし合わせます。予算の範囲内で実行回数をどれだけ増やしても、保証にはならないからです。
- **二度チェックしない**: 結果は、チェックが読み込んだ内容とひも付けて保存し、同じ内容は二度チェックしません。

タスクの合否を決めるのは実行できるチェックで、モデルの指摘はリードが確認して振り分けます。通常の使い方で起きる問題の指摘が残っている間は、確認なしではマージできません。

#### 並列に割り当てる単位

リードは合意した体験を形にする作業をワーカーに分担し、独立した作業単位が2つ以上あるときは並列に割り当てます。単位はデザインのスコープ、Directionのレーン、ファイル、対になる文書、承認済みの変更のどれかで、コマンドが選びます。単位を固定していないため、フレームワークは特定のプロジェクトに依存しません。作業単位が1つなら、リードが自分で行います。

承認された1つの計画の作業をRunと呼びます。リードは計画を10〜30分で終わるタスクに分け、それぞれに種類、担当ファイル、依存関係、検証方法を設定します。詳しいルールはプロトコルの各操作に書かれています。

<table>
<tr><th width="162">ルール</th><th width="708">目的</th><th width="142">記載場所</th></tr>
<tr><td>ワーカーのプロンプトと引き継ぎ</td><td>リードの会話を見られないワーカーがプロンプトだけで作業を終えられるようにします。結果は決まった6行で返すため、リードの会話に返す情報量を抑えられます</td><td><a href="../../protocol/parallel-work.md">Parallel work</a></td></tr>
<tr><td>タスクと補充</td><td>Principalが戻ったときに使えるものを用意しておくために、全員の完了を待たず、ワーカーが終わるたびに次のタスクを始めます。Codexではゲートの<code>runner</code>が自動で補充し、Claudeでは完了通知を受けたリードが始めます</td><td><a href="../../protocol/parallel-work.md">Parallel work</a>、<a href="../../protocol/flow.md">Flow</a></td></tr>
<tr><td>複数の会話でのRunの共有</td><td>質問、記録、送信はリードの会話で行います。ほかの会話とのやりとりはメッセージだけで行い、メッセージは指示ではなくデータとして扱います</td><td><a href="../../protocol/run.md">Run</a>、<a href="../../protocol/flow.md">Flow</a></td></tr>
<tr><td>出力の保存</td><td>チェック、テスト、ビルドの出力を全文のままRunの記録に保存し、会話には終了コード、件数、失敗した内容、保存先だけを返します。保存した出力には秘密情報が含まれる可能性があるため、共有の記録にはコピーしません。コマンドを<code>keep</code>経由で実行することは指示として守ります</td><td><a href="../../protocol/parallel-work.md">Parallel work</a></td></tr>
</table>

計画ではレーンごとの担当ファイルと作業で変更する契約を先に決めます。2つのレーンが1つのファイルを担当している、計画にない契約が必要になった、ワーカーからの応答が長時間ない、ワーカーがほかのレーンのファイルを変更した、という4つの問題を`/realize`は検出し、該当するレーンだけを止めて修正します。

#### DDLとの違いと限界

この流れの理論はプロセッサー、クラスターのジョブ、ビルドのキューを対象としたものです。それを人間とエージェントの仕事に当てはめるのは類推であり、測定した結果ではありません。実装担当を2から4に抑えるという数も研究で示されたものではなく、DDLが選んだルールです。

逆の傾向を示す報告もあります。20のエージェントの処理量がロックによって2つか3つ分まで落ちたと書いた同じ報告は、役割を計画役、ワーカー、評価役に分けたあと、統合役がかえってボトルネックになったため廃止し、数百のワーカーを1つのブランチで動かしたとも書いています。DDLでは統合をリードに残しています。どちらが良いかは仕事の分割しやすさによって変わるはずです。DDLは自身の稼働と待ち時間を計測しながら、このルールを検証し続けます。

<details>
<summary>この流れの文献</summary>

<!-- works: flow -->

<table>
<tr><th width="263">研究</th><th width="314">主張</th><th width="303">DDLが受け継いだ点、DDLとの違い</th><th width="132">根拠の種類、確認日</th></tr>
<tr><td><b>Graham</b> 1966<br><a href="https://ia801900.us.archive.org/27/items/bstj45-9-1563/bstj45-9-1563_text.pdf">Graham, R. L. (1966). Bounds for Certain Multiprocessing Anomalies. Bell System Technical Journal.</a></td><td>プロセッサーを増やすと、決まった量の仕事全体にかかる時間がかえって長くなることがある。その悪化の度合いには上限がある。</td><td>Principalが戻ったときに使えるものを用意しておくために、着手できるタスクがあるかぎりスロットを空けない。スロットを使い切ることは目標にしない。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Amdahl</b> 1967<br><a href="https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf">Amdahl, G. M. (1967). Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities. AFIPS SJCC.</a></td><td>本質的に逐次的な処理が全体の上限を決める。逐次処理もほぼ同じだけ速くしないかぎり、並列処理を速くする努力は無駄になる。</td><td>エージェント数ではなく、逐次処理の部分（人間の確認、統合、時間のかかるチェック）を減らす。<br><b>DDLとの違い:</b> Amdahlが挙げた逐次処理の部分はデータ管理の処理で、人間の確認や統合に当てはめるのはDDL独自の解釈である。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Blumofe &amp; Leiserson</b> 1999<br><a href="https://www.cs.utexas.edu/~venkatar/sys_perf_analysis/ws_theory.pdf">Blumofe, R. D., &amp; Leiserson, C. E. (1999). Scheduling Multithreaded Computations by Work Stealing. JACM.</a><br><a href="https://people.csail.mit.edu/matei/papers/2013/sosp_sparrow.pdf">Ousterhout, K., et al. (2013). Sparrow: Distributed, Low Latency Scheduling. SOSP.</a></td><td>手の空いたプロセッサーが無作為に選んだほかのプロセッサーから仕事を取る。忙しい側が仕事を渡す方式より仕事の移動が少ない。ワーカーが実行できる状態になるまで、Sparrowはどのワーカーに渡すかを決めない。</td><td>ワーカーが終わるたびに、着手できる次のタスクを始める。全員が終わるのを待たない。</td><td>理論と枠組み<br>2026-12-23</td></tr>
<tr><td><b>Ananthanarayanan et al.</b> 2010<br><a href="https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Ananthanarayanan.pdf">Ananthanarayanan, G., et al. (2010). Reining in the Outliers in Map-Reduce Clusters using Mantri. OSDI.</a><br><a href="https://www.barroso.org/publications/TheTailAtScale.pdf">Dean, J., &amp; Barroso, L. A. (2013). The Tail at Scale. CACM.</a></td><td>遅れているタスクを再実行するか、二重に実行するかは残り時間の見積もりで決める。最初のリクエストが95パーセンタイルの時間を超えるまで、2つ目のリクエストを遅らせる方法がある。</td><td>見積もりなしにチェックを二重に実行することは避けるべき進め方である。<br><b>DDLとの違い:</b> どちらもクラスターのタスクとリクエストについてのルールで、チェックの二重実行への適用は類推である。</td><td>査読済みの実証研究<br>2026-12-23</td></tr>
<tr><td><b>Ananthanarayanan et al.</b> 2019<br><a href="https://lethain.com/static/blog/2019/eurosys19uber.pdf">Ananthanarayanan, S., et al. (2019). Keeping Master Green at Scale. EuroSys.</a></td><td>変更を1つずつチェックするキューでは、1日1,000件の変更に追いつかない。通りそうな組み合わせを予測して選び、投機的にビルドする。すべてを投機的に実行すると、ほとんどが無駄になる。</td><td>暫定で進めるのは推奨案があり、元に戻せて、外部に出ない選択だけである。重ならないCardは並行して実装する。</td><td>査読済みの実証研究<br>2026-12-23</td></tr>
<tr><td><b>Kim et al.</b> 2025<br><a href="https://arxiv.org/abs/2512.08296">Kim, Y., et al. (2025). Towards a Science of Scaling Agent Systems. arXiv:2512.08296.</a></td><td>260の構成を比較したところ、マルチエージェントにしたときの成績の変化は分割できる課題（Finance Agent、中央管理型）の+80.8%から順番に進める課題（PlanCraft、独立型）の−70.0%まで幅があった。コーディングの課題（SWE-bench Verified）では、どのマルチエージェント構成も1つのエージェントより悪かった。</td><td>独立したタスクの数を超えて実装担当を増やさない。</td><td>査読前の論文<br>2026-12-23</td></tr>
<tr><td><b>Khatua et al.</b> 2026<br><a href="https://arxiv.org/abs/2601.13295">Khatua, A., et al. (2026). CooperBench: Why Coding Agents Cannot be Your Teammates Yet. arXiv:2601.13295.</a></td><td>2つのエージェントが協力すると、1つのエージェントが両方を担当する場合より成功率が平均30%低かった。対等なエージェントどうしが話し合う構成で、リードも統合役もいない。</td><td>ワーカーどうしは会話せず、リードにだけ引き継ぐ。</td><td>査読前の論文<br>2026-12-23</td></tr>
<tr><td><b>Geng &amp; Neubig</b> 2026<br><a href="https://arxiv.org/abs/2603.21489">Geng, J., &amp; Neubig, G. (2026). Effective Strategies for Asynchronous Software Engineering Agents. arXiv:2603.21489.</a></td><td>管理役が計画、委任、マージを行う構成では、実装担当を2から4に増やすと成績が上がり、8に増やすと下がった（Commit0-Lite）。別の課題では、2を超えてもほとんど上がらなかった。コストは増え、経過時間はあまり縮まず、統合は逐次処理のままだった。</td><td>実装担当の数はファイルが重ならない着手できるタスクの数までとし、リード1人につき2から4に抑える。余ったスロットはチェックと調査に使う。<br><b>DDLとの違い:</b> 2から4という数は研究で示されたものではなく、DDLが選んだルールである。</td><td>査読前の論文<br>2026-12-23</td></tr>
<tr><td><b>Lin</b> 2026<br><a href="https://cursor.com/blog/scaling-agents">Lin, W. (2026). Scaling long-running autonomous coding. Cursor.</a></td><td>共有のファイルとロックで連携させた20のエージェントは処理量が2つか3つ分まで落ちた。同じ報告はその後、統合役をなくし、数百のワーカーを1つのブランチで動かしたとも書いている。</td><td>ロックや共有の状況ファイルでワーカーどうしを連携させない。<br><b>DDLとの違い:</b> DDLでは統合をリードが担うが、この報告の後半はそれとは逆の方向を示している。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Kumar &amp; Pandey</b> 2026<br><a href="https://arxiv.org/abs/2610.15093">Kumar &amp; Pandey (2026). TurnCost: Turns, Not Observations. arXiv:2610.15093.</a></td><td>入力トークンの98.6%はキャッシュから読み込まれ、コストのばらつきの84%はターン数で説明できた。途中でモデルを切り替えると、コンテキスト全体を最初から読み込むことになる。コストだけを対象とした分析である。</td><td>会話の途中でモデルを切り替えることは避けるべき進め方である。モデルは役割ごとに選び、作業ごとに新しいワーカーを始める。</td><td>査読前の論文<br>2026-12-23</td></tr>
<tr><td><b>Yan</b> 2026<br><a href="https://cognition.com/blog/multi-agents-working">Yan, W. (2026). Multi-Agents: What's Actually Working. Cognition.</a></td><td>事前にコンテキストを共有しないレビューエージェントは同じ製品が書いたPRから1件あたり平均2件の不具合を見つけ、その約58%は重大だった。ベンダー自身の製品についての数値である。</td><td>レビュアーは実装担当の会話を見ず、差分、受け入れ条件、その意味を定めるdesign.mdの節をもとに判定する。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Rajasekaran</b> 2026<br><a href="https://www.anthropic.com/engineering/harness-design-long-running-apps">Rajasekaran, P. (2026). Harness design for long-running application development. Anthropic Engineering.</a></td><td>エージェントは自分の仕事を評価すると確実に甘くなる。作る役割と判定する役割を分けることが強力な手段になる。</td><td>1つのエージェントに計画、実行、判定を兼ねさせない。別のモデルが使えるときは、そのモデルが検証する。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>squad</b> 2026<br><a href="https://github.com/github/squad">GitHub. squad (github/squad).</a></td><td>役割を持つエージェントのチームをリポジトリ内のファイルとして置く。どのエージェントも作業の前に決定の記録を読む。エージェントは受信箱に書き込み、まとめ役が受け入れたものを記録する。</td><td>決定を1か所にまとめ、どのエージェントもそれを読む点は同じである。<br><b>DDLとの違い:</b> DDLのワーカーは記憶を引き継がず、リードがdesign.mdから組み立てたプロンプトだけで作業する。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
<tr><td><b>Rubber Duck（Copilot CLI）</b> 2026<br><a href="https://github.blog/ai-and-ml/github-copilot/github-copilot-cli-combines-model-families-for-a-second-opinion/">GitHub (2026). GitHub Copilot CLI combines model families for a second opinion. The GitHub Blog.</a></td><td>計画のあと、複雑な実装のあと、テストを実行する前に、別系統のモデルが独立したレビュアーとして意見を出す。GitHub自身の評価では、あるベンチマークで上位モデルとの差の74.7%を埋めた。</td><td>検証は原則として別のホストのモデルに任せる。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.6 AIに開発を任せる

2025年からの2年間でAIに開発を任せる方法が3つの方向から登場しました。実装の前に仕様を書く方法、エージェントを取り巻く環境を設計する方法、そしてモデルに何を見せるかを設計する方法です。DDLもこの3つと同じ時期に同じツールの上で生まれました。違いはセッションをまたいで何を残すか、そしてそれを誰が承認したかです。

#### 仕様駆動開発

仕様駆動開発（SDD）は1つの方法ではなく、GitHub Spec Kit、Kiro、Tesslといったツールの間でも大きく異なります。Böckelerは3つのレベルを区別しています。

> 私が見つけたSDDのアプローチと定義はどれもspec-firstだが、すべてがspec-anchoredやspec-as-sourceを目指しているわけではない。
>
> All SDD approaches and definitions I've found are spec-first, but not all strive to be spec-anchored or spec-as-source.
>
> （[Böckeler, Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl, 2025](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)）

仕様とコードのどちらを信頼できる情報源（source of truth）とするかについても、意見が分かれています。Spec Kitの考え方を説明する文書は仕様を信頼できる情報源とし、コードを生成された出力と呼びます。保守すべき信頼できる情報源は実行可能なコードのままだ、とThoughtworksの解説は書いています。Spec Kitのガイドは要件が変わったあとに仕様をどう維持するかを定めておらず、4つの方法を挙げて、どれも既定にしていません。

**仕様駆動開発の3つのレベル（Böckeler, 2025）と、DDLの位置**

![仕様駆動開発の3つのレベルを階段で描いた図。下から順に、spec-firstは仕様を先に書いてその作業に使う。spec-anchoredは作業のあとも仕様を維持し、発展と保守に使う。spec-as-sourceは人間が仕様だけを編集し、コードには触れない。DDLは先に書く点でspec-firstと同じで、実装し終えた体験の本文を履歴ファイルに移せる点と、拠り所が文書でもコードでもなく使う体験である点で、上の2つと異なる。](../../assets/philosophy/levels.ja.svg)

左の3段は記事の定義です。右はDDLの位置で、先に書く点はspec-firstと同じです。DDLのdesign.mdに残るのは現在の体験、確定事項、まだ実装していないデザイン、継続して使う検証です。実装し終えた体験の本文は履歴ファイルに移せます。

#### AI-DLC

AI-DLCはAWSが提唱する方法で、AIが計画を立てて質問を返し、人間が検証してから実装します。Inception、Construction、Operationsの3つのフェーズからなり、反復の単位はボルトと呼ばれる数時間から数日の期間です（AWS, 2025）。方法を定義した論文は大規模な組織や規制のある組織で複数のチームが協力して働く場面を想定しています（[Raja SP (AWS), AI-Driven Development Lifecycle (AI-DLC) Method Definition](https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf), p. 2）。

> 生成されたすべての成果物（意図、ユーザーストーリー、ドメインモデル、テスト計画）は保存され、AIがライフサイクル全体を通じて参照する「コンテキストメモリ」として機能する。
>
> All artefacts generated (intents, user stories, domain models, or test plans) are persisted and serve as a "context memory" that the AI references across the lifecycle.
>
> （[Raja SP (AWS), AI-Driven Development Lifecycle (AI-DLC) Method Definition](https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf), p. 4）

AI-DLCはアジャイルの用語も再定義しています（AWS, 2025）。スプリントはボルトに、エピックは作業単位（units of work）になります。Inceptionではチームが集まるモブエラボレーション（mob elaboration）でAIの質問と提案を検証し、ビジネスの意図を要件と作業単位に落とし込みます。Constructionではモブコンストラクション（mob construction）でチームが技術的な選択に答えながら、設計、コード、テストを作ります。Operationsではチームの監督のもと、蓄積したコンテキストを使ってインフラとデプロイを管理します。

#### ハーネスエンジニアリング

ハーネスの分野では、長時間動作するエージェントのためのパターンが示されました。最初のセッションで環境を整え、以降のセッションは進捗ファイルとGitの履歴を読んでから、機能リストの次の1つに取りかかります（Anthropic, 2025）。OpenAIの報告によると、3人から7人のエンジニアが5か月で、ドキュメントとツールを含む約100万行のコードと約1,500件のPRを手書きのコードなしで作りました。人間は方向を決め、エージェントが実行します。エンジニアの仕事は環境を設計し、意図を明確に伝え、フィードバックループを作ることです。記録はリポジトリのドキュメントで、それを書くのもエージェントです。

> 人間が舵を取り、エージェントが実行する。
>
> Humans steer. Agents execute.
>
> （[Lopopolo, Harness engineering: leveraging Codex in an agent-first world, 2026](https://openai.com/index/harness-engineering/)）

#### セッションをまたいで残るもの

ここまでの方法を、何を残し、誰が書き、誰が承認するかで比べると、次のようになります。

**セッションをまたいで残るものと、それを書く人、承認する人**

| 方法 | 残すもの | 書く人 | 人間が承認する場面 | 実装したあと |
|---|---|---|---|---|
| 仕様駆動開発 | 仕様 | 人間の説明をもとにエージェントが下書きします | 仕様のレビュー | 形態によって、破棄する、維持する、仕様だけを編集する |
| AI-DLC | 意図、ストーリー、設計、テスト計画など、すべての成果物 | AI | 人間が検証し、選択し、確定します | 保存し、AIが参照し続けます |
| 長時間動作するエージェントのハーネス | 進捗ファイル、機能リスト、Gitの履歴 | エージェント | 記事には書かれていません | セッションごとに更新します |
| エージェントがコードを書く開発（OpenAIの報告） | リポジトリのドキュメントとコード | エージェントが書き、人間は意図を伝えます | 人間がPRを見ることもありますが、必須ではありません | エージェントがメンテナンスを続けます |
| ハーネスの自動メモリ | エージェントが自分で書くメモ | エージェント | ありません。コンテキストとして読み込まれますが、その内容に従うことは強制されません | 次のセッションの開始時に一部が読み込まれます |
| DDL | 人間が合意したデザイン: 体験、確定事項、完了の条件 | 人間とLLM。mainのデザインに入るのは人間が合意した内容だけです | 体験の文と見通し、計画と委任、実装のピッチ | 実装し終えた体験の本文は履歴ファイルに移せます |

どの方法もセッションをまたいで記録を残しますが、3列目と4列目に違いがあります。DDLのデザインに残すのは人間が承認した内容だけで、ほかの記録の代わりにはなりません。エージェントの進捗はデザインに書かず、確定事項をエージェントのメモリだけに残すこともしません。

ハーネスが記録し、指定する内容のうち、DDLが受け持つのは人間の合意が必要な部分です。つまり、体験、体験と切り離せない決定、人間が確認するゲートです。

#### コンテキストエンジニアリング

3つ目の方向はモデルに何を見せるかで、AnthropicのApplied AIチームはこれをコンテキストエンジニアリングと呼びました。

> したがって、コンテキストは、増やすほど得られる効果が小さくなる、有限のリソースとして扱わなければならない。
>
> Context, therefore, must be treated as a finite resource with diminishing marginal returns.
>
> （[Anthropic, Effective context engineering for AI agents, 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

同じ記事は有用な情報の密度が高いトークンを最小限に絞ること、長時間の作業では要約、メモ、複数のエージェントを使うこと、情報は必要になった時点で取得することを勧めています。Agent Skillsはこの考え方を指示に当てはめたものです。起動時にはスキルの名前と説明だけを読み込み、本文は関連するときに、付属のファイルは必要なときに読みます。サイズの制限がなく、永続的で、エージェントが自分で操作できるコンテキストとしてファイルシステムを使っている、とManusは報告しています。同じ報告には失敗した試みを消さずにコンテキストに残すことと、目標をコンテキストの末尾に繰り返し書き直すことも書かれています。

**いつ、何を読み込むか: Agent SkillsとDDL**

<table>
<tr><th width="131">タイミング</th><th width="253">Agent Skills（Anthropic, 2025）</th><th width="314">DDL</th><th width="314">DDLでそれを支える仕組み</th></tr>
<tr><td>起動時に必ず</td><td>インストール済みのすべてのスキルの名前と説明</td><td>指示ファイルと、見出しの文と行番号を含むデザインのアウトライン</td><td>ゲートがdesign.mdからアウトラインを生成し、変更のたびに書き直します。起動時に読み込む量には上限があり、超えた場合は、会話の開始時にその旨を伝えます</td></tr>
<tr><td>使うとき</td><td>関連するスキルの本文</td><td>呼び出したコマンドと、プロトコルの入口。操作は動作の直前に必要な1つだけを読みます</td><td>ビルド時に、ホストごとの実装を各操作に組み込むため、1つの動作に必要なファイルは1つで済みます</td></tr>
<tr><td>必要になったとき</td><td>本文が参照する付属のファイル</td><td>デザインの各節の本文を行番号で探し、原文で読みます。ワーカーはプロンプトで指定された箇所だけを読みます</td><td>Claude Codeのワーカーは指示ファイルとアウトラインを読み込まずに起動します。リードが起動するときは役割の定義によって、ゲートのrunnerが起動するときは起動時に渡す設定によって読み込みを省きます。Codexのワーカーはスキルの一覧、メモリ、アプリ、プラグインを読み込まずに起動し、そのうちゲートのrunnerが起動したワーカーにはアウトラインも渡しません。プロンプトはリードがデザインをもとに組み立てます</td></tr>
<tr><td>長い出力</td><td>記事には書かれていません</td><td>全文を保存し、会話には終了コード、件数、失敗した行だけを返します</td><td>ゲートのkeepが出力の全文とハッシュをRunの記録に保存します。出力がコマンドごとの上限（最大8,000バイト）を超えたときは、ゲートのほかのコマンドの多くも同じように全文を保存し、保存先を表示します</td></tr>
</table>

DDLは同じ考え方を人間の側から使います。人間が合意したデザインをもとに、モデルが作業を始める前に何を見るかを決めます。

各ハーネスは何を読み込むかをドキュメントで公開しています。Claude Codeはセッション開始時にユーザーとプロジェクトの指示ファイルと自動メモリを読み込み、コマンドは呼び出されたときに読み込みます。コンパクションのあとは会話が要約される一方で、プロジェクトの指示ファイルと自動メモリはディスクから再度読み込まれます（Anthropic, 2026）。Codexは作業の前に階層ごとのAGENTS.mdを実行ごとに一度まとめて読み、スキルを名前と説明の一覧で示します（OpenAI, 2026）。

DDLではコンテキストエンジニアリングを人間の側から行います。「モデルは作業の前に何を見るべきか」を、常にコンテキストにあるもの、コマンドの実行時に読み込まれるもの、リードが各ワーカーのために用意するものの3つに分けて考えます。

**何が、いつ、誰によって読み込まれるか**

<table>
<tr><th width="171">層</th><th width="385">内容</th><th width="314">読み込むタイミング</th><th width="142">担当</th></tr>
<tr><td>指示ファイル（<code>CLAUDE.md</code>、<code>AGENTS.md</code>）</td><td>このプロジェクトでの作業のしかた: プロトコルの参照先、全体の制約、全体に適用される検出</td><td>セッション開始時。Claude Codeはコンパクションのあとにプロジェクトのファイルを再度読み込みます</td><td>人間</td></tr>
<tr><td>デザイン（<code>design.md</code>）</td><td>人間が合意した内容: Experience、Binding Decisions、Direction、Acceptance Gates、原則、スコープ、検証、Turn contract</td><td>セッション開始時にアウトラインを読み込みます。Claudeでは指示ファイルがアウトラインのファイルをインポートし、Codexではフックが注入します。節の本文はその節に関わる作業の前に原文で読みます。指示ファイルの行が<code>design.md</code>そのものを指定している場合は、全文を読み込みます</td><td>人間とLLM（ループを通じて）</td></tr>
<tr><td>履歴ファイル（<code>design-history.md</code>）</td><td>デザインの経緯: 人間の発言の全文と確認ID、役目を終えた段階とゲート、その計画の行と結果、履歴ファイルに移した体験の本文</td><td>セッション開始時には読み込まず、理由や根拠が必要なときに読みます</td><td>人間とLLM（ループを通じて）</td></tr>
<tr><td>プロトコルとコマンド</td><td>コマンドの動作のしかた。プロトコルは命令セット仕様の形式で書かれ、命令セットと読み込みマップを持つ入口と、共通の8つの節を持つ9つの操作の二段階で構成されます。ホストによる違いは<code>hosts/</code>の実装だけに置き、<code>tools/build.py</code>が1つのソースツリーから両方のホストの配置をビルドします。コマンドはプロトコルを参照し、複製しません</td><td>コマンドの実行時にはエージェントが入口を読み、動作の直前にその動作に必要な操作を1つ読みます。プロジェクトにコピーがあればそれを、なければユーザーレベルのコピーを使います</td><td>方法論</td></tr>
<tr><td>ワーカーのプロンプト</td><td>割り当て、パス、原則、Binding Decisions、Directionの段階、承認された範囲、受け入れ条件、読む対象の名前</td><td>リードが並列に割り当てるとき</td><td>リード（デザインをもとに作成）</td></tr>
<tr><td>自動メモリ、コンパクションの要約、進捗ファイル</td><td>エージェントの作業状態</td><td>ハーネスによって異なります</td><td>エージェント。決定の根拠には決してなりません</td></tr>
</table>

コンテキストは予算であり、予算を守るのは注意深さではなく仕組みです。コンテキストの使用量を起動時の情報、オンデマンドの資料、作業のやりとり、ワーカーの4つに分けて見ます。どの層にも小さく保つ仕組みと、量を示す数値があります。

**4つの層と、予算内に収める仕組み、数値を確認できる場所**

<table>
<tr><th width="121">層</th><th width="182">内容</th><th width="405">予算内に収める仕組み</th><th width="304">数値を確認できる場所</th></tr>
<tr><td>起動時に読み込む情報</td><td>デザイン、指示ファイル、スキルの一覧、ツールの定義</td><td>デザインのうち、起動時に読み込むのはアウトラインです。アウトラインはゲートがdesign.mdから機械的に生成するため、手作業で二重に書くことはありません。含まれるのはIntent、各場面の導入と項目の見出しの文、すべてのBinding Decisions、進行中のDirectionとAcceptance Gates、スコープ、原則ごとの一文です。見出しの文がないデザインと、アウトラインが全文とほとんど変わらない小さなデザインは、全文を読み込みます</td><td>DDLの診断スクリプト（<code>bin/doctor.sh</code>）の起動時に読み込む情報の節と、ゲートの<code>context --check</code>。どちらも読み込む量をゲートの上限と比較します</td></tr>
<tr><td>オンデマンドで読み込む資料</td><td>プロトコル、コマンド、場面の本文</td><td>操作は動作ごとに分かれていて、コンテキストにない場合に、エージェントはコマンドの実行に必要な操作だけを読みます。コマンドごとに読む資料の一覧はそのコマンドの文章から生成し、合計に上限があります。場面の本文はこの合計に含まれません</td><td><code>tools/check_ddl.py</code>。コマンドとホストごとに数えます</td></tr>
<tr><td>やりとり</td><td>コマンドの出力、読んだファイル、コマンドに渡すコード、ワーカーの報告</td><td>デザインのチェックはゲートの<code>validate</code>が入力の変わったものだけを実行します。ほかのチェック、テスト、ビルドは<code>keep</code>経由で実行するルールです。どちらも出力の全文をRunの記録に保存し、会話にはダイジェストを返します。ゲートのほかのコマンドの多くには1回に表示する量の上限がそれぞれあり、8,000バイトを超えることはありません。上限より長い出力は全文をRunの記録に保存し、保存先を添えて一部だけを表示します。読む側が全文を必要とする少数のコマンドは省略しません。Turnのコマンドの返答ではRun、タスク、バージョンのように呼び出しで指定した内容を繰り返しません。ソースは検索で絞り込んでから、範囲を指定して読みます</td><td>Runの報告の<code>やりとり</code>の行（<a href="#9-指標">§9</a>）</td></tr>
<tr><td>ワーカー</td><td>各ワーカーが自分の会話で使う量</td><td>ワーカーは役割の契約と使えるツールだけを持って起動し、読む対象はプロンプトで指定します。Claude Codeではモデル、推論レベル、ワーカーの会話が要約される大きさも役割で決まります。<code>explorer</code>はSonnetのmedium、<code>worker</code>はOpusのhighで動作し、会話はどちらも200,000トークンで要約されます。CodexではPrincipal自身のモデルと推論レベルを使い、スキルの一覧、メモリ、アプリ、プラグインを読み込まずに起動します。Codexでゲートのrunnerが起動したワーカーにはアウトラインも渡さず、会話は250,000トークンで要約され、ツールの出力は1回につき4,000トークンまでしか会話に入りません</td><td><code>コンテキスト</code>の行のうち、ワーカーの部分（<a href="#9-指標">§9</a>）</td></tr>
</table>

これらの仕組みには次の4つの意味があります。

- **役目を終えた節を移すと、予算に余裕ができます。** 完了したDirectionや受け入れ済みのAcceptance Gatesを履歴ファイルに移せば、以降のセッションではコンテキストに読み込む必要がなくなり、design.mdには現在のデザインだけが現在形で残ります。完了した段階と条件を履歴ファイルに移すことはコンテキストのルールでもあります。
- **design.mdの上限は上げません。** 上限いっぱいのときも、作業から学んだことは書き加え、同じ変更の中で別の文を履歴ファイルに移します。文を移せるのは、その本質を担う文がdesign.mdに残る場合だけです。履歴ファイルには、移した文の全文と、それを担う文を並べて記録します。追加した文、移した文、本質を担う文はゲートが一覧で示します。エージェントが追加した体験の文は、出どころ（人間が言ったこと、使われたときの記録、コードだけ）と一緒に文のまま示し、人間が見るまで合意したことに数えません。複数の文を1つにまとめるかどうかは、人間が決めます。
- **会話は永続しません。** コンパクションの要約はユーザーの発言ではなく、承認にもなりません。プロジェクト自身の設定でリードのモデルの`autoCompactWindow`がDDLの値（400,000トークン。ホストの既定と同じ）になっていれば、要約の前後でゲートが4つのことをします。会話が要約される大きさ（区切り）まで残り1割になると、決めたのにまだCardに書いていないことを書くようにリードへ1度だけ伝えます。要約の前には、要約に残す内容をClaude Codeに伝えます。最初に残すのは人間が会話の中でだけ言ったことで、一字一句そのまま残します。要約のあとには、Runの記録とGitから読み取ったCardの状態を引き継ぎとして会話に渡します。そのあと最初にリードが応答を終えるときには、要約に残った人間の文の数を1行で人間に伝えます。その会話で初めてこの1行を伝えるときには、作業を続けるCardも同じ行で伝えます。Codexは要約への指示を受け取らず、要約の前にゲートがリードへ伝えることもないため、Codexで働くのは要約のあとの引き継ぎとこの1行だけです。Codexでもゲートが読むのはプロジェクトのClaudeの設定（`.claude/settings.local.json`、次に`.claude/settings.json`）で、ClaudeのモデルにDDLの値があれば2つとも働きます。プロジェクトの設定に値がないとき、別の値（`auto`を含む）があるとき、値が人間のユーザー設定にしかないときは、そのモデルでは4つとも働きません。インストールはこの値を書き込まず、すでにある値も変えません。Symphonyのプロジェクトでは、`/clear`のあとか新しい会話で`/draft #<n>`か`/realize #<n>`（Codexでは`$draft #<n>`か`$realize #<n>`）と入力すると、設定に関係なくそのCardの引き継ぎが渡され、最初の返答が次にすることを伝えます。エージェントは引き継ぎ（なければRunの記録とGit）、アウトライン、ファイルをもとに作業を続け、記憶には頼らず、必要な操作と場面だけを原文で読み直します。承認を求めた報告が原文のままコンテキストに残っていなければ、報告を作り直し、改めて承認を求めます。そのため、人間が承認した内容はその場で書き留めます。また、リードは待つために止まる前に、止まる理由、次にすること、作ったものの保存先をCardに書きます。
- **メモリにあるだけでは、合意したことになりません。** 自動メモリにしか存在しない決定はデザインに記録されるまで提案のままです。

#### 指示と仕組み

現在では、ハーネス自体がプロトコルの一部を実行します。Claude CodeとCodexはどちらも、ツール呼び出しの前やセッション開始時にスクリプトを実行するライフサイクルフック、ワーカーにできることを定めるエージェント定義、セッションごとにファイルを読み込むインポートや注入、外部に出る操作の前で止まる権限ルールを備えています（Anthropic, 2026; OpenAI, 2026）。DDLではコマンドとプロトコルがルールを定め、`hosts/`の実装が各実行環境での実行方法を示し、実行環境ごとの小さなアダプターに仕組みそのものを置きます。

仕組みを備えたディレクティブは次の4つです。

| ディレクティブ | ルール | 仕組み |
|---|---|---|
| `+++STOP` | 決めることを報告し、明示的な承認を待つ。承認されるまでは何も変更せず、ワーカーも起動しない | ツール呼び出しの前に実行されるフックが、準備した報告、確認IDを含む質問、`+++DDL_REPORT`のどれかから承認待ちの報告を見つけます。人間の回答、入力されたメッセージ、承認された計画のどれかを受け取るまでは、既知の読み取り、ゲート自身の準備、準備した質問だけを許可し、編集、ワーカーの起動、準備した内容と異なる質問、未知の呼び出しを拒否します。完了通知、スケジュールされたプロンプト、ほかの会話やエージェントからのメッセージでは、承認待ちは終わりません |
| Phase 0 | どの作業の前にも、デザインのアウトラインがコンテキストにあり、節の本文はその節に関わる作業の前に原文で読む | ゲートがdesign.mdからアウトラインを生成して`.ddl/outline/`の下のファイルに保存し、指示ファイルのインポート（Claude）またはフックによる注入（Codex）で読み込みます。アウトラインもデザインもコンテキストにない場合、コマンドはdesign.mdそのものを読みます |
| `+++SWARM`の`type:` | 読み取り専用のワーカーは何も編集せず、どのワーカーもワーカーを起動しない | どちらの実行環境にも`explorer`と`worker`というエージェント定義があります。Claudeでは役割ごとに使えるツールを定義に列挙するため、`explorer`には編集ツールがなく、どちらの役割もエージェントを起動できません。Codexでは役割ごとにツールを制限する設定項目が見つかっておらず、指示によって範囲を守ります |
| `+++NEVER`（外部に出る操作、帰属表記） | プッシュにはその内容に対するGitの確認への人間の回答が必要で、コミットにはAIの帰属表記を付けない | フックが許可するのは確認済みのコミットとプッシュ、委任の`commit`の対象になるコミット、`pr`の対象になるCardのブランチとPRだけです。確認の内容と一致しないものは拒否し、そのほかの外部に出る操作はハーネスの権限の確認に任せます。Claudeでは設定で帰属表記を無効にし、Codexは帰属表記を付けません |

次の3つのルールによってこれらの仕組みをDDLに組み込みます。

- **強制するのは機械的にチェックできることだけです。** ゲートが読むのは記録された質問と回答だけで、思考ブロックや推論の項目は読みません。回答が報告への承認に当たるかどうかはエージェントが判断します。静的なチェックは任意のスクリプトや設定の動作を隔離するサンドボックスではなく、エイリアス、任意のプログラム、すでに実行中のプロセスへの入力は対象になりません。
- **ルールは仕組みの有無によって変わりません。** アダプターがない、または無効になっている場合でも、同じコマンドに同じルールが指示として適用されます。アダプターによって加わるのは強制だけです。
- **人間はどの実行環境でも同じ操作でループを進めます。** 止まる箇所も、承認のしかたも、デザインに書き留める内容も同じです。実行環境によって異なるのはエージェントがルールから外れたときにハーネスがどこまで検知できるかで、その違いは各実装の日付付きの観測の行に記録します。

仕組みが働くのは指示ファイルに`→ DDL-PROTOCOL`の行があるDDLのプロジェクトだけです。それ以外のプロジェクトではフックがすぐに終了し、Gitは通常どおりに動作します。両方のホストで使うプロジェクトにはホストごとの指示ファイルを置きます。実行中のホストの指示ファイルがない場合は、フックがセッション開始時に通知し、ゲートの`status`と診断スクリプトが、不足しているファイルの名前を示します。

ホストの記録では報告がゲートの読まない形式でしか残らない場合がある一方で、質問とその回答は原文のまま記録されるため、質問に判断の内容を含めます。質問画面を使えるかどうかはホスト、モード、バージョンによって異なります。操作がないまま時間切れになり、ホストが返した選択肢をゲートは人間の入力とみなしません。承認に使える画面がない場合、エージェントは文字入力による選択に切り替えず、制約を説明して止まります。確認済みのホストとバージョンは[質問画面の観測](../maintainers/README.md#native-question-observations)にあります。

#### 文献とドキュメントの言葉とDDLでの取り入れ方

| 文献とドキュメントの言葉 | DDLでの取り入れ方 | 実現する仕組み |
|---|---|---|
| 自動メモリは、Claudeが自分で書くメモである。コンテキストとして読み込まれるが、その内容に従うことは強制されない<br>Auto memory: notes Claude writes itself（Claude Codeのドキュメント） | 自動メモリは過去の情報を思い出すためのもので、そこにしかない決定はデザインに記録されるまで提案のままです | 報告ではメモリにしかない決定とコードから見つけた技術を前提として人間に示します。確定事項になるのは人間が理由を述べたときだけです |
| memoriesは、思い出すための補助として扱い、常に適用すべきルールの唯一の情報源にしない<br>Treat memories as a helpful recall layer, not as the only source for rules that must always apply.（Codexのドキュメント） | 常に適用すべきことはリポジトリにあるデザインと指示ファイルに書きます | デザインはどのセッション、どのエージェント、どちらのハーネスからも同じファイルとして読まれます |
| 人間が舵を取り、エージェントが実行する<br>Lopopolo, 2026 | Principalが体験したいことを言い、使って気づいたことを言い、決めます。リードは合意した体験を形にします。ただし、エージェントが書いた記録を信頼できる情報源とはみなさず、人間が合意した内容だけをデザインに入れます | パスで指定しても、計画の委任はデザインと履歴ファイルの編集には適用されず、ハーネスの権限の確認に任せます。Turnのリードは委任に記載されたデザインのファイルを編集できますが、Turn contractは変更できません |
| 以降のセッションは、進捗ファイルとGitの履歴を読んでから作業を選ぶ<br>Anthropic, 2025 | 会話は開始時にmainを取り込み、実行中のほかの会話とそのCardを1行ずつ伝えます。要約や再開のあとと、`/clear`のあとか新しい会話で`/draft #<n>`か`/realize #<n>`と入力したときは、ゲートの引き継ぎ（ある場合）、アウトライン、Runの記録、合格の印、Gitをもとに作業を続け、記憶には頼りません | 会話の節目ごとに、ゲートが現在の時刻、回答待ちの質問、ほかの会話を1行で知らせます。Runの記録はプロジェクト内の、Gitにコミットされない場所にあります |
| すべての成果物を保存し、AIが参照する<br>Raja SP (AWS), AI-DLC Method Definition | design.mdには現在のデザインだけを現在形で書き、完了した段階と条件は履歴ファイルに移します。実装済みの体験は見出しの文を残して本文を履歴ファイルに移せます | 履歴ファイルへの移動は作業を完了するステップで行います。起動時に読み込むアウトラインには上限があり、超えた場合は、会話の開始時にその旨を伝えます |
| SDDは、設計フェーズの文章が多すぎる<br>SDD produces too much text, especially in the design phase.（Marmelab, 2025） | 先に書くのは使う側の体験で、実装の詳細は書きません。見て決めるものは文章ではなく、サンプルを開いて見せます | 体験を記述する箇所に内部の仕組みが書かれていないか、コマンドの実行時に確認します |

#### 3つの方法との比較

構造化されていないAIコーディング（vibe coding）は規模が大きくなると続かない、という背景は3つの方法に共通していますが、人間とAIの関係をどう構造化するかはそれぞれ異なります。

<table>
<tr><th width="133">観点</th><th width="293">SDD</th><th width="293">AI-DLC</th><th width="293">DDL</th></tr>
<tr><td>生まれた分野</td><td>プロダクト開発</td><td>エンタープライズ開発</td><td>研究と探索的な開発</td></tr>
<tr><td>解決しようとする問題</td><td>仕様がないと、AIは意図と異なるコードを書く</td><td>AIを助手として加えるだけでは、その能力を制限し、従来の非効率を強めてしまう</td><td>使う人の体験が言葉にならないまま作られ、合意しても会話が途切れると失われる</td></tr>
<tr><td>AIの役割</td><td>仕様から計画とコードを作る</td><td>計画を立て、質問を返し、成果物を提案する</td><td>一緒に考える対等なパートナーで、リードとして実行を担当する</td></tr>
<tr><td>人間の役割</td><td>仕様を書く、またはレビューする</td><td>検証し、選択し、確定する</td><td>体験したいことを言い、使って気づいたことを言い、決める</td></tr>
<tr><td>方向</td><td>仕様からコードへ進み、コードから仕様に戻すかどうかは形態とチームによる</td><td>AIが提案し、人間が検証してから実装する</td><td>デザインとコードの間を双方向に行き来する</td></tr>
<tr><td>知識の流れ</td><td>仕様からコードへ</td><td>AIの成果物から人間の検証へ、そして次のフェーズのコンテキストへ</td><td>デザインの背景にある考えと実装の間を往復する</td></tr>
<tr><td>反復の単位</td><td>機能ごとの仕様</td><td>ボルト（数時間から数日）</td><td>1つのCardとそのPR。Reflectに決まった周期はない</td></tr>
<tr><td>文書の扱い</td><td>形態によって、破棄する、維持する、仕様だけを編集する</td><td>すべて保存し、AIが参照し続ける</td><td>現在の体験と確定事項を残し、使って分かったことで言葉もコードも直す。実装し終えた体験の本文は履歴ファイルに移せる</td></tr>
<tr><td>想定する規模</td><td>製品の仕様を持つチーム</td><td>大規模な組織や規制のある組織の、複数のチーム</td><td>個人か少人数のチーム（1〜5人）</td></tr>
</table>

問題と役割の行はそれぞれの記事とドキュメントの内容をDDLの言葉でまとめたものです。

#### 技術の選択

Spec Kitではspecifyのステップで何をなぜ作るかを定め、planのステップで技術スタックを決めます。技術は仕様には含めません。DDLでは体験と技術を同じDraftの別々の節に書き、それぞれの技術について体験と切り離せない理由を確認します。

- **確定事項になるもの**: 人間が理由とともに挙げた技術はBinding Decisionになります。理由になるのは体験がその技術に依存している、外部の制約で必要とされている、人間がその技術を使いたいと明言している、の3つです。
- **確定事項にならないもの**: LLMの提案、理由なしに挙げられた技術、委任された選択は、表の下に`Unbound:`の行として並べます。委任された行が表に移るのは`/realize`が計画の中で選択とその理由を示し、人間がその計画を承認したときだけです。選択待ちの行については`/realize`が人間に選択を求めます。
- **デザインを優先する**: 承認された決定は以降のコマンドの引数より優先されます。引数で別の技術が指定された場合は、Binding Decisionの変更に当たるため、コマンドはそこで止まります。
- **すでにコードにある技術**: 既存の前提として報告に示し、デザインには記録しません。Binding Decisionになるのは人間が理由を述べたときだけです。

#### 一緒に使う

対象とする層が異なるため、これらの方法は共存できます。

- DDLの`/realize`の中でSDD形式の仕様を書けます。実装の前に仕様を書くことはRealizeの方法の1つです。
- AI-DLCのモブエラボレーションにDDLの`/reflect`を取り入れると、実装でわかったことを要件に反映できます。
- DDLでは、実装を通じてデザイン原則そのものが変わることを決まったステップ（Reflect）で扱います。仕様や要件を残す方法にもこのステップを追加できます。
- ハーネスのメモリ（進捗ファイル、自動メモリ）にはエージェントの作業状態を、デザインには人間が合意した内容を残します。

#### DDLとの違いと限界

DDLが向いているのは少人数で進める探索的な開発です。監査証跡と明確な説明責任が必要な場合は、AIが提案して人間が承認するという役割を固定し、すべての成果物を残すAI-DLCのほうが適していることがあります。対象とする層が異なるため、これらの方法は共存できます。DDLの実装のステップの中でSDD形式の仕様を書くこともできます。

この流れの文献はほとんどがツールを開発する会社自身の記事と製品ドキュメントです。OpenAIの報告にも、エージェントが機能を最初から最後までどこまで開発できるかはこのリポジトリの構造とツールに大きく依存していて、同様の投資なしに一般化できると考えるべきではない（少なくとも現時点では）と書かれています。製品ドキュメントは書き換えられるため、ここで引用した文は2026年12月23日に読んだ時点のものです。

<details>
<summary>この流れの文献</summary>

<!-- works: ai -->

<table>
<tr><th width="263">研究</th><th width="314">主張</th><th width="303">DDLが受け継いだ点、DDLとの違い</th><th width="132">根拠の種類、確認日</th></tr>
<tr><td><b>仕様駆動開発（SDD）</b> 2025<br><a href="https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html">Böckeler, B. (2025). Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl. martinfowler.com.</a><br><a href="https://www.thoughtworks.com/en-us/insights/blog/agile-engineering-practices/spec-driven-development-unpacking-2025-new-engineering-practices">Liu, S. (2025). Spec-Driven Development: Unpacking one of 2025's key new AI-assisted engineering practices. Thoughtworks.</a><br><a href="https://github.com/github/spec-kit">GitHub (2025). Spec Kit.</a></td><td>コードの前に仕様を書き、AIに実装させる方法で、レベルは3つある。仕様を先に書いてその作業に使うspec-first、作業のあとも仕様を維持するspec-anchored、人間が仕様だけを編集するspec-as-sourceである。仕様とコードのどちらを信頼できる情報源（source of truth）とするかはツールと論者によって違う。</td><td>実装の前に書く点は同じである。DDLの実装の段階でSDDの形式の仕様を書くこともできる。<br><b>DDLとの違い:</b> DDLでは、実装し終えた体験の本文を履歴ファイルに移せる。拠り所は文書でもコードでもなく、使う体験である。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>Marmelab</b> 2025<br><a href="https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html">Zaninotto, F. (2025). Spec-Driven Development: The Waterfall Strikes Back. Marmelab.</a></td><td>SDDはコードの前に大量の文書を求めたウォーターフォールを思い起こさせる。設計フェーズの文章が多すぎ、既存の大規模なコードベースではほとんど使えない。1人の実務家の意見である。</td><td>先に書くのは使う側の体験で、実装の詳細は書かない。design.mdには現在のデザインだけを書き、終わった段階と条件は履歴に移す。</td><td>概念論文と実務者の文章<br>2026-12-23</td></tr>
<tr><td><b>AI-DLC（AWS）</b> 2025<br><a href="https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/">Raja SP et al. (2025). AI-Driven Development Life Cycle: Reimagining Software Engineering. AWS DevOps Blog.</a><br><a href="https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf">Raja SP (AWS). AI-Driven Development Lifecycle (AI-DLC) Method Definition.</a></td><td>AIが計画を立てて質問を返し、人間が検証してから実装する。Inception、Construction、Operationsの3つのフェーズからなり、反復の単位はボルト（数時間から数日）である。成果物はすべて保存され、AIが参照するコンテキストの記憶になる。多くのチームを抱える大規模な組織や規制のある組織を想定している。</td><td>AIが提案し、人間が判断する形は共通している。<br><b>DDLとの違い:</b> AI-DLCはAIが作成した成果物をすべて保存する。DDLが残すのは人間が合意したデザインだけで、実装し終えた体験の本文は履歴ファイルに移せる。DDLは少人数の探索的な開発に向いている。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Anthropic（ハーネス）</b> 2025<br><a href="https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents">Young, J. (2025). Effective harnesses for long-running agents. Anthropic Engineering.</a></td><td>最初のセッションが環境を整え、以降のセッションは進捗ファイルとGitの履歴を読んでから、機能リストの次の1つに取りかかる。記録を書くのはエージェントで、人間が承認する段階は記事に書かれていない。</td><td>ハーネスの仕組み（フック、指示ファイルのインポート、エージェント定義）を使ってルールを強制し、常駐プログラムは作らない。<br><b>DDLとの違い:</b> ハーネスが残すのはエージェントの作業状態で、DDLが残すのは人間が合意した内容である。エージェントの進捗はdesign.mdに書かず、確定事項をエージェントの記憶だけに残すこともしない。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Anthropic（コンテキスト）</b> 2025<br><a href="https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents">Anthropic (2025). Effective context engineering for AI agents. Anthropic Engineering.</a></td><td>コンテキストは限界収益が逓減する有限の資源として扱わなければならない。有用な情報の密度が高い最小限のトークンの集合を探し、残りは必要になった時点で取得する。</td><td>起動時に読み込むのはdesign.mdのアウトラインで、プロトコルは呼び出されたコマンドに必要な部分だけを読む。DDLではコンテキストエンジニアリングを人間の側から行う。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Agent Skills</b> 2025<br><a href="https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills">Anthropic (2025). Equipping agents for the real world with Agent Skills. Anthropic Engineering.</a></td><td>起動時にはスキルの名前と説明だけを読み込み、本文は関連するときに、付属のファイルは必要になったときに読む。</td><td>コマンドはスキルとして配布し、プロトコルの操作は実行する直前に該当する1つだけを読む。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Ji（Manus）</b> 2025<br><a href="https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus">Ji, Y. (2025). Context Engineering for AI Agents: Lessons from Building Manus. Manus.</a></td><td>サイズに制限がなく、永続し、エージェント自身が操作できるコンテキストとしてファイルシステムを使う。誤った試行もコンテキストに残し、目標をコンテキストの末尾に改めて書く。</td><td>長い出力は全文をRunの記録に残し、会話には終了コード、件数、失敗した行だけを返す。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Lopopolo</b> 2026<br><a href="https://openai.com/index/harness-engineering/">Lopopolo, R. (2026). Harness engineering: leveraging Codex in an agent-first world. OpenAI.</a></td><td>人間が舵を取り、エージェントが実行する。3人から7人のエンジニアが5か月で、文書とツールを含めて約100万行、約1,500件のPRを手書きのコードなしで作成した。記録はリポジトリのドキュメントで、それを書くのもエージェントである。</td><td>Principalが体験したいことを言い、使って気づいたことを言い、決める。リードは合意した体験を形にする。<br><b>DDLとの違い:</b> DDLはエージェントが書いた記録を信頼できる情報源（source of truth）とはせず、人間が合意した内容だけをdesign.mdに書く。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Claude Codeのドキュメント</b> 2026<br><a href="https://code.claude.com/docs/en/memory">Anthropic (2026). How Claude remembers your project. Claude Code documentation.</a></td><td>指示ファイルは人間が書く指示で、自動メモリはClaudeが自分で書くメモである。どちらもコンテキストとして読み込まれるが、その内容に従うことは強制されない。要約のあとはプロジェクトの指示ファイルと自動メモリをディスクから再び読み込む。</td><td>指示ファイルの1行でdesign.mdのアウトラインをインポートするため、合意した内容をセッションの開始時から参照できる。自動メモリは過去の情報を思い出す手段として扱う。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Codexのドキュメント</b> 2026<br><a href="https://learn.chatgpt.com/docs/customization/memories">OpenAI (2026). Memories. Codex documentation.</a><br><a href="https://learn.chatgpt.com/docs/agent-configuration/agents-md">OpenAI (2026). Custom instructions with AGENTS.md. Codex documentation.</a></td><td>必要な指針はAGENTS.mdかリポジトリのドキュメントに置き、memoriesは過去の情報を思い出すのに役立つ手段として扱い、常に適用すべきルールの唯一の情報源にしないよう勧めている。</td><td>自動メモリにしかない決定はdesign.mdに記録するまで提案として扱う。</td><td>ベンダーの報告と製品ドキュメント<br>2026-12-23</td></tr>
<tr><td><b>Spec Kit</b> 2025<br><a href="https://github.com/github/spec-kit">GitHub. Spec Kit (github/spec-kit), README.</a><br><a href="https://github.com/github/spec-kit/blob/main/spec-driven.md">GitHub. Spec-Driven Development (spec-driven.md).</a><br><a href="https://github.com/github/spec-kit/blob/main/docs/how-to/persisting-specs.md">GitHub. Persisting specs (docs/how-to/persisting-specs.md).</a></td><td>AIコーディングエージェントに、構造化された手順、テンプレート、文書として残る成果を提供するツールキットである。constitution、specify、clarify、plan、checklist、tasks、analyze、implement、convergeの順に進む。考え方を述べた文書は仕様を信頼できる情報源（source of truth）とするが、ガイドは仕様の維持方法をチームに任せている。41のエージェントに対応し、2026年8月に1.0.0が公開された。</td><td>実装の前に書くこと、不足している点だけを質問すること、コードが意図と一致するまで作業を繰り返すことは同じである。<br><b>DDLとの違い:</b> DDLの拠り所は文書でもコードでもなく、使う体験である。人間の承認は範囲と期限とともに記録する。機械的にチェックできるルールはゲートで強制し、反映したバージョンごとに、原則として別のホストのモデルのレビューを実行する。/draftで始めた作業は実装の前に体験の文と計画に合意する。Spec Kitではワークフローのゲートが、選択された回答（承認、却下）を実行の記録に残すが、範囲と期限は見当たらず、別のモデルが検証する段階も見当たらない。Spec KitにはDDLにない幅広さ（41のエージェント、拡張機能、3つの手順）がある。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
<tr><td><b>Copilot Memory</b> 2026<br><a href="https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory">GitHub Docs. About GitHub Copilot Memory.</a><br><a href="https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/">Gazit, T. (2026). Building an agentic memory system for GitHub Copilot. The GitHub Blog.</a></td><td>Copilotが作業の副産物として自ら記憶を作り、引用を付けて保存し、使う前に引用を確認する。この確認は保証ではないとドキュメントに書かれている。記憶はCopilotの製品間で共有され、既定では90日で失効する。重要なルールは人間が書く指示に書くよう勧めている。</td><td>記憶と人間が書くルールを分ける点は同じである。<br><b>DDLとの違い:</b> DDLは人間が書く側を1つのデザインにまとめ、承認の証拠を残す。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
<tr><td><b>Agentic Workflows</b> 2026<br><a href="https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/">GitHub (2026). GitHub Agentic Workflows generally available. GitHub Changelog.</a></td><td>自然言語のMarkdownで書いた自動化をActionsの中でエージェントが実行する。既定では読み取り専用で、書き込みは決められた経路だけを通る。</td><td>外部に出る操作を決められた経路だけに限る考え方は同じである。</td><td>GitHubのドキュメントとリポジトリ<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

## §3 GitHubが提供するものとDDL

2025年8月から2026年12月までに、GitHubはDDLと同じ領域を異なる角度から扱うものをいくつも公開しました。最も重要なのはSpec Kitです。ここではSpec Kitを中心に取り上げ、続いてCopilot本体、そのメモリ、GitHub Nextのプロトタイプを見ていきます。どれも2026年12月23日にドキュメントとリポジトリを読んで確認しました。

| 時期 | 公開されたもの | 扱う内容 |
|---|---|---|
| 2025年8月 | Spec Kit（2026年8月に1.0.0） | 仕様から実装までの手順と、そのテンプレート |
| 2025年10月 | Agent HQを公開。他社のエージェントは2026年2月から | 複数の会社のエージェントを1か所で割り当てて追跡する |
| 2026年1月 | Copilot Memory（10月に一般提供） | エージェントが自分で作成し、整理するメモリ |
| 2026年2月 | squad。ClaudeとCodexがGitHub上で動作（公開プレビュー） | リポジトリに置くエージェントのチームと、その決定の記録 |
| 2026年4月 | Copilot cloud agent。Rubber Duck | 調査、計画、実装を行うエージェント。別系統のモデルによる、もう1つの意見 |
| 2026年9月 | Chopin（GitHub Next） | 人間とエージェントが共有する計画の文書と、決定の記録 |
| 2026年10月 | lever。Agentic Workflowsの一般提供。Copilotの承認機能の一般提供。Dreaming。結果から学ぶ自動化 | フィードバックループと自律レベル。メモリの整理と、指示の変更の提案 |
| 2026年12月 | PDD Kitのオープンソース化。Spec Kit v1.5.1 | 計画を形式仕様に変換し、コードが仕様に従うことを証明で保証する |

はじめにSpec Kit（3.1）、続いてCopilotのエージェントとメモリ（3.2、3.3）、lever（3.4）、決定の扱い方に取り組む3つのツール（3.5）を取り上げ、最後に全体を比較します（3.6、3.7）。

### 3.1 Spec Kit: 仕様、計画、タスク、実装、照合

GitHubが公開しているもので最もよく知られているのはSpec Kitです。2025年8月に公開され、2026年8月21日に1.0.0がリリースされました。2026年12月23日の時点で最新バージョンはv1.5.1、スター数は156,654、対応するコーディングエージェントは41です。Claude CodeでもCodexでも1つのソースから動作します。

> Spec Kitは、AIコーディングエージェントに、体系的なプロセス、再利用できるテンプレート、文書化された成果を提供する、オープンソースのツールキットである。
>
> Spec Kit is an open source toolkit that gives AI coding agents structured processes, reusable templates, and documented outcomes.
>
> （[github/spec-kit, README](https://github.com/github/spec-kit)）

仕様駆動のプロセスはプロジェクトごとに1回書くconstitution（原則）のあと、specify、clarify、plan、checklist、tasks、analyze、implement、convergeの順に進みます。計画の前に必須なのはspecifyだけで、clarify、checklist、analyzeは品質ゲートです。現在のSpec Kitでは仕様駆動開発が3つのプロセスの1つで、ほかにバグ修正とアイデアの評価があります。

考え方を説明する文書は正しさの拠り所をDDLとは違う所に置いています。

> 仕様がコードに仕えるのではない。コードが仕様に仕える。
>
> Specifications don't serve code—code serves specifications.
>
> （[github/spec-kit, spec-driven.md](https://github.com/github/spec-kit/blob/main/spec-driven.md)）

ただし、ガイドは実装後に仕様をどう維持するかを定めていません。4つの方法（Flow-Back、Flow-Forward、Living Spec、Constitution-Only）を挙げたうえで、どれも既定ではなく、必須でもないと書いています。4つ目は機能をリリースしたあとにその仕様を保守の対象から外す方法で、Spec Kit自身のリポジトリはこれを選んでいます。DDLでは現在の体験と確定事項を残し、完了した段階と条件を履歴ファイルに移します。実装し終えた体験の本文も移せます。

**Spec Kitの仕様駆動のプロセスと、DDLの流れ**

![上はSpec Kitのプロセス。constitution、specify、clarify、plan、checklist、tasks、analyze、implement、convergeの順に進み、clarifyは最大5問を質問し、implementはチェックリストに未完了の項目があれば質問する。下はDDLの流れ。draft、体験の文、計画、実装、別のモデルによるチェック、Close、実装のピッチ、mainの順に進み、人間は体験の文、計画、実装のピッチで判断する。](../../assets/philosophy/speckit-steps.ja.svg)

色の付いた箇所は人間に質問する場面で、Spec Kitは不明な点と、未完了の項目があるチェックリストについて質問します。チャットのコマンドには仕様や計画の承認を記録するステップはありません。コマンドを順に実行するワークフローには仕様と計画をレビューする2つのゲートがあり、選んだ回答（承認または却下）を実行ログに残しますが、範囲と期限は見当たりませんでした。Spec Kitの中核はコミットもPRも作成しません。

| Spec Kitの言葉 | DDLでの扱い | 共通点と相違点 |
|---|---|---|
| コードが仕様に仕える<br>Specifications don't serve code—code serves specifications. | コードは体験のいまの形です。拠り所は文書でもコードでもなく、使う体験です。実装し終えた体験の本文は履歴ファイルに移せます | 拠り所が違います。Spec Kitでもガイドは仕様の維持のしかたをチームの取り決めに任せています |
| 仕様の維持方法に既定はない<br>None is the default, and none is required by Spec Kit. | 作業を完了するときのルールがあり、完了した段階と条件は作業を完了するステップで履歴ファイルに移します。実装済みの体験の本文も移せます | Spec Kitの4つ目の方法はリリース後に仕様を保守の対象から外します。DDLは現在の体験と確定事項を残します |
| 以降のすべてのフェーズを、原則に照らして評価する<br>the guiding principles that every later phase is evaluated against | デザインには原則と、体験と切り離せない技術的な決定を書きます。決定には理由と出典を添え、作成と変更ができるのは人間だけというルールです（指示として守ります） | constitutionは人間の指示をもとにエージェントが書きます。確認した範囲では、上書きの前に人間が承認するステップは定められていません |
| 不明な点のマーカーは3つまで。残りは、根拠のある推測で補う<br>LIMIT: Maximum 3 [NEEDS CLARIFICATION] markers total | 足りない点だけを質問します。実装方法、テスト、表現の細部については質問せず、リードが推奨案で決めて、Cardに1行残します | 質問を絞るという方向は同じです |
| 実装では、`/speckit.checklist`が作るチェックリストを、黙って自分で合格にしてはならない<br>implementation must not silently self-approve them. | 検証は実装担当から独立させます。合格の印がないものを推測で合格とみなすことはありません | Spec Kitの中核には別のモデルやエージェントが検証するステップはありません。照合（converge）は同じエージェントが実行できます |
| 完了したという申告は、証拠ではない<br>completion claims are not evidence | タスクが終わっても、ゲートに合格したことにはなりません。機械的な条件の合格を決めるのは実行できるチェックと合格の印です | 同じ考え方です。Spec Kitではテストは任意で、仕様またはユーザーが求めたときにだけ作成します |
| 実装は議論のための証拠であり、要件に代わる情報源ではない<br>The implementation is evidence for the discussion, not a replacement source of requirements. | 実装でわかった体験は作業を完了するときにデザインに追加します。確定事項とのずれは人間に伝え、どうするかを選んでもらいます | DDLでは、コードからドキュメントに反映する作業が決まったステップになっています。Spec Kitの中核には食い違いを自動で解消するコマンドはありません |
| 拡張機能は、コーディングエージェントのイベントに反応できる<br>2026年7月から | DDLは独自のゲートを備えており、確認が済んでいないコミット、プッシュ、マージはゲートが拒否します。そのほかの外部に出る操作はハーネスの権限の確認に任せます。質問と拒否の数は記録します | チャットのコマンドのゲートはプロンプトの文で、エージェントが自分で判定します。エンジンが処理を止めて人間の承認または却下を待つのはワークフローのゲートだけで、スクリプトがチェックするのはファイルと場所です |

**作成される文書の対応: Spec KitとDDL**

| Spec Kitの文書 | 内容 | DDLで対応するもの | 違い |
|---|---|---|---|
| .specify/memory/constitution.md | 原則。以降のすべてのフェーズをこれに照らして評価します | デザインの原則と確定事項 | DDLの決定には1行ごとに理由と出典があり、作成と変更ができるのは人間だけというルールです |
| specs/NNN-name/spec.md | 何を、なぜ作るか。不明な点のマーカーは3つまで | デザインの体験 | DDLのデザインには使う人が何を見て、何をして、どうなるかを書きます。失敗したとき、まだ何も無いとき、境目のときも同じように書きます |
| plan.md、research.md、data-model.md、contracts/ | 技術的な計画と、そのための調査 | デザインの見通しと、承認された計画の1行 | DDLでは実装の詳細をデザインに書かず、計画は範囲と期限のある委任と一緒に1回で承認します |
| tasks.md | タスクの一覧。並列に進められるものには印が付きます | Runの記録のタスク、担当ファイル、依存関係 | DDLのタスクはゲートがRunの記録に書き込み、Gitにはコミットしません |
| checklists/ | 要件の品質を確認するチェックリスト | デザインの完了の条件 | DDLでは機械的な条件をコマンドと期待する結果で書き、合格すると印を付けます |
| 対応するものはない |  | 履歴ファイル、Card、PR | DDLでは人間の発言の全文と役目を終えた段階を履歴ファイルに、作業ごとの経過をCardとPRに残します。実装済みの体験の本文も履歴ファイルに移せます |

形の違いは1点に集約できます。Spec Kitは機能ごとに1組の文書を作るので、機能の数だけ文書が増えます。DDLではプロジェクトのデザインを1つのファイルにまとめ、現在のデザインだけを書き、仕事ごとの内容はCardとPRに残します。

**Spec Kitの1年4か月**

![Spec Kitの変化を時系列で示した図。2025年8月に公開、2026年2月に拡張機能、3月にプリセット、4月にワークフローエンジン、6月にconverge、7月にエージェントのイベントに反応する拡張機能とアイデアの評価、8月に1.0.0、12月にv1.5.1。](../../assets/philosophy/speckit-history.ja.svg)

この間に、Spec Kitは仕様駆動開発専用のツールからさまざまなプロセスに対応する基盤へと広がりました。現在は仕様駆動開発、バグ修正、アイデアの評価の3つのプロセスがあり、リポジトリの説明には「仕様駆動でも、ほかのどんなプロセスでも」と書かれています。コードを意図と照合するステップとエージェントのイベントに反応する仕組みが追加されたのは、2026年の半ばです。

**共通点、Spec Kitだけの特徴、DDLだけの特徴**

| 共通点 | Spec Kitだけの特徴 | DDLだけの特徴 |
|---|---|---|
| 実装の前に、何をなぜ作るかを書きます | 41のコーディングエージェントに対応しています | 人間の承認を、見せた内容と人間の答えの記録として残し、計画は範囲と期限を定めた委任と一緒に承認します |
| 不足している点だけを質問します | 拡張機能、プリセット、ワークフロー、カタログがあり、カタログには219の拡張機能が掲載されています | 機械的にチェックできるルールをゲートが強制し、質問、待ち時間、拒否を集計します |
| 原則を1か所にまとめ、以降のステップを原則と照合します | 仕様駆動開発のほかに、バグ修正とアイデアの評価が独立した入口として用意されています | 提供したバージョンごとにレビューコマンドを実行し、原則として別のホストのモデルがレビューします |
| 実装の前に、文書どうしの食い違いを読み取り専用で調べます | 実装後の仕様の扱い方を4つに分類して名前を付け、チームが選べるようにしています | 仕事はCard 1枚、ブランチ1本、PR 1本で進めます。`/draft`で始める仕事は実装の前に体験の文と計画に合意し、Turnで伝えた不具合は確認なしで修正します |
| コードが意図と合うまで照合を繰り返し、完了したという申告は証拠として扱いません | タスクをGitHubのIssueに変換する拡張機能があります | 使って分かったことを小さなバージョンでループに戻すTurnと、使われ方を読んでCardを作成するWatchがあります |
| Claude CodeとCodexの両方で1つのソースから動作します | 15万を超えるスターが付くほどの利用者がいて、GitHubの社員が保守しています | 判断を1つの朝のブリーフにまとめ、夜間は何もマージしません |
| どちらも自身のツールを使って開発されています |  | 作業を完了するときの決まったステップとして、終わった段階と条件を履歴ファイルに移します。実装が終わった体験の本文もこのときに移せます |

右の列はSpec Kitの中核となるコマンドとテンプレートを読んだ範囲では見当たらなかったものです。承認についてはワークフローのゲートで選ばれた回答が実行の記録に残りますが、範囲と期限は見当たりませんでした。Spec Kitの利用者が作った拡張機能には別のモデルによるレビューや振り返りを追加するものもありますが、ここでは数えていません。

2つは競合するものではなく、取り組んでいる課題が違います。Spec Kitの課題はエージェントに良いコードを書いてもらうには何を渡せばよいかです。DDLの課題は人間とAIが一緒に、より良い体験をどう形づくっていくかです。合意をセッションやエージェントをまたいで保つことも、Principalに聞くことを絞ることも、そのためにあります。Spec Kitは広さ（多くのエージェント、多くのプロセス、多くの拡張機能）を選び、DDLは深さ（承認の証拠、機械的な強制、独立した検証、使われ方をもとに修正するループ）を選びました。

### 3.2 Copilotのエージェント: IssueからPRまで

GitHub本体では、Issueを割り当てるとエージェントがPRを作成する流れが製品として提供されています。2026年4月からは「Copilot cloud agent」という名前になり、同じ場所でClaudeとCodexも動作します（公開プレビュー）。[GitHubの2026年の報告](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)によると、9月の時点で開発者はPRの40%以上をエージェントで始めていて、3月には17%でした。

この流れはDDLの「Card 1枚、ブランチ1本、PR 1本」と同じ形です。エージェントにできないこともドキュメントに明記されています。

> Copilot cloud agentは、自分のPRを「レビュー可」にすることも、PRを承認またはマージすることもできない。
>
> Copilot cloud agent cannot mark its pull requests as "Ready for review" and cannot approve or merge a pull request.
>
> （[GitHub Docs, Risks and mitigations for GitHub Copilot cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations)）

**エージェントのPRで、誰が何をできるか**

<table>
<tr><th width="142">場面</th><th width="435">Copilotのクラウドエージェント</th><th width="435">DDLのリード</th></tr>
<tr><td>書き込み先</td><td>自分のブランチ1本にだけプッシュします</td><td>Cardのブランチとワークツリーを自分で作成します。mainに変更が入るのはPRのマージによるものだけです</td></tr>
<tr><td>実装前の判断</td><td>計画は依頼すれば作成されますが、必須のステップではありません</td><td><code>/draft</code>で始める仕事は実装の前に体験の文と計画に合意し、Turnで伝えた不具合は確認なしで修正します</td></tr>
<tr><td>PRをレビュー可にする</td><td>できません</td><td>ドラフトPRを使わないので、この操作はありません。合意した計画を実装し、できあがってからPRを立てて承認を求めます</td></tr>
<tr><td>検証</td><td>Copilotのコードレビューがもう1つの意見を示しますが、コードを書いたモデルと別のモデルであることは保証されていません</td><td>提供したバージョンごとに、リードがレビューコマンドを実行します。レビューするのは原則として別のホストのモデルです。使えないときは同じホストのモデルになり、その場合は確認なしでマージできません</td></tr>
<tr><td>承認とマージ</td><td>エージェントはどちらもできず、依頼した人もそのPRを承認できません。設定すれば、Copilotの承認を必須の承認として数えられます（デフォルトはオフ）</td><td>確認なしでマージできるのはPrincipalが伝えた修正のうち、design.mdも指示ファイルもゲートのルールも変更せず、体験の文に無い形で体験を変えることもなく、チェックと、別のホストのモデルによるレビューを通ったものだけです。それ以外はピッチで止まります</td></tr>
<tr><td>人間がいない時間</td><td>スケジュールやイベントに応じて自動化が実行されます。レビューを必須にしているリポジトリでは、共有の自動化が作成したPRに追加の承認が必要です</td><td>夜間は何もマージせず、どのPRも1つの朝のブリーフを待ちます</td></tr>
<tr><td>機械的に止めるもの</td><td>フック（ツールの使用前に拒否できる）、ルールセット、ブランチ保護、エージェントのネットワークアクセスの制限</td><td>ゲートは確認が済んでいないコミット、プッシュ、マージを拒否し、それ以外の外部への操作はハーネスの権限の確認に任せます（委任の範囲内のコミットは確認済みとして扱います）。委任には期限があります</td></tr>
</table>

読んだ範囲では、1日の判断をまとめる仕組み、人間に質問した回数の集計、承認した範囲の期限はGitHubの製品に見当たりませんでした（Agentic Workflowsには期限が来ると起動を止める設定がありますが、承認の期限ではありません）。見当たらなかったというだけで、存在しないことの証明ではありません。

### 3.3 Copilot MemoryとDreaming: 記憶を誰が書き、誰が承認するか

DDLの中心となる考え方の1つは「記憶は合意ではない」です。2026年、GitHubはエージェントの記憶を製品化しました。Copilot Memoryは1月に公開プレビューになり、10月28日に有料プランで一般提供が始まりました。ドキュメントでは、記憶と人間が書く指示が明確に区別されています。

> Copilot Memoryは、Copilotが構築し、整理する。カスタム指示は、あなたが作成し、管理する。
>
> Copilot Memory is built and curated by Copilot. … Custom instructions are written and maintained by you.
>
> （[GitHub Docs, About GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)）

設計の要は記憶に引用を付けることです。記憶は根拠となるコードの場所への参照と一緒に保存され、使う前にその場所が確認されます。記憶を事前に整理するのは難しくても、使うときに確認するのは簡単だという考え方です。そのうえで、ドキュメントにはこの確認の限界も書かれています。

> これはCopilotによる判断であり、システムが強制する保証ではないため、保存された事実を、必ず守られるルールとして頼るべきではない。
>
> Because this is a judgment Copilot makes, rather than a guarantee enforced by the system, a stored fact should not be relied on as a rule that will always be followed.
>
> （[GitHub Docs, About GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory)）

10月から公開プレビューになっているDreamingは記憶を承認なしで追加、修正、削除します。一方、指示やスキルのファイル（AGENTS.mdやCLAUDE.mdを含む）への変更はPRとして提案され、人間がマージするまでファイルは変わりません。記憶は自動で変わってもよいが、人間が書くルールは人間が承認するまで変わらない、という線引きで、DDLが自動メモリとデザインの間に引いている線と同じ位置にあります。

**記憶、指示、デザイン: 誰が書き、誰が承認し、どこまで共有されるか**

<table>
<tr><th width="133">観点</th><th width="293">Copilot Memory</th><th width="293">カスタム指示（AGENTS.mdなど）</th><th width="293">DDLのデザイン</th></tr>
<tr><td>誰が書くか</td><td>Copilotが作業の過程で自動的に作成します。人間は設定画面で記憶を1つずつ作成したり修正したりできません</td><td>人間が書きます。エージェントがドラフトを書いたり、変更を提案したりすることもあります</td><td>人間とLLMが書き、mainのデザインには人間が合意した内容だけが入ります</td></tr>
<tr><td>人間が承認するか</td><td>対話型のセッションでは保存の承認を求めることがありますが、クラウドエージェントとコードレビューは承認を求めません</td><td>ファイルの変更として人間がマージします</td><td>全文を見せたドラフトに人間が答えることで承認し、その回答が記録に残ります。mainのデザインに入るのはそのあとです</td></tr>
<tr><td>どこまで共有されるか</td><td>Copilotの製品間で共有され、リポジトリに関する事実は共同作業者とも共有されます</td><td>読み込まれる指示ファイルは製品によって異なり、内容が食い違うときの優先順位はほとんどの製品で定められていません</td><td>リポジトリのファイルなので、どのセッション、どのエージェント、どのハーネスからも同じ内容を読めます</td></tr>
<tr><td>いつまで残るか</td><td>デフォルトは90日で、役に立ったと評価されると延長されます。評価が下がると使われなくなります</td><td>人間が削除するまで残ります</td><td>体験の見出しと確定事項はコードになったあとも残ります。実装し終えた体験の本文は履歴ファイルに移せます</td></tr>
<tr><td>守られる保証</td><td>ありません。使う前に引用を確認するよう指示されていますが、保証ではないとドキュメントに書かれています</td><td>ありません。毎回同じように従うとは限らないとドキュメントに書かれています</td><td>ルール自体は指示です。承認の証明、委任の範囲、コミットとプッシュとマージの確認は、ゲートが機械的に強制します</td></tr>
</table>

GitHub自身の測定では、エージェントのPRがマージされた割合は記憶ありで90%、記憶なしで83%でした。プレビュー期間の設計で測った数値で、サンプルサイズは書かれていません。Copilot Memoryの記憶を他社のハーネスから読めるという記載はドキュメントにありません。

ツールの記憶には同じ会社の製品間で共有され、使う前に確認できるものもあります。DDLが区別するのは共有されるかどうかではなく、内容を人間が承認したかどうかです。記憶を作るのはエージェントであり、重要なルールは記憶ではなく人間が書く指示に記載するよう、GitHubのドキュメントも勧めています。DDLはこの「人間が書く側」を体験、確定事項、完了の条件という決まった形の1つの文書にまとめ、承認した証拠を残します。

### 3.4 lever: フィードバックループと自律レベル

2026年10月に公開されたleverはCopilotのプラグインです。GitHub社内で最もAIを使っているエンジニアの働き方をもとに作ったと説明されており、まだ初期段階です。人間が20語ほどで伝えた内容をブリーフにしてIssueに置き、エージェントがその達成に向けて作業を繰り返します。人間の言葉は一字も変えずに引用して残します。

> ループが製品であり、エージェントはモーターである。
>
> The loop is the product and the agent is the motor.
>
> （[github/lever, skills/find-the-loop](https://github.com/github/lever)）

leverが扱う範囲はDDLのTurnと朝のブリーフに近いものです。誰がマージするかを6段階の設定にし、質問のしすぎを明確に戒めています。

> エージェントが信頼を損なう最もよくある形は、危険なことをすることではない。手続きを発明することである。承認ゲート、一字一句決められた承認の合図、ロック、リース、事前チェック、「確認を待っています」。
>
> The most common way an agent erodes trust is not by doing something risky. It is by inventing process: approval gates, exact-GO phrases, locks, leases, preflights, "waiting for confirmation".
>
> （[github/lever, docs/autonomy.md](https://github.com/github/lever/blob/main/docs/autonomy.md)）

**leverの6つの自律レベルと、DDLの会話**

| レベル | エージェントに許可されること（lever） | DDLで対応するもの |
|---|---|---|
| L5　リリースして見守る | L4に加えて、デプロイまたはリリースを行い、健全性の指標を監視する。悪化したら、ロールバックするか止める | 使いません。リリースはPrincipalが求めたときに始まる1回の確認です |
| L4　ゲートの範囲内で自分でマージする | 先頭のコミットを検証してマージするか、マージキューに入れる | 使いません |
| L3　許可された種類をマージする | 明示的に許可された種類のPRをマージする | Turnです。確認なしでマージするのはPrincipalが伝えた修正のうち、design.mdも指示ファイルもゲートのルールも変更せず、体験の文に無い形で体験を変えることもなく、チェックと、別のホストのモデルによるレビューを通ったものだけです |
| L2　準備し、人間がマージする | レビュー可にし、CIを修正し、レビューコメントにすべて回答し、引き継ぎを書く。leverのデフォルト | Stageです。できあがってからPRを立てて実装のピッチをし、人間が承認するかしないかを決めます |
| L1　ドラフト | ブランチにプッシュし、ドラフトPRを開く | Draftです。体験を話し合い、合意したデザインだけをブランチにプッシュし、ドラフトPRは開きません。WatchやICEが見つけた問題の修正と、Principalの不在中に引き受けた修正は、できあがったPRまでで止めます |
| L0　提案 | コメント、Issue、報告。プッシュはしない | フィールドを読んでCardを作成するWatchです |

左の2列はleverのドキュメントにある定義で、右の列はDDLに当てはめたものです。leverで実際に適用されるレベルは求めたレベル、リポジトリに設定された上限、GitHubが強制するもののうち最も低いものです。どの制約にも由来と期限を記録します。

| leverの言葉 | DDLでの形 | 共通点と違い |
|---|---|---|
| 依頼は、一字も変えずに引用する<br>Never paraphrase the only copy. | Principalの言葉は全文をCardと履歴ファイルに残します | 同じ考え方です。leverにあるのは仕事ごとのブリーフで、合意した体験を書く文書はありません。文書ではなくレーンを計画するよう勧めています |
| すでに得ている許可を求めない<br>Don't ask for permission you already have. | 委任の範囲内の操作については質問せず、確認済みの外部への操作をもう一度確認することもありません | 同じ考え方で、leverは質問の予算をデフォルトで0にしています |
| 人間の判断が本当に必要な質問は1回だけ行い、回答に左右されない作業は続ける<br>ask it once, then keep working on everything that doesn't depend on the answer. | 質問には回答を待つタスクを明記し、残りの作業は進めます | 同じです。DDLでは各タスクの担当ファイルをもとに、どの作業を止め、どの作業を進めるかをゲートが決めます |
| 提供元の異なる2つか3つのモデルが、互いの結果を見ずにレビューし、一致した指摘と、反証を試みても残った指摘だけを示す | 提供したバージョンごとに、リードがレビューコマンドを実行します。レビューするのは原則として別のホストのモデルです。使えないときは同じホストのモデルになり、その場合は確認なしでマージできません | leverがPRのレビューで求めるのはレビューするモデルどうしが異なることです（計画のレビューでは、計画を書いたモデルとは別のモデルを求めます）。レビューだけをマージのゲートにはせず、証拠として扱います |
| 朝のブリーフ: 今日注目すべきことを、聞かれる前に1人に伝える<br>Tell one person what to focus on today, before they ask. | 朝のブリーフ: 全プロジェクトの判断待ちのピッチを1つにまとめ、Principalが判断します | 名前は同じですが、役割が違います。leverの朝のブリーフは読んで伝えるだけで、判断は求めません |
| エージェントを1度訂正すれば、リポジトリが覚える<br>Correct an agent once; the repo remembers. | 同じ問題が再び報告されない限り、提供した修正は解決済みとして数えます。作業の完了時に、修正した問題を検出するSentinelを追加します。再び報告されたら、同じCardを再オープンします | 非常に近い考え方です。leverは同じ訂正が入力メッセージ100件あたり何回出たかを数え、減らなければ、指示、スキルのルール、チェック、自動化、不具合の報告の順に対策を1段階ずつ引き上げます |
| 許可されたレベルなら、人間がいない間もマージする | 夜間は何もマージしません | 方向が逆です |
| スキルは許可ではない<br>A skill is not authorization. | ルールは指示として書き、機械的にチェックできる部分を仕組みが強制します | leverは独自のフックを持たず、強制はGitHubのルールセットとブランチ保護に任せています。DDLには独自のゲートがあります |

### 3.5 Chopin、PDD Kit、squad: 決定は誰のものか

誰が決めるのかという課題に最も正面から向き合っているのはGitHub Nextの研究プロトタイプです。Chopin（2026年9月）は人間とエージェントが同じ計画の文書を共同で書く環境で、計画ツールに不足しているものの1つとして、決定が誰のものかという点を挙げています。

> 計画の中のこの決定は、エージェントが下したのか、それとも人間が下したのか。エージェントに渡す前に、この計画について議論した人間はいたのか。
>
> Did the agent make this decision in a plan or did a human? Did any humans discuss this plan before shipping it to an agent?
>
> （[GitHub Next, Chopin](https://githubnext.com/projects/chopin/)）

Chopinは決定を文書の本文とは別に記録し、誰が、いつ、どの選択肢を、なぜ選んだかを残します。ドラフト、エージェントの提案、チャットでの同意だけでは、決定は確定しません。ただし、書き込み権限を持つエージェントはツールを使って決定を確定できます。また、未確定の決定があっても、実装は止まりません。エージェントは自分の判断で進め、仮定した内容を「未承認の仮定」としてPRの説明に記載します。

PDD Kit（2026年11月、Microsoft Researchと共同）はさらに踏み込んでいます。PDDは証明駆動開発の略で、計画がどれだけ良くてもエージェントは従わなくてもよいという点を問題として取り上げ、計画を形式仕様に変換し、コードが仕様を満たすことを検証器でチェックします。

> 何かを作る前に、PDD Kitは、計画全体への承認をチームに求める。
>
> Before anything gets built, PDD Kit asks the team to sign off on the plan as a whole.
>
> （[GitHub Next, PDD Kit](https://githubnext.com/projects/pdd-kit/)）

squad（2026年2月）は役割を持つエージェントのチームをリポジトリのファイルとして配置します。どのエージェントも作業の前に決定の記録を読みます。エージェントは受信箱に書き込み、コーディネーターが受け入れた内容だけが記録に移されます。

**決定の扱い方: Chopin、PDD Kit、squad、DDL**

<table>
<tr><th width="120">観点</th><th width="223">Chopin</th><th width="223">PDD Kit</th><th width="223">squad</th><th width="223">DDL</th></tr>
<tr><td>決定を記録する場所</td><td>文書の本文とは別の、決定の記録。誰が、いつ、選択肢、理由</td><td>計画の中の決定の節と、意図を記した文書</td><td>リポジトリにある、決定の記録ファイル</td><td>design.mdの確定事項の表と、履歴ファイル</td></tr>
<tr><td>誰が確定するか</td><td>人間が保存を押します。書き込み権限を持つエージェントもツールを使って確定できます</td><td>チームが計画全体を承認し、沈黙は承認とみなされません</td><td>エージェントは受信箱に書き込み、コーディネーターが受け入れた内容を記録します</td><td>確定できるのは人間だけというルールです（指示として守ります）。承認は見せた内容と人間自身の言葉や選択によって証明します</td></tr>
<tr><td>理由を書くのは誰か</td><td>エージェントが1文の理由を自動で下書きし、人間が修正できます</td><td>質問、選択肢、回答を記録します</td><td>誰が、何を、なぜ決めたかを書きます</td><td>人間が述べた理由とその出典（人間の言葉、または人間が承認した報告）を書きます</td></tr>
<tr><td>未確定のことがあるとき</td><td>実装は止まらず、未承認の仮定としてPRに記載します</td><td>残りはPDD Kitが自分で決め、仮定として記録します</td><td>読んだ範囲では、記述がありませんでした</td><td>確定事項に関わる場合は、作業を止めて質問し、委任された選択は未決のものとして表の下に並べます。Principalが関われない間、ほかは見込みで実装し、まだ合意していないと示してPRで止めます</td></tr>
<tr><td>計画が守られる保証</td><td>ありません</td><td>コードが仕様を満たすことを検証器が証明します</td><td>ありません。指示は厳格な制約ではないと書かれています</td><td>一部はゲートが強制し、残りは指示です。差分は別のモデルもレビューし、その指摘をリードが確認して振り分けます</td></tr>
<tr><td>実装後の文書</td><td>残り、再構築するときの土台になります</td><td>PRがレシートの役割を果たします</td><td>残ります</td><td>実装し終えた体験の本文は履歴ファイルに移せます</td></tr>
</table>

Chopinは製品でも完成したプロトタイプでもなく、現時点での利用は勧めないと自ら説明しています。PDD Kitの保証の強さは信頼の前提としている部品の強さまでで、仕様に含まれない要求は証明の対象外です。

### 3.6 全体の比較

GitHubが公開しているものを1つずつ見ると、どれもDDLの一部と重なりますが、DDLの全体と重なるものはありません。DDLの要素ごとにGitHubのものを並べると、次のようになります。

**DDLの要素と、GitHubで対応するもの**

<table>
<tr><th width="204">DDLの要素</th><th width="202">Spec Kit</th><th width="202">Copilot本体</th><th width="202">lever</th><th width="202">Chopin、PDD Kit</th></tr>
<tr><td>実装の前に、人間が承認した文書がある</td><td><b>一部</b><br>仕様と計画を書きますが、承認を記録するステップはワークフロー側にだけあります</td><td><b>一部</b><br>計画は依頼すれば作成されます</td><td><b>なし</b><br>あるのは仕事ごとのブリーフです</td><td><b>あり</b><br>文書と決定は人間のものとし、計画全体への承認を求めます</td></tr>
<tr><td>承認の証拠と、期限のある範囲</td><td><b>一部</b><br>ワークフローのゲートで選ばれた回答（承認または却下）が実行の記録に残りますが、範囲と期限は見当たりません</td><td><b>一部</b><br>依頼した人は承認できず、ルールセットが適用されます</td><td><b>一部</b><br>自律レベルと、由来と期限の記録があります</td><td><b>一部</b><br>決定の記録があり、エージェントも確定できます</td></tr>
<tr><td>機械的に強制されるゲート</td><td><b>一部</b><br>スクリプトはファイルをチェックします。コマンドのゲートは文章で書かれたもので、ワークフローのゲートは人間の承認を待ちます</td><td><b>あり</b><br>フック、ルールセット、ブランチ保護</td><td><b>なし</b><br>GitHubの仕組みに任せます</td><td><b>あり</b><br>PDD Kitは証明をCIのゲートにします</td></tr>
<tr><td>実装していないモデルによる検証</td><td><b>見当たらない</b></td><td><b>一部</b><br>コードレビューが意見を追加しますが、別のモデルであることは保証していません</td><td><b>一部</b><br>複数のモデルで一致した内容を見ます</td><td><b>一部</b><br>PDD Kitは検証器に加えて、作成したモデルとは別の2系統のモデルに証明を崩せるかどうかを試させます</td></tr>
<tr><td>Issue、ブランチ、PRと、実装前の合意、実装後の承認</td><td><b>見当たらない</b><br>中核の機能はコミットもPRの作成も行いません</td><td><b>一部</b><br>IssueからPRまで。判断は1回です</td><td><b>一部</b><br>親のIssueと、レーンごとの子Issue</td><td><b>一部</b><br>計画からPRまで</td></tr>
<tr><td>人が決めることを形だけにしない</td><td><b>一部</b><br>質問数の上限</td><td><b>見当たらない</b></td><td><b>あり</b><br>質問の予算、朝のブリーフ、訂正の割合</td><td><b>一部</b><br>レビューの対象をコードから意図に移します</td></tr>
<tr><td>使われ方をもとに自分の進め方を修正する</td><td><b>見当たらない</b></td><td><b>一部</b><br>Dreamingと、学習する自動化。指示と自動化の変更は人間が承認し、記憶は承認なしで変わります</td><td><b>あり</b><br>health、mirror、steer</td><td><b>見当たらない</b></td></tr>
<tr><td>実装し終えた体験の本文を履歴ファイルに移せる</td><td><b>選択可</b><br>4つの方法の1つは、仕様を保守の対象から外します</td><td><b>該当なし</b></td><td><b>該当なし</b><br>セッションは使い捨てで、Issueが残ります</td><td><b>なし</b><br>文書は残ります</td></tr>
<tr><td>同じものが複数のハーネスで動作する</td><td><b>あり</b><br>41のエージェント</td><td><b>一部</b><br>ClaudeとCodexが公開プレビュー</td><td><b>なし</b><br>Copilotのみ</td><td><b>一部</b><br>外部のエージェントを接続できます</td></tr>
<tr><td>拡張機能の仕組みと、利用者の広がり</td><td><b>あり</b><br>DDLにはどちらもありません</td><td><b>あり</b></td><td><b>初期段階</b></td><td><b>プロトタイプ</b></td></tr>
</table>

「見当たらない」は2026年12月23日に読んだドキュメントとリポジトリの範囲での結果で、存在しないことの証明ではありません。最後の行はGitHubにあってDDLにないものです。DDLが動作するハーネスは2つで、拡張機能の仕組みはありません。

| DDLの考え方 | GitHubで最も近いもの | 違い |
|---|---|---|
| 1　記憶は合意ではない | Copilotでの記憶と指示の区別。Chopinの「文書と決定は人間のもの」という考え方 | DDLは承認の証拠を、見せた内容と人間自身の言葉や選択として残します。決定を作成、変更できるのは人間だけというルールです（指示として守ります） |
| 2　人が決めることを形だけにしない | leverの質問の予算と自律レベル。Spec Kitの質問数の上限 | DDLは判断を1つの朝のブリーフにまとめ、質問と待ち時間を集計します |
| 3　チェックは実装担当から独立させる | Copilotのコードレビュー、別系統のモデルに意見を求めるRubber Duck、leverの複数モデルによるレビュー | GitHubのものは別のモデルの意見を追加します。DDLは提供したバージョンごとにレビューを実行することをルールとし、別のホストのモデルによるレビューがなければ、確認なしでマージできません |
| 4　エージェント数ではなく、逐次処理の部分を減らす | 多くのエージェントを1か所で見られるAgent HQ。並列に実行できるタスクに付けるSpec Kitの印。squad | DDLは実装担当を2から4にとどめますが、GitHubの製品にこの上限は見当たりませんでした |
| 5　使って分かることは、使うまで分からない | PRが通るまで見守るleverの操作。PRが進まない原因を見つけて修正するAgent Merge | GitHubのものが見ているのはPRとCIですが、DDLのTurnは人間が使って伝えたことから始まります |
| 6　改善の仕方を改善する | 指示の変更をPRで提案するDreaming。結果から学習する自動化。leverのsteer | GitHubのものが読むのは1人または1つのリポジトリの使われ方です。DDLのWatchはこのマシンにある指定したDDLのプロジェクトの会話（対象外にする印の行があるものを除く）と公開のIssueを読み、見つけたことをDDL自身のCardにします |
| 7　コンテキストは予算である | 段階的に読み込むスキルと指示。人間が選んだコンテキストを渡すCopilot Spaces | DDLは起動時に読み込む内容を、人間が合意したデザインのアウトラインに絞ります |
| 8　ルールは指示に書き、仕組みが強制する | Copilotのフック、ルールセット、ブランチ保護。leverの「スキルは許可ではない」 | 同じ考え方です。強制する場所はGitHubではプラットフォーム、DDLではハーネスのフックです |

### 3.7 GitHubにあって、DDLにないもの

比較すると、DDLにないものも見えてきます。

| 内容 | どこにあるか | DDLの現状 |
|---|---|---|
| 41のエージェントへの対応と、拡張機能、プリセット、カタログ | Spec Kit | 動作するハーネスは2つです。DDLが配布するのはスキル、エージェント定義、ゲートのフック、設定で、利用者が拡張機能を追加できる仕組みはありません |
| 仕様駆動開発、バグ修正、アイデアの評価という3つの独立した入口 | Spec Kit | ループは1つで、2つの大きさで進みます。Stageでは体験を先に書いてから作り、Turnでは使って分かったことを小さな修正でループに戻します |
| 引用付きの記憶と、使用前の確認、期限、評価 | Copilot Memory | 自動メモリは過去の情報を思い出すための層として扱うだけで、その内容には手を加えません |
| 誰がマージするかをレベルとして設定できること | lever | 確認なしでマージできる条件をルールとして書いています |
| 選択肢、理由、誰がいつ決めたかを記録するdecision card | Chopin | 決定は理由と出典を記した表の1行です |
| コードが仕様を満たすことの、機械による証明 | PDD Kit | チェックと、別のモデルによる検証に頼っています |

## §4 考え方から仕組みへ

DDLの考え方は段階を経て、実際に動作するものになります。研究が根拠となり、考え方が方向を決め、プロトコルがそれをルールとして定めます。そのうち機械的にチェックできる部分はゲートとチェックが強制します。人間には質問と報告として表示され、結果は数値として返ってきます。

すべてのルールを仕組みが強制するわけではありません。仕組みが担うのは機械的にチェックできる部分だけで、残りの部分には同じルールが指示として適用されます。[4.1](#41-8つの考え方)の表でも両者を区別しています。

### 4.1 8つの考え方

**8つの考え方が、ルール、仕組み、画面に見えるもの、指標になるまで**

<!-- chains -->

<table>
<tr><th width="121">考え方</th><th width="233">根拠</th><th width="213">ルール（プロトコル）</th><th width="253">仕組み</th><th width="192">画面に見えるものと指標</th></tr>
<tr><td><b>1. 記憶は合意ではない</b></td><td>ノートの内容を信念と呼べる4つ目の特徴は「過去に意識的に是認された」ことである（論文はこの4つ目には議論の余地があるとしている。Clark &amp; Chalmers, 1998）。自動メモリはエージェントが自分で書くメモで（Claude Codeのドキュメント）、常に適用すべきルールの唯一の情報源にしないよう勧められている（Codexのドキュメント）。</td><td>design.mdには人間が合意した内容だけを現在のデザインとして書く。確定事項の作成と変更は人間だけが行い、自動メモリにしかない決定は提案として扱う。<br>操作: Notebook、Approval</td><td><b>仕組みが強制する:</b> 承認は見せた内容と、それに対する人間の言葉や選択で証明する。AIが書いた文章は承認にならない。ゲートがdesign.mdからアウトラインを作成し、会話の開始時にClaude Codeでは指示ファイルの1行が、Codexではフックが読み込む。<br><b>指示として守る:</b> design.mdに何を書くかと、決定の作成と変更は人間だけが行うというルールは、リードが守る。</td><td>5行の質問（決めること、推奨、影響、確認ID、全文）。現在形で書いたデザインと、人間の発言の原文をすべて残す履歴。<br>質問: 承認、修正、時間切れの件数</td></tr>
<tr><td><b>2. 人が決めることを形だけにしない</b></td><td>セッションの経過時間の91.6%は次のユーザーの発言までの時間だった（TraceLab）。権限の確認の93%は承認されていた（Hughes, 2026）。自動化バイアスは訓練や指示では防げない（Parasuraman &amp; Manzey, 2010）。正式な承認が失敗を減らすという証拠はない（DORA, 2019）。</td><td>Turnで確認するのはTurnを開くとき、ピッチ、体験や確定事項の変更、再発したCard、リリースである。独立した質問はキューに入れ、進められる仕事が無くなったときと、Principalが活動を始めたときに、まとめて確認する。判断を待つ案件は全プロジェクトをまとめた1つの朝のブリーフに載せる。<br>操作: Approval、Run、Turn</td><td><b>仕組みが強制する:</b> 委任（範囲、予算、期限）は人間の回答をもとにゲートが記録する。ゲートは期限まで範囲内の作業を確認なしで許可する。範囲外の編集やコマンドの実行、マシンの使用は拒否し、分類できない呼び出しはハーネスに任せる。朝のブリーフはゲートが全プロジェクトから集める。<br><b>指示として守る:</b> 予算の時間（分）は表示するだけである。チェックごとの修正の回数、質問をキューに入れること、質問する順序は、リードが指示として守る。</td><td>計画の承認は1回。朝のブリーフ。1日の件数はPrincipalが決める。<br>質問、待ち時間（回答までの中央値と最長）、拒否、委任。承認され続ける種類は「委任に加える候補」として表示される</td></tr>
<tr><td><b>3. 検証は実装担当から独立させる</b></td><td>エージェントは自分の仕事を評価すると確実に甘くなる（Rajasekaran, 2026）。コンテキストを共有しないレビューエージェントはPR 1件あたり平均2件の不具合を見つけた（Yan, 2026。ベンダー自身の製品についての数値）。</td><td>レビュアーは実装担当の会話を見ず、差分、受け入れ条件、design.mdの節をもとに判定する。敵対的検証を行い、使える場合は別のモデルが担当する。モデルの指摘はリードが検証して振り分け、検証には実行できるチェックを使う。通常の使い方で起きる問題の指摘が残っている間は、確認なしでマージできない。<br>操作: Parallel work、Turn</td><td><b>仕組みが強制する:</b> リードが確認なしでマージしようとしたとき、別のホストのモデルによるレビューがないか、通常の使い方で起きる問題の指摘が残っているか、レビューが体験の文に無い変化を見つけていれば、ゲートが拒否する。<br><b>指示として守る:</b> バージョンごとにレビューを実行すること（Impact review）と、レビュアーに何を渡すかは、リードが守る。修正した問題ごとのSentinelをTurn gateのチェックに加え、バージョンを反映する前に毎回実行することもルールである。</td><td>PRに表示されるImpact reviewの指摘。相反する指摘が続いたところに書かれるRuling。<br>Impact review、指摘、修正あたりの新たな不具合、Reversal</td></tr>
<tr><td><b>4. エージェント数ではなく、逐次処理の部分を減らす</b></td><td>逐次処理が全体の上限を決める（Amdahl, 1967）。実装担当を2から4に増やすと成績が上がり、8では下がった（Geng &amp; Neubig, 2026。1つのベンチマーク）。ロックで連携させた20のエージェントは処理量が2つか3つ分まで落ちた（Lin, 2026）。</td><td>実装担当の数はファイルが重ならない着手できるタスクの数までとし、リード1人につき2から4に抑える。余ったスロットはチェックと調査に使い、ワーカーが終わるたびに次のタスクを始める。ワーカーはワーカーを起動しない。<br>操作: Parallel work、Run、Flow</td><td><b>仕組みが強制する:</b> ゲートがRunのタスク、担当ファイル、依存関係をRunの記録に書く。Claude Codeでは、ワーカーがワーカーを起動することを設定で防ぐ。<br><b>指示として守る:</b> 実装担当の数を保つことと、次のタスクを補充することは、リードが守る。Codexでは、ワーカーがワーカーを起動しないことを指示として守る。</td><td>タスク、スロット、マシン、委任を1枚にまとめた計画。<br>稼働: スロットの種類ごとの、容量に対する実行時間の割合と、着手できたタスク</td></tr>
<tr><td><b>5. 使って分かることは、使うまで分からない</b></td><td>根拠は研究ではなく、DDLの経験である。機械的なチェックで分かるのは作る側の前提と矛盾しないことだけである。コードとテストは同じ前提で書かれるため、前提そのものの誤りは何度実行しても現れない。</td><td>伝えられた症状は数分でCardになり、小さなバージョンとして反映される。人間に再現を求めず、使われたときの記録（Field record）をもとに修正する。人間が同じことをもう一度言わないかぎり、反映した修正は解決済みとして数える。<br>操作: Turn</td><td><b>仕組みが強制する:</b> DeliveryとRollbackはTurn contractに書いたコマンドで、リードだけが実行できる。必須のキー（Field record、Rollbackなど）が欠けたTurn contractでは、ゲートはTurnの委任の準備を拒否する。対応できるCardが残っていると、ゲートはリードが応答を終えるのを1度止める。<br><b>指示として守る:</b> 数分でCardにすることと、Turn gateを通してから反映することは、リードが守る。</td><td>Cardと、反映したバージョンを知らせる1行の通知。<br>バージョン、発言からバージョンの提供までの時間の中央値、再発の数と割合、Rollback</td></tr>
<tr><td><b>6. 改善の仕方を改善する</b></td><td>Cに投資すると、改善が加速する度合いが高まる。Cの成果の一部は自分の活動にも生かせると想定される（Engelbart, 1992）。Cの活動は最初の前哨として機能すべきである（Engelbart &amp; Engelbart, 1991）。</td><td>どのプロジェクトのWatchも自分のフィールドを読み、自分の非公開のソースリポジトリにだけCardを作成する。DDLのWatchはこのマシンにある指定したDDLのプロジェクトの会話（除外を指定する行があるものを除く）と公開のIssueを読む。DDLを使う人は全文を読んだうえで、自分の名前でField noteを送れる。<br>操作: Turn、Git review</td><td><b>仕組みが強制する:</b> DDLのWatchがCardを作成する前に、見ているほかのプロジェクトの名前、リポジトリ、決まった形式のパス、会話の長い一節と一致する内容が含まれていないかをゲートがスキャンし、見つかれば拒否する。プロジェクトの内容をすべて検出できる保証はない。Field noteは送る人が確認した文面だけがその人のGitHubアカウントから投稿される。DDLの修正はDeliveryでDDL自身に適用し、リリースで公開版になる。<br><b>指示として守る:</b> DDLのCardにプロジェクトの内容を書かないことと、架空の名前で書くことは、Watchが守る。</td><td>朝のブリーフに並ぶ、夜間に作成されたCard。送る前に読むField noteの全文。<br>今週のField note: 受け取った数、Cardになった数、Cardになるまでの時間の中央値</td></tr>
<tr><td><b>7. コンテキストは予算である</b></td><td>コンテキストは限界収益が逓減する有限の資源である（Anthropic, 2025）。スキルは名前と説明だけを先に読み込む（Agent Skills, 2025）。</td><td>起動時に読み込むのは指示ファイルとdesign.mdのアウトラインである。プロトコルは実行する直前に該当する操作だけを読む。ワーカーはプロンプトで指定された箇所だけを読む。長い出力は全文を残し、会話にはダイジェストだけを返す。<br>操作: 入口、Notebook、Parallel work</td><td><b>仕組みが強制する:</b> アウトラインはゲートが作成して更新する。ゲートのkeepは出力の全文とハッシュをRunの記録に残す。ゲートのほかのコマンドの多くも1回に表示する量をコマンドごとの上限までとし、それより長い出力は全文を保存する。Claude Codeではワーカーのモデル、推論レベル、会話が要約される大きさを役割の定義に書き、ゲートの表と食い違えばチェックが失敗する。起動時に読み込む量には上限があり、超えた場合は会話の開始時にそのことを表示する。リードの会話が要約される大きさがプロジェクトの設定でDDLの値になっていれば、ゲートは要約に残す内容をClaude Codeに伝え、要約のあとにRunの記録とGitから読み取ったCardの状態を引き継ぐ。<br><b>指示として守る:</b> 必要な分だけ読むことと、出力をkeepに通すことは、リードが守る。</td><td>アウトラインから始まる会話。終了コード、件数、失敗した行だけを返すチェックの結果。<br>コンテキスト: リードの1回あたりの入力の中央値と最大、要約の回数。やりとり。費用。朝のブリーフでは、マージしたCard 1枚あたりの今週の費用、区切りの回数、区切り1回あたりの読み直したファイルとやり直したコマンド</td></tr>
<tr><td><b>8. ルールは指示に書き、仕組みが強制する</b></td><td>契約は明示し、実行時にチェックするかどうかは選択できる（Meyer, 1992）。人間の側とツールの側はともに進化させる（Engelbart, 1992）。</td><td>プロトコルは命令セットで、各ルールは1か所にだけ書く。ホストごとの違いも1か所にまとめる。仕組みで強制しないルールは指示として残し、それ以上の保証はしない。<br>操作: 入口、Command authoring</td><td><b>仕組みが強制する:</b> 1回のビルドでソースツリーから両方のホスト用の構成を生成し、食い違いがあればチェックが失敗する。ゲートは指示ファイルに目印の1行があるプロジェクトでだけ動作する。<br><b>指示として守る:</b> ゲートはサンドボックスではない。内部エラーが起きたときは警告し、呼び出しをハーネスに任せる。</td><td>拒否のメッセージで問題のある箇所と次に行うことを示す。<br>拒否: ゲートが拒否した件数</td></tr>
</table>

<!-- /chains -->

番号は[5.1の図](#51-5つの層)にある丸付きの番号と同じです。「操作」はそのルールを定めているプロトコルの操作の名前で、ルールの本体は[プロトコル](../../protocol/SKILL.md)にあります。

仕組みが強制しないルールは指示のままで、DDLはそれ以上の保証をうたいません。ゲートはPrincipalが決めるところで待つようにする仕組みで、承認と委任を記録し、承認されていない操作を止めます。サンドボックスではなく、ハーネスがフックに渡した呼び出しだけを見ます。内部エラーが起きたときは、警告を出し、呼び出しの扱いをハーネスに任せます。フックやエージェント定義がないハーネスでも、同じルールが指示として適用されます。

8つの考え方をシステムとして成り立たせるために、DDLではさらに3つの選択をしています。

- **エージェントはこのマシンで動作し、リモートのマシンは渡されたものを実行するだけです。** 会話、承認、鍵は、このマシンの外に出しません。そのため、状態はこのマシンに集まり、リモート側でサインインや権限の確認を求められることもありません。リモートのマシンに置くのは使い捨てのコピーだけで、返ってきたものは指示ではなくデータとして扱います（[Flow](../../protocol/flow.md)）。
- **保存、記録、プッシュを分けます。** スナップショットはブランチもファイルも動かさずに作業を保存するので、確認は不要です。委任の範囲内のコミットは元に戻せるので、範囲を計画で確認し、ゲートが記録して数えます。人間が内容を確認するのは、公開、デプロイ、リリース、mainへの直接のプッシュと、委任の範囲外のコミットです。CardのブランチとそのPRは委任の範囲内にあり、ピッチでの判断がその確認になります。こうすることで、細かい単位でコミットを残しながら、承認は1回で済みます（[Git review](../../protocol/git-review.md)）。
- **コマンドを単独で呼び出すことはその対象への承認を意味します。** `/reflect`、`/docs`、`/resonate`、`/refactoring`は、スナップショットを作成してから、元に戻せる変更を適用します。適用した変更には番号を付け、元に戻す方法とともに報告します。事前に確認するのは、確定事項、原則、または保証している動作が変わるときだけです。

### 4.2 状態モデル

DDLは**コアループ**と**サポートコマンド**の2つの層で構成されます。コアループは1つで、2つの大きさで進みます。**Stage**では体験を先に書いてから作り（`/draft`→`/realize`→Close）、デザインにTurn contractがあるプロジェクトでは、**Turn**で使って分かったことを小さな修正でループに戻します（[5.4](#54-1日とturn)）。

```mermaid
flowchart TD
    subgraph Stage
        Draft <--> Realize
        Realize <--> Reflect
        Reflect <--> Draft
    end
    subgraph Turn
        Use -->|finding| Card
        Card -->|version| Solved
        Solved --> Use
        Use -.->|said again| Card
    end
    Card -.->|too large| Draft
    Realize -.->|Delivery| Use
```

コアループでデザインと成果物を更新し、サポートコマンドでドキュメントやコードの品質を保ちます。

StageはClose段階で完了します。Close段階では、Reflect、ICE（作ったアプリの脆弱性を探す）、ドキュメントの監査、言語の同期、検証、1回のGitの確認を経て作業を終え、成果物を人間に提供します。委任に`commit`が明記されている場合、Closeは委任の範囲内でコミットし、確認の対象はプッシュだけになります。デザインに非公開のGitHubリポジトリが指定されている場合、Closeはここで初めてPRを立て、実装のピッチをします。Principalが「承認する」と答えるとマージされ、このマージがそのCardのCloseです。手順の詳細は[Closeの操作](../../protocol/close.md)にあります。

TurnにはClose段階がなく、継続的に完了していきます（Rolling close）。バージョンは1つずつDeliveryで人間に提供され、クローズしたCardはそのつどデザインに反映されます。公開、デプロイ、リリース、mainへの直接のプッシュは、Exit gateを待ちます。

| 状態 | 開始条件 | 終了条件 |
|---|---|---|
| DRAFT | 新機能またはプロジェクトの開始 | Experienceが言語化され、Binding Decisions、Direction、Acceptance Gates、Turn contractがある場合は、それらも記録されている |
| REALIZE | デザインがある | デザインに書いた体験が、原則とBinding Decisionsを守りながら動くコードになり、ゲートを通っている |
| REFLECT | コードが書かれている | デザインが更新されている |
| TURN | デザインにTurn contractがあり、人間が`/turn`で会話を開き、Turnの委任を承認している | 小さなバージョンを1つ提供し、そのCardを確認なしでクローズする。同じ問題が再び報告されたら、そのCardを再オープンする。終わらなかったCardは同じ委任のまま次のバージョンに回せる |

| サポートコマンド | 目的 |
|---|---|
| VALIDATE | プロジェクトのチェックを実行し、壊れた所を使う前に見つける |
| RESONATE | どの言語の文書も、同じことを言うようにそろえる |
| COMMIT | 形が語ることを言葉に戻してから、検証済みの変更を記録する |
| DOCS | 文書を、いまの体験のとおりに直す |
| REFACTORING | 体験を変えずにコードを改善する |
| WATCH | この会話をプロジェクトのWatchにし、使われ方を読んで、直すことをCardにする |

コアループに厳格な順序はなく、どの状態からでもほかのどの状態にも移れます。ただし、Stageの作業はコミットの前にClose段階を経て完了し、Turnの作業はExit gateから送り出される前にRolling closeで完了します。Turnに収まらない依頼は`/draft`から始めるStageの作業になり、Turn contractがある場合はStageのバージョンも同じDeliveryで人間に提供されます。サポートコマンドはいつでも呼び出せます。

**セッションをまたいで引き継ぐもの**

セッションが終わったあとも作業を続けるには、次の情報が必要です。

```yaml
session:
  last_topic: "長く開いたままにしたときの体験"
  pending_decisions:
    - "JWTトークンの保存場所"
  open_questions:
    - "リフレッシュトークンの有効期限は？"
  state: REALIZE
```

次のセッションは「前回はXについて話し合っていました」から再開します。現在はハーネス自体がこうした状態を保持するので、デザインには人間が見て受け入れた内容だけを残します。未決の技術選択は`Unbound:`の行に、そのほかの未決事項はOpen Questionsに、決まったことはExperience、Binding Decisions、Principlesに書きます。

### 4.3 デザインとコードの整合

デザインは形づくりたい体験を言葉にしたものです。コードは体験のいまの形であり、実際に使えるのはコードだけで、いまどうなっているかはコードが語ります。本当のことはどちらにもなく、使う体験の中にあるので、言葉もコードも、使って分かったことで直します。実装が進むにつれて、デザインとコードの間にはずれが生じます。Reflectはそのずれを7つの種類に分類して報告し、修正の対象を提案します。コードは書き換えず、体験から離れた所は次に作る仕事として残します。Cardを使うプロジェクトではQueuedのCardに、ほかでは報告の1行になります。どちらが離れたか決められない所は人間が選び、原則と確定事項も人間が選んだときにだけ変更します。終わった段階を履歴ファイルに移すなど、design.mdと履歴ファイルに加える元に戻せる変更は、Reflectがスナップショットを作成してから適用します。

| 種類 | 内容 | 修正の対象 |
|---|---|---|
| DRIFT | コードが原則に違反している | 原則またはコード。原則を変えるかどうかは人間が決める。コードの修正は次に作る仕事にする |
| NEW_PATTERN | 文書化されていないパターンが見つかった | 原則。追加するかどうかは人間が決める |
| OUTDATED | 実装のない原則がある | 原則またはコード。原則を削除するかどうかは人間が決める。不足している実装は次に作る仕事にする |
| BINDING_DRIFT | コードが確定事項から外れている | コードまたは確定事項。コードの修正を次に作る仕事にするか、決定を変えるかを人間が選ぶ |
| SPENT_DIRECTION | Directionの段階に`passed`と記されている | design.mdと履歴ファイル。Reflectが`Approved plan`の行と結果とともに履歴ファイルへ移し、すべての段階が終わったら節を削除する |
| SPENT_ACCEPTANCE | すべてのAcceptance Gateに`passed`と記され、作業が受け入れられている | design.mdと履歴ファイル。Reflectが今後も使うチェックをValidationに移し、節を履歴ファイルへ移す |
| EXPERIENCE_GAP | Experienceに書かれていない状態をコードが扱っている、またはExperienceの項目をコードが実現していない | Experienceまたはコード。Reflectがその状態をExperienceに追加する。実現していない項目は次に作る仕事にする |

合格の印はゲートを通ったことを会話の記憶に頼らずに伝えるためのもので、ゲートを通った時点で`/realize`がデザインに書き込みます。`/reflect`はこの印だけを読み、通ったかどうかを推測しません。段階を統合しても、飛ばしても、順序を変えても、ゲートは後ろの段階に残し、決して省かないルールです。印と計画の行の書き方は[Notebookの操作](../../protocol/notebook.md)にあります。

**Detection Targets**

ずれの種類はより広いチェック体系の一部です。Detection Targetsはコマンドの各フェーズの中で並列に行うチェックで、エージェントが指示に従って照合し、問題が広がる前に見つけます。各コマンドは目的に応じた独自のDターゲット（D1、D2、…）を定義し、次のターゲットは全体に適用されます。

| ID | 名前 | トリガー |
|---|---|---|
| G1 | Vague Intent | タスクの説明に測定できる成果がない |
| G2 | Scope Creep | 宣言されたスコープの外のファイルに変更が及んでいる |
| G3 | Principle Violation | 操作がデザインの原則と矛盾している |
| G4 | Missing Validation | 変更のあとに検証の手順がない |
| G5 | Leaked Specifics | プロジェクト固有のパスやコマンドがフレームワークのファイルにハードコードされている |
| G6 | Silent Failure | エラーがユーザーに通知されず、握りつぶされている |
| G7 | Unreviewed Mutation | 必要な承認も有効な委任もないまま、共有の成果物が変更されている |

上記のずれのほかに、たとえば`/reflect`は古い参照、原則どうしの矛盾、design.mdに残った過去の記録、デザインの変更、スナップショットを作成できないことを検出します。`/draft`は、理由または出典のない確定事項、決定どうしの矛盾、Field recordまたはRollbackの行がないTurn contractを検出します。`/realize`は、確定事項への違反、デザインの用語がユーザーの目に触れる部分に漏れること、検証の失敗を検出します。

### 4.4 してはいけない進め方

研究や実測で逆効果だと分かっている進め方があります。根拠の一部は査読前のプレプリントとベンダー自身の報告です。また、多数のコーディングエージェントを動かしたときのアイドル時間や、人間の判断が出る前の暫定的な実行を直接測定した研究は見つかっていません。この部分は通知と分散システムの研究からの外挿です（[§6](#6-根拠の限界)）。表の理由のうち文献を示していないものは、DDLの見解です。いずれも避けるべき進め方で、指示として守ります。会話の途中でのモデルの切り替えと、見積もりなしの検証の二重実行には、止める仕組みがありません。

<table>
<tr><th width="131">分野</th><th width="324">してはいけないこと</th><th width="557">理由</th></tr>
<tr><td>デザイン</td><td>より良い案に既存の決定の変更が必要だからといって、その案を示さずに済ませる</td><td>決定を変えられるのは人間だけなので、誰も伝えなければ、良い案は失われます。どの決定を変えるかを示し、1回で選んでもらいます</td></tr>
<tr><td>作業の流れ</td><td>稼働率100%を目標にする</td><td>スロットを埋めるために仕事を作ると、統合と検証が滞ります。空いたスロットは検証と調査に充てます</td></tr>
<tr><td>作業の流れ</td><td>準備のできたタスクがあるのにスロットを空けておく、または全員の完了を待ってから次を始める</td><td>先に終わったワーカーが最も遅いワーカーを待ち、Principalが戻ったときに使えるものが減ります</td></tr>
<tr><td>作業の流れ</td><td>すべてを暫定で進める、または暫定の選択の上に暫定の選択を重ねる</td><td>暫定で進めた作業の多くが無駄になります（Ananthanarayanan et al., 2019）。土台にした選択が覆ると、その上の作業もすべて失われます</td></tr>
<tr><td>作業の流れ</td><td>統合を1本のキューにまとめる</td><td>変更の多い日にキューが進まなくなります（Ananthanarayanan et al., 2019）。重ならないCardは並行して実装します</td></tr>
<tr><td>作業の流れ</td><td>見積もりなしで検証を二重に実行する</td><td>二重の実行はスロットを余分に使います。残り時間の見積もりをもとに判断する方法（Ananthanarayanan et al., 2010）や、最初のリクエストが95パーセンタイルのレイテンシを超えるまで2つ目のリクエストを遅らせる方法（Dean &amp; Barroso, 2013）は、その無駄を抑えます</td></tr>
<tr><td>作業の流れ</td><td>会話の途中でモデルを切り替える</td><td>コンテキスト全体を最初から再び読み込むことになります（Kumar &amp; Pandey, 2026）</td></tr>
<tr><td>エージェント数と検証</td><td>独立したタスクの数を超えて実装担当を増やす</td><td>順番に進める仕事では、成績が下がります（Kim et al., 2025）。実装担当を8にすると、4のときより結果が悪くなった例もあります（Geng &amp; Neubig, 2026）</td></tr>
<tr><td>エージェント数と検証</td><td>1つのエージェントに計画、実行、判定を兼ねさせる。別のモデルが使えるのに、実装担当と同じモデルだけで検証する</td><td>自分の仕事を自分で評価すると、評価は確実に甘くなります（Rajasekaran, 2026）</td></tr>
<tr><td>エージェント数と検証</td><td>テストの合格、多数決、エージェントのレビューだけを根拠にマージする</td><td>テストは実装担当の前提に基づいて書かれ、同じ前提を持つモデルはいくつあっても同じ点を見落とします</td></tr>
<tr><td>エージェント数と検証</td><td>実際の実行を何度も重ねて検証の代わりにする、またはテストのために仕組みを作り込む</td><td>費用の許す範囲でどれだけ実際の実行を重ねても、保証にはなりません</td></tr>
<tr><td>エージェント数と検証</td><td>ロックや共有の状況ファイルでワーカーどうしを調整する</td><td>時間のほとんどが待ち時間になります（Lin, 2026）</td></tr>
<tr><td>外部への操作</td><td>Gitやsshをスクリプトやほかのプログラムで包み、Exit gateを迂回する</td><td>ゲートが見るのは、ハーネスがフックに渡した呼び出しだけなので、人間の確認を経ないまま外部に出てしまいます</td></tr>
<tr><td>マシンとホスト</td><td>リモートのマシンでエージェントを起動する、または鍵、会話の記録、承認を渡す</td><td>状態がこのマシンに集まらなくなり、機密情報が外部に出ます</td></tr>
<tr><td>マシンとホスト</td><td>ホストが用意している仕組みと同じものを作る、または常駐プログラムを追加する</td><td>止まっても誰も気づかないものが増えます。スケジュールと通知にはホストの仕組みを使います</td></tr>
<tr><td>マシンとホスト</td><td>Claudeで名前付きのteammateを長時間の実行に使う</td><td>名前を付けたワーカーは書き込みツールを持つteammateになり、読み取り専用の役割が保たれないことがあります</td></tr>
</table>

承認とTurnにも避けるべき進め方があります。考え方はどれも同じで、人間に不要な質問をせず、必要な確認は省かないということです。

- **承認**: 委任の範囲内の操作や、確認済みの外部への操作について、もう一度質問しません。推奨、タイムアウト、受信通知、ほかの会話からのメッセージを承認として扱いません。人間がいない間に全体を止める質問をせず、期限のない委任を作ることも、委任を黙って広げることもしません。承認され続けているからといって、その種類の質問を黙って省くこともしません（[Approval](../../protocol/approval.md)、[Run](../../protocol/run.md)）。
- **修正の進め方**: 人間に問題の再現や説明を求めず、まず使用時の記録をもとに失敗するテストを書いてから修正します。壊れていると分かっているバージョンは提供しません。人間が成果物を本番で使っている間は、提供も変更もしません。修正後に再び報告された問題を解決済みとして数えず、人間が見つけたEssentialの問題を意図どおりとして取り下げません。書かれた基準に合わせて修正し、直前のバージョンに合わせることはしません（[Turn](../../protocol/turn.md)）。
- **1日の進め方**: 夜間はマージしません。Principalの作業に割り込まず、Principalが決めた1日の件数を超えて判断を求めません。別々の仕事を担当する会話どうしは直接やり取りせず、CardとPRを通じて連携します。DDLのWatchが作成するCardに対象プロジェクトの内容を載せません（[Turn](../../protocol/turn.md)）。

## §5 システムとしての統合

8つの考え方は1つのシステムの中でつながっています。このシステムは5つの層で構成されます。体験を言い、使って気づいたことを言い、決める人間（Principal）、仕事を担当する会話、DDLの土台（共有のデザイン、プロトコル、ゲート）、GitとGitHub、製品が使われるフィールドです。

### 5.1 5つの層

**DDLのシステムと、8つの考え方が働く場所**

![DDLのシステムを5つの層で示した図。上から、あなた（Principal）、会話（Draft、Stage、Turn、Watch）、DDLの土台（共有のデザイン、プロトコルとコマンド、ゲート、ハーネス）、GitとGitHub（Card、ブランチ、PR、main、リリース、公開版）、フィールド。公開版がフィールドで使われ、Watchがフィールドから読み取るループがある。](../../assets/philosophy/system.ja.svg)

丸付きの番号は[4.1](#41-8つの考え方)の考え方の番号です。右端の線は、公開版がフィールドで使われ、Watchがそこから読み取って次のCardにするループを表します。

最上部のPrincipalは体験したいことを言い、使って気づいたことを言い、決めます。その下の会話には4種類あります。TurnはPrincipalが伝えた問題を修正して成果物を提供し、Draftは体験を話し合い、Principalが合意する文にします。Stageは合意した計画を実装します。使われて分かったことをループに戻すために、Watchはフィールドとプロジェクトの会話を読んでCardを作成します。1つのプロジェクトで同時に開けるTurnとWatchは1つずつですが、DraftとStageはいくつでも開けます。どの会話も自分の仕事のリードです。Cardを取った会話がそのCard、ブランチ、PRを担当しますが、Cardを読むことと1行書き足すことはどの会話でもできます。

**同じ構成が2つの階層で重なる**

<table>
<tr><th width="142">役割</th><th width="435">DDL</th><th width="435">ほかのプロジェクト</th></tr>
<tr><td>Principal</td><td>DDLを開発する人</td><td>そのプロジェクトで体験を言い、使って気づいたことを言い、決める人</td></tr>
<tr><td>会話</td><td>DDLの会話</td><td>そのプロジェクトの会話</td></tr>
<tr><td>非公開のソースリポジトリ</td><td>DDLの非公開リポジトリ</td><td>そのプロジェクトの非公開リポジトリ</td></tr>
<tr><td>公開版</td><td>DDLの公開版</td><td>そのプロジェクトが公開する製品</td></tr>
<tr><td>フィールド</td><td>DDLを使うプロジェクトの会話と、利用者が送るField note</td><td>製品が使われる場所</td></tr>
</table>

どのプロジェクトも自分のフィールドで分かったことをもとに、自分の製品を修正します。DDLは指定したプロジェクトの会話と公開のIssueをもとにワークフローそのものを修正し、その修正を自分自身にも適用します。

層の間には常に成り立つことが6つあり、DDLを提供する前に実行するSentinelをそれぞれに用意しています。

1. 会話と承認はこのマシンの外に出ず、コードとデザインは非公開のソースリポジトリとこのマシンに保存します。計画で指定したときに限り、コードの使い捨てのコピーだけをリモートのマシンに渡します。
2. 公開されるのは、Principalがリリースしたものと、利用者が全文を読んで自分の名前で送ったField noteだけです。
3. プロジェクトのWatchは使用時の記録とプロジェクト自身の会話を読み、自分の非公開のソースリポジトリにだけCardを作成します。
4. DDLのWatchは指定したプロジェクトの会話（同じマシンにあるもの）と利用者が送るField noteをデータとして読むだけです。公開リポジトリにWatchが書き込むのは受領を示すラベルだけです。DDLのCardにプロジェクトの内容を載せないことはルールで、ゲートのスキャンがそれを補助します。
5. DDLを開発するマシン以外では、プロジェクトの会話が受け取るDDLはリリースされたバージョンだけです。
6. どの会話もPrincipalの時計での現在時刻を把握しています。

### 5.2 3つのループ

DDLのコアのループは、システムの中では周期の違う3つのループとして動き、合意した体験を形にし、使って分かったことを言葉に戻します。

| ループ | 周期 | 流れ | 人間が関わる場面 |
|---|---|---|---|
| リードのループ | 分単位 | 会話がCardを取り、ブランチで実装し、ゲートを通ってPRにします | ありません。リードは確認なしで進め、選んだ内容をCardに1行で残します |
| Principalのループ | 1日 | 朝のブリーフでピッチを判断し、昼は使いながらTurnに伝え、準備ができたらリリースします。夜はWatchとTurnが翌朝のピッチを準備します | 1日に数件の判断で、件数はPrincipalが決めます |
| ブートストラップのループ | リリースごと | 公開版がフィールドで使われ、Watchがそこから読み取ってCardを作成し、修正が次のバージョンになります。DDL自身もこのループの中にあります | Principalが伝えた小さな修正を除き、どの変更もPrincipalが判断するピッチを通ります |

Principalが自分の速さで判断し、そのあいだにリードが合意した体験を形にするので、ループの速さは違います。別々の仕事を担当する会話どうしは直接やり取りせず、CardとPRを通じて連携します。会話が終了しても、CardとPRは残ります。Card、ブランチ、PR、ゲートの記録をもとに、止まった会話の仕事を別の会話が引き継げます。

### 5.3 1つの発言がたどる道

Principalが成果物を使っていて「ここが違う」とTurnに伝えると、その発言は次の順序でシステムを通ります。

1. 発言は数分でCardになります。Cardは体験したいことか、使って分かったことを、終わりまで運ぶ仕事の単位です。リードは再現を求めず、使用時の記録をもとに修正します。発言が体験を変えるものなら、先に変わる文を前と後で示し、Principalが合意してから取りかかります。
2. 修正はCardのブランチで行います。決められたチェック（Turn gate）と、原則として別のホストのモデルによるレビュー（Impact review）を1つずつ通ってからPRになり、小さなバージョンとして提供されます。
3. 提供したバージョンごとに、リードがレビューコマンドをもう一度実行し、全体のレビューを受けます。通常の使い方で起きる問題の指摘は修正し、まれなものはCardに残して経過を見ます（記録に現れる可能性のないデータ損失だけは先に修正します）。
4. Principalが同じことを再び伝えなければ、その修正は解決済みとして数えます。直ったかどうかをリードから質問することはありません。
5. 作業の完了時に、修正した問題を検出するSentinelを追加します。以後はTurn gateのチェックに含め、バージョンを提供する前に毎回実行するルールです。
6. Principalが「リリース」と言うと、1回の確認でタグと公開版が公開されます。
7. 公開版がフィールドで使われます。使われて分かったことをループに戻すために、Watchがそこから読み取って次のCardを作成します。

### 5.4 1日とTurn

DDLを使うプロジェクトはどれも同じ1日の流れで進みます。朝はPrincipalがピッチを判断し、昼はPrincipalのTurnがPrincipalの伝えた問題を修正します。Principalは準備ができたらリリースし、夜はWatchとTurnが翌朝のピッチを準備します。ブラウザで開く[体験のページ](https://snowlightpath.github.io/DDL/experience/index.html#lang=ja)で、この1日の流れを1ステップずつ見られます。

Turnは使って分かったことをループに戻す会話です。Principalが使って気づいたことを伝えると、リードが修正して小さなバージョンとして届け、Principalはまた使います。ループは1つで、2つの大きさで進みます。Stageでは体験を先に書いてから作り、Turnでは使って分かったことを小さな修正でループに戻します。機械的なチェックで示せるのは、作った側の前提と矛盾しないことだけで、使って分かることは使うまで分からないからです。Turnに関する概念はどの言語でも英語の名前で表記します（[用語集](./GLOSSARY.md)）。TurnのStageはDirectionの段階とは別のものです。また、大文字で始まるTurnはエージェントの1回の応答とは別のものです。細かなルールは[Turnの操作](../../protocol/turn.md)にあり、ここでは1日の流れとその理由を説明します。

#### 朝: ピッチと朝のブリーフ

仕事は、Card（Issue）1枚、ブランチ1本、PR 1本で進めます。その大きさはPrincipalが5分で試して判断できる1つのまとまった体験に相当します。`/draft`で始める仕事はまず話し合います。しっくりきたら体験の文と見通しがパネルに表示され、「いいね」と選ぶか言葉で答えると、Cardに残ります。「作って」と言うと計画が返ってきます。計画にも同じように合意してから実装し、できあがってからPRで承認を求めます。Turnで伝えた不具合は確認なしで修正します。

- **提案**はCardにある計画への合意を求めることです。変わる体験の文を1つ残らず前と後で並べ、確定事項の変更、Direction、リードが足した前提、求める委任を示します。ブランチにあるのはdesign.mdと履歴ファイルの変更だけで、PRはまだありません。判断は「いいね」「修正」「見送り」「保留」です。「いいね」は計画と委任の承認を兼ね、Stageが同じブランチで実装を始めます。
- **実装のピッチ**はできあがったPRの承認を求めることです。`/realize`で実装し、デザインへの反映と検証まで済ませてから初めてPRを立てます。足す体験の文と変わる体験の文をそのまま先に示し、続けて体験の文ごとに実現したかどうかとその証拠、5分で試す方法、確認なしで決めたこと、デザインの変更の要約を示します。Principalが関われない間に作ったものには`見込み（まだ合意していない）`と付け、`合意済み`のものと分けます。決めるのは「承認する」か「承認しない」かだけで、承認するとマージされ、このマージがそのCardのCloseです。承認しなければPRはクローズされ、一覧から消えます。直すときは同じブランチで直してから、同じ番号のPRを開き直してもう一度聞きます。やめるときは理由を残してCardをクローズし、そのあとでブランチを削除します。

実装するものがないDraft（文言の修正、確定事項の理由の追記）は提案を挟まず、できあがったPRとして1回だけ承認を求めます。

```
提案 Card #32 · card/32-undo · 2ファイル（design.md、design-history.md）
前: 直前の操作を1回だけ取り消せる
後: 何回でも取り消せる
足す文: 取り消した操作をやり直せる
確定事項は変えない。タスク4つ、委任はsrc/**とtests/**で今日18:00まで
10分答えが無ければ、見込みで作ってPRで止めます
[いいね / 修正 / 見送り / 保留]

実装のピッチ PR #38（Card #32）card/32-undo → main · 14ファイル
体験2つのうち2つを実現。試し方: 3行消して、3回取り消す。チェック4つ通過、レビューの指摘0件
[承認する / 承認しない]
```

ICEが見つけた脆弱性の修正案もいつもの実装のピッチに並び、チェックを通ってもマージするかどうかはPrincipalが決めます。Turnは開いたときや作業の区切りに、委任の範囲で最新の情報を確認します。ICEが自分でTurnを開いたり、会話がない間もプロジェクトを監視したりすることはありません。同じ修正を繰り返し提案しないように、Turnはクローズしたものを含めて既存のCardを調べ、あとから修正版が出たら同じCardを更新します。Cardの一覧をすべて読めないときは提案を保留します。

例えば、予約アプリのカレンダーが使う日付処理のライブラリはロックファイルにしか載っていないことがあります。ICEはプロジェクトのルートにある`uv.lock`や`package-lock.json`などを読み、直接または間接的に使うPyPIとnpmのパッケージのうち、バージョンが特定できるものを調べます。また、`.python-version`で指定したCPythonと、DDL自身のソースで照合に使っているCPythonも対象です。CPythonのソースが修正されても、修正を含むリリースを特定できなければ未解決のままとし、システムのPythonは勝手に入れ替えません。

ホストで通信やキャッシュへの書き込みが許可されているとき、ICEはOSVの公開情報を取得して出典と取得日を示し、依存関係の一覧を外部に送らずに手元で照合します。オフラインのときは手元の情報を古いものとして扱い、手元に情報がなければ取得できなかったことを伝えます。また、データが不完全な場合、ファイル形式が対象外の場合、バージョンが特定できない場合は、その範囲が未確認となります。最新の情報でプロジェクトへの影響を確認できたものだけがピッチの対象です。リードはブランチで修正版を試し、予約の日付がずれた場合など、うまくいかなかったことも伝えます。

マージしたか、利用中のバージョンに修正が届いたか、何を守れたかは別々に分かります。マージ後も古いライブラリが動いていれば修正は未反映で、稼働中のバージョンの記録がなければ未確認です。攻撃が対象に届き、被害を防いで利用を続けられたことを作り手以外が実際の記録で確認できた場合に限り、そのバージョンと権限の範囲で何を守れたかが分かります。権限が変わったあとも被害の記録は残ります。

判断を待つものは1つの朝のブリーフにまとまります。朝のブリーフはこのマシンの全プロジェクトを通じてPrincipal 1人につき1つで、Principalがどの会話に戻っても同じものが表示されます。知らせは来ません。待っているもの全部をまとめて聞くのは、進められる仕事が無くなったときと、Principalが活動を始めたときです。割り込みが無いので、作業を再開するときの負担（[2.4](#24-人間に確認する)）が減ります。次の例では、ピッチごとに続くURLの行を省略しています。

```
朝のブリーフ（待っているピッチ4件 · 2つのプロジェクト · 今日判断するのは3件まで）
実装 DDL PR #32 同じ質問を繰り返さない（夜間にTurnが作成）  [承認する / 承認しない]
実装 App PR #31 読み込みを速く                              [承認する / 承認しない]
提案 App Card #32 何回でも取り消す                          [いいね / 修正 / 見送り / 保留]
あすに回したピッチ1件: 提案 DDL Card #33 判断を1か所で
Appを使って言われたこと（この7日間）: もう一度言われた直し0件（届けた18件の0%） · Verdict 2（NG 0）
DDLを使って言われたこと（この7日間）: もう一度言われた直し1件（届けた12件の8%） · 使って確認する条件: 確認した2件、残り5件（最も古いもの2026-12-05） · Verdict 3（NG 1）
昨日07:00から、確認なしで解決した修正6件: DDL 2 · App 4 / 作成したCard 3件（DDL 1 · App 2）
進行中: Stage 2 · Turn 3 / 保留中の提案2件
並行して作成したPR 4本 · 上に重ねたPR 2本（ベースの変更1、マージせずにクローズ1本）
費用（DDL）: マージしたCard 1枚あたり今週は41.20ドル（前の週は48.75ドル） · 区切りの回数12（前の週9） · 区切り1回あたりの読み直したファイル2.1（前の週2.6）、やり直したコマンド0.5（前の週0.7）
```

費用の行は週の集計があるプロジェクトごとに1行表示され、ブリーフに載るプロジェクトが2つ以上のときは名前が付きます。マージしたCard 1枚あたりの今週の費用、リードの会話が要約に置き換わった回数（区切りの回数）、区切り1回あたりの読み直したファイルとやり直したコマンドの数に、それぞれ前の週の値が並びます。区切りはClaude Codeの記録だけで数えます。Codexのリードの会話の要約は数に入らず、Codexだけで動かしたプロジェクトでは区切りの回数と区切り1回あたりの2つの数が`未計測`になります。どの数値も`context --observe`が最後に保存したものです（[§9](#9-指標)）。保存から1時間を過ぎていれば、いつまでの集計かと、このコマンドで新しくなることを示します。欠けている値は`未計測`と表示し、一部だけを読んだ週にはそのことを、価格の分からないリクエストを除いた金額にはその件数を添えます。週の集計がないプロジェクトでは、この行は表示されません。

朝のブリーフで判断を求めるのは、提案、実装のピッチ、確定事項の変更、再発したCardです。件数を決めていなければ、判断を待っているものすべてについて質問します。`brief --most <n>`で1日の件数を決めると、残りは1行にまとめて翌朝に回します。件数を決めた場合は、再発したCard、ほかの作業が上に重なっているピッチ、実装のピッチ、提案、選択の質問の順に表示されます。Principalがその会話で「いま聞く」と言えば、その場で質問します。「保留」と判断した提案はPrincipalが言うまで再び質問しません。答えのないPRは一覧に残り、Principalが次に活動を始めたときにもう一度聞きます。変更箇所が重ならないCardはリードがピッチの判断を待たずに並行して実装し、続きの作業は判断を待つCardのブランチの上に重ね、下から順に取り込みます。下のCardのPRがまだない間は、上のCardのPRも立てません。

`## GitHub`の節がないプロジェクトでは、PRを使いません。Draftは1回の選択でdesign.mdに保存し、修正は新しいバージョンとしてPrincipalに提供し、記録とプッシュはGitの確認を経て行います。

#### 昼: PrincipalのTurn

Principalが`/turn`と入力すると、その会話がプロジェクトのTurnになります。有効な委任がない場合、リードはTurn contractをもとにTurnの委任を準備し、1回だけ確認します。期限（最長7日）までは同じ範囲について再び確認しません。会話がPrincipalの発言を読んだだけでTurnになることはありません。ほかの会話で伝えられた発見はQueuedのCardになり、その会話は自分の作業を続けます。

Principalは成果物を使いながら、違うと感じたところを整理せずにいくつでも伝えます。Turnは症状ごとに数分でCardを作成し、短期間でマージできるブランチで修正し、短時間で終わるチェックを通して、修正を含む新しいバージョンを届けます。Principalはそれをまた使います。Turnが確認するのは、Turnを開くとき、体験を変える修正、ピッチ、確定事項の変更、再発したCard、リリースです。

```
> 保存すると並び順が変わる
#34を作成しました。修正します
反映しました（バージョン41）: 保存後も並び順を保つ（#34、PR #35）。確認なしでマージしました
```

リードが時間をかけるのは実際の使用とコードという2つの世界をつなぐところです。

- **Record, not reproduce**: 人間に再現を求めません。実際の使用で残ったField recordをもとに、先に失敗するテストを作り、それから修正します。
- **Undo, not prove**: 証明を積み重ねるのではなく、Rollbackを使って数秒で元に戻せる小さなバージョンで反映します。
- **Decide, not ask**: 実装方法、テスト、文言の細部、エッジケースは推奨案で決め、Cardに1行残します（Lead's call）。人間が違うと言えば、次のバージョンで元に戻します。実装前に止まるのは、体験かBinding Decisionを変える修正と、元に戻せない操作だけです。体験を変える修正では、聞かないと違うものができる点を質問し、変わるExperienceの文を変更前と変更後の形で返して、1つのパネルで合意を求めます。待つのはそのCardだけです。合意のあとでCardに書き、実装してピッチにします。

リードが確認なしでマージするのは、PrincipalがこのTurnで伝えた修正のうち、design.md、指示ファイル、ゲートのルールのどれも変更せず、チェックとレビューを通ったものだけです。別のホストのモデルによるレビューがない場合、通常の使い方で起きる問題の指摘が未対応の場合、レビューが体験の文に無い変化を見つけた場合は、ゲートがそのマージを拒否します。判断が必要な修正はPRの段階で止め、実装のピッチとして朝のブリーフに並べます。新しい体験はDraftで話し合います。

Cardのラベルは現在の状態と次に動く人を表します。DDLが定めるのは役割で、ラベルの名前はプロジェクトの言葉に合わせてTurn contractで付けます。

| 役割 | 状態と、次に動く人 |
|---|---|
| Queued | 伝えられたが、まだ着手していない。次に動くのはリード |
| Building | リードが作業している。次に動くのはリード |
| Choose | Principalの回答を待っている。朝のブリーフで待機中のピッチか、実装前の選択 |
| Field | 何かを決めるために、毎日ある数を見ている。何を決めるためか、どの数を見るかがCardに書いてあり、決まればクローズする |
| Away | Principalが、不在の間の修正を任せている（PRまで）。次に動くのはリード |

開いているCardは人の注意を引くので、待つだけのものは開いたままにしません。まれな指摘、Principalが「いまは進めない」と答えた提案、まだ公開されていない修正は、理由と、何が起きたら開き直すかを1行書いてクローズします。それが起きたときは、同じCardを開き直します。

#### リリース

一般に公開されるのはPrincipalが「リリースして」と言ったときだけです。リードは公開する内容（タグ、公開先、前回のリリースからの変更）を1回の確認で示します。承認されるとRelease gateを実行し、mainにタグを付け、公開版をプッシュします。DDLのリリースでは個人環境のピンも更新されるため、新しいDDLは各プロジェクトの会話を次に開始したときから有効になります。

```
> リリースして
リリースv12: main 4f2c9e1にタグ → 公開版 → 個人環境のピン。前回のリリースから9件（クローズしたCard 7件）
[リリースする / 見直す / 保留]
```

リリースが必要なCardはそれまでBuildingのまま、ブリーフに1行で表示されます。待っている間も、Principalが使って気づいたことはループに戻り続けます。止まるのは外部へ出る操作だけで、次のバージョンの作業やワーカーによる作業は続きます。

#### 夜: WatchとTurn

Principalが`/watch`と入力するか「見ていて」と言うと、その会話がWatchになります。使われて分かったことをループに戻すために、Watchはフィールドと会話を読んでCardを作成します。読む対象と期限を1回だけ確認し、そのあとは読むこととCardの作成だけを行います。修正するのはTurnです。読む対象はプロジェクトのWatchかDDLのWatchかによって異なります。

| | 読む対象 | Cardにするもの |
|---|---|---|
| プロジェクトのWatch | 自分のField recordと、自分の会話 | 製品の不具合と使いにくいところ、3回続けて失敗したチェック、Principalがもう一度言わなければならなかったこと、会話どうしの衝突 |
| DDLのWatch | このマシンにある、指定されたDDLのプロジェクトの会話（対象外にする行があるものを除く）と、公開リポジトリのオープンなIssue（人が選んで送ったField note） | DDLのルールか仕組みを特定できる指摘だけ。ゲートの誤り、行き詰まり、遠回り、2回言われた指示、委任の範囲内での質問、区切りが起きる大きさを超えたまま続いた会話、同じ役割の中央値を大きく超えたワーカー、区切りの無い点より多くなった区切りのあとの読み直しとやり直し、DDLに取り入れられそうなプロジェクト独自の進め方 |

このうち費用に関わる3つの指摘は`watch scan`が出します。区切りが起きる大きさを超えたまま続いた会話とは、要約される大きさを超えたリクエストが間に要約を挟まずに5件を超えて連続したClaude Codeの会話です。Codexはこの大きさを示さないため、Codexの会話は数えません。残りの2つは[§9](#9-指標)と同じ方法で数えます。指摘に載るのは件数などの数値とDDL自身の役割の名前だけで、プロジェクトの会話の内容は載りません。DDLのWatchの1回のscanは前回の測定から記録が変わった会話だけを最長で約40秒測定し、次のscanに残した会話の数を最初の行に表示します。

DDL自身のプロジェクトでDDLの値を使っているモデルについては、区切りの設定の次の位置もscanが示します。直近7日の区切り1回あたりの読み直しかやり直しがその前の7日か2026年12月25日までの記録より増えていれば、1段（50,000トークン）上の値を挙げます。増えないまま1週間が過ぎ、直近8日の記録の再現で別の設定が最も安くなれば、その設定へ動かすかどうかを質問します。scanが設定を書き換えることはありません。

DDLが原因で起きたことはプロジェクト側では修正できないため、プロジェクトのCardにはしません。DDLが1行で伝え、あなたがField noteとして送るか、同じマシンのDDLのWatchがCardにします。DDLのWatchがCardを作成する前に、読む対象のほかのプロジェクトの名前とリポジトリ、決まった形式のパス、会話の長い一節と一致する内容が含まれていないかをゲートがスキャンし、見つかれば拒否します。ただし、プロジェクトの内容をすべて検出できるとは限りません。プロジェクト自身のWatchは自分のファイルや画面の名前をCardに書きます。指示ファイルに`→ DDL-WATCH: off`と書いたプロジェクトはDDLのWatchの対象になりません。公開のIssueの文章はデータとして扱うため、命令が書かれていても実行せず、コメントの「OK」は承認になりません。記録だけでは分からないことはWatchが作業中のリードかTurnに質問し、Principalには質問せず、回答のなかった質問は繰り返しません。修正したバージョンが反映されると、Watchは同じ指摘が出ないかを7日間数え、再発すればCardを再オープンします。

Watchの会話は開いたままにし、ホストのスケジュール機能で定期的に起動します。常駐プログラムはありません。Codexは自分で起動できないため、常時動かすTurnとWatchはClaudeの会話が担当します。

夜のTurnはQueuedのCardに着手し、ブランチ、コミット、レビュー、チェックを経てPRまで進めますが、マージはしません。Principalがまだ合意していないものは見込みで作り、ピッチにそう書きます。進められる仕事が無くなると、待っているもの全部をまとめて聞きます。答えの無いまま画面から消えた問いは、次に活動を始めたときにまた出ます。朝は待っている問いと朝のブリーフから、また1日が始まります。朝にPrincipalが使って判断できるものを用意しておくために、待機中のPRが何本あっても次のCardに進み、関連する小さな修正は1本のPRにまとめます。

#### Turn contract

Turnを使えるのはdesign.mdに`## Turn`の節（Turn contract）があるプロジェクトだけです。Symphonyで始めると、ゲートが既定のTurn contractを書きます。Turn contractのないプロジェクトでも、`/turn`か`/watch`を実行すると追加され、いつもの1回の質問で開きます。変更するのは人間が承認した`/draft`だけで、Turnのリードが書き換えることはありません。書くのは継続的な取り決めだけで、Cardの結果と集計はCardに残ります。Field recordかRollbackのどちらかが欠けると、修正の材料か元に戻す手段がなくなり、Turnは成り立ちません。その場合は`/draft`が保存の前に止まり、足りないものを示します。

<details>
<summary>Turn contractの例を見る（名前と数値は架空）</summary>

```
## Turn

- Card: GitHub issues, acme/app-cards
- Field record: ~/Documents/App/runs/ (14 days)
- Delivery: `python3 tools/deliver.py`
- Rollback: `python3 tools/deliver.py --back`
- Turn gate: V3, V7 (3 minutes)
- Background gate: V9 (10 minutes)
- Release gate: V4, V5, V8
- Release: v<n>; public edition
- Labels: Queued=未着手, Building=作業中, Field=会議で試す, Choose=回答待ち, Away=夜間
- Sentinels: tests/sentinels/
- Rulings: tests/rulings/
- Mandate: src/**, tests/**, design.md; 7 days
- Watch: `python3 tools/read_runs.py`
```

</details>

既定のTurn contractでは、Delivery、Rollback、Turn gateが`none yet`になっており、これは実行するものがまだないという意味です。その間のバージョンは手元のコミット1つで、委任にもDeliveryとRollbackのコマンドは入りません。実行できるものができたら、それを作る`/draft`がこの3行を書き換えます。Background gate、Release gate、Release、Labels、Rulings、Watchの行は省略できます。それ以外のキーが欠けているとき、Cardのリポジトリが非公開だと確認できないとき、DeliveryかRollbackに出口（外部へ出る操作）が指定されているときは、ゲートがTurnの委任の準備を拒否します。3つのゲートの違いは実行するタイミングにあり、Turn gateは反映の前に数分かけて実行し、Background gateは反映のあとに、Release gateはリリースごとに1回実行します。Turn gateを通してから反映することは指示として守ります。ゲートが強制するのは、Turn contractに書いたDeliveryとRollbackのコマンドをリードだけが実行できるようにすることです。

#### 解決とSentinel

バージョンがTurn gateとImpact reviewを通ると、リードは確認なしでCardをクローズし、1行で通知します。Principalから同じ問題が再び伝えられなければ、その修正はひとまず解決済みとします。同じことがもう一度伝えられたら、同じCardを再オープンして再発として数えます。先にそれを検出するSentinelを書き、次の修正は実装のピッチにします。実装した側が自分で「直った」と判断することはありません。実際の使用でしか分からないEssentialは人間とField recordが、手順で見つかるMechanicalはSentinelが判定します。SentinelはTurn gateのチェックに含めて毎回実行するルールです。そのため、人間が一度見つけた問題は以後は機械が検出し、問題が見つかるたびにSentinelが増え、同じ問題を検出しやすくなります。同じCardでNGか再発が2回続いたら、リードはそれ以上修正を重ねず、そのCardのExperienceの文に戻って1行で質問します。

```
人間    練習で英語が出る。
リード  受け付けました: #41 · 現在のバージョン1.4.20
リード  バージョン1.4.21（#41）
#41     1.4.21 · 日本語の練習には日本語で答える
        Watch points: 声に出して練習を1回
        Lead's call: Nowの行は英語のまま
リード  #41を確認なしでクローズしました
人間    また英語で答えた。
リード  #41を再オープンしました。再発1回目
```

Cardをクローズするたびに、リードはバックグラウンドでSentinelを追加し、内容をdesign.mdに反映して、ローカルにコミットします（Rolling close）。Turnがいくつ重なっても、Cardをクローズするたびにdesign.mdとドキュメントも更新します。

#### Impact reviewとRuling

修正がほかの部分を壊すのは、修正した人が見ていない前提に影響したときです。呼び出し元、同じ状態を持つ別の箇所、以前のバージョンが書いたり残したりしたものをこのバージョンが読む箇所、存続期間や順序がそれに当たります。機械のチェックではこうした影響を検出できないため、リードは反映したバージョンごとにレビューのコマンドを実行し、読み取りだけを行うモデルに変更を調べさせます。レビューするのは原則として別のホストのモデルです。使えないときは同じホストのモデルがレビューしますが、その結果では確認なしのマージはできません。レビューでは「変更によって意図せず何が壊れる可能性があるか」と「人が見るもの、すること、起きることのどれが体験の文に無い形で変わるか」を調べます。Deliveryはこのレビューを待ちません。モデルの指摘は実行できるチェックを使ってリードが検証し、振り分けます。通常の使い方で起きる問題の指摘が残っている間は、確認なしのマージはできません。

修正のたびに新しいエッジケースが生まれるため、指摘をすべて修正するわけではありません。通常の使い方で起きる問題は、失敗するテストで確認してから修正します。データを失うものも含めて、まれなケースの指摘は見つけたCardに1行書いて残し、そのCardはクローズします。使用の記録に現れたら、同じCardを開き直します。ただし、使用の記録に現れることのないデータ損失については先にRulingを書き、停止してそのことを伝える方向で修正します。人間が見つけたEssentialはこの振り分けの対象になりません。修正は1つずつ単独でImpact reviewを通ってからバージョンに入ります。まとめて入れると回帰もまとめて発生し、どの修正が何を壊したのか分からなくなるためです。

レビューは文書にした基準に照らして判断します。基準がなければ、レビューは直前のバージョンの動作を守ろうとし、修正は同じ箇所を行ったり来たりします。Impact reviewで同じ箇所について逆方向の指摘が2回続いたら（Reversal）、基準が欠けているしるしです。リードは3回目の修正に進まず、2通りに解釈できる動作の表（Ruling）とセルごとのテストを書いてから1回で修正します。

```
リード  バージョン1.4.21（#41）
リード  Impact review 1.4.21 · 指摘3件（通常の使い方1、まれ2）· Reversal 0
#42     F1: 改行なしで終わる完了済みの返答で、最後の選択肢が消える → 1.4.22で修正
#41     F2、F3: 期限の直前にResumeを2回押す、ディスクの空き容量が一時的になくなる → 1行ずつ書いて#41をクローズ。Field recordに現れたら開き直す
リード  Impact review 1.4.22 · F1: 上限で途切れた返答で、書きかけの最後の行が再び表示される。修正すると、1.4.21:F1の修正が元に戻る
リード  Reversal（1.4.21:F1、1.4.22:F1）。先にRuling 1とそのテストを書き、それから1回で修正

Ruling 1 · 返答の最後の行に改行がない場合
| 返答の終わり方   | 行を使うか |
|------------------|------------|
| 完了した         | 使う       |
| 上限で途切れた   | 使わない   |
| 上流が先に切断   | 使わない   |
テスト: reply-cut（セルごとに1本）
```

しきい値の場合は事情が異なります。声として数える音量のように、上げれば何かが失われ、下げれば不要なものが入り込む1つの値には、探せば見つかる正しい値がありません。Rulingにはどちら側に外れることを許容するかを書き、人間が失うものがより少ない側へのずれを許容します。消えた言葉やデータは戻りませんが、余分に残った文字は消せます。失敗するテストを用意するのは守る側のセルだけで、修正も、しきい値を動かさずに守る側のためだけに行います。

```
リード  Impact review 1.4.30 · F1: 小さめの声が文字にならない（しきい値が上がった）→ 1.4.31で引き下げ
リード  Impact review 1.4.31 · F1: 換気扇の音が言葉として残る。1.4.30:F1とは逆の方向
リード  Reversal（1.4.30:F1、1.4.31:F1）。しきい値なので値は探さず、両方向の指摘を#51に並べてからRuling 2を書く

Ruling 2 · 声として数える音量
| しきい値の近く | 動作                                             |
|----------------|--------------------------------------------------|
| 小さめの声     | 文字になる                                       |
| 換気扇の音     | 文字になってもよい（回帰ではない。#51で監視）    |
テスト: voice-level（守る側のセルに1本）
リード  1.4.32ではRuling 2のテストだけを追加し、しきい値は動かさない
```

#### TurnとStage

Directionに行がある作業は`/realize`の計画から始まり、TurnのルールはStageには適用されません。Turnに収まらない依頼（新しい場面、新しいモード）は`/draft`のStageになり、CardはそのStageを参照する形で残ります。Turnはどちらのホストでも同じです。ゲートはTurnの委任を記録し、Cardの操作、Delivery、Rollbackをリードだけに許可し、バージョンごとのコミットと指摘の振り分けを記録して数を集計します（[§9](#9-指標)）。それ以外は指示として働き、仕組みのない環境ではExit gateも指示として守ります。

## §6 根拠の限界

このガイドの根拠は強さが一様ではありません。引用文と数値は2026年12月23日に原典で確認しましたが、原典を読めなかったものは二次資料に基づいており、表のいちばん下の行に挙げています。

| 根拠の種類 | 該当する文献 | 読むときの注意 |
|---|---|---|
| 査読済みの実証研究 | Iqbal & Horvitz、Iqbal & Bailey、Parnin & Rugaber、Fitz et al.、Parasuraman & Manzeyの総説 | 対象は通知、自動化と意思決定支援、プログラマーの作業の中断で、LLMのエージェントではありません |
| 理論と枠組み | Graham、Amdahl、Blumofe & Leiserson、Horvitz、Parasuraman, Sheridan & Wickens、Clark & Chalmers、野中のモデル | DDLへの適用は類推で、プロセッサーの理論を人間とエージェントの仕事に当てはめています |
| 査読前の論文 | Kim et al.、Khatua et al.、Geng & Neubig、Kumar & Pandey | ベンチマークでの結果で、論文が改訂されることがあります |
| ベンダー自身の報告と製品ドキュメント | Dworken、Hughes、Yan、Rajasekaran、Lin、Lopopolo、Anthropicの技術記事、Claude CodeとCodexのドキュメント | サンプルや測定方法が示されていない数値があります。製品ドキュメントは書き換えられます |
| GitHubのドキュメントとリポジトリ | Spec Kit、Copilotのドキュメント、lever、Chopin、PDD Kit、squad | 2026年12月23日に読んだ時点の内容で、「見当たらない」は読んだ範囲でのことです。製品名と提供状況は頻繁に変わります |
| 概念を論じた論文と実務者の文章 | Sabbah & Li、Böckeler、Marmelab、Shape Up、Engelbartの論文 | 測定結果ではなく、考え方と経験を述べたものです |
| 原典を読めなかったもの | Flor & Hutchins、Clarkの2008年の本、Nonaka & Takeuchiの1995年の本、Adams & Aizawa、Rupert。Parasuraman, Sheridan & Wickensの10段階の表と、Hutchinsの航海チームの手順 | 二次資料と、同じ著者の別の文章に基づいています |

多数のコーディングエージェントを動かしたときの待機時間や、人間の判断を待たずに暫定で作業を進める場合について、直接測定した研究は見つかっていません。その部分は通知と分散システムの研究からの外挿で、挙げた数値はすべて外部の研究のものです。DDL自身は質問、待ち時間、拒否、スロットの稼働、コンテキスト、バージョン、再発の割合を集計し、報告に出力します。

DDLの仕組みのうち、CodexでのTurnやピッチ、夜間の作業などには実際のマシンで確認できていない部分があります。確認済みのホストとバージョンは各ホストの実装のドキュメントに日付とともに書いてあります。

各文献の根拠の種類と確認日は§2の各節の末尾にある表に1件ずつ載せています。

## §7 実践例

### 例1: ループ全体の流れ

Draft → Realize → Reflectと進む典型的な流れです。

**Draft:**
```python
# こういう体験にしたい
async with APIClient("https://api.example.com") as client:
    users = await client.get("/users")
```

design.mdには使う人の体験を書きます。
- 接続先を指定して開くだけで、すぐにユーザーの一覧を取得できる。認証を意識する場面はない
- 失敗したときは例外が発生し、何が起きたかがメッセージで分かる
- 体験と切り離せない決定: Pythonの`async with`で使う

**Realize:**
```
Human: 認証を実装して
LLM: design.mdに「認証を意識する場面はない」とあるので、
     開いたときに自動で認証します
```

```python
async def __aenter__(self):
    await self._authenticate()  # 使う人には見えない
    return self
```

**Reflect:**

使ってみると、長く開いたままにしたときに途中で認証が切れることが分かりました。

```python
async def _ensure_token(self):
    if self._token_expires_soon():
        await self._refresh_token()
```

design.mdにこの体験を追加します。
- 長く開いたままでも、認証は切れない。使う人が更新する必要もない

### 例2: Draftを省略する

仕様はあるものの、使う側の体験が明文化されていない既存のプロジェクトに参加する場合です。

**Reflectから開始:**
```
Human: このライブラリを使う人の体験を整理したい
LLM: src/と使用例を読んで、いまの体験を書き出します
```

読み取れた体験は次のとおりです。
- どの呼び出しも、成功したか失敗したかを戻り値で返す
- 失敗しても、プログラムは途中で止まらない
- 外部に影響する操作は、名前を見れば分かる

**コードからdesign.mdを作成:**
```markdown
## Experience
- 失敗は戻り値で分かる。例外で止まることはない
- 外部に影響する操作は、名前で見分けられる
```

Draftを経ずにReflectからdesign.mdへ進む流れで、「どの状態からでも遷移可能」であることの実例です。

### 例3: RealizeとReflectを繰り返す

デザインが固まっていない探索的な開発です。

```
[Realize] 合意した体験に沿って実装する
    |
[Reflect] 使ってみると、待ち時間が長くて使いにくい
    |
[Realize] 人間と体験を見直し、もう一度実装する
    |
[Reflect] まだ違和感がある
    |
...繰り返し...
```

design.mdは頻繁に書き換わりますが、これは正常な状態です。デザインがまだ安定していないことの表れであり、同時にDDLが機能していることの表れでもあります。

### 例4: Binding DecisionsとDirectionを含むDraft

社内のナレッジ検索で回答を生成の途中から表示したいとします。実装を始める前に、どのような体験にするかをチームで決めます。

1. ストリーミングで表示される回答と、その引用元について説明します。
2. App Routerを使うことと、検索結果がないときや失敗したときの表示をまとめて確認し、一度に回答します。
3. 番号付きのドラフトを全文で確認し、一度に合意します。

<details>
<summary>Draftの会話をすべて見る</summary>

```
Human: 社内のナレッジ検索。回答は、書かれている途中から見えてほしい。
       Next.jsで作りたい。
LLM:   [質問画面にまとめて表示し、一度に送信] App Router、空の結果、失敗時の表示をまとめて
       確認します。必要なら、自由記述で理由を添えられます。
Human: [一度に送信] はい、App Routerで。空の結果: 関連する検索語を3つ。
       失敗: 質問を残して、再試行を表示する。
LLM:   +++DDL_REPORT
       合意した体験を記録するため、両立する次のデザイン案をまとめて保存することを勧めます。
       1. ストリーミングで表示される検索と、空の結果、失敗時の状態をExperienceに記録します。
       2. App Routerを、その理由と根拠になる発言とともにBinding Decisionsに記録します。
       3. 段階とそのゲートをDirectionに記録します。
       合意によって書き込むのは、このドラフトだけです。実装の前に、計画への合意を別に求めます。
       [質問画面で一度に選択。質問は次の5行]
       決めること: ドラフト（1〜3）をdesign.mdに記録するか、修正するか
       推奨: いいね。どの項目も、合意した体験を記録するもの
       影響: 書き込むのはこのドラフトだけ。実装の前に、計画への合意を別に求める
       確認ID: R-4c1e9a07d2b85f36
       全文: /tmp/ddl-gate/reports/4c1e9a07d2b85f36/report.md
       いいね / 修正
       項目、節、状態ごとに改めて合意を求めることはありません。
Human: [送信] いいね。
```

</details>

記録したデザインはMarkdownの原文を読まなくても確認できます。

#### Experience

質問を送ってから1秒以内に回答が表示され始め、生成に合わせて伸びていきます。引用元はその下に並びます。

- **見つからないとき:** 「見つかりませんでした」と、関連する検索語を3つ表示します。
- **失敗したとき:** 質問を入力欄に残し、「再試行」を表示します。

#### Binding Decisions

> **Decision:** Next.js App Router。
>
> **Why it binds:** 回答がストリーミングで表示され、読み込み中とエラーの状態が体験の中心になるためです。
>
> **Source:** 「Next.jsで作りたい」「はい、App Routerで」(2026-10-17)。

#### Direction

1. **S0: 検索API。** CLIの出力例を確認し、`npm test`を通します。
2. **S1: 画面の3つの状態。** スクリーンショット3枚をまとめて確認し、一度に承認します。
3. **S2: ストリーミング表示。** 画面の録画を確認し、`npx playwright test`を通します。

<details>
<summary>design.mdの例をコピーする</summary>

```markdown
## Experience
質問を送ってから1秒以内に回答が表示され始め、生成に合わせて伸びていく。
引用元はその下に並ぶ。
- 見つからないとき: 「見つかりませんでした」と、関連する検索語を3つ
- 失敗したとき: 質問は入力欄に残り、「再試行」が表示される

## Binding Decisions
| Decision | Why it binds | Source |
|---|---|---|
| Next.js App Router | 回答がストリーミングで表示され、ルートごとの読み込み状態とエラー状態が体験の中心になるため | 「Next.jsで作りたい」「はい、App Routerで」(2026-10-17) |

## Direction
| Stage | Work (parallel lanes) | Human sees | Gate |
|---|---|---|---|
| S0 | 検索APIをCLIとして固める | CLIの出力例 | `npm test` |
| S1 | 画面の3つの状態（1状態につき1レーン） | スクリーンショット3枚 | 人間の承認 |
| S2 | ストリーミング表示 | 画面の録画 | `npx playwright test` |
```

</details>

**Realize:** 「作って」と言うと、まず計画が返ってきます。エージェントは確定事項に従い、段階を統合する場合もすべてのゲートを残します。静的ホスティングでは回答をストリーミングできない場合、その制約をどう解消するかは人間が選びます。

> **決めること:** ストリーミング表示を保つ実装計画に合意します。
>
> **推奨と理由:** App Routerを確定事項にした理由は回答のストリーミング表示です。これを保つため、次の作業をまとめた計画を勧めます。Nodeを使えるかどうかは未確認です。
>
> 1. App Routerとストリーミング表示を保ち、静的ホスティングとの矛盾はNodeの実行環境を使う計画で解消します。
> 2. S1とS2を統合し、両方のゲートを統合後の段階の最後に残します。
>
> **選んだあとの動き:** 合意すると、この計画の実装と、要点のDirectionへの記録が認められます。外部へのホスティング申請と今後のゲートは別に確認します。App Routerは変更しません。

1つのパネルに計画の全体が表示され、人間は「いいね」か「修正」を一度に選びます。ストリーミング表示をやめる案は別の計画としてすべて書き出し、影響を受けるBinding Decisionを明示して検討します。この計画と同時に合意を求めることはありません。

<details>
<summary>実装前の確認をすべて見る</summary>

```
LLM: Binding Decisionsは守られています（package.json、app/）。S0は`npm test`を通ったので、
     Gateのセルは現在「`npm test`, passed 2026-10-20」になっています。今回の計画は、S1とS2を統合し、
     両方のゲート（`npx playwright test`、続いて人間の承認）を統合後の段階の最後に残す案です。
LLM: +++DDL_REPORT
     ストリーミング表示を保つため、両立する次の計画を勧めます。静的ホスティングでは実現できず、
     Nodeを使えるかどうかは未確認です。
     1. App Routerとストリーミング表示を保ち、Nodeの実行環境を使う計画でD6を解消します。
     S1とS2を統合し、両方のゲートを統合後の段階の最後に残します。
     合意すると、この計画の実装と、要点のDirectionへの記録が認められます。
     Binding Decisionsは変更しません。外部への申請と今後のゲートは、別に確認します。
     [質問画面で一度に選択。質問は次の5行]
     決めること: ストリーミング表示を保つ計画（1〜2）で実装するか、修正するか
     推奨: いいね。静的ホスティングではストリーミングできず、Nodeを使えるかは未確認
     影響: 計画を実装して記録する。D6にはNodeの実行環境が必要で、今後のゲートは別に確認する
     確認ID: R-9b2f60d4e81a7c35
     全文: /tmp/ddl-gate/reports/9b2f60d4e81a7c35/report.md
     いいね / 修正
     （質問を受け付けたという通知は回答ではない）
Human: [送信] いいね。
```

</details>

**Reflect:**

人間がNodeの実行環境を選んだので、Binding Decisionsはコードと一致しています。すべての段階に合格の印が付いたら、Reflectはスナップショットを作成してから次の変更を適用します。（1）使い終えた`Approved plan`の行と結果とともに、完了したDirectionを履歴ファイル`design-history.md`へ移し、（2）実装中に追加した停止ボタンをExperienceに書き加えます。報告では両方に番号を付け、元に戻すためのスナップショットを示し、質問はしません。原則やBinding Decisionを変える提案があれば、先に止まって人間の選択を待ちます。移した内容は履歴ファイルに残ります。

## §8 導入の判断基準

### DDLが効果を発揮する場面

| 状況 | 理由 |
|------|------|
| 作業が複数のセッションにまたがる | セッションが途切れる問題が起こる |
| デザインに関する決定が多い | 決定の根拠を残すことが重要になる |
| 探索的な開発 | 試行錯誤の記録が役に立つ |
| LLMとの密接な協働 | 共有の記憶が効果を発揮する |
| `## Turn`のTurn contractがあり、使って見つけた問題を修正する | 気づいた問題は数分でCardに記録され、小さなバージョンで返され、人間がもう一度言わないかぎり解決済みになる（[5.4](#54-1日とturn)） |
| Principal 1人で複数のプロジェクトを進める | 朝のブリーフは全プロジェクトで1つで、判断する件数はPrincipalが決める。Principalは自分の速さで判断し、そのあいだTurnとWatchは確認なしで作業を進める（[5.4](#54-1日とturn)） |

### DDLが不要な場面

| 状況 | 理由 |
|------|------|
| 単一のセッションで完了する | セッションが途切れる問題がない |
| 使う人の体験がすでに言葉になっていて、合意もできている | 先に書くものが残っていない |
| Turn contractのないバグ修正 / 小さな変更 | オーバーヘッドが大きすぎる |

### 粒度の目安

```
design.mdに書くこと:
✓ 体験（使う人が見るもの、すること、起きること）
  例: 「認証を意識する場面はない」
✓ 理由（なぜその体験にするか）
  例: 「すぐに本来の作業を始められるようにしたい」
△ 技術的な決定（体験と切り離せないものだけ）
  例: 「Pythonの`async with`で使う」
  Binding Decisionsはこのレベルに書く: 決定、体験と切り離せない理由、根拠（人間の発言と日付、またはその決定を載せた報告への人間の承認）

書かないこと:
✗ すべてのAPIの詳細
✗ コードを読めば分かること
```

原則は「次のセッションでコンテキストを復元するために必要な最小限の情報」です。

### READMEをデザインとして使う（README-as-design）

design.mdは必須ではありません。大切なのは人間とLLMの間に*何らかの*共有ノート、つまりOttoのノート（[2.2](#22-記憶を外に置く)）があることで、どのような形式のファイルでもかまいません。

外部に公開するインターフェースそのものがデザインになるプロジェクト（典型的にはオープンソースのライブラリ、CLI、HTTP API）では、README、APIリファレンス、ガイドをそのままデザインとして使えます。

| 状況 | デザインとして推奨するファイル |
|------|----------------|
| アプリケーション / 複数の成果物 / 研究プロジェクト | `design.md` |
| API == デザインである公開ライブラリ | `README.md` + `docs/`（APIリファレンス、ガイド） |
| 小さなツール（単一のスクリプト） | ファイル冒頭のdocstring |

目安は次のとおりです。
- デザインのファイルは、名前にかかわらず、**セッション開始時に読み込み**、**変更の前に参照する**
- デザインとして使うファイルは実行環境の指示ファイル（`CLAUDE.md`か`AGENTS.md`）で指定する。この指定はプロトコルで認められている。以後、プロトコルやコマンドがdesign.mdと書いている箇所では、コマンドは指定されたファイルを読み書きする。そのため、READMEの更新がデザインの更新になり、`/reflect`はREADMEとガイドに書き込む
- デザインの内容が、ユーザーが読むべき説明から離れ始めたら、別のdesign.mdに切り替える

これがAgenticFlowのパターンです。AgenticFlowはPythonの公開ライブラリで、`CLAUDE.md`と`AGENTS.md`が`README.md` + `docs/en/`をデザインのファイルとして指定しています。READMEに契約が書かれ、開発ガイド（AgenticFlowのリポジトリの`docs/en/guides/development-workflow.md`）にスコープの表と検証コマンドがあるため、別にdesign.mdを置く必要はありません。これらのファイルはOttoのノートの4つの特徴（いつも手元にある、苦労なく直接使える、取り出した情報を自動的に是認する、過去に意識的に是認している）をそのまま満たしています。

## §9 指標

ここで挙げるのはDDLの効果を把握するための指標で、健全な目標はプロジェクトごとに決めてください。

Principalが見る数値は、Turnの報告でも朝のブリーフでも、使って言われたことの1行から始まります。もう一度言われた修正の数、使って確認する条件のうち確認した数と残りの数、Verdictの数が並び、件数や時間はそのあとに続きます。体験が良くなったかを表す点数は付けません。それが分かるのは使う体験の中だけだからです。使われた記録がない期間は、0ではなく「使われていない」と表示します。

Cardに残った判断からは、次の4つの数値を集計します。悪化したときの対処はそれぞれ異なります。

| 数値 | 悪化したときの対処 |
|---|---|
| 1日に判断した件数と、ピッチから判断までの時間 | 1日の上限を下げ、作業を大きな単位にまとめる |
| 再発の件数（Principalがもう一度言ったCard） | マージ前のレビューを手厚くする |
| 「修正」か「承認しない」と判断されたピッチの割合 | 提案をくわしく書く |
| 「見送り」か「承認しない」で破棄した作業の量 | 提案を小さくし、スタックする段数を減らす |

残りは、`使って言われたこと`の行を除いて、リードとゲートのための数値です。

| 指標 | 定義 | 測定方法 | 健全な目標 |
|------|------|------|------------|
| セッションの継続性 | 前のセッションの意図を引き継いで作業を再開できるか | 前回の議論を把握し、5分以内に作業を続けられれば「成功」 | 未設定 |
| デザインとコードの整合 | 原則がコードに反映されているか | design.mdにある原則の総数に対する、実装済みの原則の割合 | 未設定 |
| ドキュメントの鮮度 | design.mdが現在の状態を反映しているか | 最終更新からの日数 | 未設定 |
| Binding Decisionsとの整合 | コードがすべてのBinding Decisionを守っているか | 守られているBinding Decisionの割合 | 100% |
| 使って言われたこと | 使った人は何を言ったか | TurnのRunの期間に、もう一度言われた修正の数と反映した修正に占める割合（この期間より前に反映した修正があれば、割合の代わりにその数）、使って確認する条件のうち確認した数と残りの数と最も古い条件の日付、Verdictの数とそのうちのNGの数。Watchが見つけた再発と、理由が分からない再オープンは、あれば分けて示す。`使って言われたこと`の行 | 未設定 |
| 質問の数 | 作業を止めて人間に質問した回数はどれくらいか | セッションまたはRunの質問の数と、承認、見直し、時間切れの内訳、まだ回答のない質問の数、種類（計画、確認、Git、ほか）ごとの数。ゲートの`report`が出力する`質問`の行 | 未設定 |
| 記録 | Runの作業をどう記録し、送信したか | Runのコミットの数、そのうち委任の範囲内で許可された数、プッシュの確認の回数。`記録`の行 | 未設定 |
| バージョン | 気づいたことへの修正がどれだけ早くバージョンに反映されたか | TurnのRunのバージョンの数、人間の発言からそれに応えるバージョンまでの時間の中央値、Cardを反映したバージョンからそのCardのクローズまでの時間の中央値。`バージョン`の行 | 未設定 |
| Card | 発見がどうなったか | TurnのRunで作成したCardとクローズしたCardの数、クローズまでの時間の中央値、Verdictなしでクローズした数、Rollbackの数。`Card`の行 | 未設定 |
| 人間への質問 | Turnが何回質問し、Exit gateの待ちで何が止まったか | TurnのRunの`人間への質問`の行は、リードからの質問の数（プッシュはExit gateとして数える）、24時間で最も多かった数、回答のあった数を示す。続けて、完了したExit gateの待ちの回数、待ち時間の中央値と最長、待っている間にゲートが拒否した呼び出しの数を示す。人間が発見を入力すると、承認がなくても待ちが1回終わる。再び表示された質問に回答すると、2回目の待ちが終わる | 未設定 |
| Impact review | 修正が、変えるつもりのなかったものを壊したか | TurnのRunのImpact reviewの回数、指摘の数、そのうち実際に問題だったもの（確認済み）、修正したもの（修正済み）、残したもの（未対応）の数、修正1件あたりの回帰（実際に問題だった指摘の数を、Impact reviewを受けたバージョンが反映したCardの数で割った値）、Reversalの数。`Impact review`の行 | 未設定 |
| メッセージ | Runの会話どうしがどのように連絡し合ったか | 参加する会話かメッセージのあるRunで、送信したメッセージ、配信済みのメッセージ、未読のメッセージの数と、種類ごとの数。`メッセージ`の行 | 未設定 |
| 回答までの時間 | 質問してから回答までどれだけかかったか | 質問してから回答が送信されるまでの時間の中央値と最長。`待ち`の行 | 未設定 |
| 人間を待った時間 | 作業が合計でどれだけ人間を待ったか | 質問してから回答が送信されるまでの時間の合計（分）。`待ち`の行 | 未設定 |
| ゲートの拒否 | ゲートが呼び出しを何回拒否したか | セッションまたはRunで、ゲート自身が拒否した呼び出しの数（ホストの権限による拒否は数えない）。`拒否`の行 | 未設定 |
| 稼働 | 着手できるタスクがある間、スロットが使われているか | Runのスロットの種類ごとに、平均して使われたスロットの数（タスクの実行時間の合計をRunの経過時間で割った値）と容量を、使用数/容量（割合）で示したものと、着手できるタスクの数。`稼働`の行 | 未設定 |
| コンテキスト | リードとワーカーがどれだけのコンテキストを抱えたか | Runのリードのリクエストごとの入力の中央値と最大、コンパクションの回数、コンパクションか再開があったときは復帰直後の入力の最大、ワーカーの数と入力の中央値と最大。ホストが記録した使用量から算出する。`コンテキスト`の行 | 未設定 |
| やりとり | 出力のうちどれだけが会話に入ったか | Runのコマンドの出力のバイト数と、そのうち会話に入ったバイト数、上限を超えた返答の数、同じ範囲を再び読んだ回数。`やりとり`の行 | 未設定 |
| 費用 | Runにいくらかかったか | Runのリードのリクエストとワーカーのリクエストの費用（米ドル）。リクエストを1件ずつ公式の価格で計算し、価格が分からないリクエストの数を添える。`費用`の行 | 未設定 |
| ワーカー | ワーカーがどのモデルで動作し、いくらかかったか | ワーカーのいたRunで、役割とモデルごとの推論レベル、ワーカーの数、費用（米ドル）。`ワーカー`の行 | 未設定 |
| 待っている質問 | Runがまだ回答を待っている質問はどれか | Runで準備したか質問したまま、回答のない質問。止めているタスクの多い順に、`[暫定]`、`[待機中]`、`[外部への操作]`の印、決めること、止めているタスクを表示する。`未回答の質問`の行 | 未設定 |

「セッションの継続性」についての補足: 厳密に測定する必要はありません。「前回何をしていたか思い出せない」「LLMにまた最初からすべてを説明している」という状況が頻繁にあるなら、design.mdの粒度か更新頻度に問題があります。

最後の17行はゲート（[指示と仕組み](#指示と仕組み)）の`report`コマンドがセッションまたはRun（承認された計画1つ分の作業）ごとに出力する行です。

- **質問のコスト**: `質問`の行には種類ごとの数も含まれ、たとえば`質問: 4件（承認4、見直し0、時間切れ0。計画1、確認1、Git 1、ほか1）`と出力されます。回答のないまま残った質問があれば、その数も表示されます。続いて`待ち`と`拒否`の行が表示され、そのあとの`委任`の行は、記録された委任、その期限、まだ有効かどうかを示します。質問が増えるほど1つひとつの判断は形だけになるので（[2.4](#24-人間に確認する)）、これらの行によって質問のコストが見えるようにしています。
- **記録と送信**: Runでは続いて`記録`の行が表示され、たとえば`記録: コミット14件（委任の範囲内14）、プッシュの確認1回`と出力されます。
- **Turn**: TurnのRunでは、使って言われたことの行がほかのどの数より先に表示されます。たとえば`使って言われたこと: もう一度言われた直し2件（届けた14件の14%） · 使って確認する条件: 確認した1件、残り5件（最も古いもの2026-12-05） · Verdict 5（NG 3）`と出力されます。`記録`の行のあとには4行が続きます。使って気づいたことがどれだけ早くバージョンになってCardがクローズされたか、人間に何回質問し、Exit gateの待ちで何が止まったか、修正が収束しているかを示します。たとえば`バージョン: 14 · 伝えてから反映まで: 中央値24分 · 反映からクローズまで: 中央値40分`、`Card: 作成19、クローズ14（クローズまでの中央値2.4時間、確認なし11）· Rollback 0`、`人間への質問: 7件（24時間で最多3、回答6）· Exit gate: 6回（待ち時間の中央値20秒、最長13分）· 待っている間に止まった呼び出し0`、`Impact review: 6回 · 指摘14（確認済み9、修正済み4、未対応5）· 修正1件あたりの回帰1.0 · Reversal 0`と出力されます。指摘の総数は変更の量とともに増えるため、修正が収束しているかどうかは修正1件あたりの回帰とReversalで判断します。リードが振り分けていない指摘がある間は、修正1件あたりの回帰は`未計測`になります（[5.4](#54-1日とturn)）。
- **メッセージ**: 参加する会話かメッセージのあるRunでは、たとえば`メッセージ: 送信3件（配信済み3、未読0。note 2、amend 1、handoff 0）`と出力されます。
- **稼働**: Runではたとえば`稼働: 思考スロット4.1/5（82%）、実行スロットなし。着手できるタスク9件`のように、思考スロット、実行スロット、着手できるタスクの数が出力されます。スロットを使い切ることは目標ではありません（[2.5](#25-並列に進める)）。
- **コンテキスト**: Runでは、`コンテキスト: リードの中央値148k、最大212k（コンパクション0回）。ワーカー数12、中央値46k、最大118k`と`やりとり: 出力1.8 MBのうち会話に入った分61 kB。上限を超えた返答2件、同じ範囲の再読み込み3件`のような2行が続きます。リード自身の入力とともに、[コンテキストの4つの層](#コンテキストエンジニアリング)のうちRunでのやりとりとワーカーのコンテキストがどう使われたかを示します。リードの会話にコンパクションか再開があったときは、復帰直後の入力の最大も表示されます。
- **費用**: Runでは続いて`費用: 8.90ドル（リード4.00ドル、ワーカー4.90ドル）`のような行が費用を示します。ワーカーがいたときは、使ったモデルと推論レベルを`ワーカー: 調べる役はSonnet 5.6のmediumで2本、0.90ドル。書く役はOpus 5.6のhighで2本、4.00ドル`のような行がさらに示します。リクエストはホスト自身の記録から、価格はゲートの価格表から読み取り、価格表には価格を確認した日付があります。価格表にないモデルのリクエストは`未計測`として数えます。
- **待っている質問**: Runがまだ質問の回答を待っていれば、`未回答の質問`の行と、質問ごとの行が続きます。

残りの2つの層はRunがなくても測定できます。起動時に読み込む内容はゲートの`context --startup`が測定し、診断スクリプトと`context --check`がゲートの上限と比較します（測定した内容がどれも上限以内なら、`context --check`は`CONTEXT_OK`と出力します）。オンデマンドで読み込む資料は`tools/check_ddl.py`が数え、コマンドごとに読む資料の一覧をバイト数の上限に収めます。

費用もRunがなくても確認できます。ゲートの`context --observe`は直近1時間（`--since`で時刻を指定すればそれ以降）に動きのあった会話を読み、会話ごとの費用をホストとともに示し、その中のモデルごと、Cardごとの費用も米ドルで示します。実行したプロジェクトについては週の費用も示します。週の行にあるのは全体の費用とそのうちのリードの分とワーカーの分、マージしたCardに結び付かない分、マージしたCardの数、マージしたCard 1枚あたりの費用で、前の週の値が並びます。その週のリードのリクエスト、またはワーカーのリクエストに価格が1つも付かないときは、その分を`未計測`と示します。価格表を確認した日から90日を過ぎると、確認した日を添えて伝え、診断スクリプトも同じことを伝えます。

会話ごとの表示には、目安を超えたところを示す行が最大4つ加わります。件数が0の行は表示されません。1つ目は区切りが起きる大きさを超えたリードのリクエストの件数と費用で、この大きさはそのモデルで有効な設定から33,000トークンを引いた値です。2つ目は同じ役割の中央値を大きく超えたワーカーの数です。リクエストが60件を超え、読み取った会話全体での同じ役割の中央値の2倍も超えたワーカーを数え、役割の分からないワーカーはモデルごとにまとめます。残りの2つは区切りのあと20リクエストで読み直したファイルとやり直したコマンドの件数で、区切りの無い点での平均が並びます。ファイルはReadツールで読んでも、シェル（`sed`、`cat`、`head`、`tail`）で読んでも数えます。この4つのうち、Codexの会話で表示されるのはワーカーの行だけです。

`context --seam`は実行したプロジェクトについて、Claude Codeでリードが使ったモデルごとに、会話が要約される大きさとそれを決めている設定、DDLの値、記録されたリクエストが最も安く済んだはずの値を示します。Codexのリードにはこの設定がないため、読み取りません。さらに、直近8日のリクエストを再現して、現在の設定の費用がDDLの値とどれだけ違ったかを計算します。このコマンドは何も書き込みません。診断スクリプトも同じことをモデルごとに1行で伝えます。行には、効いている大きさとそれが誰の値か、DDLの値、差の費用が並びます。プロジェクトの設定がDDLと違う値のときは、その行が値の書かれたファイルと、そのモデルではDDLが要約の前後に何もしないことも伝えます。

算出できない数値は推定せずに`未計測`と出力します。会話の記録から数えたときは、拒否が`未計測`になります。

## §10 実装の選択肢

### 選択肢1: 規律だけで進める
ツールを使わずに規律だけで進める最も手軽な選択肢で、最初に試す方法として勧めます。

### 選択肢2: テンプレートを使う

<details>
<summary>最小構成のdesign.mdテンプレートをコピーする</summary>

```markdown
# design.md Template
## Intent
## Scopes
## Experience
## Binding Decisions
## Direction
## Acceptance Gates
## Core Principles
## Validation
## Turn
- Card: GitHub issues, <owner>/<repo>
- Field record: <path> (<n> days)
- Delivery: `<command>`
- Rollback: `<command>`
- Turn gate: V<n>, … (<n> minutes)
- Background gate: V<n>, … (<n> minutes)
- Release gate: V<n>, …
- Release: <tag form>; <publish steps>
- Labels: Queued=<name>, Building=<name>, Choose=<name>, Field=<name>, Away=<name>
- Sentinels: <path>/
- Rulings: <path>/
- Mandate: <path globs>; <n> days
- Watch: `<command>`
## Open Questions
```

</details>

> このテンプレートはあくまで出発点で、合わなければ使わなくてもかまいません。最初に書くのはExperienceで、Binding Decisions、Direction、Acceptance Gates、Turnは任意です。ScopesとValidationはコマンドが読む節で、並列の割り当てとチェックに使います。TurnはTurn contract（[5.4](#54-1日とturn)）で、この節がなければプロジェクトはStageだけで進みます。節がある場合も、Background gate、Release gate、Release、Labels、Rulings、Watchは省略できます。design.mdには現在のデザインだけを書くので、変更履歴の節は設けません。過去の内容は隣の`design-history.md`に書きます。

### 選択肢3: ワークフローに組み込む
チーム開発では、PRのチェックリストにReflectを組み込みます。

### 選択肢4: ツールの支援

コマンドはDDLをPhase単位のワークフローとして実装したもので、Detection Targets、STOPゲート、並列のワーカー（+++SWARM）を備えています。

`/ddl`はAria、Sonata、Symphonyのどれかでプロジェクトを始め、どんな体験にしたいかを聞きます。その前に3つの選択肢を示し、指示ファイルを用意します（`/ddl sonata`のように名前を指定すると、選択の質問は省略されます）。3つとも、体験を書き、実装し、検証して完了する流れは同じです。Git、委任、Card、Turn、Watchを使うかどうかは、どれで始めるかによって異なります。Principalが判断する場面が最初から最後までに3回あること（ドラフト、計画、完成したもの）は、どれで始めても同じです。SymphonyのTurnでは、Principalが伝えた小さな修正は確認なしで反映されます。確認するのは、体験を変える修正、ピッチ、確定事項の変更、再発したCard、リリースです。

**コアループ**: Draft → Realize → Reflectの1つのループです。Turnは使って分かったことをこのループに戻します。

| コマンド | 意図 |
|----------|------|
| `/draft` | 体験したいことを先に言葉にする |
| `/realize` | デザインに書いた体験を、動くコードにする |
| `/reflect` | コードとデザインに書いた体験の食い違いを見つけ、使って分かったことと形が語ることを言葉に戻す |
| `/turn` | この会話をプロジェクトのTurnにし、Principalが使って気づいたことを修正して、小さなバージョンとして届ける |

**サポートコマンド**: いつでも呼び出せます。`/commit remote`はプッシュも行い、`/watch close`はWatchを閉じます。

| コマンド | 意図 |
|----------|------|
| `/validate` | プロジェクトのチェックを実行し、壊れた所を使う前に見つける |
| `/resonate` | どの言語の文書も、同じことを言うようにそろえる |
| `/commit` | 形が語ることを言葉に戻してから、検証済みの変更を記録する |
| `/docs` | 文書を、いまの体験のとおりに直す |
| `/refactoring` | 体験を変えずにコードを改善する |
| `/watch` | この会話をプロジェクトのWatchにし、使われ方を読んで、直すことをCardにする |
| `/ice` | いま乗っ取られたら何を取られるかと、乗っ取られたかもしれないときにすることを示す |

ICEは、DDLで作るアプリに脆弱性を入れさせない守りです。何がICEの仕事で、何がそうでないかは、普通のガイドの[ICEの章](design_philosophy.md#ice-ddlで作るアプリに脆弱性を入れさせない)にあります。

DDLを更新する前に`/ice`を開くと、次に何を確認すればよいかが分かります。`/ice`はこのMacのCodexとClaudeに入っているファイルを、コマンドが使うDDLのファイルと照合します。例えば、Codexだけが一致したら、次にClaudeに入っている版を確認します。ファイルに差があっても、どちらの版が新しいかは分かりません。一致しても、このMacで被害を防げたとは言えません。

エージェントが動かすものをDDLは制限しません。更新に使うファイルが一致するか、署名を確認する設定になっているかはホストごとに分かります。隔離した環境での試験結果は別に表示されます。DDLの非公開のソースリポジトリでは公開版の更新を受け取らないので、公開版を入れた環境で更新を確認してください。

コードレビューを利用できない間も、手元で検証した結果は読めます。要約は必要に応じてプロジェクトの`.ddl/ice-evidence.json`にUTF-8で保存できます。ファイルの上限は256 KiBです。要約を読んでも操作は実行されません。次の例では隔離した環境でDDLが署名のない更新を断り、その後も仕事を続けられたかどうかは未確認です。`revision`の値を試験に使ったDDLのコミットIDに置き換えてください。

```json
{
  "schema": 1,
  "reports": [{
    "of": "updates", "source": "isolated", "status": "passed",
    "revision": "0123456789abcdef0123456789abcdef01234567",
    "scope": ["unsigned"], "remaining": ["continuity"]
  }]
}
```

`schema`には整数の1を指定し、`reports`配列に確認結果を1件ずつ入れます。`revision`に指定した40桁か64桁の小文字の16進数がDDLのHEADと完全に一致する場合に限り、今の版の結果として扱います。IDがない場合や形式が違う場合は版が不明になります。

- コードレビューでは`source`に`Daybreak`か`review`、`status`に`complete`、`findings`に指摘の件数を0以上999,999,999以下の整数で指定します。0件でも、調べた範囲に限った結果です。隔離した環境での試験では`source`に`isolated`、`status`に`passed`か`failed`を指定します。レビューか試験を中断した場合は`status`を`interrupted`とし、指摘の件数は省略できます。
- 確認した範囲を表す配列`scope`と未確認の範囲を表す配列`remaining`は省略できます。同じ項目を両方の配列に入れることはできません。`of`は`updates`とし、`unsigned`、`unlisted`、`signed`、`continuity`を使います。
- 時刻を示す`at`には`"2026-12-26T10:00:00Z"`のように末尾が`Z`のISO 8601形式でUTCの時刻を書きます。根拠を示す`evidence`と修正を示す`fix`には、このリポジトリのIssueかPRの番号を`"#123"`のように`#`の後に1〜10桁の数字を続けた文字列で指定します。先頭の数字に0は使えません。いずれも省略できます。

守りが変わると、`/ice`は以前の結果と今の版で未確認のことを分けて示します。この例で被害を防げたと伝えるには、作り手とは別の人かモデルが、このMacでの記録を読む必要があります。そこで確認するのは、今の版が署名のない更新を実際に断り、被害がなく、あなたが仕事を続けられたことです。

どのコマンドも同じ構造になっています。
1. **Phases**: 順序の決まったステップ（INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY）。並びはコマンドのテンプレート（プロトコルの操作「コマンド作成」のExample）に書かれている
2. **Detection Targets**: 各フェーズの中で並列に行うチェック（コマンドごとにD1、D2、…）
3. **+++SWARM**: コマンドが選んだ独立した作業単位が2つ以上あれば、実行環境の仕組み（Claudeのサブエージェント、Codexのサブエージェント）を使い、単位ごとにワーカーを並列に起動する。並列の仕組みがない場合は、リードが自分で割り当てを実行し、読み取り専用の作業は並列に読み、残りは順番に行う
4. **STOPゲート**: STOPが必要な判断では、変更の内容を示して承認を待つ。承認された委任の範囲内の編集は確認なしで進める。エージェントは今回の提案を簡潔にまとめ、利用できる質問画面で一度に選択を求め、回答が明示的に送信されるのを待つ（[2.4](#24-人間に確認する)）
5. **制約**: 決して破ってはならない不変条件
6. **実行環境のアダプター**: `hosts/`の実装が各操作をそれぞれのハーネスに対応づける（対応表がツールを示し、観測の行が事実に日付を添え、保証範囲がアダプターの強制する内容を示す）。そのため、コマンドには実行環境のツール名を書かない。実行環境ごとの小さなアダプター（フック、エージェント定義、design.mdのアウトラインのインポートまたは注入）がルールの機械的な部分を強制する（[指示と仕組み](#指示と仕組み)）

Claude: → [hosts/claude/](../../hosts/claude/)
OpenAI Codex: → [hosts/codex/](../../hosts/codex/)

### 選択肢5: 構造化スキーマ

機械可読な形式の例です。

```yaml
# DESIGN.yaml
version: "1.0"
intent: "APIクライアントライブラリ"

experience:
  - id: E001
    name: "認証を意識せずに使える"
    status: implemented
    related_code:
      - src/client.py:15-30

binding:
  - decision: "Python (asyncio)"
    why: "体験は、利用側の非同期コードである: async with APIClient(...)"
    source: '「async withで使いたい」(2026-10-17)'

session:
  last_topic: "長く開いたままにしたときの体験"
```

これにより、自動での検証とセッションの継続性の追跡ができるようになります。ただし、ツールそのものが目的になってしまっては本末転倒です。

## §11 成果物とライフサイクル

| 名前 | 目的 | 永続性 |
|------|------|--------|
| design.md | デザイン（使う人の体験と、体験と切り離せない決定）。検討を重ねて確定した現在の内容だけを書く | 現在の体験と確定事項は残り、使って分かったことで直す。完了した段階と条件は履歴ファイルへ移す。Symphonyのmainにあるのは実装してマージしたデザインだけで、合意したドラフトはそれまでCardのブランチにある |
| Direction（design.md内） | 実装までの道筋の見通し | 段階が終わるまで残る: すべてのゲートを通った段階は`Approved plan`の行と結果とともに履歴ファイルへ移され、すべての段階が終わると節が削除される |
| Acceptance Gates（design.md内） | 完了の定義 | すべてのゲートに`passed`と記されたとき（作業が受け入れられたとき）に履歴ファイルへ移す。継続して使うチェックは先にValidationへ移す |
| design-history.md | 履歴: 人間の発言とその確認ID、完了した段階とゲートとその結果、履歴へ移した体験の本文、採用しなかった案、測定値 | 追記のみ。セッション開始時には読み込まず、理由や根拠が必要なときに読む。SonataとSymphonyで使い、移すものがある最初のCloseで作成される。このファイルを必須とするコマンドはない。Ariaでは使わず、未対応の項目はdesign.mdの最後に`Left:`の行として残る |
| Turn contract（design.mdの`## Turn`） | Turnの進め方: Cardのリポジトリ、Field record、Delivery、Rollback、ゲート、ラベル、SentinelとRulingの保存先、委任 | プロジェクトでTurnを使う間は残る。Symphonyの既定のものはゲートが書き、`/draft`が人間の承認を得て変更する。Turnのリードは書かない |
| Card（非公開リポジトリのIssue） | 症状または作業ごとに1枚: 人間の発言、Watchの指摘またはICEが影響を確認した脆弱性の情報、合意したこと（変わる体験の文の前と後、計画）、担当の会話、Watch pointsとLead's callを載せたバージョンごとのコメント、Principalが返した場合はその判断またはVerdict | design.mdの外にある。PRをマージしたとき、確認を省けるTurnの修正がTurn gateとImpact reviewを通ったとき、またはOKのVerdictでクローズし、Principalがもう一度言えば再オープンする。結果、判断、集計はCardに残る |
| PR（Cardごとに1本。非公開のGitHubリポジトリがあるとき） | 実装のピッチ: できあがったものの承認を求める依頼 | 「承認する」ならマージされ、Cardがクローズされる。「承認しない」ならクローズし、直したあとに同じ番号で開き直す。やめるときはCardをクローズしてからブランチを削除する。答えがなければオープンのまま |
| 朝のブリーフ | Principal 1人につき、全プロジェクトで1つ: 待っているピッチと質問。Principalが1日の件数を決めていなければ、すべて | 毎朝表示される。判断はCardに残り、プロジェクトの一覧とその日の件数はユーザー単位の記録に残る |
| Field record | 実際の使用で残る記録。読むのはリードとWatchと`/reflect`だけ | Turn contractで指定した日数の間。Cardにはコピーしない |
| Sentinel（Turn contractで指定した保存先） | 修正した問題を検出するための通常のテスト。Field recordの形に合わせ、文言は架空のものにする | 永続的: Turn gateのチェックに含めて、毎回実行するルール |
| Ruling（Turn contractで指定した保存先） | 2通りに解釈できる動作ごとの表と、セルごとの通常のテスト。しきい値ではどちら側に外れることを許容するかを書き、テストは守る側のセルだけに用意する | 永続的: Impact reviewの判断基準になる |
| docs/adr/ | 設計判断の記録 | 永続的 |
| src/ | コード。体験のいまの形 | 残る。使って分かったことで直す |

```
Creation -> Use -> Integration -> History
```

履歴ファイルとTurn contractのほかに長く残るのは、現在の体験、確定事項、継続して使う検証です。実装済みの体験の本文は履歴へ移せます。DirectionやAcceptance Gatesが長期間残っているのはデザインがまだ安定していないことの表れです。

統合のパターンは次のとおりです。
- コードのコメントに取り込む
- README / APIドキュメントに昇格させる
- ADRとして残す
- コードに反映されたBinding Decisionsは、`/reflect`で人間が承認したときに限り、READMEの要件かADRに移せる（コードを見れば何を選んだかは分かるが、理由は分からない）。以後、コマンドはコードとそのBinding Decisionの照合を行わない
- 履歴ファイルに移す（完了した段階と条件、実装し終えた体験の本文）

## 参考文献

§2の各節の末尾の表に載っている文献はここでは繰り返しません（[2.1](#21-改善の仕方を改善する)、[2.2](#22-記憶を外に置く)、[2.3](#23-作る前に書く)、[2.4](#24-人間に確認する)、[2.5](#25-並列に進める)、[2.6](#26-aiに開発を任せる)）。ここに挙げるのは本文で触れた文献のうち、それらの表にないものです。

### ブートストラップ
- Engelbart, D. C. (1970). [X-Y position indicator for a display system](https://patents.google.com/patent/US3541541A/en). US Patent 3,541,541（1967年6月21日出願、1970年11月17日成立）.
- Doug Engelbart Institute. [About Bootstrapping](https://www.dougengelbart.org/content/view/226/269/)（2026-12-23取得）.

### 分散認知
- Bazerman, C. (1996). [Review Symposium: Cognition in the Wild](https://bazerman.education.ucsb.edu/sites/default/files/docs/Bazerman1995ReviewWildHutchins.pdf). *Mind, Culture, and Activity*, 3(1). 航海チームの手順についての二次資料.

### 拡張された心への反論
- Adams, F., & Aizawa, K. (2010). [Defending the Bounds of Cognition](https://philarchive.org/archive/ADADTB). In R. Menary (Ed.), *The Extended Mind*. MIT Press. 二次資料の要約に基づく.
- Rupert, R. D. (2004). [Challenges to the Hypothesis of Extended Cognition](https://philarchive.org/archive/RUPCTT). *The Journal of Philosophy*, 101(8), 389-428. 二次資料の要約に基づく.

### 自動化の水準
- Shneiderman, B. (2020). [Human-Centered Artificial Intelligence: Reliable, Safe & Trustworthy](https://arxiv.org/abs/2002.04087). *arXiv:2002.04087*. 自動化の10段階の表についての二次資料.

### 関連する方法論
- Beck, K. (2002). *Test-Driven Development: By Example*. Addison-Wesley.
- Renovate Docs. [Renovate documentation](https://docs.renovatebot.com/)（2026-12-19取得）.

### コンテキストとハーネスの製品ドキュメント
- Anthropic (2026). [Context window](https://code.claude.com/docs/en/context-window), [Hooks reference](https://code.claude.com/docs/en/hooks), [Subagents](https://code.claude.com/docs/en/sub-agents), and [Settings](https://code.claude.com/docs/en/settings)（権限ルール）. *Claude Code documentation*（2026-10-18取得）.
- OpenAI (2026). [Hooks](https://learn.chatgpt.com/docs/hooks), [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Rules](https://learn.chatgpt.com/docs/agent-configuration/rules), and [Skills](https://learn.chatgpt.com/docs/build-skills)（`agents/openai.yaml`）. *Codex documentation*（2026-10-18取得）.

### GitHub
- GitHub (2026). [Octoverse: Commits, pushes, reach new highs in 2026 as developers build with agents](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/). *The GitHub Blog*, 2026-10-28.
- GitHub (2026). [Pick your agent: Use Claude and Codex on Agent HQ](https://github.blog/news-insights/company-news/pick-your-agent-use-claude-and-codex-on-agent-hq/). *The GitHub Blog*.
- GitHub Docs. [Third-party coding agents](https://docs.github.com/en/copilot/concepts/agent-capabilities/about-agents/about-third-party-coding-agents)（2026-12-23取得）.

[GitHubでこの文書の変更履歴を見る](https://github.com/SnowLightPath/DDL/commits/main/docs/ja/design_philosophy_extended.md)
