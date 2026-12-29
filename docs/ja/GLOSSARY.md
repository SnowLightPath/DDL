# 用語集（翻訳・編集用の内部資料）

> このページは日本語版を保守する人のための内部資料です。DDLを使う方は[ガイド](./design_philosophy.md)や[詳細ガイド](./design_philosophy_extended.md)をご覧ください。

英語版（`docs/en/`）と日本語版（`docs/ja/`）で、同じ概念に同じ言葉を使うための対応表です。ページの辞書（`experience/index.html`）、図、コマンドとゲートのメッセージもこの表に従います。`python3 -I tools/check_ddl.py docs`は、DDLを決めている文がどの場所でも同じかと、使わない言い方が文書、ページ、図、コマンド、ゲートのメッセージに残っていないかをチェックします。残してよい所は、理由と一緒にチェックの中の一覧（`STAYS`）に書きます。

## 方針

- 英語の文をなぞらず、日本語の技術文書として自然な文を書きます。訳語を作る前に、Claude Code、GitHub、Microsoft、Google、AWS、OpenAIの日本語公式ドキュメントでの言い方を調べ、定着している語を使います。定着した語がなければ造語せず、文を書き直します（2026-12-24に48ページを調査）。
- DDLが書くのは仕様ではなく、使う側の体験です。`design.md`は「デザイン」と呼びます。
- 名前のDesign-Doc LoopのDocは`design.md`、つまり書いて共有するデザインを指します。英語でも`design.md`は「the design」と呼びます。
- セクションの名前、ディレクティブ、検出の名前、下の「英語のまま書く名前」は訳しません。固有名詞、ファイル名、識別子、参考文献は原文のまま書きます。
- 本文は「です・ます」で書きます。em-dash（—）は使わず、太字ラベルのあとのコロンは半角の「: 」にし、和文と英数字の間に空白を入れません。
- 見出しの数と階層は、英語版に合わせます。

## DDLを決めている文

この節の文を変えるのは、Principalの判断だけです。README、ガイド、詳細ガイド、ページ、図、プロトコル、コマンド、指示ファイルのひな形は、どこもこの節と同じ文を使います。表の1行が1つの文で、日本語と英語のセルにあるのがその文の全体です。

### 文

| 名前 | 日本語の文 | 英語の文 |
|---|---|---|
| DDLとは | Design-Doc Loop（DDL）は人間とAIが一緒に、より良い体験を形づくっていくための方法です。コアは1つのループであり、体験したいことを言葉にして先に書き（Draft）、言葉から形にし（Realize）、使って分かったことと形が語ることを言葉に戻します（Reflect）。 | Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. |
| 5つの文の前置き | ループは次の5つの文でできています。 | Five sentences make the loop: |
| 文1 | 先に書くのは使う側の体験であり、作る前に、一緒に、しっくりくるまで書きます。 | The experience of the person who uses the thing is written first: before building, together, until it feels right. |
| 文2 | 決めるのは人で、エージェントは選びません。 | People decide; agents do not choose. |
| 文3 | 本当のことは言葉にもコードにもなく、体験の中にあり、一緒に形づくっていく先にあります。コードは体験のいまの形であり、言葉もコードも、使って分かったことで直されます。 | The truth is in neither the words nor the code: it is in the experience, and lies ahead, where shaping it together leads. The code is the present form of the experience, and what use teaches corrects both the words and the code. |
| 文4 | 合意はファイルに残り、会話にもモデルの記憶にも残りません。 | What is agreed stays in files, not in a conversation or a model's memory. |
| 文5 | 仕組みはループのためにあり、ループを妨げたときは仕組みの側に欠陥があります。 | The mechanism is there for the loop; when it gets in the loop's way, the defect is the mechanism's. |
| `design.md`とは | `design.md`はデザインです。作るものを使う人が何を見て、何をして、どうなるかをここに書き、体験と切り離せない決定だけを添えます。ここにあるのは人間が合意したことだけであり、どの会話もここから始まります。 | `design.md` is the design. It says what the person who uses the thing sees, what they do, and what happens, and adds only the decisions that cannot be separated from that experience. It holds only what the human agreed to, and every conversation starts from it. |
| デザインとコード | デザインは形づくりたい体験を言葉にしたものです。コードは体験のいまの形であり、実際に使えるのはコードだけで、いまどうなっているかはコードが語ります。本当のことはどちらにもなく、使う体験の中にあるので、言葉もコードも、使って分かったことで直します。 | The design is the experience to be shaped, put into words. The code is the present form of that experience: only the code can be used, and it tells how things are now. The truth is in neither, but in the experience of using the thing, so what use teaches corrects both the words and the code. |
| Principalとは | 体験したいことを言い、使って気づいたことを言い、決める人をPrincipalと呼びます。エージェントは案を出し、選びません。 | The principal is the person who says what experience they want, says what they notice in use, and decides. Agents propose and do not choose. |
| 体験の書き方 | 体験を書くときは、使う人が何を見て、何をして、どうなるかを具体的な例で書きます。失敗したとき、まだ何も無いとき、境目のときも同じように書きます。書くのは人が言ったことであり、言っていないことは足さずに、聞くか、前提として見せます。 | An experience is written as what the person who uses the thing sees, what they do, and what happens, in concrete examples, and the same for when something fails, when nothing is there yet, and at the boundaries. It is written from what was said: what was not said is asked, or shown as a premise, never added. |
| `/realize` | `/realize`はデザインに書いた体験を、確定事項を守りながら動くコードにします。 | `/realize` manifests the experience written in the design as working code, honoring its Binding Decisions. |
| `/reflect` | `/reflect`は使って分かったことと形が語ることを言葉に戻します。コードとデザインの食い違いを、言葉が古い所とコードが体験から離れた所に分けて見つけ、言葉が古い所はデザインを直し、コードが離れた所は次に作る仕事にします。 | `/reflect` brings what use teaches and what the form tells back into the words: it detects where the code and the design have parted, updates the design where the words are outdated, and leaves code that has left the experience as the next work to build. |
| Turn | Turnは使って分かったことをループに戻す会話です。Principalが使って気づいたことを伝えると、リードが修正して小さなバージョンとして届け、Principalはまた使います。 | A Turn is the conversation that brings what use teaches back into the loop: the principal says what they notice in use, the lead fixes it and delivers a small version, and the principal uses it again. |

