# 用語集（翻訳・編集用の内部資料）

> このページは日本語版を保守する人のための内部資料です。DDL を使う方は[基本ガイド](./design_philosophy.md)や[詳説版](./design_philosophy_extended.md)をご覧ください。

英語版（`docs/en/`）を正本として日本語版（`docs/ja/`）を訳すときの対応表です。ページの辞書（`experience/glossary.js`）、protocol、コマンド、ゲートの文言も、この表の対に従います。表に無い語を新しく訳したら表に足します。`python3 -I tools/check_ddl.py docs` は「使わない訳」の列の語が日本語版に残っていないかを確かめます。

## 翻訳・編集の方針

- 節の名前とディレクティブ（Experience、Binding Decisions、Direction、`+++STOP` など）、検出の名前、`passed` のような印は訳しません。
- DDL の名前（Turn、Draft、Stage、Watch、Card、Ruling、Delivery など）と、ラベルの Queued、Building、Try、Choose、Field、Away は英語のまま書き、カタカナや造語にしません。似た日本語の語とは別のものです。
- Git のことは Git の語（Issue、ブランチ、コミット、PR、マージ、main、タグ、プッシュ）で書きます。
- 固有名詞、方法論の略語、ファイル名、識別子、参考文献の節は原文のまま書きます。
- 見出しは日本語に訳します。ただし節の名前と固有名詞を含む見出しは残し、見出しの数と階層は英語版に合わせます。
- 本文は「です・ます」で書き、em-dash（—）は使わず、太字ラベルのあとのコロンは半角の「: 」にします。
- 同じ英語の語には同じ日本語を当てます。

## 用語

