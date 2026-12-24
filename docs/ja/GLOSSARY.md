# 用語集（翻訳・編集用の内部資料）

> このページは日本語版を保守する人のための内部資料です。DDLを使う方は[ガイド](./design_philosophy.md)や[詳細ガイド](./design_philosophy_extended.md)をご覧ください。

英語版（`docs/en/`）と日本語版（`docs/ja/`）で、同じ概念に同じ言葉を使うための対応表です。ページの辞書（`experience/index.html`）、図、コマンドとゲートのメッセージもこの表に従います。`python3 -I tools/check_ddl.py docs`は、「使わない語」が日本語版に残っていないかをチェックします。

## 方針

- 英語の文をなぞらず、日本語の技術文書として自然な文を書きます。訳語を作る前に、Claude Code、GitHub、Microsoft、Google、AWS、OpenAIの日本語公式ドキュメントでの言い方を調べ、定着している語を使います。定着した語がなければ造語せず、文を書き直します（2026-12-24に48ページを調査）。
- DDLが書くのは仕様ではなく、使う側の体験です。`design.md`は「デザイン」と呼びます。
- セクションの名前、ディレクティブ、検出の名前、下の「英語のまま書く名前」は訳しません。固有名詞、ファイル名、識別子、参考文献は原文のまま書きます。
- 本文は「です・ます」で書きます。em-dash（—）は使わず、太字ラベルのあとのコロンは半角の「: 」にし、和文と英数字の間に空白を入れません。
- 見出しの数と階層は、英語版に合わせます。

## デザイン

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| design doc (design.md) / shared design doc / Otto's notebook | デザイン（design.md）/ 共有のデザイン / Ottoのノート | 設計書 | 使う側の体験を書くもので、コードを書く側の仕様書ではない。ファイルを指すときはdesign.md |
| design（DDLが体験を） | デザイン / デザインする |  | ほかの方法が構造や仕様を決めることは「設計」 |
| design principles / design philosophy / design policy | デザイン原則 / デザイン哲学 / デザインの方針 | 設計原則、設計哲学、設計方針 |  |
| history file | 履歴ファイル |  | design-history.md。表紙とページのたとえは使わない |
| outline | アウトライン | 骨子 |  |
| Binding Decisions / a decision that binds | Binding Decisions / 確定事項、体験と切り離せない決定 | 拘束する決定 | セクションの名前は英語のまま |
| outlook（Direction） | 見通し |  |  |
| scene | 場面 |  | Experienceの`###`の見出し1つ分 |
| source of truth | 信頼できる情報源（source of truth） |  | 初出に英語を添える |
| session discontinuity | セッションが途切れる問題 | セッションの断絶 |  |
| living document / living spec | 生きた文書 / 生きた仕様 |  |  |
| idea（DDLの8つの） | 考え方 | 思想 |  |
| endorse / endorsement | 是認する / 是認 |  | approvalの「承認」とは別 |

## 人と役割

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| principal / you (principal) | Principal / あなた（Principal） | オーナー、プリンシパル | DDL以外の「所有者」はowner |
| human / equal partner | 人間 / 対等なパートナー | 我々 |  |
| lead / lead agent | リード / リードエージェント |  | Turnを率いる会話も「リード」 |
| worker / background worker | ワーカー / バックグラウンドワーカー | 背景のワーカー |  |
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
| DDL (Design-Doc Loop) / Design-Doc Loop Workflow | DDL（Design-Doc Loop）/ Design-Doc Loopワークフロー |  | 人間とAIが、より良い体験を形づくっていくための方法。「回す」とは書かない |
| project / field project / self-application | プロジェクト / フィールドのプロジェクト / 自己適用 |  |  |
| one shape / two levels | 同じ構成 / 2つの階層 | 2段の入れ子 |  |
| build | 実装する |  | `tools/build.py`のbuildは「ビルド」 |
| fix | 修正 / 修正する |  | 「見直す」「やり直す」はふつうの動詞 |
| item / ready item（Runの） | タスク / 着手できるタスク | アイテム |  |
| thinking slot / run slot | 思考スロット / 実行スロット |  |  |
| serial part / in parallel | 逐次処理の部分 / 並列、並行 | 直列の部分 |  |
| provisional / confirm / overturn | 暫定で進める / 確定する / 取り消す | 見込みで |  |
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
| verify / confirm / make sure | 検証する / 確認する | 確かめ | 正しさを示すのは検証、人が見るのは確認 |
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
| question / native question UI | 質問 / 標準の選択画面 |  |  |
| pending（STOPが） | 待機中 |  |  |
| decision（ピッチへの） | 判断 |  |  |
| Go / Merge / Revise / Pass / Hold | 進める / マージ / 修正 / 見送り / 保留 |  |  |
| human attention | 人間の注意力 |  |  |
| budget | 予算 |  |  |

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
| pull request (PR) / draft pull request / ready for review | プルリクエスト（PR）/ ドラフトPR / レビュー可（レビュー可能） |  |  |
| merge / pin / submodule / worktree | マージ / ピン / サブモジュール / ワークツリー |  |  |
| stack | 上に重ねる |  |  |
| pitch / proposal pitch / build pitch | ピッチ / 構想のピッチ / 実装のピッチ |  | PRを見せて判断を聞くこと |

## ベンチマーク

| 英語 | 日本語 | 使わない語 | 備考 |
|---|---|---|---|
| walk（モデルが1日を） | 実行する | 歩かせる |  |
| works / works with help / departs from intent / does not work / not measured | 動作する / 一言で動作する / 意図とずれる / 動作しない / 未計測 |  |  |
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
