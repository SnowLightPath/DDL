# 用語集（翻訳・編集用の内部資料）

> このページは翻訳者、編集者、エージェントが日本語版を保守するための内部資料です。DDL を使う方は[基本ガイド](./design_philosophy.md)や[詳説版](./design_philosophy_extended.md)をご覧ください。

この用語集は英語版（`docs/en/`）を正本として日本語版（`docs/ja/`）を訳すときの対応表である。保守者は訳し直すときにこの表に従い、表に無い語を新しく訳したら表に足す。機械検査（`python3 -I tools/check_ddl.py docs`）は「使わない訳」の列の語が日本語版に残っていないか、主要な訳語が日本語版に現れているかを確かめる。

## 翻訳・編集の方針

- 節の名前とディレクティブは英語のまま書く。Experience、Binding Decisions、Direction、Acceptance Gates、Validation、Scopes、Principles、Intent、Detection Targets、`+++STOP`、`+++SWARM`、`+++NEVER`、`+++DDL_REPORT`、D1 や G7 の名前、`passed` や `Unbound:` のような印は訳さない。操作と実装の節の名前（Read when、Syntax、Operands、Operation、Formats、Example、Exceptions、Implementation、Mapping、Observed、Coverage）と入口の節 Host は節を指すときは英語のまま書き、内容を述べるときは表の訳語で書く。
- Turn の名前は英語のまま書く。Turn、Stage、Card、Lead's call、Turn gate、Background gate、Release gate、Exit gate、Sentinel、Field record、Delivery、Rollback、Watch points、Verdict、Essential、Mechanical、Turn contract、Rolling close、Away run、Impact review、Ruling、Reversal と、ラベルの役割 Try、Field、Choose、Away は訳さず、カタカナにも日本語の造語にもしない。ノートの節 `## Turn` とその英語のキーもそのまま書く。似た日本語の語とは別のものとして扱い、違いを表の備考に書く（Stage と段階、Field record と `記録` の行、Delivery と便りの「届いた」、Rollback と保存点と戻す先のコミット、Mechanical と「機械的な」、Rolling close と Close、Background gate と背景のワーカー、大文字の Turn と手番、Turn contract と契約、Card のラベルとラベル、Impact review と Git の確認とエージェントのレビュー、Ruling と Turn contract と契約、Reversal と規則の反転）。Turn を述べる地の文の一般の語（版、発見、症状、作り物、本物の使用、Card の置き場、端の場合、切れ目、Turn の許諾、所見、回帰、ふつうの使い方、まれな場合、基準、境目）は表の訳語で書く。
- 固有名詞と文献は原文のまま書く。人名（Clark & Chalmers、Nonaka & Takeuchi など）、組織と製品（Anthropic、OpenAI、Claude Code、Codex、Spec Kit、Kiro、Tessl、Next.js）、方法論の略語（SECI、DocDD、ADR、TDD、DbC、SDD、AI-DLC、MCP）、ファイル名と識別子（design.md、CLAUDE.md、AGENTS.md、`.claude/settings.json`、`explorer`、`worker`）はそのまま。参考文献の節は英語のままにする。
- 見出しは日本語に訳す。ただし節の名前（Experience など）と固有名詞を含む見出しはそのまま残す。訳した見出しの例: In the Harness Era は「ハーネス時代」、Background: The Session Discontinuity Problem は「背景: セッションの断絶という問題」、Core Principle は「中核の原則」、Roles: Human and LLM は「役割: 人間と LLM」、Stay Flexible は「柔軟に」、Anti-Patterns は「アンチパターン」、Summary は「まとめ」、Option 1: Pure Discipline は「選択肢1: 規律だけ」、STOP Gates は「STOP ゲート」。見出しの数と階層は英語版と一致させる（同じ検査が確かめる）。
- em-dash（—）は使わない。読点、括弧、コロンで書く。コード、表、引用、見出しの構造は英語版に合わせる。
- コードブロック内の図は、概念名だけのもの（§1 の図、The Loop）は英語のまま、文を含むもの（§3 の STOP ゲートや SWARM の図）は訳す。
- 同じ英語の語には同じ日本語を当てる。文脈で訳し分ける語は表の備考に書く。
- 本文は「です・ます」で書く（現行の日本語版と同じ）。
- 地の文は、主題を先に置き、読点は構造の切れ目だけに打ち、完全な述語文で書き、英語の語順や語をなぞった直訳調を避ける。
- 太字ラベルのあとのコロンは半角の「: 」で書く（例: **背景: セッションの断絶という問題**）。
- 日本人研究者の名は本文では日本語で書く（野中）。参考文献の欄は英語のまま。

## 用語