### 短い形

図、表のセル、一覧の行が使います。

| 名前 | 日本語の文 | 英語の文 |
|---|---|---|
| プロトコルの1行目 | ― | Design-Doc Loop: a way for people and AI to shape a better experience together. |
| `design.md`とは | デザイン（使う人の体験と、体験と切り離せない決定） | the design: the experience of the person who uses the thing, and the decisions bound to it |
| デザインとコード | コードは体験のいまの形 | The code is the present form of the experience |
| デザインとコード（方法を比べる表のセル） | 文書でもコードでもなく、使う体験 | Neither the document nor the code: the experience in use |
| Principalとは | Principal（体験を言い、使って気づいたことを言い、決める人） | Principal, who says what they want, says what they notice in use, and decides |
| 体験の書き方 | 使う人が見るもの、すること、起きること。具体的な例で、失敗、空、境目の場合も書く | What the person who uses the thing sees, does and gets: concrete examples, with the failure, empty and boundary cases |

### コマンドの1行

コマンドの1行目、description、コマンドの表が使います。最後の列は、英語の1行のすぐあとに続けてよい言葉です。かっこで始まるものは、半角の空白を1つ置いて続けます。

| コマンド | 日本語の1行 | 英語の1行 | 英語に続けてよい部分 |
|---|---|---|---|
| `/ddl` | Aria、Sonata、Symphonyのどれかでプロジェクトを始め、どんな体験にしたいかを聞く | Start a project as Aria, Sonata or Symphony, then ask what experience is wanted |  |
| `/draft` | 体験したいことを先に言葉にする | Put the experience people want into words first | , with the decisions and outlook it depends on |
| `/realize` | デザインに書いた体験を、動くコードにする | Manifest the experience written in design.md as working code | , then close the work with one Git review or pull request |
| `/reflect` | コードとデザインに書いた体験の食い違いを見つけ、使って分かったことと形が語ることを言葉に戻す | Detect where code or use has parted from the experience in design.md, then reconcile |  |
| `/validate` | プロジェクトのチェックを実行し、壊れた所を使う前に見つける | Run the project's checks, to find what is broken before people use it |  |
| `/resonate` | どの言語の文書も、同じことを言うようにそろえる | Keep the documents saying the same in every language |  |
| `/docs` | 文書を、いまの体験のとおりに直す | Make the documents tell the experience as it is now |  |
| `/refactoring` | 体験を変えずにコードを改善する | Improve the code without changing the experience |  |
| `/commit` | 形が語ることを言葉に戻してから、検証済みの変更を記録する | Bring what the form tells back into the words, then record the verified changes | (`/commit remote` also pushes) |
| `/turn` | この会話をプロジェクトのTurnにし、Principalが使って気づいたことを修正して、小さなバージョンとして届ける | Make this conversation the project's Turn: what the principal notices in use is fixed, delivered as a small version, and used again |  |
| `/watch` | この会話をプロジェクトのWatchにし、使われ方を読んで、直すことをCardにする | Make this conversation the project's Watch: it reads how the thing is used and raises what to fix as Cards | (`/watch close` closes it) |
| `/ice` | いま乗っ取られたら何を取られるかと、乗っ取られたかもしれないときにすることを示す | Show what an intruder could take now, and what to do after a break-in |  |