| 英語 | 日本語 | 使わない訳 | 備考 |
|---|---|---|---|
| context window | コンテキストウィンドウ | 窓 | モデルに一度に載る量 |
| context（モデルに載っている内容） | コンテキスト |  | 「in context」は「コンテキストにある」 |
| context engineering | コンテキストエンジニアリング |  |  |
| compaction | コンパクション |  | 会話を要約してコンテキストを空ける操作 |
| summary / conversation summary | 要約 / 会話の要約 |  | compaction の結果として残る文章 |
| harness era | ハーネス時代 | ハーネスの時代 |  |
| automatic memory | 自動メモリ |  |  |
| memory（モデルやハーネスが覚えること） | 記憶 |  | 機能名のときだけ「メモリ」 |
| memories（Codex の機能） | memories |  | 英字のまま |
| runtime | 実行環境 | ランタイム | Claude Code や Codex を指す |
| adapter / runtime adapter | アダプタ / 実行環境のアダプタ | アダプター |  |
| instruction file / runtime guidance | 指示ファイル / 実行環境の指示ファイル |  | CLAUDE.md と AGENTS.md |
| instruction（規則としての指示） | 指示 |  | prompt とは区別する |
| prompt（ワーカーに渡す文） | プロンプト |  | 「ワーカーのプロンプト」 |
| mechanism | 仕組み | メカニズム |  |
| mechanical | 機械的な |  | 一般の形容（「機械的に導く」「機械的なゲート」） |
| enforce / enforcement | 執行する / 執行 | 強制力 | 指示が規則を述べ、仕組みが執行する |
| gate | ゲート | 門 |  |
| human gate | 人間のゲート | 承認点 | 人間が見て承認する地点 |
| hook / lifecycle hook | hook / ライフサイクルの hook | フック | 英字のまま、コード体で書く |
| agent definition | エージェント定義 | エージェントの定義 |  |
| permission rule | 権限規則 |  |  |
| attribution / AI attribution | 帰属表記 / AI の帰属表記 | 署名 | Co-Authored-By のような記名 |
| tool（エージェントが使う操作） | ツール | 道具 |  |
| mutate / mutation | 変更する / 変更 |  |  |
| read-only | 読み取り専用 | 読み取りだけ |  |
| worker | ワーカー |  |  |
| lead / lead agent | リード / リードエージェント |  | Turn を率いる会話も「リード」（Turn のリード） |
| spawn（ワーカーを） | 起動する | ワーカーを生成、エージェントを生成 | `spawn:` フィールドは英字のまま |
| fan out | 並列に割り振る |  | 「スコープごとに割り振る」も可 |
| team / team primitive | チーム / チームの基本機能 |  | primitive は実行環境が備える基本機能 |
| role | 役割 | 役目 | 「役」一字でも書かない |
| turn（エージェントの手番） | 手番 |  | 「end the turn」は「手番を終える」 |
| approval / approve | 承認 / 承認する |  |  |
| advance approval / approved in advance | 事前承認 / `approved in advance` |  | 印としての英字はそのまま |
| passed mark / marked passed | `passed` の印 / `passed` と記された | passed の記録 |  |
| retire（節を） | 退役させる | 片づける |  |
| durable | 永続する |  | 「会話は永続しない」 |
| artifact / shared artifact | 成果物 / 共有の成果物 | アーティファクト |  |
| design.md | design.md |  | 設計書の名前 |
| design doc (design.md) / shared design doc / Otto's notebook | 設計書（design.md）/ 共有の設計書 / Otto のノート |  | 前の語は notebook / ノート |
| history file（設計書の） | 履歴ファイル |  | `design-history.md` |
| living document / living spec | 生きた文書 / 生きた仕様 |  |  |
| source of truth | 正（source of truth） |  | 初出に英語を添える |
| session discontinuity (problem) | セッションの断絶（という問題） | 記憶の切断 |  |
| import（指示ファイルへの） | 取り込み / 取り込む |  | Claude Code の `@` 行 |
| inject / injection | 注入する / 注入 |  | Codex の SessionStart hook |
| re-inject | 入れ直す |  |  |
| load（コンテキストに） | 読み込む |  |  |
| name（指示ファイルがファイルを） | 名指しする |  |  |
| outline（設計書の） | 骨子 |  |  |
| whole design doc / load whole（骨子に対して） | 設計書の全文 / 全文が載る |  | 骨子ではなく設計書そのものが載ること |
| derive（骨子や読む資料の一覧を） | 導く |  |  |
| scene / scene body（Experience の） | 場面 / 場面の本文 |  | 場面は Experience の `###` の見出し一つ分 |
| heading sentence（項目の） | 見出しの文 |  | 場面の項目が先頭に持つ太字の文 |
| start-up material | 始まりに載る材料 |  |  |
| material read on call | 呼んだときに読む資料 |  |  |
| traffic（コンテキストの層） | やりとり |  |  |
| children（コンテキストの層） | 子 |  | ワーカーが自分の会話で使う分 |
| skill | スキル |  | Agent Skills は英字のまま |
| command / /realize | コマンド / /realize |  | `/draft` と `$draft` も英字のまま |
| directive | ディレクティブ |  | 「命令」とは訳さない |
| protocol | プロトコル |  | 英字で protocol と書く箇所は「プロトコル」に統一 |
| protocol lookup | プロトコルの探索先 |  |  |
| instruction set | 命令セット | 指示セット | ISA のたとえ |
| instruction（ISA のたとえ。`+++` ディレクティブ一つ一つ） | 命令 |  | ISA |
| specification（protocol の） | 仕様 |  | 命令セット仕様 |
| instruction-set reference | 命令セット仕様 |  | protocol の形式 |
| protocol tree | プロトコルの木 |  | 入口と操作の二段 |
| tier（protocol の木の二段） | 段 |  | 「二段からなる」 |
| entry（protocol の入口。`SKILL.md`） | 入口 | エントリ | 命令セット（十の命令の表）と読み込み地図を持つ |
| reading map | 読み込み地図 | 読み込みマップ |  |
| operation（protocol の操作。入口の隣の 9 本） | 操作 | 参照資料、例の資料 |  |
| command authoring（操作の名） | コマンド作成 |  | 「コマンド作成の操作」 |
| Run（操作の名。承認された計画一つ分の作業も指す） | Run |  | 英字のまま書く |
| Flow（操作の名） | Flow |  | 英字のまま書く |
| command template | コマンドのテンプレート | 雛形 | command-authoring.md の Example にある |
| Operation（操作の節） | 動作 |  | 規則の本体 |
| procedure（一般の手順） | 手順 |  | 節やファイルの名前には使わない |
| format（literal string） | 形式 |  | コマンドが書き出す文字列の定義 |
| example（操作の節 Example） | 例 |  | 各操作に短い例が一つ |
| Exceptions（操作の節） | 例外 |  | 動作が決めない状況と振る舞いの対 |
| boundary（一般の境界） | 境界 | 境界線 | 入力の境界など |
| Implementation（操作の節） | 実装 |  | 操作の 8 番目の節 |
| `hosts/`（protocol の実装を置くディレクトリ） | `hosts/` |  | ディレクトリ名は英字のまま |
| implementation（`hosts/` の 14 本） | 実装 | 実行環境の資料、ホスト資料 | `hosts/claude/` と `hosts/codex/` の 14 本 |
| Host（入口の節） | Host |  | 導入されたスキルの入口にある節 |
| fold / folded | 畳み込む / 畳み込まれた |  |  |
| DDL project / project detection | DDL のプロジェクト / プロジェクトの判定 |  |  |
| host（`claude`、`codex`） | ホスト |  | `hosts/` の下の名前で実行環境を指すときの語 |
| source tree | 正本の木 |  |  |
| build（`tools/build.py`） | 生成（build） |  | 正本の木から両ホストの生成物を `dist/` に書き出すこと |
| generated layout / dist | 生成物（`dist/`） |  | `dist/claude/.claude/` と `dist/codex/` |
| guidance.md | 指示ファイルのテンプレート（`guidance.md`） |  |  |
| observed（dated fact） | 観測 | 観察 | 日付と版つきの事実 |
| coverage | 保証範囲 |  | アダプタが執行することとその限界 |
| phase（固有名: Phase 0 など） | Phase |  |  |
| phase（一般） | フェーズ |  |  |
| scope / cross-scope | スコープ / スコープをまたぐ | クロススコープ |  |
| stage | 段階 |  | Direction の段階と「Close 段階」 |
| lane | レーン |  |  |
| outlook | 見通し |  | Direction の意味 |
| bind / binds / binding | 拘束する / 拘束 |  | 「Why it binds」は表の見出しのまま |
| existing premise | 既存の前提 |  |  |
| delegated | 委任された |  | 「任された」とは書かない |
| human | 人間 | 我々 | 役割としての human |
| equal partner | 対等なパートナー | 対等な関係 |  |
| principle / design principles | 原則 / 設計原則 |  | 「方針」「デザイン」とは訳さない |
| discipline（規律の意味） | 規律 |  |  |
| discipline（分野の意味。the discipline had a name） | 分野 |  |  |
| contract | 契約 | 約束 | DbC も Direction の文脈も「契約」 |
| hold（ハーネスがループの一部を） | 担う |  | 「守る」とは訳さない |
| fixed（人間が固定したこと） | 固定した |  | 「決めた」に弱めない |
| honored（Binding Decisions が） | 守られている |  | 「確認した」に弱めない |
| feedback loop | フィードバックループ |  | 「仕組み」とは訳さない |
| recall / recall layer | 想起する / 想起の層 |  |  |
| label | ラベル |  | Card のラベルも「ラベル」（「Choose のラベル」） |
| layer | 層 | レイヤー |  |
| layer / scenario / step（ページの図の） | レイヤー / シナリオ / ステップ |  | ページの図の列のまとまりだけレイヤーと書き、一般の layer は「層」 |
| report / `+++DDL_REPORT` | 報告 / `+++DDL_REPORT` | レポート |  |
| prepare / preparation（報告や確認案を） | 準備する / 準備 |  | 質問の前に報告の全文をファイルに書くこと |
| native question / native question UI / native choice | 質問 / 質問画面 / 標準の選択画面 |  |  |
| confirmation ID / review ID | 確認 ID |  | 質問の 4 行目 |
| full report / full report file | 全文 / 全文報告ファイル |  | 質問の 5 行目のラベルは「全文」 |
| Git review / prepared review | Git の確認 / 確認案 |  | 準備された一式（差分、メッセージ、送信先）は「確認案」 |
| pending（STOP が） | 待機中 / STOP の待機 |  | 「待機中の報告」「待機中の確認 ID」 |
| typed message | 入力されたメッセージ |  | 質問への回答ではなく、人間が書いて送った発言 |
| thinking block / signed thinking block | 思考ブロック |  | Claude の記録の thinking |
| reasoning item（Codex の記録） | 推論の項目 |  | Codex の記録の reasoning |
| count lines（ゲートの `report` が出力する 4 行と、Run の `Flow`、`Context`、`Traffic` の行。`Questions` line、`Waiting` line など） | 数の行（`問い` の行、`待ち` の行など） |  |  |
| not measured | `未計測` |  | 数の行のうち導き出せない値 |
| snapshot（ゲートの `snapshot` が作る途中の版） | 保存点 |  |  |
| mandate（計画が名指しする範囲、予算、期限） | 委任 | 許諾 | 前の英語は grant。入力と記録のキー `grant` は変えない |
| exit / exit gate | 出口 / 出口のゲート |  | 手元の戻せる作業の外へ出る操作 |
| human attention / owner's attention | 人間の注意 / オーナーの注意 |  | 「オーナーの注意は予算」（基本ガイドの節） |
| reversible | 戻せる |  | 保存点から戻せること |
| protected file | 保護されたファイル |  | どの委任も及ばないファイル |
| standalone command | 単独で呼んだコマンド |  |  |
| allow / deny（ゲートの `hook` の判定） | 許可する / 拒む |  | 名詞は許可 / 拒否 |
| ledger | 台帳 |  | `.ddl/` に置く Run の記録 |
| resource / resource table | リソース / リソースの表 | 資源の表 | 一般の「資源」は 資源 と訳し、表の用語だけリソース |
| confirmation（`confirm = "each run"` のリソースの 1 回の実行への） | 確認 |  |  |
| handover（リモートのマシンへの） | 受け渡し / 受け渡す | 引き渡し |  |
| throwaway copy / throwaway directory | 使い捨ての写し / 使い捨てのディレクトリ | 使い捨てのコピー |  |
| secret-shaped（ファイルの名前が） | 秘密情報に見える名前の |  | 受け渡しで除くファイル |
| busy（マシンが） | 混んでいる |  |  |
| exit status（コマンドの） | 終了コード |  | 出口（exit）とは別の語 |
| item / ready item（Run の） | 項目 / 用意できた項目 | アイテム | 10〜30 分で終わる作業の単位 |
| thinking slot / run slot | 考える枠 / 回す枠 | スロット | `稼働` の行のラベルと同じ語 |
| refill | 補充 / 補充する |  | ワーカーが終わるたびに用意できた次の項目を始めること |
| runner（ゲートの `runner`） | `runner` | ランナー | 英字のままコード体で書く |
| wave | 波 |  | 全員の完了を待ってから次を始める進め方 |
| writer / reviewer | 書き手 / レビュアー | 確かめ役、確かめる役 | 前の英語は verifier |
| acceptance conditions | 受け入れの条件 |  | 節の名前 Acceptance Gates は英字のまま |
| static check | 静的なチェック |  | 走らせずに文、構造、形式を調べる検査 |
| random walk | ランダムウォーク |  | 操作を無作為な順に重ねて規則に照らす確かめ |
| adversarial verification | 敵対的な確かめ |  |  |
| live run（モデルの） | 実走 |  | モデルを実際に走らせること |
| deliver（人間に） | 届ける |  | 確かめを通った作業を Close 段階で閉じて人間に届けること |
| background worker / completion notice | 背景のワーカー / 完了の通知 |  | 完了の通知は人間の発言ではない |
| scheduled prompt | 予約した入力 |  | cron や wakeup のように予約が始めた手番の入力 |
| symbolic link | シンボリックリンク | シムリンク | 利用者レベルの導入がホームに置くリンク |
| serial part | 直列の部分 |  | 書き手を増やしても縮まない部分（人間の確認、統合、長い確かめ） |
| holds / held item（質問の `holds`） | 止める項目 / 止めた項目 |  | 質問が名指しする Run の項目 |
| queued question / queue | 貯めた質問 / 貯める |  | 準備しても STOP を待機中にしない質問（`queue: true`） |
| provisional / go ahead provisionally | 見込み / 見込みで進める |  | 保存点を作ってから推奨の第一の選択肢で先に進めること |
| confirm / overturn（見込みを） | 確定する / 覆す |  | 確認（confirmation）とは別の語 |
| restore（ゲートの `restore`） | `restore` / 戻す |  | サブコマンドは英字のままコード体で書く |
| stale（質問が） | 古くなった |  | `replaces` を付けて変えずに尋ね直す |
| connector / MCP tool | コネクタ / MCP のツール |  |  |
| Questions waiting（`report` の行） | `待っていた問い` の行 |  | Run がまだ待っている質問を 1 件ずつ並べる |
| commit（委任のコマンドの種類） | `commit` |  |  |
| push review | プッシュの確認 | 送信の確認 | push の Git の確認 |
| Records（`report` の行） | `記録` の行 |  |  |
| Turns / Cards / Asked the human / Impact reviews（`report` の行） | `Turn` の行 / `Card` の行 / `人に聞いた` の行 / `Impact review` の行 |  |  |
| question kinds（plan、confirm、Git、other） | 質問の種類（計画、確認、Git、ほか） |  | `問い` の行が種類ごとに数える |
| pin（`pin`）/ pin（個人環境の） | `pin` / ピン |  | Git の確認の `pin` はコード体で書く |
| superproject / submodule / gitlink | 親リポジトリ / サブモジュール / サブモジュールの参照 |  |  |
| `close` item | `close` の項目 |  | Run の項目の種類 |
| the commit to undo them to | 戻す先のコミット |  | push しない Close の報告がコミットの一覧とともに示す |
| Principles of a Run（§3.7 の見出し） | Run の原則 |  |  |
| head count | 人数 |  | 「人数ではなく直列の部分を減らす」 |
| integrator | 統合する役 |  | integration は「統合」の行に従う |
| utilization | 稼働率 |  | 目標にはしない |
| Flow（アンチパターンの分野） | 流し方 |  | 数の行のラベル `Flow`（`稼働`）とも、操作の名の Flow とも別 |
| named teammate（Claude の） | 名前つきの teammate |  | teammate は英字のまま |
| message（Run の会話どうしの） | メッセージ | 便り | 前の英語は mail。`mail send` は英字のまま |
| peer / member（Run の） | 参加する会話 |  | `run-join` で Run に参加した会話 |
| main conversation（ワーカーでない） | 会話そのもの |  | `agent_id` の無い呼び出し |
| amendment / `amend` | 改定 / `amend` |  | Run のあいだに承認された `/draft` |
| item boundary | 項目の境界 |  |  |
| promotion candidate / demotion candidate | 上げる候補 / 下げる候補 |  | ゲートのラベルと同じ語 |
| public edition（`project` の push） | 公開版 |  |  |
| include list / overlay directory | 含めるものの一覧 / 重ねるディレクトリ |  |  |
| owner lane | 持ち主のレーン |  | 各ファイルに 1 つだけ |
| safe point | きりのよいところ |  |  |
| `keep`（ゲートの `keep`） | `keep` |  | 英字のままコード体で書く |
| saved output | 保存した出力 |  |  |
| digest（`keep` が会話に返す行） | 判断に要る行 |  |  |
| counts（出力が述べるテストの数） | 件数 |  | 判断に要る行の 1 行目に、出力が述べる数だけが載る |
| omission（出力の） | 省略 |  |  |
| handoff（ワーカーからリードへの） | 引き継ぎ |  | ワーカーの最後のメッセージの全体 |
| Context（`report` の行） | `コンテキスト` の行 |  |  |
| Traffic（`report` の行） | `やりとり` の行 |  |  |
| request / input per request（ホストが記録する使用量の） | リクエスト / リクエストごとの入力 |  |  |
| tools list（エージェント定義の `tools`） | 使えるツールの一覧 |  | Claude の役割の定義が役割ごとに並べるツール |
| assignment（ワーカーへの） | 割り当て |  | プロンプトが最初に述べるそのワーカーの仕事 |
| approved scope（プロンプトが持つ） | 承認の範囲 |  |  |
| fresh worker | 新しく始まるワーカー |  |  |
| promised behavior | 保証した振る舞い |  | contract の行の「使わない訳」に当たる語を避ける |
| check（照らし合わせる）/ check（PR ごとに走るテスト） | 照らす、確かめる / チェック |  | 名詞の前の語は「検査」 |
| validation / Validation | 検証 / Validation |  | 節の名前は英字のまま |
| verbatim | 逐語で / そのまま |  |  |
| outward-facing action | 外に出る操作 | 外に向けた操作、外向き |  |
| budget（文脈は予算） | 予算 |  |  |
| Core Loop / Support Commands | コアループ / サポートコマンド |  |  |
| Close（Direction の最後の段階） | Close |  | 英字のまま |
| close the work | 作業を閉じる |  | Close 段階で作業を終えること |
| Turn（使って直す、開いたままの会話） | Turn |  | 英字のまま、大文字で始めて書く。1 回の直しと届けは「版」 |
| Stage（書いてから作るループ） | Stage |  | 英字のまま書く。一般の stage は段階と訳す |
| Card | Card | カード | 英字のまま書く |
| Card repository | Card の置き場 |  |  |
| DDL (Design-Doc Loop) / Design-Doc Loop Workflow | DDL（Design-Doc Loop）/ Design-Doc Loop ワークフロー |  |  |
| project / field project / self-application / two levels | プロジェクト / フィールドのプロジェクト / 自己適用 / 2 段の入れ子 |  |  |
| field（プロジェクトが使われる場所） | フィールド | 現場 | ラベルの Field と Field record は英字のまま |
| owner / you (owner) | オーナー / あなた（オーナー） |  |  |
| plan | 計画 |  |  |
| morning brief | 朝のブリーフ | 朝のまとめ | 判断を待つピッチが並ぶ 1 つのキュー |
| release / "release it" | リリース / 「リリースして」 | 「送って」 | 前の英語は send。キーの Release と Release gate は英字のまま |
| notice | 通知 | 知らせ | 「知らせる」も書かない |
| hearing | ヒアリング |  |  |
| draft pull request / ready for review | ドラフト PR / レビュー可 |  |  |
| private source | 非公開の正本 |  |  |
| roadmap（まだ作っていないものの印） | ロードマップ |  | 前の印は「下書き」 |
| Issue / repository / branch / commit / pull request (PR) / review / push / tag / main | Issue / リポジトリ / ブランチ / コミット / プルリクエスト（PR）/ レビュー / プッシュ / タグ / main |  | Git の語。前の語は「枝」と、push の意味の「送信」 |
| pitch / proposal pitch / build pitch | ピッチ / 構想のピッチ / 実装のピッチ | 発表 | PR を見せて判断を聞く。前の英語は presentation |
| decision（ピッチへの） | 判断 |  | 前の語は「答え」 |
| Merge / Revise / Pass / Hold / Go | マージ / 修正 / 見送り / 保留 / 進める | 「直す」、「消す」、「待つ」 | Go は構想のピッチだけ。前の英語は Fix / Delete / Wait。記録の識別子 merge、fix、delete、wait は変えない |
| Labels（contract のキー）/ Queued、Building、Try、Choose、Field、Away | Labels / Queued、Building、Try、Choose、Field、Away |  | 英字のまま書く |
| Lead's call | Lead's call |  | 英字のまま書く |
| Turn gate / Background gate / Release gate | Turn gate / Background gate / Release gate |  | 英字のまま書く |
| Exit gate | Exit gate |  | 英字のまま書く |
| deploy | デプロイ | 配備 | Exit gate が待つ操作の一つ（push、公開、デプロイ、Release） |
| Sentinel / Sentinels（contract のキー） | Sentinel / Sentinels | センチネル | 英字のまま書く |
| Field record | Field record |  | 英字のまま書く |
| Delivery | Delivery | デリバリー | 英字のまま書く |
| Rollback | Rollback | ロールバック | 英字のまま書く |
| Draft / Watch / Watch points | Draft / Watch / Watch points |  | 英字のまま書く |
| Verdict | Verdict | 評決 | 英字のまま書く |
| Essential / Mechanical | Essential / Mechanical |  | 英字のまま書く |
| Turn contract / `## Turn` | Turn contract / `## Turn` |  | 英字のまま書く |
| Turn mandate | Turn の委任 |  | Turn contract のキーは `Mandate`（`Grant` も読む） |
| Rolling close | Rolling close |  | 英字のまま書く |
| Away run | Away run |  | 英字のまま書く |
| Impact review | Impact review | インパクトレビュー、影響レビュー、影響の確認 | 英字のまま書く |
| Ruling / Rulings（contract のキー） | Ruling / Rulings | ルーリング、裁定 | 英字のまま書く |
| Reversal | Reversal | リバーサル、逆転 | 英字のまま書く |
| version（Turn の） | 版 |  | Turn が人間に届ける小さな変更の単位 |
| finding | 発見 |  | 人間が使って見つけたこと |
| said again（閉じた Card の発見を） | 再発 |  | 同じ Card を開き直す。NG と並べて「NG か再発」 |
| solved（届いた直しが） | 解決済み | 解いたとみなす | 人間がまた言わない限り、Card を尋ねずに閉じる |
| summary（Turn の切れ目に出す） | ブリーフ |  | compaction の「要約」とは別 |
| symptom | 症状 |  | Card は症状ごとに 1 枚 |
| made-up（名前と数が） | 作り物 |  | Card の証拠、Sentinel の言葉、例の名前と数 |
| real use | 本物の使用 |  | 人間が成果物を本当に使うことで、Field record を残す |
| edge cases | 端の場合 |  | Lead's call が決めるもの |
| finding（Impact review の） | 所見 |  |  |
| regression / regressions per fix | 回帰 / 直し 1 件あたりの回帰 |  | 直しが前にできていたことを壊すこと |
| ordinary use / rare case | ふつうの使い方 / まれな場合 |  | Impact review の所見の振り分け |
| threshold（1 つの値の境目） | 境目 | しきい値、閾値 | 一般の語で、Turn の名前ではない |
| standard（直しの正しさを決める、書いたもの） | 基準 |  |  |
| break（人間がいる） | 切れ目 |  |  |
| Tool-Assisted Option（短い文書の末尾のラベル） | ツール支援の選択肢 |  | §7 の見出し「選択肢4: ツールの支援」はそのまま |
| stream / streaming | 書きながら伸びる / ストリーミング |  | 例文の中では状況に合わせる |
| Distributed Cognition | 分散認知 |  | 見出しでは英語を添える |
| Cognitive Foundations（§1 の見出し） | 認知の基盤 | 認知科学的基盤 | 本文は哲学も含む |
| Nonaka's SECI model | 野中の SECI モデル |  | 文献欄は Nonaka & Takeuchi のまま |
| bootstrapping / ecosystem | ブートストラップ / エコシステム |  | 先行例の語 |
| Human-AI / Human-LLM | 人間と AI / 人間と LLM |  |  |
| bolted on / organic | 後付け / 有機的 |  |  |
| spent（Direction が） | 使い終えた |  |  |
| wrong turns | 誤った道筋 |  |  |
| high-signal tokens | 信号の濃いトークン |  |  |
| role fluidity | 役割の流動性 |  |  |
| co-thinker | 共に考える者 |  |  |
| persist / persistence | 永続させる / 永続化 |  | 表の見出し Persistence は「永続性」 |
| endorse | 承認する |  |  |
| Mapping（実装の節） | 対応表 |  | ツールと関心事の対応を書く節 |
| vibe coding | vibe coding |  | 英字のまま |
| deliverables | 成果物 |  | artifact と同じ語でよい |
| runtime（実行時の意味。runtime checks） | 実行時 |  | Claude Code や Codex を指す runtime は「実行環境」 |
| design policy | 設計方針 |  | principle の「原則」とは別の語 |
| design philosophy | 設計哲学 | 設計思想 |  |
| embody / manifested | 体現する / 具現化された |  |  |
| lasting checks | 長く残るチェック |  |  |
| Changelog / Follow-up / Initial version | 変更履歴 / 追補 / 初版 |  |  |
| README-as-design Alternative（§5 の見出し） | README-as-design という代替 |  |  |
| source（Binding Decision の出どころ） | 出どころ | 出典 | 表の見出し Source は英字のまま |
| framework（枠組みの意味） | 枠組み |  | Next.js のような framework は「フレームワーク」 |
| public surface | 外部に公開する面 |  |  |
| integration | 統合 |  | Git の merge は「マージ」 |
| alignment | 整合 |  | terminology alignment は「用語の統一」 |
| where / wherever（場所の意味） | ところ | 所では | 「所では」「所だけ」とは書かない |