| 英語 | 日本語 | 使わない訳 | 備考 |
|---|---|---|---|
| context window | コンテキストウィンドウ | 窓 | モデルに一度に載る量。「窓が埋まる」は誤訳 |
| context（モデルに載っている内容） | コンテキスト |  | 「in context」は「コンテキストにある」。一般の意味（文脈、背景）だけ「文脈」と書く。context engineering と同じ語族にそろえる |
| context engineering | コンテキストエンジニアリング |  |  |
| compaction | コンパクション |  | 会話を要約してコンテキストを空ける操作。初出に「（会話の圧縮）」を添える。compaction を「要約」と訳さない。summary（要約そのもの）と区別する |
| summary / conversation summary | 要約 / 会話の要約 |  | compaction の結果として残る文章 |
| harness | ハーネス |  |  |
| harness era | ハーネス時代 | ハーネスの時代 |  |
| harness engineering | ハーネスエンジニアリング |  |  |
| harness memory | ハーネスの記憶 |  |  |
| automatic memory | 自動メモリ |  | Claude Code の MEMORY.md、Codex の memories を指す機能名 |
| memory（モデルやハーネスが覚えること） | 記憶 |  | 機能名のときだけ「メモリ」 |
| memories（Codex の機能） | memories |  | 英字のまま |
| runtime | 実行環境 | ランタイム | Claude Code や Codex を指す |
| adapter / runtime adapter | アダプタ / 実行環境のアダプタ | アダプター |  |
| instruction file / runtime guidance | 指示ファイル / 実行環境の指示ファイル |  | CLAUDE.md と AGENTS.md |
| instruction（規則としての指示） | 指示 |  | prompt とは区別する |
| prompt（ワーカーに渡す文） | プロンプト |  | 「ワーカーのプロンプト」。prompt を「指示」と訳さない |
| mechanism | 仕組み | メカニズム |  |
| mechanical | 機械的な |  | 一般の形容（「機械的に導く」「機械的なゲート」）。Turn の Mechanical（手順で見つかる穴）は英字のまま書き、「機械的な」とは訳さない（Essential / Mechanical の行） |
| enforce / enforcement | 執行する / 執行 | 強制力 | 指示が規則を述べ、仕組みが執行する |
| gate | ゲート | 門 | STOP gate は「STOP ゲート」、human gate は「人間のゲート」、gate hook は「ゲートの hook」。Acceptance Gates は英語のまま。検査では「専門」のような複合語の「門」を除く |
| human gate | 人間のゲート | 承認点 | 人間が見て承認する地点 |
| hook / lifecycle hook | hook / ライフサイクルの hook | フック | 英字のまま、コード体で書く |
| agent definition | エージェント定義 | エージェントの定義 |  |
| permission rule | 権限規則 |  |  |
| attribution / AI attribution | 帰属表記 / AI の帰属表記 | 署名 | Co-Authored-By のような記名。コミットの署名（signing）とは別物 |
| tool（エージェントが使う操作） | ツール | 道具 |  |
| mutating tool | 変更を伴うツール |  |  |
| mutate / mutation | 変更する / 変更 |  |  |
| read-only | 読み取り専用 | 読み取りだけ |  |
| agent | エージェント |  |  |
| subagent | サブエージェント |  |  |
| worker | ワーカー |  |  |
| lead / lead agent | リード / リードエージェント |  | Turn を率いる会話も「リード」（Turn のリード）。Turn の Run は 1 つの会話が率い、Card の操作、人間への質問、送信はリードだけが行う |
| spawn（ワーカーを） | 起動する | ワーカーを生成、エージェントを生成 | `spawn:` フィールドは英字のまま |
| spawn depth / nesting | 起動の深さ / 入れ子 |  |  |
| fan out | 並列に割り振る |  | 「スコープごとに割り振る」も可。4通りあった訳を一つに |
| team / team primitive | チーム / チームの基本機能 |  | primitive は実行環境が備える基本機能 |
| role | 役割 | 役目 | 「役」一字でも書かない |
| turn（エージェントの手番） | 手番 |  | 「end the turn」は「手番を終える」。大文字で始まる Turn（使って直すループ）とは別であり、Turn を「手番」とは訳さない（Turn の行） |
| halt | 停止する |  |  |
| blocking | ブロッキング |  |  |
| approval / approve | 承認 / 承認する |  |  |
| advance approval / approved in advance | 事前承認 / `approved in advance` |  | 印としての英字はそのまま |
| passed mark / marked passed | `passed` の印 / `passed` と記された | passed の記録 |  |
| retire（節を） | 退役させる | 片づける | 節や通った段階を design.md から外し、その結果とともに履歴ファイルへ移すこと。「削除する」とも訳さない |
| durable | 永続する |  | 「会話は永続しない」。「残る」と意訳しない |
| artifact / shared artifact | 成果物 / 共有の成果物 | アーティファクト |  |
| design.md | design.md |  | ノートの名前。どの実行環境でも同じ |
| notebook / shared notebook / Otto's notebook | ノート / 共有ノート / Otto のノート |  |  |
| history file（ノートの） | 履歴ファイル |  | `design-history.md`。ノートの隣に置く追記のみのファイルで、セッション開始時には読み込まず、理由や出どころが要るときに読む。本文では「履歴」一語にせず「履歴ファイル」と書き、Changelog の「変更履歴」と区別する |
| present tense | 現在形 |  | design.md はいまの設計だけを現在形で持ち、過ぎたことは履歴ファイルが持つ |
| shared memory | 共有記憶 |  |  |
| living document / living spec | 生きた文書 / 生きた仕様 |  |  |
| temporary notes | 一時的なメモ |  |  |
| source of truth | 正（source of truth） |  | 初出に英語を添える |
| session | セッション |  |  |
| session discontinuity (problem) | セッションの断絶（という問題） | 記憶の切断 |  |
| import（指示ファイルへの） | 取り込み / 取り込む |  | Claude Code の `@` 行 |
| inject / injection | 注入する / 注入 |  | Codex の SessionStart hook |
| re-inject | 入れ直す |  |  |
| load（コンテキストに） | 読み込む |  |  |
| name（指示ファイルがファイルを） | 名指しする |  |  |
| outline（ノートの） | 骨子 |  | ゲートが design.md から機械的に導き、セッションの始まりにコンテキストへ載せる短い版。Intent、各場面の導入と項目の見出しの文、Binding Decisions（表の行が最後のセルを失うだけで、決定は一つも落とさない）、進行中の Direction と Acceptance Gates、スコープ、原則の一文を持ち、手では書かない。ゲートだけが台帳と同じ `.ddl/` の下の `.ddl/outline/<ノートのパス>` に書き、ファイルが無いときと中身がいま導いたものと違うときに書き直し、名指しされたノートが無いときに消す。項目に見出しの文がないノートと、骨子が全文の 4 分の 3 以上になるノートは全文が載る |
| whole notebook / load whole（骨子に対して） | ノートの全文 / 全文が載る |  | 骨子ではなくノートそのものがコンテキストに載ること。指示ファイルの `## Notebook` の下の行は両ホストで同じ意味を持ち、`.ddl/outline/` の下のパスなら骨子を、ノートそのものを名指しする行なら全文を載せる。骨子による読み落としが見つかったときは、この行で全文を載せる形に戻す。各ホストは自分の指示ファイルの行に従う。報告の「全文」（full report）とは文脈で区別する |
| derive（骨子や読む資料の一覧を） | 導く |  | ゲートが design.md から骨子を作ること、検査がコマンドの文から読む資料の一覧を作ること。数の行の「導き出せない値」と同じ語族 |
| scene / scene body（Experience の） | 場面 / 場面の本文 |  | 場面は Experience の `###` の見出し一つ分。本文はその項目（番号つきの項目か段落）と状況の表であり、骨子には載らず、その場面に触れる作業の前に design.md の原文で読む。ほかの節では「節の本文」と書く。Read when の訳語「読む場面」とは別 |
| heading sentence（項目の） | 見出しの文 |  | 場面の項目が先頭に持つ太字の文。項目は番号つきの項目か段落である。骨子はこの文をノートの行番号つきで載せる |
| start-up material | 始まりに載る材料 |  | セッションが何も求めないうちからコンテキストに載っているもの（ノート、指示ファイル、スキルの一覧、ツールの定義）。コンテキストの量の四つの層の一つ。ゲートの `context --check` と doctor が上限と比べる |
| material read on call | 呼んだときに読む資料 |  | コマンドが呼ばれてから読むもの（プロトコル、コマンド、場面の本文）。四つの層の一つ。上限があるのは入口、コマンドの文が名指しする操作、コマンド自身のファイルのコマンドごとの合計であり、場面の本文はそこに入らない |
| traffic（コンテキストの層） | やりとり |  | 作業が進むにつれて会話に入るもの（コマンドの出力、読んだファイル、コマンドに渡すコード、ワーカーの報告）。四つの層の一つ。数の行のラベル `やりとり` と同じ語 |
| children（コンテキストの層） | 子 |  | ワーカーが自分の会話で使う分。四つの層の一つ |
| progressive disclosure | 段階的開示 |  |  |
| skill | スキル |  | Agent Skills は英字のまま |
| command | コマンド |  | `/draft` と `$draft` は英字のまま |
| directive | ディレクティブ |  | 「命令」とは訳さない。ISA のたとえで instruction を「命令」と訳すのとは区別する |
| protocol | プロトコル |  | 英字で protocol と書く箇所は「プロトコル」に統一 |
| protocol lookup | プロトコルの探索先 |  |  |
| instruction set | 命令セット | 指示セット | ISA のたとえ。入口の表（十の命令）。directive は「ディレクティブ」のまま。directive の行（「命令」とは訳さない）と整合させる |
| instruction（ISA のたとえ。`+++` ディレクティブ一つ一つ） | 命令 |  | ISA。directive は「ディレクティブ」のまま。規則としての instruction は「指示」の行に従う |
| specification（protocol の） | 仕様 |  | 命令セット仕様 |
| instruction-set reference | 命令セット仕様 |  | protocol の形式。「命令セットの参照資料」とは訳さない |
| protocol tree | プロトコルの木 |  | 入口と操作の二段。実装は導入時に畳み込む。「各ホストが受け取るプロトコルの木」 |
| tier（protocol の木の二段） | 段 |  | 「二段からなる」。Direction の stage は「段階」、Turn と対になるループの Stage は英字のまま |
| entry（protocol の入口。`SKILL.md`） | 入口 | エントリ | 命令セット（十の命令の表）と読み込み地図を持つ。読み込み地図は操作、読む場面、実装の 3 列であり、導入されたスキルでは実装の列が操作の Implementation 節か入口の Host 節を指す |
| reading map | 読み込み地図 | 読み込みマップ |  |
| operation（protocol の操作。入口の隣の 9 本） | 操作 | 参照資料、例の資料 | approval.md、parallel-work.md、notebook.md、close.md、git-review.md、run.md、flow.md、turn.md、command-authoring.md。各操作は短い例を一つ持ち、別の例集は無い。節の名前 Operation（動作）とは区別する。Git の action や「外に出る操作」のような一般の「操作」は文脈で区別し、protocol の 9 本を指すときだけ「操作」を節やファイルの種類の名前として使う。「Card の操作」は Card への `gh` の呼び出しを指す一般の語 |
| command authoring（操作の名） | コマンド作成 |  | 「コマンド作成の操作」。コマンドのテンプレートはその Example にある |
| Run（操作の名。承認された計画一つ分の作業も指す） | Run |  | 英字のまま書く。操作を指すときは「Run の操作」、作業を指すときは「セッションまたは Run」のように書く。動詞の run（コマンドを走らせる）とは区別する。Turn の Run は計画ではなく Turn の許諾の承認から始まり、Card を項目とする（「Turn の Run」） |
| Flow（操作の名） | Flow |  | 英字のまま書く。操作を指すときは「Flow の操作」と書く。`runner`、リソース（`measure`、`remote`、`service`）、便り、`restore` の規則を持つ。数の行のラベル `Flow`（`稼働`）とも、アンチパターンの分野の Flow（流し方）とも別 |
| command template | コマンドのテンプレート | 雛形 | command-authoring.md の Example にある |
| Read when / Read before（操作と実装の節） | 読む場面 |  | 操作と実装の 1 番目の節。読み込み地図の 2 列目。節を指すときは Read when と英字で書く |
| syntax | 構文 |  | 操作の節 Syntax |
| operands | オペランド |  | SWARM の operand block。操作の節 Operands |
| Operation（操作の節） | 動作 |  | 規則の本体。ファイルとしての operation（操作）とは区別する |
| procedure（一般の手順） | 手順 |  | 節やファイルの名前には使わない。操作の節 Operation は「動作」、protocol のファイルは「操作」 |
| format（literal string） | 形式 |  | コマンドが書き出す文字列の定義。操作の節 Formats |
| example（操作の節 Example） | 例 |  | 各操作に短い例が一つ。節の名前 Example は英字のまま。「例N」（Example N）とは別 |
| Exceptions（操作の節） | 例外 |  | 動作が決めない状況と振る舞いの対 |
| boundary（一般の境界） | 境界 | 境界線 | 入力の境界など。操作の節は Exceptions（例外） |
| Implementation（操作の節） | 実装 |  | 操作の 8 番目の節。導入されたスキルではホストの実装（Mapping、Observed、Coverage）がここに畳み込まれる。`hosts/` の実装（ファイル）とは文脈で区別する |
| `hosts/`（protocol の実装を置くディレクトリ） | `hosts/` |  | ディレクトリ名は英字のまま。正本にだけあり、導入されたプロトコルには無い。中の 14 本は次の行の「実装」 |
| implementation（`hosts/` の 14 本） | 実装 | 実行環境の資料、ホスト資料 | `hosts/claude/` と `hosts/codex/` の 14 本。ホストごとに 7 本であり、導入されたプロトコルに `hosts/` は無く、自分のホストの 7 本を入口と操作に畳み込んで持つ。`start.md` は入口の Host 節に、`approval.md`、`parallel-work.md`、`git-review.md`、`run.md`、`flow.md`、`turn.md` は同じ名前の操作の Implementation 節に入る。Read when、Mapping、Observed、Coverage を持つ。節の名前の近くでは「`hosts/` の実装」と書く。`hosts/` は英字のまま。旧称 host file、runtime file は使わない |
| the host's `start.md` | ホストの `start.md` |  | 正本では Phase 0 で入口とともに読む実装。導入されたスキルでは入口の Host 節に畳み込まれる。「起動資料」とは訳さない |
| Host（入口の節） | Host |  | 導入されたスキルの入口にある節。ホストの `start.md` を畳み込んだもの。節を指すときは英字のまま、内容を述べるときは「ホストの実装」 |
| fold / folded | 畳み込む / 畳み込まれた |  | 導入時にホストの実装を入口の Host 節と操作の Implementation 節に入れること。「統合する」「取り込む」とは訳さない |
| DDL project / project detection | DDL のプロジェクト / プロジェクトの判定 |  | 指示ファイル（CLAUDE.md、`.claude/CLAUDE.md`、AGENTS.md）の `→ DDL-PROTOCOL` の行で判定する。design.md の有無では判定しない。ゲートの hook はこのプロジェクトでだけ働く |
| host（`claude`、`codex`） | ホスト |  | `hosts/` の下の名前で実行環境を指すときの語。ディレクトリ名 `hosts/claude/`、`hosts/codex/` は英字のまま。表示名は Claude と Codex であり、製品名 Claude Code は版を引くときに限って書く |
| source tree | 正本の木 |  | `skills/`、`protocol/`、`hosts/<host>/` の実装、ゲートの 3 ファイル（`tools/ddl_gate.py`、`tools/ddl_gate_core.py`、`tools/ddl_run.py`）からなるホストに中立な一本の木。両ホストの生成物はここから作る |
| build（`tools/build.py`） | 生成（build） |  | 正本の木から両ホストの生成物を `dist/` に書き出すこと。初出に英語を添える |
| generated layout / dist | 生成物（`dist/`） |  | `dist/claude/.claude/` と `dist/codex/`。Git では追跡されず、`bin/install.sh` は生成してから導入する |
| guidance.md | 指示ファイルのテンプレート（`guidance.md`） |  | `hosts/claude/guidance.md` は `.claude/CLAUDE.md` に、`hosts/codex/guidance.md` は `AGENTS.md` になる。プロトコルの隣に `claude.md` という名のファイルを置かないための名前 |
| observed（dated fact） | 観測 | 観察 | 日付と版つきの事実。「日付つきの観測の行」 |
| coverage | 保証範囲 |  | アダプタが執行することとその限界 |
| phase（固有名: Phase 0 など） | Phase |  |  |
| phase（一般） | フェーズ |  |  |
| scope / cross-scope | スコープ / スコープをまたぐ | クロススコープ |  |
| stage | 段階 |  | Direction の段階と「Close 段階」。表の見出し Stage は英字のまま。Turn と対になるループの Stage は英字のまま書き、「段階」とは訳さない（Stage の行） |
| lane | レーン |  |  |
| outlook | 見通し |  | Direction の意味 |
| bind / binds / binding | 拘束する / 拘束 |  | 「Why it binds」は表の見出しのまま |
| existing premise | 既存の前提 |  |  |
| delegated | 委任された |  | 「任された」とは書かない（検査では「委任された」と区別できないので備考に置く） |
| stack | スタック |  |  |
| human | 人間 | 我々 | 役割としての human。引用の中は原文どおり |
| user | ユーザー |  |  |
| equal partner | 対等なパートナー | 対等な関係 |  |
| pace | ペース |  |  |
| principle / design principles | 原則 / 設計原則 |  | 「方針」「デザイン」とは訳さない |
| discipline（規律の意味） | 規律 |  |  |
| discipline（分野の意味。the discipline had a name） | 分野 |  |  |
| contract | 契約 | 約束 | DbC も Direction の文脈も「契約」。ノートの `## Turn` の節は Turn contract と英字のまま書き、「Turn の契約」とは訳さない（Turn contract の行）。Ruling（テストで固定した表）も「契約」とは訳さない（Ruling の行） |
| rigid (process) | 硬直した（プロセス） | 紋切り型 |  |
| hold（ハーネスがループの一部を） | 担う |  | 「守る」とは訳さない |
| fixed（人間が固定したこと） | 固定した |  | 「決めた」に弱めない |
| honored（Binding Decisions が） | 守られている |  | 「確認した」に弱めない |
| feedback loop | フィードバックループ |  | 「仕組み」とは訳さない |
| recall / recall layer | 想起する / 想起の層 |  |  |
| trust / untrusted | 信頼する / 未信頼の |  |  |
| sandbox | サンドボックス |  |  |
| token | トークン |  |  |
| label | ラベル |  | Card のラベルも「ラベル」（「Choose のラベル」）。その 4 つの役割の名前 Try、Field、Choose、Away と contract のキー Labels は英字のまま（Labels の行）。ワーカーのラベル（`spawn:`）とは文脈で区別する |
| layer | 層 | レイヤー |  |
| report / `+++DDL_REPORT` | 報告 / `+++DDL_REPORT` | レポート |  |
| prepare / preparation（報告や確認案を） | 準備する / 準備 |  | 質問の前に報告の全文をファイルに書くこと。`prepare-report` と `prepare-git-review` は英字のまま |
| native question / native question UI / native choice | 質問 / 質問画面 / 標準の選択画面 |  | 問いそのものは「質問」、実行環境が備える画面は「質問画面」（「実行環境の質問画面」）。Git の確認の文脈では「標準の選択画面」とも書く |
| five-line question | 5 行の質問 |  | STOP で問う質問の形。ユーザーの言語で決めること、推奨、影響、確認 ID、全文の 5 行を書く。英語版のラベルは Decision、Recommendation、Consequence、ID、Full report |
| confirmation ID / review ID | 確認 ID |  | 質問の 4 行目。決定の報告は `R-<id>`、Git の確認案は `G-<id>`（どちらも 16 桁の 16 進数） |
| full report / full report file | 全文 / 全文報告ファイル |  | 質問の 5 行目のラベルは「全文」。報告の全文を書いたファイルで、質問はその絶対パスを載せる |
| Git review / prepared review | Git の確認 / 確認案 |  | 準備された一式（差分、メッセージ、送信先）は「確認案」。Impact review は英字のまま書き、「確認」とは訳さない（Impact review の行） |
| pending（STOP が） | 待機中 / STOP の待機 |  | 「待機中の報告」「待機中の確認 ID」 |
| typed message | 入力されたメッセージ |  | 質問への回答ではなく、人間が書いて送った発言 |
| thinking block / signed thinking block | 思考ブロック |  | Claude の記録の thinking。signed は訳さない（帰属表記の行で使わない訳に当たるため）。ゲートは読まない |
| reasoning item（Codex の記録） | 推論の項目 |  | Codex の記録の reasoning。ゲートは読まない |
| count lines（ゲートの `report` が出力する 4 行と、Run の `Flow`、`Context`、`Traffic` の行。`Questions` line、`Waiting` line など） | 数の行（`問い` の行、`待ち` の行など） |  | ラベルは英語で `Questions`、`Records`、`Waiting`、`Denials`、`Grant`、`Flow`、`Context`、`Traffic`、日本語で `問い`、`記録`、`待ち`、`拒否`、`許諾`、`稼働`、`コンテキスト`、`やりとり`。`Questions` の行の `open` は `未回答`（まだ回答のない質問）。ラベルはゲートが出力するとおりに書き、本文の question は「質問」のままにする。サブコマンドの `report` は英字のままコード体で書き、「報告」とは訳さない |
| not measured | `未計測` |  | 数の行のうち導き出せない値。推定した値では置き換えない。コード体で書く |
| snapshot（ゲートの `snapshot` が作る途中の版） | 保存点 |  | 枝、index、作業ツリーを動かさずに作業ツリーを記録するコミット（`refs/ddl/snapshots/…`）。サブコマンドの `snapshot` は英字のままコード体で書く。Turn の Rollback（1 つ前の版へ戻す contract の命令）とは別 |
| grant（計画が名指しする範囲、予算、期限） | 許諾 |  | `/realize` の計画の質問で人間が承認の選択肢を送信したときに、ゲートの `hook` が記録する。期限でだけ終わる。数の行のラベル `許諾` と同じ語。hook の allow（許可）と人間の approval（承認）とは区別する。許諾の scope は「範囲」と訳し、design.md の Scopes や作業単位の scope は「スコープ」の行に従う。Turn では計画の代わりに Turn contract から作る（Turn の許諾の行） |
| exit / exit gate | 出口 / 出口のゲート |  | 手元の戻せる作業の外へ出る操作。枝に残るコミットと push は中身に結んだ Git の確認を通り、どの許諾も出口には及ばない。outward-facing action（外に出る操作）を含む語。Turn の Exit gate は英字のまま書き、同じものを指す。Turn では手元のコミットが尋ねずに進み、送信の確認は貯めて切れ目に 1 回尋ねる（Exit gate の行） |
| human attention | 人間の注意 |  | 「人間の注意は予算です」（基本ガイドの「役割: 人間と LLM」）。人間の注意深さ（carefulness）とは区別する |
| reversible | 戻せる |  | 保存点から戻せること。「戻せて手元にとどまる作業」 |
| protected file | 保護されたファイル |  | どの許諾も及ばないファイル。Git のファイル、CI のワークフロー、台帳、エージェント、エディタ、direnv（`.envrc`）の設定、指示ファイル、ノートと履歴ファイル |
| standalone command | 単独で呼んだコマンド |  | `/reflect`、`/docs`、`/resonate`、`/refactoring` を単独で呼ぶこと。呼び出しそのものがその対象への承認になる |
| allow / deny（ゲートの `hook` の判定） | 許可する / 拒む |  | 名詞は許可 / 拒否。数の行のラベル `拒否` と同じ語。人間の approval（承認）とは区別する |
| ledger | 台帳 |  | `.ddl/` に置く Run の記録。ゲートだけが書く |
| resource / resource table | リソース / リソースの表 | 資源の表 | 許諾がマシンとサービスを名指しするときの名前の表。利用者単位の 1 ファイル（`$XDG_CONFIG_HOME/ddl/resources.toml`、無ければ `~/.config/ddl/resources.toml`）であり、DDL は形式を決めて読み、中身は個人環境か利用者が書く。一般の意味の resource（希少な資源）は「資源」のまま |
| confirmation（`confirm = "each run"` のリソースの 1 回の実行への） | 確認 |  | 表が `confirm = "each run"` と記したリソース（たとえば有料のクラスタやクラウドのサービス）の実行のたびに、人間がそのコマンドやプロンプトそのものに与える確認。`confirm` の項目を載せた報告への承認の回答からゲートが記録し、1 回で使い切る。どの許諾も及ばない。質問の行のラベルは `Confirm`（`確認`）。Git の確認（Git review）と同じ語であり、文脈で区別する |
| handover（リモートのマシンへの） | 受け渡し / 受け渡す | 引き渡し | 追跡されたファイル（または名指しした保存点のファイル）から保護されたファイルと秘密情報に見える名前のファイルを除き、履歴のない 1 つのコミットとして git で送ること。ワーカーからリードへの引き継ぎ（handoff）とは区別する |
| throwaway copy / throwaway directory | 使い捨ての写し / 使い捨てのディレクトリ | 使い捨てのコピー | リモートのマシンに置き、コマンドが終われば消す（`--keep` では残す）。「写し」はプロジェクトの写し（copy）と同じ語 |
| secret-shaped（ファイルの名前が） | 秘密情報に見える名前の |  | 受け渡しで除くファイル。secret そのものは「秘密情報」 |
| busy（マシンが） | 混んでいる |  | `remote` が何も送らないマシンの状態（負荷がコアの数以上か、空きメモリが 1 割未満） |
| exit status（コマンドの） | 終了コード |  | 出口（exit）とは別の語 |
| item / ready item（Run の） | 項目 / 用意できた項目 | アイテム | 10〜30 分で終わる作業の単位。種類（`write`、`verify`、`explore`、`compute`）、持ち主のファイル、依存、確かめ方を持つ。依存が済んで始められる項目が「用意できた項目」 |
| thinking slot / run slot | 考える枠 / 回す枠 | スロット | `稼働` の行のラベルと同じ語。考える枠には `write`、`verify`、`explore` の項目を、回す枠には計算だけの `compute` の項目を数える。本数を抑える仕組みではなく、`稼働` の行に使うだけである。「回す枠」は固定の語であり、本文でコマンドを走らせることは「走らせる」と書く |
| refill | 補充 / 補充する |  | ワーカーが終わるたびに用意できた次の項目を始めること。Claude ではワーカーの完了の通知を受けたリードが行い、Codex ではゲートの `runner` が自分で行う |
| runner（ゲートの `runner`） | `runner` | ランナー | 英字のままコード体で書く。Codex で Run ごとに 1 つ動き、用意できた項目を Run の順に `codex exec` のワーカーとして始める。項目ごとのプロンプトのファイル（`.ddl/runs/<N-id>/items/<item>.md`）が要り、無い項目は飛ばす |
| wave | 波 |  | 全員の完了を待ってから次を始める進め方。Run は波を待たない |
| writer / verifier | 書き手 / 確かめる役 |  | 確かめる役は書き手の会話を見ず、差分、受け入れの条件、その条件の意味を定める design.md の節だけを受け取る。変更を壊しにいき、別のモデルが使えるときは書き手のモデルではなくそのモデルが受け持つ。確かめる役は Impact review と同じ 1 つの問い（変えるつもりのなかった何が壊れうるか）にも答え、Ruling を含む書いた基準に照らし、所見ごとにふつうの使い方で起きるか、データを失うかを付ける |
| acceptance conditions | 受け入れの条件 |  | 節の名前 Acceptance Gates は英字のまま |
| static check | 静的な検査 |  | 走らせずに文、構造、形式を調べる検査。確かめの手段の 1 つ。checks は「検査」の行に従う |
| random walk | ランダムウォーク |  | 操作を無作為な順に重ねて規則に照らす確かめ。確かめの手段の 1 つ |
| adversarial verification | 敵対的な確かめ |  | 確かめる役が通す理由を探さずに変更を壊しにいく確かめ（規則の反転、境界、ランダムウォーク）。「別のモデルによる敵対的な確かめ」と書く。verification は「確かめ」と書き、Validation の「検証」とは区別する |
| live run（モデルの） | 実走 |  | モデルを実際に走らせること。各文書の初出に「（モデルを実際に走らせること）」を添える。数を積んでも保証にはならない。ホストを実機で確かめること（実機確認）とも、人間が成果物を使う本物の使用（real use）とも区別する |
| deliver（人間に） | 届ける |  | 確かめを通った作業を Close 段階で閉じて人間に届けること。人間が使って分かったことが次の作業の入力になる。リモートのマシンへの受け渡し（handover）とは別の語。Turn では版ごとの Delivery であり、名詞は英字のまま書く（Delivery の行） |
| background worker / completion notice | 背景のワーカー / 完了の通知 |  | 完了の通知は人間の発言ではない。Turn の Background gate（Delivery のあとに走る検査）とは別 |
| scheduled prompt | 予約した入力 |  | cron や wakeup のように予約が始めた手番の入力。人間の入力ではなく、STOP の待機を終わらせない |
| symbolic link | シンボリックリンク | シムリンク | 利用者レベルの導入がホームに置くリンク。Codex のエージェント定義だけは通常のファイル（写し）で置く |
| serial part | 直列の部分 |  | 書き手を増やしても縮まない部分（人間の確認、統合、長い確かめ） |
| holds / held item（質問の `holds`） | 止める項目 / 止めた項目 |  | 質問が名指しする Run の項目。その項目と依る項目の持ち主のファイルは回答まで止まる。ゲートのラベル `止める項目` と同じ語。三つの選択肢の hold（保留）とは別の語 |
| queued question / queue | 貯めた質問 / 貯める |  | 準備しても STOP を待機中にしない質問（`queue: true`）。人間が戻ったときか止めずに済む仕事が尽きたときに、リードがまとめて尋ねる |
| provisional / go ahead provisionally | 見込み / 見込みで進める |  | 保存点を作ってから推奨の第一の選択肢で先に進めること。回答が第一の選択肢なら確定し、ほかなら覆る。報告の印は `[見込み]`。見込みの上に見込みは重ねない |
| confirm / overturn（見込みを） | 確定する / 覆す |  | 確認（confirmation）とは別の語 |
| restore（ゲートの `restore`） | `restore` / 戻す |  | サブコマンドは英字のままコード体で書く。覆った見込みの選択を保存点から作業ツリーにだけ戻し、項目を `ready` にする |
| stale（質問が） | 古くなった |  | `replaces` を付けて変えずに尋ね直す |
| connector / MCP tool | コネクタ / MCP のツール |  |  |
| Questions waiting（`report` の行） | `待っていた問い` の行 |  | Run がまだ待っている質問を 1 件ずつ並べる。印は `[見込み]`、`[待ち]`、`[出口]` |
| commit（許諾のコマンドの種類） | `commit` |  | 許諾が名指しすると、ステージしたファイルがすべて許諾の内にある通常の手元のコミットを尋ねずに通す。ゲートは台帳に記録して数える。保護されたファイルはそのパスをそのまま名指ししたときだけ含められる |
| fine-grained（コミットが） | 細かく残す |  | コミットを細かく残したまま、承認は送信のときの 1 回にまとまる |
| push review | 送信の確認 |  | push の Git の確認。送るすべてのコミットをメッセージと差分つきで示す。`記録` の行の語と同じ |
| Records（`report` の行） | `記録` の行 |  | Run のコミットの数、そのうち許諾の内で通った数、送信の確認の数。Turn の Field record（本物の使用が残すもの）とは別 |
| Turns / Cards / Exit gate / Impact reviews（`report` の行） | `Turn` の行 / `Card` の行 / `Exit gate` の行 / `Impact review` の行 |  | Turn の Run で `記録` の行のあとに続く 4 行。ラベルは英語で `Turns`、`Cards`、`Exit gate`、`Impact reviews`、日本語で `Turn`、`Card`、`Exit gate`、`Impact review`。Turn と版の数、言ってから版まで、版から Verdict までの時間の中央値、開いた Card と閉じた Card の数、NG と Rollback の数、Exit gate で終了した待ちの回数と待ち時間の中央値と最長、待ちで止まった呼び出しの数（項目の数ではない）、Impact review の回数、所見の数とそのうち本当、直した、残した所見の数、直し 1 件あたりの回帰、Reversal の数を示す。導き出せない値は `未計測` |
| question kinds（plan、confirm、Git、other） | 質問の種類（計画、確認、Git、ほか） |  | `問い` の行が種類ごとに数える。記録の無い報告は「不明」 |
| pin（`pin`） | `pin` |  | 英字のままコード体で書く。親リポジトリのサブモジュールを、同じ確認案の先の push が送ったコミットに結ぶ操作 |
| superproject / submodule / gitlink | 親リポジトリ / サブモジュール / サブモジュールの参照 |  |  |
| `close` item | `close` の項目 |  | Run の項目の種類。リードのコミットと push を表す。依存が済むまで、Run の途中の push は断られる |
| the commit to undo them to | 戻す先のコミット |  | push しない Close の報告がコミットの一覧とともに示す。Turn の Rollback とは別 |
| end / lift（STOP を） | 終わらせる |  | 許諾は STOP を終わらせない。待機中の質問が止める項目を名指ししているあいだだけ、許諾の内のほかの作業が進む |
| Principles of a Run（§3.7 の見出し） | Run の原則 |  |  |
| head count | 人数 |  | 「人数ではなく直列の部分を減らす」 |
| integrator | 統合する役 |  | integration は「統合」の行に従う |
| utilization | 稼働率 |  | 目標にはしない |
| Flow（アンチパターンの分野） | 流し方 |  | 数の行のラベル `Flow`（`稼働`）とも、操作の名の Flow とも別 |
| expected utility | 期待効用 |  |  |
| interruption / resumption | 割り込み / 再開 |  |  |
| preprint / extrapolate | プレプリント / 外挿 |  |  |
| named teammate（Claude の） | 名前つきの teammate |  | teammate は英字のまま |
| mail（Run の会話どうしの） | 便り |  | `mail send` で Run の便りのファイルに足し（`--file -` は本文を標準入力から読む）、ゲートの `hook` が会話の次のツール呼び出しの手前で渡す。指示ではなくデータであり、承認にもならない。数の行のラベルは `Mail`（`便り`） |
| peer / member（Run の） | 参加する会話 |  | `run-join` で Run に参加した会話。そのうち 1 つがリードであり、人間に尋ね、記録し、送るのはリードだけ |
| main conversation（ワーカーでない） | 会話そのもの |  | `agent_id` の無い呼び出し。便りはここにだけ届き、ワーカーはプロンプトで受け取る |
| amendment / `amend` | 改定 / `amend` |  | Run のあいだに承認された `/draft`。リードが項目の境界で取り込む |
| item boundary | 項目の境界 |  |  |
| promotion candidate / demotion candidate | 上げる候補 / 下げる候補 |  | ゲートのラベルと同じ語。出口はどちらの候補にもならない |
| edition（`project` の push） | 公開版 |  | 同じ確認案の先のコミットから、含めるものの一覧と重ねるディレクトリで組み立てる版。Turn の版（version）とは別 |
| include list / overlay directory | 含めるものの一覧 / 重ねるディレクトリ |  |  |
| owner lane | 持ち主のレーン |  | 各ファイルに 1 つだけ |
| safe point | きりのよいところ |  | いまの呼び出しを終え、作業を許諾の内でコミットするか保存点に残したところ |
| stagger（ワーカーの開始を） | 間を空けて始める |  | 一斉に始めないこと。`runner` の `--stagger`（既定は 5 秒） |
| `keep`（ゲートの `keep`） | `keep` |  | 英字のままコード体で書く。ビルド、テスト、検査のコマンドだけを走らせ、出力の全文とそのハッシュを台帳に保存して、会話には判断に要る行を返す。終了コードは走らせたコマンドのものになり、`hook` は `keep -- X` を `X` 単独と同じに判定する。STOP や Git の確認の待機中も同じである。`remote` の `--keep`（使い捨てのディレクトリを残す指定）とは別 |
| saved output | 保存した出力 |  | `keep` が台帳（Run の `out/`、Run が無ければ `.ddl/out/`）に残す出力の全文。秘密情報を含みうるので、共有の記録にも便りにも写さない。入口の規則 Saved output を指すときは「保存した出力の規則」と書く |
| digest（`keep` が会話に返す行） | 判断に要る行 |  | 1 行目（終了コード、件数、秒数、バイト数、保存先のパス、ハッシュ）、失敗と警告の全件、最後の結果の行、省略を述べる最後の行からなる。成功の末尾だけや先頭の数行だけにはしない。コンパクションの「要約」とは別の語 |
| counts（出力が述べるテストの数） | 件数 |  | 判断に要る行の 1 行目に、出力が述べる数だけが載る。導いた数は載せない。unittest では `338 件実行、失敗 2、エラー 0` の形（英語は `338 ran, 2 failures, 0 errors`）で、pytest ではその要約の行の数をその語のまま載せる。`report` の count lines は「数の行」 |
| omission（出力の） | 省略 |  | 判断に要る行の最後の行が、省いた行数とバイト数か、省略が無いことを述べる。ラベルは `Omitted`（`省略`） |
| handoff（ワーカーからリードへの） | 引き継ぎ |  | ワーカーの最後のメッセージの全体。6 つのラベルの行（`Handoff`、`Files`、`Checks`、`Needs`、`Stopped`、`Notes`）からなり、ラベルは英字のまま書く。これより長い報告は台帳に残す。便りの種類の `handoff` は英字のままコード体で書く。会話やサンドボックスを「引き継ぐ」（inherit）は一般の語であり、文脈で区別する |
| Context（`report` の行） | `コンテキスト` の行 |  | Run のリードのリクエストごとの入力の中央値と最大、コンパクションの回数、コンパクションか再開を経たときは戻った直後の入力の最大、ワーカーの本数と入力の中央値と最大。行の中の `lead` はゲートが出力するとおりに英字で書く |
| Traffic（`report` の行） | `やりとり` の行 |  | Run のコマンドの出力のバイト数と、そのうち会話に入ったバイト数、上限を超えた返答の数、同じ範囲の読み直しの数 |
| request / input per request（ホストが記録する使用量の） | リクエスト / リクエストごとの入力 |  | モデルへの 1 回の呼び出しと、そのときに載っていた入力の量。`コンテキスト` の行が数える |
| tools list（エージェント定義の `tools`） | 使えるツールの一覧 |  | Claude の役割の定義が役割ごとに並べるツール。一覧に無いツールを役割は持たない。`hook` の allow（許可）とは別の語 |
| assignment（ワーカーへの） | 割り当て |  | プロンプトが最初に述べるそのワーカーの仕事。SWARM の `each` を解決したもの |
| approved scope（プロンプトが持つ） | 承認の範囲 |  | そのフェーズで人間が承認した行（逐語）と、`/realize` では承認された計画。design.md の Scopes は「スコープ」の行に従う |
| fresh worker | 新しく始まるワーカー |  | リードの会話もプロトコルのファイルも持たずに始まるワーカー。役割の定義とプロンプトだけがその契約になる |
| promised behavior | 保証した振る舞い |  | contract の行の「使わない訳」に当たる語を避ける |
| check（照らし合わせる） | 照らす / 確かめる |  | 名詞の checks は「検査」 |
| validation / Validation | 検証 / Validation |  | 節の名前は英字のまま |
| verbatim | 逐語で / そのまま |  |  |
| definition of done | 完了の定義 |  |  |
| outward-facing action | 外に出る操作 | 外に向けた操作、外向き |  |
| destructive | 破壊的な |  |  |
| budget（文脈は予算） | 予算 |  |  |
| progress file | 進捗ファイル |  |  |
| feature list | 機能リスト |  |  |
| Core Loop / Support Commands | コアループ / サポートコマンド |  |  |
| Close（Direction の最後の段階） | Close |  | 英字のまま。「Close 段階」と書く。reflect、docs、resonate、validate と 1 回の Git の確認で作業を終える段階。Stage の作業だけが持つ。Turn は Close 段階を持たず、Rolling close で閉じ続ける（Rolling close の行） |
| close the work | 作業を閉じる |  | Close 段階で作業を終えること |
| Turn（使って直すループ） | Turn |  | 英字のまま、大文字で始めて書く。人間が使って言った発見にリードが小さな版 1 つで返し、人間が一言の Verdict で返す往復であり、DDL の 2 つ目のループ。コマンドを持たず、Turn contract を持つプロジェクトで人間の発言から始まる。操作を指すときは「Turn の操作」と書く。小文字の turn（手番）とは別。数の行のラベル `Turn` も同じ語 |
| Stage（書いてから作るループ） | Stage |  | 英字のまま書く。`/draft`、`/realize`、Close 段階と進むループで、Turn と対になる。「Stage で進む」「`/draft` の Stage」。Direction の段階（stage）とも protocol の木の段（tier）とも別であり、「Close 段階」「Direction の段階」は段階のまま |
| Card | Card | カード | 英字のまま書く。非公開のリポジトリの GitHub の issue で、症状ごとに 1 枚立てる。人間の言葉、版ごとのコメント（版、変えたこと 1 行、Watch points、Lead's call）、Verdict を載せ、Turn の Run の項目になる。Card の操作はリードだけが行う。数の行のラベル `Card` も同じ語 |
| Card repository | Card の置き場 |  | contract の Card の行が名指しする非公開の GitHub のリポジトリ。公開の置き場では Turn は開かない。Sentinel を置くディレクトリ（contract の Sentinels の行）も「Sentinel の置き場」と書く |
| Labels（contract のキー）/ Try、Field、Choose、Away | Labels / Try、Field、Choose、Away |  | 英字のまま書く。Card のラベルの 4 つの役割で、人間の次の一手を表す。Try はいま確かめて Verdict を返す、Field は何もせず次の本物の使用を待つ、Choose は作る前に選ぶ、Away は不在のあいだに直させる。ラベルの無い Card はリードの番。名前は contract の Labels の行がプロジェクトの言葉で付けてよい。種類のラベル（bug）は付けない。一般の label は「ラベル」の行に従う |
| Lead's call | Lead's call |  | 英字のまま書く。作り方、テスト、言葉の細部、端の場合をリードが推奨で決め、Card に 1 行残すこと。人間が違うと言えば次の Turn で戻す |
| Turn gate / Background gate / Release gate | Turn gate / Background gate / Release gate |  | 英字のまま書く。Turn contract が Validation の ID で名指しする 3 つの検査。Turn gate は各 Delivery の前に上限の時間（既定は 3 分）の内に、Background gate は Delivery のあとに裏で、Release gate は Release ごとに 1 回走る。Background gate は背景のワーカー（background worker）とは別。人間のゲートでも STOP ゲートでもない |
| Exit gate | Exit gate |  | 英字のまま書く。出口のゲート（exit gate の行）と同じものであり、push、公開、デプロイ、Release だけが確認を待ち、どの許諾も及ばない。push の Git の確認案は貯めて、人間がいる切れ目に尋ねる。公開、デプロイ、Release は、それぞれ `confirm` かホストの機能で中身に結んだ確認を取る。数の行のラベル `Exit gate` も同じ語 |
| deploy | デプロイ | 配備 | Exit gate が待つ操作の一つ（push、公開、デプロイ、Release）。AI-DLC の「AI が監視するデプロイ」も同じ語 |
| Sentinel / Sentinels（contract のキー） | Sentinel / Sentinels | センチネル | 英字のまま書く。直した発見ごとに足す普通のテストで、Field record の形を写し、言葉は作り物にする。Sentinels の行が置き場を名指しし、どの Turn gate も走らせる。Mechanical を決める |
| Field record | Field record |  | 英字のまま書く。本物の使用が残すもので、リードだけが読み、Card には写さない。contract が置き場と日数を名指しする。数の行の `記録`（Records）とも、一般の動詞の「記録する」とも別 |
| Delivery | Delivery | デリバリー | 英字のまま書く。Turn gate を通った版を contract の命令で人間に届けること。許諾の内の Delivery は手元で終わり、Rollback で戻せるものに限る。地の文では「届ける」「届く」と書いてよい（deliver の行）。便りの「届いた」（mail delivered）とは別 |
| Rollback | Rollback | ロールバック | 英字のまま書く。人間が「戻して」と言ったときに 1 つ前の版を数秒で戻す contract の命令。保存点（snapshot）とも、ゲートの `restore`（戻す）とも、push しない Close の報告の戻す先のコミットとも別。数の行の `Rollback` も同じ語 |
| Watch points | Watch points |  | 英字のまま書く。版ごとの Card のコメントに載せる、人間が見るところ（3 つまで、5 分で済む量） |
| Verdict | Verdict | 評決 | 英字のまま書く。人間が版に返す一言（OK、NG、待ち）。OK は Card を閉じるが、Exit gate を承認しない。ゲートの `hook` の判定（allow と deny）とも、モデルの判定とも別 |
| Essential / Mechanical | Essential / Mechanical |  | 英字のまま書く。Essential は本物の使用でしか分からない不具合で、人間が最初に見つけ、Verdict と Field record が決める。Mechanical は手順で見つかる穴で、Sentinel が決める。形容詞の mechanical（機械的な）とは別 |
| Turn contract / `## Turn` | Turn contract / `## Turn` |  | 英字のまま書く。ノートの `## Turn` の節で、`/draft` が書いて人間が承認し、Turn のリードは書き換えない。キー（Card、Field record、Delivery、Rollback、Turn gate、Background gate、Release gate、Labels、Sentinels、Rulings、Grant）も英字のまま。DbC や Direction の文脈の contract（契約）とは別 |
| Turn grant | Turn の許諾 |  | Turn は英字のまま、grant は「許諾」の行に従う。ゲートが Turn contract から準備し、Turn を開くときに 1 回だけ尋ねる。範囲は Grant の行のパス、命令の種類は `build`、`test`、`check`、`snapshot`、`commit`、`card`、`deliver`、`rollback`、期限は 1〜7 日。許諾を尋ねた会話には Run が始まる前から効き、Run のリードとメンバー（runner のワーカーを含む）、およびこれらの会話の子エージェントにも効く。Card の操作、Delivery、Rollback を行えるのは Run の現在のリードだけ |
| Rolling close | Rolling close |  | 英字のまま書く。Card が閉じるたびに裏で Sentinel を足し、Reflect を行い、手元にコミットして閉じ続けること。Close 段階（Close の行）とは別 |
| Away run | Away run |  | 英字のまま書く。人間が指した Card か Away のラベルの付いた Card を、人間のいないあいだに直して 1 つの版で返すこと。そのあいだは何も尋ねない |
| Impact review | Impact review | インパクトレビュー、影響レビュー、影響の確認 | 英字のまま書く。Turn gate を通って届いた版ごとに、その版を作っていない別のモデルが読み取り専用で、前に届けた版のコミットからこの版のコミットまでの変更を読み、「変えるつもりのなかった何が壊れうるか」の 1 つの問いに答えること。別のモデルはもう一方のホストのモデルで、その CLI が無いかモデルを走らせられないときはリード自身のホストが行い、報告にそう書く。Delivery を待たせず、所見は数分でリードに届く。何も決めず、決めるのはテスト。Stage の確かめる役も同じ問いに答える。review を「確認」と訳さない（「確認」は Git の確認の語）。エージェントのレビューとも別。数の行のラベル `Impact review`（英語で `Impact reviews`）も同じ語 |
| Ruling / Rulings（contract のキー） | Ruling / Rulings | ルーリング、裁定 | 英字のまま書く。2 通りに読める振る舞いを書いた表と、マスごとに、振る舞いがそこから外れると落ちる普通のテスト。Turn contract の Rulings の行（省ける）が置き場を名指しする。Impact review は Ruling に照らし、直前の版だけには照らさないので、Ruling に沿った変更は前の版と違っても回帰ではない。既存の Experience の文を変える Ruling は作る前に Choose の Card にする。境目（境目の行）の Ruling は、どちら向きに外れてよいか（人間が失うものの小さい側）を名指しし、落ちるテストは守る側のマスだけに置き、外れてよい側のマスには「回帰ではない」と書く。Turn contract（ノートの `## Turn` の節）とも、DbC や Direction の文脈の契約（contract）とも別であり、「契約」とは書かない。テストのための仕組みは作り込まない |
| Reversal | Reversal | リバーサル、逆転 | 英字のまま書く。続く 2 回の Impact review が同じところを逆の向きに指すこと。ゲートは、前の版の Impact review で本当と記録して直した所見を戻す向きの所見のうち、本当と記録したものだけを数える。Ruling が欠けている印であり、リードは 3 回目の直しに進まず、Ruling とマスごとのテストを書いてから 1 回で直す。同じ Card で NG が 2 回続いたときの決まりと同じ形。境目の Reversal では値を探して行き来せず、両向きを Field の 1 枚の Card に並べて Ruling を書く。Ruling が外れてよいとした向きの所見は回帰ではなく、本当とは記録せず、Reversal にも数えない。確かめる役が規則の意味を反転させること（敵対的な確かめ）とは別。数の行の `Reversal` も同じ語 |
| version（Turn の） | 版 |  | Turn が人間に届ける小さな変更の単位。`x.y.z` の番号を持ち、通常は 1 つずつ手元のコミットになる。コミットの `hook` があるときは、通常の Git の確認でコミットと push をまとめて承認するまで保存点のまま残す。`Turn` の行の「版」も同じ語。公開版（edition）、製品の版（Claude Code の版）、多言語のドキュメントの版、骨子の「短い版」とは文脈で区別する |
| finding | 発見 |  | 人間が使って見つけたこと。数分で Card になる。「発見されたパターン」のような一般の語と同じ。Impact review や確かめる役が示すものは「所見」と書き、発見とは書かない（所見の行） |
| symptom | 症状 |  | Card は症状ごとに 1 枚。「直した症状がまた出たか」 |
| made-up（名前と数が） | 作り物 |  | Card の証拠、Sentinel の言葉、例の名前と数。Field record の本文と名前の代わりに使う。「例（作り物）」 |
| real use | 本物の使用 |  | 人間が成果物を本当に使うことで、Field record を残す。「本物で使っている最中」。実走（モデルを走らせること）とも実機確認とも別 |
| edge cases | 端の場合 |  | Lead's call が決めるもの。境界（boundary）とは別の語 |
| finding（Impact review の） | 所見 |  | Impact review や確かめる役が示す、変えるつもりのなかったところが壊れうること。場所、壊れる前の振る舞い、人間がすることと見るもの、確かさ（コードで確かめた / あり得る）、いちばん小さい直し、ふつうの使い方で起きるか、データを失うかを持つ。リードは所見ごとに本当か、直したか残したかを記録する（数の行の `本当`、`直した`、`残した`、英語で `true`、`fixed`、`kept`）。人間が使って見つけた発見とは別であり、人間の発見は振り分けず、取り下げない |
| regression / regressions per fix | 回帰 / 直し 1 件あたりの回帰 |  | 直しが前にできていたことを壊すこと。基準に照らして決め、直前の版との違いだけでは回帰としない。直し 1 件あたりの回帰は、本当の所見の数を Impact review を受けた版が届けた Card の数で割ったもの。所見の総数は変更の量で増えるので、直しが収まっているかは直し 1 件あたりの回帰と Reversal で見る |
| ordinary use / rare case | ふつうの使い方 / まれな場合 |  | Impact review の所見の振り分け。ふつうの使い方で起きる所見は落ちるテストで本当と確かめてから直し、まれな場合の所見はデータを失うものも Field のラベルの Card に残して Field record で見張る。Field record に現れたら人間が見つけたものとして数え、Ruling を書いてから直す。境目の食い違いの中では境目の Ruling がこの振り分けより先に立ち、守る側の所見はまれでも直し、外れてよい側の所見はふつうの使い方で起きても Card に残す。普通のテスト（plain test）の「普通」とは別の語 |
| threshold（1 つの値の境目） | 境目 | しきい値、閾値 | 一般の語で、Turn の名前ではない。声として数える音の大きさ、待つ時間、件数のように、上げても下げても逆向きに何かが壊れる 1 つの値。正しい値が無いので、Ruling はどちら向きに外れてよいかを名指しする。the side to err toward は「外れてよい向き」（「外れてよい側」とも）、the protected side は「守る側」と書く。使用とコードの境目（where use meets code、border）も一般の語として同じ字を使う |
| standard（直しの正しさを決める、書いたもの） | 基準 |  | Experience、Binding Decisions、Sentinel、Ruling。直しは基準に向けて行い、前の版に向けては行わない。Impact review も確かめる役もこれに照らし、直前の版だけには照らさない。「採用の基準」（§5 の criteria）は一般の語 |
| break（人間がいる） | 切れ目 |  | 人間がそこにいて仕事が区切れるところ（Verdict を返した直後、人間が「送って」と言ったとき）。Exit gate はここで 1 回尋ねる。「仕事の切れ目」（割り込みの研究）も同じ語 |
| Tool-Assisted Option（短い文書の末尾のラベル） | ツール支援の選択肢 |  | §7 の見出し「選択肢4: ツールの支援」はそのまま |
| stream / streaming | 書きながら伸びる / ストリーミング |  | 例文の中では状況に合わせる |
| Distributed Cognition | 分散認知 |  | 見出しでは英語を添える |
| tacit knowledge / explicit knowledge | 暗黙知 / 形式知 |  |  |
| functional equivalence | 機能的等価 |  |  |
| bounded rationality / satisficing | 限定合理性 / 満足化 |  |  |
| Cognitive Foundations（§1 の見出し） | 認知の基盤 | 認知科学的基盤 | 本文は哲学も含む |
| Nonaka's SECI model | 野中の SECI モデル |  | 文献欄は Nonaka & Takeuchi のまま |
| Human-AI / Human-LLM | 人間と AI / 人間と LLM |  |  |
| bolted on / organic | 後付け / 有機的 |  |  |
| spent（Direction が） | 使い終えた |  |  |
| wrong turns | 誤った道筋 |  |  |
| high-signal tokens | 信号の濃いトークン |  |  |
| role fluidity | 役割の流動性 |  |  |
| co-thinker | 共に考える者 |  |  |
| persist / persistence | 永続させる / 永続化 |  | 表の見出し Persistence は「永続性」 |
| endorse | 承認する |  |  |
| units of work | 作業単位 |  |  |
| sprint / bolt / epic | スプリント / ボルト / エピック |  |  |
| mob elaboration / mob construction | モブエラボレーション / モブコンストラクション |  |  |
| runtime table（protocol の） | 実行環境の対応表 |  | 旧構造の語。現在は Mapping（対応表） |
| Mapping（実装の節） | 対応表 |  | ツールと関心事の対応を書く節。ツールの名前は `hosts/` の実装にだけ現れる |
| vibe coding | vibe coding |  | 英字のまま |
| deliverables | 成果物 |  | artifact と同じ語でよい |
| runtime（実行時の意味。runtime checks） | 実行時 |  | Claude Code や Codex を指す runtime は「実行環境」 |
| design policy | 設計方針 |  | principle の「原則」とは別の語 |
| design philosophy | 設計哲学 | 設計思想 |  |
| fallback | 代替手順 |  |  |
| embody / manifested | 体現する / 具現化された |  |  |
| lasting checks | 長く残る検査 |  |  |
| approved picks | 承認された選択 |  |  |
| STOP semantics | STOP の意味論 |  |  |
| Changelog / Follow-up / Initial version | 変更履歴 / 追補 / 初版 |  |  |
| README-as-design Alternative（§5 の見出し） | README-as-design という代替 |  |  |
| static / dynamic（ADR の比較） | 静的 / 動的 |  |  |
| workflow | ワークフロー |  |  |
| source（Binding Decision の出どころ） | 出どころ | 出典 | 表の見出し Source は英字のまま |
| framework（枠組みの意味） | 枠組み |  | Next.js のような framework は「フレームワーク」 |
| Entry Condition / Exit Condition | 開始条件 / 終了条件 |  |  |
| public surface | 外部に公開する面 |  |  |
| rules of thumb | 経験則 |  |  |
| merge / integration | 統合 |  |  |
| alignment | 整合 |  | terminology alignment は「用語の統一」 |
| Example N | 例N |  | 見出しも本文も |
| where / wherever（場所の意味） | ところ | 所では | 「所では」「所だけ」とは書かない |

## 決定（2026-10-18）

1. gate の訳は「ゲート」に統一する（STOP ゲート、人間のゲート、ゲートの hook）。design.md を含めて例外は設けない。
2. モデルに載っている内容としての context は「コンテキスト」、一般の意味だけ「文脈」とする。
3. 見出しは固有名詞と節の名前を除いて日本語に訳す。