### 英語で使わない形

DDL自身のものを指すときには使いません。ほかの方法を紹介する文と引用では、そのまま使います。「チェックが落とす形」はDDLの文に1つも残らない形です。「読んで判断する形」には使ってよい場合があるので、モデルが決まった問いで読みます。

| 使わない形 | 代わりに書くこと | チェックが落とす形 | 読んで判断する形 | 使ってよい場合 |
|---|---|---|---|---|
| `design doc`、`design document`（`design.md`の呼び名として） | `the design`、`the shared design`。ファイルを指すときは`design.md` | `design doc` | `design document` | 名前Design-Doc Loop。ほかの方法の文書（PEPなど）を指す`design document` |
| `spec`、`specification`、`living spec`、`requirements`、`blueprint`（DDLのデザインを指して） | `the design`、`the experience`、`the decisions bound to it` | `living spec` | `spec`、`specification`、`requirements`、`blueprint` | ほかの方法のもの。DDLと比べる文（not a spec for whoever codes it）。プロトコルの形式を言う`instruction set` |
| `source of truth`（DDLのコードか文書を指して） | 「デザインとコード」の文と、その短い形 | `code becomes the source of truth`、`the code is the source of truth`、`takes the code as the source of truth` | `source of truth` | ほかの方法の見方を紹介する文。エージェントが書いた記録を拠り所にしないと言う文 |
| `ideal API`、`Consumer-side usage: inputs, outputs`（体験の書き方として） | 「体験の書き方」の文と、その短い形 | `ideal API`、`Consumer-side usage: inputs, outputs` | ― | 使う人の側から言ったあとに添える`inputs and outputs` |
| `workflow protocol`と、DDLが何であるかを言う文の`workflow` | 「DDLとは」の文 | `workflow protocol` | `workflow` | ワークフローのページの名前、コマンドの流れ、GitHubのworkflow |
| `like an investor`、`as an investor would`（Principalを指して） | 「Principalとは」の文 | `like an investor`、`as an investor would` | ― | ほかの方法を紹介する文 |
| `working note`、`memo`、`temporary`、`Delete when no longer needed`（デザインを指して） | 何が残り、何が履歴ファイルへ移るかを言う文（What stays in the design is the current experience, …） | `working note` | `memo`、`temporary`、`Delete when no longer needed` | 段階と条件が履歴ファイルへ移ることを言う文。`temporary directory` |
| `owner`（決める人を指して） | `principal` | ― | `owner` | ファイル、リポジトリ、組織の`owner`。Cardの`Owner:`の行 |
| `Human and LLM`（DDLが何であるかを言う文で） | `people and AI` | ― | `Human and LLM` | モデルそのものを指す`LLM` |

## デザイン

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| the design (design.md) / the shared design / Otto's notebook | デザイン（design.md）/ 共有のデザイン / Ottoのノート | 設計書、作業メモ | 使う側の体験を書くもので、コードを書く側の仕様書ではない。ファイルを指すときはdesign.md |
| design（DDLが体験を） | デザイン / デザインする |  | ほかの方法が構造や仕様を決めることは「設計」 |
| design principles / design philosophy / design policy | デザイン原則 / デザイン哲学 / デザインの方針 | 設計原則、設計哲学、設計方針 |  |
| history file | 履歴ファイル |  | design-history.md。表紙とページのたとえは使わない |
| outline | アウトライン | 骨子 |  |
| Binding Decisions / a decision that binds | Binding Decisions / 確定事項、体験と切り離せない決定 | 拘束する決定 | セクションの名前は英語のまま |
| outlook（Direction） | 見通し |  |  |
| experience / what the person who uses the thing sees, does and gets | 体験 / 使う人が見るもの、すること、起きること | 理想のAPI | 具体的な例で、失敗、空、境目の場合も書く |
| scene | 場面 |  | Experienceの`###`の見出し1つ分 |
| source of truth | 信頼できる情報源（source of truth） |  | 初出に英語を添える。DDLのコードと文書はこう呼ばない。ほかの方法の見方を紹介する文と、エージェントが書いた記録を拠り所にしないと言う文に使う |
| session discontinuity | セッションが途切れる問題 | セッションの断絶 |  |
| living document / living spec | 生きた文書 / 生きた仕様 | 生きた仕様（DDLのデザインを指して） | DDLのコードと文書はこう呼ばない。ほかの方法を紹介する文に使う |
| idea（DDLの8つの） | 考え方 | 思想 |  |
| endorse / endorsement | 是認する / 是認 |  | approvalの「承認」とは別 |

## 人と役割

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| principal / you (principal) | Principal / あなた（Principal） | オーナー、プリンシパル、投資家のように | 体験を言い、使って気づいたことを言い、決める人。DDL以外の「所有者」はowner |
| sender（Field noteの） | 送る人 / あなた | 本人 | Principalのことも「本人」とは書かない |
| human / equal partner | 人間 / 対等なパートナー | 我々 |  |
| lead / lead agent | リード / リードエージェント |  | Turnを率いる会話も「リード」 |
| worker / background worker | ワーカー / バックグラウンドワーカー | 背景のワーカー |  |
| turn（エージェントの）/ your turn | 1回の応答 / あなたの番 | 手番 | 大文字で始まるTurnとは別のもの |
| writer（コードの） | 実装担当 | 書き手 |  |
| reviewer | レビュアー | 確かめ役 |  |
| reader（モデルの1日を読む） | 評価者 |  | 文章の読み手は「読者」 |
| who works / member | メンバー、担当 | 働く人 |  |
| holder / owner files / owner lane | 担当の会話 / 担当ファイル / 担当レーン | 持ち主 |  |
| integrator | 統合役 |  |  |
| head count | エージェント数 |  |  |
| role | 役割 |  |  |
| team / named teammate | チーム / 名前付きのteammate |  |  |

## 作業の流れ

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| DDL (Design-Doc Loop) / Design-Doc Loop Workflow | DDL（Design-Doc Loop）/ Design-Doc Loopワークフロー |  | Design-Doc Loop（DDL）は人間とAIが一緒に、より良い体験を形づくっていくための方法です。「回す」とは書かない |
| project / field project / self-application | プロジェクト / フィールドのプロジェクト / 自己適用 |  |  |
| one shape / two levels | 同じ構成 / 2つの階層 | 2段の入れ子 |  |
| build | 実装する |  | `tools/build.py`のbuildは「ビルド」 |
| fix | 修正 / 修正する |  | 「見直す」「やり直す」はふつうの動詞 |
| item / ready item（Runの） | タスク / 着手できるタスク | アイテム |  |
| thinking slot / run slot | 思考スロット / 実行スロット |  |  |
| serial part / in parallel | 逐次処理の部分 / 並列、並行 | 直列の部分 |  |
| provisional / confirm / overturn | 暫定で進める / 確定する / 取り消す |  |  |
| Agreed / A guess, not agreed yet | 合意済み / 見込み（まだ合意していない） |  |  |
| queued question | キューに入れた質問 |  |  |
| plan / stage / lane | 計画 / 段階 / レーン |  | Stage（ループの名前）は英語のまま |
| fan out / spawn | 並列に割り当てる / 起動する |  |  |
| handoff | 引き継ぎ |  |  |
| close the work / close a Card | 完了する / クローズする |  | 工程の名前Closeは英語のまま |
| version | バージョン |  | 「公開版」「英語版」はそのまま |
| break / item boundary / safe point | 区切り / タスクの区切り / 安全に止められるところ | 切れ目 |  |
| finding（人間が使って気づいたこと）/ said again | 気づいたこと、問題 / 再発 |  |  |
| solved | 解決済み | 解いたとみなす |  |
| real use / ordinary use / rare case | 実際の使用 / 通常の使い方 / まれな場合 |  |  |
| loop / feedback loop | ループ / フィードバックループ |  | 「輪」「回る」とは書かない |
| morning brief / morning time | 朝のブリーフ / 朝の時刻 | 朝のまとめ |  |
| release / "release it" | リリース / 「リリースして」 | 「送って」 |  |
| notice / message | 通知 / メッセージ | 便り |  |
| hearing | ヒアリング |  |  |
| roadmap | ロードマップ |  |  |

## チェックとレビュー

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| check | チェック |  | 自動で走るもの |
| verify / confirm / make sure | 検証する / 確認する | 確かめ | 機械かモデルが行うのは検証、人が見るのは確認 |
| validation / Validation | 検証 / Validation |  | セクションの名前は英語のまま |
| review / Git review / prepared review | レビュー / Gitの確認 / 確認案 |  |  |
| adversarial verification / static check / random walk | 敵対的検証 / 静的チェック / ランダムウォーク |  |  |
| finding（Impact reviewの） | 指摘 |  |  |
| live run | 実際の実行 | 実走 |  |
| edge case | エッジケース | 端の場合 |  |
| regression | 回帰 |  |  |
| threshold | しきい値 | 閾値 |  |
| acceptance conditions | 受け入れ条件 |  | セクションの名前Acceptance Gatesは英語のまま |
| passed mark | 合格の印（`passed`） |  |  |
| standard | 基準 |  |  |
| contract / promised behavior | 契約 / 保証した動作 |  |  |

## ルールと権限

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| rule | ルール | 規則 |  |
| enforce / enforcement | 強制する / 強制 | 執行 |  |
| mechanism / mechanical | 仕組み / 機械的な |  |  |
| instruction / instruction file | 指示 / 指示ファイル |  | CLAUDE.mdとAGENTS.md |
| gate / human gate | ゲート / 人間のゲート |  |  |
| hook / lifecycle hook | フック / ライフサイクルフック |  |  |
| adapter | アダプター |  |  |
| approval / approve / advance approval | 承認 / 承認する / 事前承認 |  |  |
| mandate / delegated | 委任 / 委任された | 許諾 | 入力と記録のキー`grant`は変えない |
| inside the mandate | 委任の範囲内 |  |  |
| exit / outward-facing action | 外部への操作 |  | Exit gateは英語のまま |
| permission prompt / permission rule | 権限の確認 / 権限ルール |  |  |
| allow / deny | 許可する / 拒否する |  |  |
| passphrase | パスフレーズ | 合言葉 | 署名の鍵を開く語句。サービスの「パスワード」とは別 |
| question / native question UI | 質問 / 標準の選択画面 |  |  |
| pending（STOPが） | 待機中 |  |  |
| decision（ピッチへの） | 判断 |  |  |
| Looks good / Revise / Pass / Hold | いいね / 修正 / 見送り / 保留 |  | 提案への答え |
| Approve / Don't approve | 承認する / 承認しない |  | 実装のピッチへの答え |
| human attention | 人間の注意力 |  |  |
| budget | 予算 |  | モデルが読める量（コンテキスト）に使い、Principalの注意には使わない |

## 記録と保存

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| snapshot | スナップショット | 保存点 |  |
| reversible / restore | 元に戻せる / 復元する |  |  |
| ledger | Runの記録、ゲートの記録 | 台帳 | `.ddl/`にある |
| report / `+++DDL_REPORT` | レポート、報告 / `+++DDL_REPORT` |  |  |
| confirmation ID | 確認ID |  |  |
| copy / throwaway copy | コピー / 使い捨てのコピー | 写し |  |
| where it is kept / Card repository | 保存先 / Cardのリポジトリ | 置き場 |  |
| private source / source tree | 非公開ソース、非公開のソースリポジトリ / ソースツリー | 正本 |  |
| public edition | 公開版 |  |  |
| generated layout / dist | 生成物（`dist/`） |  |  |
| retire | 履歴ファイルへ移す |  |  |
| artifact | 成果物 |  |  |
| source（決定の） | 出典、根拠 |  | 表の見出しSourceは英語のまま |
| digest / saved output | ダイジェスト / 保存した出力 |  |  |
| exit status | 終了コード |  |  |
| resource table | リソースの表 |  |  |

## コンテキスト

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| context / context window / context engineering | コンテキスト / コンテキストウィンドウ / コンテキストエンジニアリング |  |  |
| compaction / summary | コンパクション / 要約 |  |  |
| seam | 区切り | 切れ目 | リードの会話が要約される大きさと、要約されるところ。`context --seam`とdoctorの`Seam:`の行。breakの「区切り」と同じ語 |
| files read again / commands run again | 読み直したファイル / やり直したコマンド |  | 区切りのあと20リクエストで数える。`context --observe`、朝のブリーフの費用、DDLのWatchの行 |
| handover | 引き継ぎ |  | 要約のあとか、Cardの番号を付けたコマンドのあとに、ゲートが会話に渡す内容。ワーカーのhandoffと同じ語 |
| memory / automatic memory | メモリ / 自動メモリ |  | 人間が覚えることと、外部に置く記憶は「記憶」 |
| runtime / harness / harness era | 実行環境 / ハーネス / ハーネス時代 |  |  |
| load / start-up material | 読み込む / 起動時に読み込む内容 | 始まりに載る |  |
| material read on call | オンデマンドで読み込む資料 |  |  |
| import / inject | インポート / 注入する |  |  |
| prompt / assignment | プロンプト / 割り当て |  |  |
| skill / command / directive / protocol | スキル / コマンド / ディレクティブ / プロトコル |  |  |
| instruction set / instruction（ISAのたとえ） | 命令セット / 命令 |  |  |
| entry / reading map / operation | 入口 / 読み込みマップ / 操作 |  | プロトコルの構成 |
| implementation / host | 実装 / ホスト |  | `hosts/`の下 |
| scope / principle / phase | スコープ / 原則 / フェーズ |  |  |
| recall | 思い出す |  |  |
| effort | 推論レベル |  |  |
| layer / scenario / step | 層、レイヤー / シナリオ / ステップ |  | ページの図の列のまとまりは「レイヤー」 |
| symbolic link | シンボリックリンク |  |  |

## GitとGitHub

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| Issue / label / repository / branch / commit / push / tag / main | Issue / ラベル / リポジトリ / ブランチ / コミット / プッシュ / タグ / main |  |  |
| pull request (PR) | プルリクエスト（PR） |  | できあがったものの承認を求める依頼 |
| draft pull request / ready for review | ドラフトPR / レビュー可（レビュー可能） |  | GitHubの機能を言うときだけに使う |
| merge / pin / submodule / worktree | マージ / ピン / サブモジュール / ワークツリー |  | 「マージ」はGitとGitHubの動作で、答えの名前には使わない |
| stack | 上に重ねる |  |  |
| pitch / proposal / build pitch | ピッチ / 提案 / 実装のピッチ | 構想のピッチ | ピッチは判断を聞くこと。提案は作る前にCardで、実装のピッチはできあがったPRで聞く |

## ベンチマーク

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| walk（モデルが1日を） | 実行する | 歩かせる |  |
| works / stopped partway / not measured | 動作する / 途中で停止 / 未計測 |  |  |
| cell | セル |  |  |

## 研究

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| stream（6つの） | 流れ |  |  |
| its form in DDL / the mechanism that runs it | DDLでの取り入れ方 / 実現する仕組み |  |  |
| system | システム |  | 認知の理論では「認知システム」 |
| Distributed Cognition / the knowledge spiral | 分散認知 / 知識のスパイラル |  |  |
| level of autonomy / level of automation | 自律レベル / 自動化の水準 |  |  |
| navigation team | 航海チーム | 航法の班 |  |

## 英語のまま書く名前

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| Aria / Sonata / Symphony | Aria / Sonata / Symphony | アリア、ソナタ、シンフォニー |  |
| Draft / Stage / Turn / Watch / Close / Run / Flow | Draft / Stage / Turn / Watch / Close / Run / Flow |  | 書いたものは「ドラフト」 |
| Card | Card |  |  |
| Delivery / Rollback / Rolling close / Away run | Delivery / Rollback / Rolling close / Away run |  | ソフトウェア一般のrollbackは「ロールバック」 |
| Sentinel / Ruling / Reversal / Verdict / Lead's call | Sentinel / Ruling / Reversal / Verdict / Lead's call | センチネル |  |
| Impact review / Field note / Field record / Turn contract | Impact review / Field note / Field record / Turn contract | インパクトレビュー、フィールドノート |  |
| Turn gate / Background gate / Release gate / Exit gate | Turn gate / Background gate / Release gate / Exit gate |  |  |
| Queued / Building / Choose / Field / Away | Queued / Building / Choose / Field / Away |  | Cardのラベル |
| field | フィールド | 現場 | 製品が使われるところ |
| realize / /realize | /realize |  | コマンド名は英語のまま |
| reflect / /reflect | /reflect |  | コマンド名は英語のまま |
