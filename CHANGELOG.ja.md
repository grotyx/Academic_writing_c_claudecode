# 変更履歴

### v1.11.27 (261216)

- 1 行インストールの Windows 版を実機で検証した。README とマニュアルの「未検証」を削除し、Windows は通常の(管理者ではない)PowerShell で実行すると記載した。

### v1.11.26 (261212)

- WORKFLOW.md の plan-first 規則を理由とともに一度だけ記す。Rule 7・8 は同じ要求を 3〜4 回（「반드시」「NEVER」「拒否」）繰り返していたが、理由を含む一文にした（結果を見てから選んだ分析は事前計画として報告できず、計画前に書いた文はほとんど書き直しになる）。大文字だけの強調「MUST FOLLOW」「MANDATORY」「3 rounds CRITICAL」「ALWAYS」は通常の文に変えた。引用の誠実性とゲートの規則、STOP 表は変えていない。

### v1.11.25 (261212)

- 4 つの「Dr.」ペルソナ（Researcher A、Researcher B、Statistician、Editor）を `docs/expert_roles.md` のレビュー観点（lens）に変えた。臨床・方法・統計・編集の 4 つのチェックリストに、何を確認しどの問いに答えるかだけを記し、作られた経験年数やロールプレイは除いた。編集の観点の文長・態・hedging は固定ルールではなく、測定されたセクションカードに従う。執筆したモデルが適用した観点は自己レビューであり、独立レビューではない。WORKFLOW.md、overview、セクションのひな形、統計ガイドもそろえた。
- `init --refresh-rules` は複数のファイルを残すとき複数形（"them"）で案内する。

### v1.11.24 (261212)

- v1.11.22-v1.11.23 のレビューによる修正。論文の未編集の `GEMINI.md` は `AGENTS.md` があるときだけ削除するので、Antigravity 用の規則がなくなる論文はない。ロックされたファイルは次回に再試行し、ほかの更新の通知は隠さない。削除したファイルに `.bak` があるという誤った案内を直した。
- ガイド・テンプレート・drafting protocol のモデル推奨（「Opus 推奨」「Plan は Opus、執筆は Sonnet」）を削除し、Rule 11（能力で選ぶ）と Rule 9（別会社の verifier を優先）を指すようにした。規則ファイルは Gemini CLI ではなく Antigravity と記す。変更したガイドは自身のバージョンを上げた。

### v1.11.23 (261212)

- `GEMINI.md` を廃止した。Antigravity は `AGENTS.md` を読む。`manuwright init` はもう作らず、規則の更新（update、セッション開始、`init --refresh-rules`）は ManuWright が作ったまま編集されていない論文のコピーを削除する。編集したコピーは残す。エンジンリポジトリの `GEMINI.md` も削除した。
- 規則ファイルを短くした。`AGENTS.md` は原稿ワークフローを書き直さず `WORKFLOW.md` を指す。Rule 9 のフック段落はフックが何を強制するかだけを記し、詳細は `docs/harness_guide.md` に任せる。Rule 4 の TodoWrite の案内を削除した。

### v1.11.22 (261212)

- medical-kag MCP をワークフローから外した。`docs/medical_kag_protocol.md` を削除し、`/suggest-citation`・`/verify-claims`・`/cite-stance`・`/evidence-table` と `docs/citation_assist_protocol.md` は `knowledge/evidence.md` と、接続されていれば Obsidian ライブラリ（RefWright、`rag-obsidian`）を読む。Rule 1 と STOP 表はライブラリと `manuwright evidence import-obsidian` を案内する。
- エンジンのリリース規則（文書、バージョン、CHANGELOG、commit・push）を `WORKFLOW.md` Rule 12 から `CLAUDE.md` の "Working on the engine" に移した。論文フォルダのエージェントは `manuwright rules` でこの規則を受け取らなくなった。`AGENTS.md` はそこを指す。`GEMINI.md` は Antigravity が独立 verifier になれると記し、Phase 2・3 のモデル推奨を削除した。

### v1.11.21 (261209)

- 保管庫のパスに韓国語などの合成文字(`OneDrive-개인` など)があると、`manuwright check` が接続済みの Obsidian ライブラリを未接続と報告していた問題を修正。macOS は保管庫を NFD で、エージェントは NFC で保存する。パスは NFC にそろえて比較する。

### v1.11.20 (261209)

- 1 つのフォルダに複数の論文(論文ごとに `project.<論文>.json`、ファイルは `drafts/<論文>/`・`data/<論文>/`・`results/<論文>/` …): 論文のサブフォルダ内では `--project` なしでその論文の設定を見つけ、上位フォルダでは設定ファイルの一覧を示す。`gate --cross-check numbers` は検査するファイルの設定(免除一覧、`results`)を読む。その論文の Methods・Results の検証には `data/<論文>/py/*.py` と環境記録も送る。

### v1.11.19 (261209)

- `project.json` のないフォルダ(テンプレートをコピーして使っていた以前の論文)で `manuwright init --refresh-rules` が新しい論文を作っていた問題(project.json、空の原稿計画、.gitignore、GEMINI.md の作成)を修正。今は何も変えず、移行ガイドを案内する。

### v1.11.18 (261209)

3 回目のエンドツーエンド試験(v1.11.17、執筆 Claude Sonnet、検証 Codex gpt-6.1-terra と Antigravity gemini-4-neon-low)で見つかった修正。
- `manuwright build --draft` コマンドでも書いたセクションだけでプレビューを作る(v1.11.17 は関数だけを直していた)。
- ライブラリから取り込んだ項目は PubMed のイニシャルをそのまま保つ(`Chin B` ではなく `Chin BZ`)。Source Status は人が全文を読むまで abstract-only のままだと記す。
- ゲートの `round` は修正・再検証の回数(0 = 最初の判定)。2 を超えると `verify` も `manuwright gate` と同じく不合格にする。著者自身の `author_decision:` があれば例外。
- `gate --cross-check numbers` は論文の `numeric_exemptions`・`numeric_allow` を適用し、`verify` と判定が食い違わない。
- チェックリストに BLOCKED 項目(研究費など著者の情報)だけが残る場合は FAIL ではなく BLOCKED になり、残る項目を名前付きで示す。
- `critical-review --role verifier --out` が台帳にそのまま貼れる `gate_entry.md` を作る。Methods・Results の検証には `data/py/*.py` と `data/environment.lock.txt` も送る。検証者への指示: 引用論文の数値は evidence.md と照合し、引用論文自身の用語は指摘しない。
- 数値チェックは時点の表現("at 12 months"、表見出し `| 12 months |`)と尺度の範囲("VAS, 0 to 10")を結果ではなくラベルとみなす。
- `manuwright target --journal` は雑誌名("The Spine Journal")を受け付ける。`check_abstract` は表を含む drafts フォルダを受け付ける。`bind --help` は手動対応付けの形式を示し、`run` のヘルプはスクリプトが論文内のファイルである必要を説明する。

### v1.11.17 (261209)

v1.11.14-v1.11.16 のコードレビューで見つかった修正。
- `manuwright approve` が Phase 3 計画ゲートを古くしない: Markdown ファイルのゲートハッシュから承認行全体(チェック、承認者・時刻、追加された行)と末尾の空行を除く。以前の台帳の単純ハッシュも、ファイルが変わっていなければ一致する。
- revision での `build --draft` もプレビュー表示を保ち(`_DRAFT_REV1_YYMMDD`)、書いたセクションだけで作る。
- `[AUTHOR TO SUPPLY]` などの `[AUTHOR ...]` プレースホルダーは `manuscript_lint` で未解決プレースホルダーになる(検証者プロンプトの約束どおり)。
- 表はあるがセクション未執筆の草稿 `verify` は `crossrefs` を FAIL ではなく BLOCKED にする。
- Constraint verifier にエンジン既定ではなく論文の用語登録簿(`project.json` `terminology`、なければ `Style/terminology.md`)を送る。
- `citations`・`abbreviations`・`crossrefs`・`coverage` は一つのフォルダ規則(`harness.paths.section_files`)を使う: リンクは飛ばし、番号付きセクションのないフォルダ(複数論文の `drafts/`)は黙って通らず使用エラーになる。
- `gates` チェックはプロジェクトが宣言したファイルだけを判定し、台帳のパスを一つのキーで比べ、`review/<paper>/gates/` も読む。
- `bind` は一つのセルに単独である数値を、複合セルの一部より先に結び付ける。

### v1.11.16 (261209)

一行インストールの最後にライブラリキーの手順を案内する: ライブラリ検索・要約には Obsidian 設定 > RefWright > API key に OpenRouter キーが必要(なければ文献の追加・引用はできるが検索インデックスは作られない)。2 回目のエンドツーエンド試験でこの問題に当たった。

### v1.11.15 (261209)

2 回目のエンドツーエンド試験(一行インストール、Obsidian に新しい RefWright ライブラリ、ライブラリのツールで文献、続いて共著者向け DOCX まで)で見つかった問題を修正。`evidence import-obsidian` は要約が PMC 全文と PubMed 抄録のどちらから作られたかを記し、「全文は未確認」という定型文の代わりに Claim Strength と Limitations を TODO として残す(検証者がその文を根拠不足と読んだ)。`manuwright check` はライブラリに接続されていないエージェントだけを示す。`p_raw`、`p_value_holm`、`pvalue_adj`、`P (Holm)` のような結果列も p 値列とみなす。`manuwright citations`・`coverage` は drafts フォルダを受け付ける。`doctor` は `agy` を表示する。Verifier には、著者だけが記入できるプレースホルダー(`[AUTHOR TO SUPPLY]`: 氏名・所属・研究費)は判定理由でなく、原稿が事後・計画外と明記した解析は constraint 違反でない(数値は引き続き検査)と伝える。

### v1.11.14 (261209)

エンドツーエンド試験(一行インストール後、合成コホート論文を文献検索から DOCX まで。執筆は Claude Code、検証は Codex・Antigravity)で見つかった問題を修正。`manuwright verify` がゲート台帳を読む: いずれかの成果物の最新記録が PASS でない、または PASS 後にファイルが変わった場合は `gates` FAIL(以前は FAIL ゲート 7 件の原稿が PASS になった)。draft プロファイルは未執筆セクションのある論文も検査し(計画、表)、欠けているセクションを示す。計画ゲート(`drafts/draft_plan.md` への `critical-review --role verifier`)は引用 Verifier のみを実行し、すべての Verifier に未執筆セクション・承認記録・Step 0・以前のゲート記録は判定理由でないと伝える。形式の合わない回答は `<model>.unusable.md` として残す。ゲートのハッシュは計画の承認チェックを無視し、ゲート後の承認で記録が古くならない。新コマンド `manuwright build --draft`(共著者向けプレビュー、`_DRAFT_` ファイル、投稿用ではない)と `manuwright target --journal <id>`。`manuwright bind` は `平均 (SD)` セルの各数値を結び付ける。チェックリスト項目に FAIL・BLOCKED を記録できる(無効ではなく未充足として表示)。`abbreviations`・`crossrefs` はフォルダを受け付け、構造化抄録の見出しを略語とみなさない。用語レジストリは "equivalence trial"、"non-inferiority trial"、"equivalent" を一律に禁止しない。`manuwright init` は用語レジストリとゲート台帳テンプレートを論文フォルダにコピーし、論文フォルダのエージェント規則は `python -m harness` ではなく `manuwright` コマンドを案内する。プロンプトフックはバックグラウンドタスクの通知に反応しない。

### v1.11.13 (261209)

ワンライン・インストールが契約中の AI を尋ねる(1 Claude、2 ChatGPT、3 Google Gemini、複数可、Enter = Claude、それ以外の答えは聞き直す)。選んだものだけを入れ(Claude Code、Codex、Antigravity `agy` の公式インストーラー)、VS Code 拡張とログイン案内もそれだけを示す。更新・接続・点検も選んだツールだけに行う(`--only`)ので、残っている古いエージェントがインストールを止めない。Codex は `~/.local` に入れ、Windows は Claude Code を選ばなければ Git を飛ばす。独立レビューは設定不要:レビュアーを選ばなければ、このコンピューターのサブスクリプション CLI のうち執筆モデルのもの以外がレビューし、既定モデルは Codex `gpt-6.2-sol`、Antigravity `gemini-4-neon-high`。CLI が一つだけなら同じ CLI の二つ目のモデル(`gpt-6.2-astra`、`gemini-4-carbon-high`)が加わる。同じ会社のレビュアーは `run.json` に記録される。`critical-review --role verifier` は `verifier_prompt_templates.md` の四つのゲート Verifier をそのモデルで実行する。Claude が書き、Codex や Antigravity が検証する(Rule 9、`verification_protocol.md` §4、Draft ゲートのみ)。誰も選んでいないレビュアーは名前を示して著者の `--yes` を待つ。`--writer` で執筆側を伝え、レビュアーの会社はモデル名で判断する。verifier は計画・解析計画・根拠・結果 CSV がなければ始めず、プロジェクト規則は自ら添付し、四つの判定がそろわない回答は失敗とみなす。Windows ではレビュー CLI をフルパス(npm `.cmd`)で呼び、Antigravity はプロンプトをファイルから読む(コマンドライン長の制限)。`check --setup` は VS Code 自身の拡張一覧を読み、対象エージェントの拡張を確認する。Antigravity のライブラリ登録は有効でこの vault を指すときだけ接続とみなす。

### v1.11.12 (261209)

一部のツールが既に入っているコンピューターでのワンライン・インストール。Node.js が 18 より古い場合(RefWright のライブラリ bridge が動かない)、既存のものはそのまま残して新しいものを別に入れ、MCP 登録はそちらを優先する(`manuwright obsidian connect` と RefWright 0.11.11 の接続ボタン)。インストーラーより新しい ManuWright はダウングレードせずそのまま残す。

### v1.11.11 (261208)

初めての人向けの 1 行インストール。`install/install.sh`(macOS、空のホームフォルダーで最初から最後まで検証)と `install/install.ps1`(Windows、実機では未実行)が uv、Node.js、Claude Code、ManuWright、VS Code と Claude Code 拡張、Obsidian と RefWright(新しいライブラリ vault、MCP オン)を入れて接続し、最初の論文フォルダーを VS Code で開く。macOS は管理者パスワード不要、再実行しても安全。エンジン: `obsidian install --new-vault PATH --email ADDR`、MCP bridge ファイルができる前でもプラグインを認識、登録は `node` の絶対パスを使い古い登録を修復、プラグインはリリースの直接リンクから取得(GitHub API の回数制限なし)、`check --setup`、ログインシェルなしで起動したエージェントでも hook が `manuwright` を見つける。

### v1.11.10 (261208)

修正: リリース直後の `manuwright update`。v1.11.9 の `--refresh-package manuwright` では不十分だった(PyPI のパッケージ索引は JSON API より数分遅れることがある)。uv を `--refresh` で実行し、それでも PyPI からのインストールが失敗すれば同じリリースを git タグからインストールする。

### v1.11.9 (261208)

ワークショップのリハーサルで見つけた追加の修正。

- 回答書を伏せた再査読: 原稿にすでにある文を指す回答(「Results に報告済み、修正なし」)も通過できる。パケットの `original/` に今回の修正で変わらなかったセクションも入り、根拠を `original/05_results.md: "..."` として引用できる。修正版があるセクションは従来どおり `revised/` から引用する。
- リリース直後の `manuwright update` が "no version of manuwright==X.Y.Z" で失敗しない。uv が manuwright のパッケージ索引キャッシュを読み直す。

### v1.11.8 (261208)

ワークショップの実習論文を `init` から revision までリハーサルして見つけた修正。

- `manuwright init` で作った論文で `verify --profile draft` が "No such file or directory: review/result_bindings.json" により BLOCKED にならない。`manuwright bind --write` で作るまで `result_bindings` は draft プロファイルで NOT_APPLICABLE、他のプロファイルで BLOCKED となり、そのコマンドを示す。
- `manuwright abstract <本文>` はエンジンのファイルではなく論文の抄録(project.json の `abstract`、なければ `drafts/02_abstract.md`)を検査する。
- `manuwright abbreviations` は `[EVID:id]` タグの `EVID` を未定義の略語として報告しない。
- `manuwright disclose` は AI 使用記録に `disclosure` がまだなくても提案を表示する(提案がその欄を埋めるため)。`--check` はその記録を引き続き失敗とする。
- Codex で "hook returned invalid user prompt submit JSON output" が出なくなった。プロンプトごとの学術モードの案内が `[` ではなく通常の文字で始まる。

### v1.11.7 (261207)

修正: 新しい論文フォルダで `manuwright status` が BLOCKED("declared artifacts are missing")で終わらなくなった。まだ書いていないセクションを `missing_artifacts` として表示し、欠けたファイルがないときだけ依存ファイルのハッシュを出す。`verify`・`packet`・`build` は未作成のセクションがある manifest を引き続き拒否する。Obsidian プラグインを現在の名前 RefWright で呼ぶ(`--help`、`obsidian` のメッセージ、マニュアル、harness guide、README。README には旧名 Academic Paper Citation Manager を併記)。

### v1.11.6 (261207)

ドキュメント: `docs/harness_guide.md` のバージョン別の記録段落を、トピック別の現行ルール "Rules the checks apply"(パスとリンク、計画先行フック、計画と承認、数値、結果の結び付け、引用、改訂の主張、ゲート台帳、ブラインドレビュー、state、ビルド、文体ツール、ライブラリ、リリース)に置き換え、セクション見出しからバージョン番号を外した。`CLAUDE.md` に参照先の一覧とエンジン作業のルールを追加。`docs/workflow_reference.md` のフォルダ構成にマニュアルと harness guide を追加。

### v1.11.5 (261207)

ドキュメント: ユーザーマニュアル(英・韓)の 8 節に単独チェック(`crossrefs`, `abbreviations`, `abstract`, `coverage`, `response-coverage`, `extract-claims`, `evidence-table`)をまとめ、トラブルシューティングに "passes through a link; use the file itself" の意味と対処を追加。

### v1.11.4 (261207)

v1.10.16〜v1.11.3 のクラウドレビューによる修正。

- 計画先行フック: project.json・WORKFLOW.md のない論文も、上位フォルダや `drafts/` で開いたセッションで引き続きブロックする(`data/`・`drafts/` を持つフォルダを論文とみなす)。`00_cover_letter.md` と日付付きメモ(`20240501_meeting.md`)はセクションではない。
- ゲート: 空行だけで区切ったブロックが `phase` の重複で FAIL しない。回答書を `artifact:` だけに書いた改訂ゲートが `revision_claims` のクロスチェックを再び通る。
- `manuwright bind` は `source.file` を `./results/x.csv` や `\` で書いた手書きの結び付けを保持する。
- 論文フォルダを移動・改名しても解析環境をそのまま使える(記録されたフォルダに別の論文があるときだけ拒否)。
- 計画書: 韓国語テンプレートの案内文は文字どおりにだけ照合する。`[주요 비교: A vs B]` のような記入済みの括弧はプレースホルダーではない。
- `revision-claims` は論文外やリンク先のセクションを traceback ではなく FAIL として報告する。補助 import が呼び出しごとに `sys.path` を増やさない。`revision_numbers` を一本化。

### v1.11.3 (261206)

パス統合の第2段階。今後の規則: 論文(またはライブラリ)内でツールが書く・検査するパスにリンクがあれば、場合ごとに辿らず「実ファイルを置いてください」として拒否する。

- `manuwright init` はリンク経由で書かない。`manuwright env` はリンクされた `data/` 経由で `requirements.txt`・`environment.lock.txt` を書かない。
- ライブラリ: Word テンプレートをリンクされた `templates/` にコピーしない。`library writing add|import` はリンク経由で書かず、リンクされた元ファイルを飛ばす。新しい論文はリンクされた `Style/terminology.md` を登録しない。
- Obsidian 取り込みはリンクされたノートを飛ばす。`check_style` は論文内だけで `style_spec.md` を探す。ライブラリ同期は論文内のファイルのみを review・signoff 記録とみなす。
- `compile_response_docx.py` は論文の `output/[paper2/]revision/REVn/` に書く。`build` は `Revision/rev1/` でも `_REVn_` を付ける。`track-changes --project custom.json` はそのマニフェストを読む。
- `init` はリンク先のシステムフォルダ(macOS `/etc` -> `/private/etc`)も認識。フォルダ検査は `.MD` も読む。

### v1.11.2 (261206)

v1.11.1 に対する Codex Sol 6.2、Gemini 4 Neon の再レビュー指摘を修正した。

- パス: リンク・ファイル・存在しないフォルダの後の `..`(`a/link/../x.md`)はどこでもリンクとして扱う。Python 3.13 以降でもリンクループはエラー。作業フォルダの `..` を保持。macOS で大文字小文字が異なる論文フォルダも同じ論文。Windows ジャンクションはすべての検査でリンク。
- 改訂: 回次のない回答書は最新の回次を見る。`section:` のファイル名は回答書の回次フォルダから探す。`drafts/paper2/revision/` の回答書は `drafts/paper2/` を使う。相対 `section:` は論文より上を探さない。リンク経由のセクションは拒否。改訂検査・`revision_scope`・スナップショットはリンクされた drafts・revision フォルダを検査前に解決しない。ゲートの `revision_claims` 再検証も `Drafts/` を見つける。
- スナップショット: 改訂検査が読むすべての drafts フォルダの全改訂フォルダをハッシュする。
- マニフェスト: `\` やリンクで書いた図の来歴ファイルの位置も状態ファイルにできない。
- 計画: `approve`・`record-approval` はリンク(経由)の計画を拒否。計画優先フックは `manuwright run` と同様に論文直下の `data/` のスクリプトのみを対象とする。リンクループはクラッシュせずエラーとして報告。
- ブラインド再査読: 再生成が失敗しても以前のパケットはそのまま残る。`check` はリンクされたパケットフォルダを拒否。
- 編集 lint はリンクされたセクションを書かれたセクションと論文として読む。`journal fit` は `\` パスを読み、リンクされた `drafts/` の表を数えない。

### v1.11.1 (261206)

v1.11.0 に対する Codex Sol 6.2、Gemini 4 Neon のレビュー指摘を修正した。

- インストール版で `manuwright init --refresh-rules` が `No module named 'harness'` で止まる問題を修正。
- パス:リンクの後の `..` を OS と同じようにたどる(計画優先フック、`manuwright run`、バインディング、ブラインドパケットが見落とすことがあった)。書かれた場所と別の所へ行く `..` を含むマニフェストのパスはエラー。リンクループはエラー。論文フォルダー自体の別名は論文とみなす。`C:/`、`//server/share/` を保持。大文字小文字だけ違う重複とリンクされた drafts フォルダーは改訂ファイルでエラー。同じ内容の `.bak` は書き直さず残す。Windows のジャンクションもリンクと同様に飛ばす。
- 計画:フックと `manuwright run` が同じ計画規則を使う。名前を変えたマニフェストの計画が、論文自体のスクリプトで `data/analysis_plan.md` の代わりになる。`data/paper2/data/x.py` は paper2 の計画を使う。project.json がなければ作業フォルダーが論文の範囲。リンク経由の計画や計画フォルダーはどちらも拒否。`\` で書いた計画名も読む。
- strict 文体モードと編集 lint はリンクの実際の対象と論文自体の `drafts/` のみを判定。
- 改訂:`drafts/revision/` の回答書は `drafts/` を基準にする。回次付きファイルを回答書横の古い写しより優先。`section:` は `\` と大文字小文字を受け付け、リンクは拒否。改訂した図にも回答書が必要。回次のない回答書はすべての改訂フォルダーをスナップショットに入れる。
- マニフェスト:状態ファイルを参考文献メタデータや図の出所記録が書かれる場所に置けない。リンクされたフォルダーの先のファイルは両方の名前で記録。`harness packet` は宣言されたリンクを省略ソースとして示さない。
- ブラインド再査読:すべての入力を読んでから消す。以前のパケットが作ったファイルだけを消す。`check` はリンクやリンクされた `packet.json` を止まらずに FAIL と報告する。

### v1.11.0 (261206)

v1.10.19 のコード全体を対象にしたパス監査(Codex Sol 6.2、Gemini 4 Neon)を受け、すべてのパス規則を一つのモジュールにまとめた。4 回のレビューで、同じ規則の複数のコピーごとに似たバグが繰り返し見つかっていた。

- 新しい `harness/paths.py`:フック、ハーネス、チェッカー、CLI が共用する。書かれたパスの表記を統一し、指定された位置と実際の位置を求め、論文フォルダー以下の位置を大文字小文字を問わず判定する。ファイルは途中にリンクのない論文内のものに限る。改訂フォルダーとセクションファイルは大文字小文字を問わず探し、リンクならエラー。拡張子を問わず通常ファイルのみ。バックアップはリンクをたどらない。
- 計画優先フックと `manuwright run`:書かれたパスと実際のパスの両方を判定する。論文フォルダー以下のフォルダーのみを見る(`~/data/` 配下の論文は data/ ではない)。`Drafts/`、`DATA/`、`.MD` も認識。`run` はフックと同じくスクリプト横の計画を使う。
- 改訂:改訂成果物を宣言パスと実パスで判定(`./`、リンク、大文字小文字)。サブ論文のファイルはその論文フォルダーと比較。論文より上の drafts・revision フォルダーは無視。回次のない回答書はディスク上の最新改訂と比較。
- スナップショットのキーはどの OS でも `/`(Windows で以前に記録したレビューは一度だけ古いと判定される)。`.CSV`/`.MD` を含み、宣言されたリンクは両方の名前を記録。状態ファイルはどの入力とも重ならない。
- 計画、承認領収書、参考文献メタデータ、図の出所記録はリンク経由で読まない。`abstract` は検証済みマニフェストの `numeric_allow` を使う。`numeric_allow` とゲート台帳は `\` と `..` の表記を受け付ける。バインディングは途中のリンクも拒否。
- ブラインド再査読:パケット内のリンクを拒否し、以前の回答書を原文基準にせず、自分で作っていないフォルダーは消さない。`/tmp` と `/private/tmp` は同じフォルダー。
- 書き込み:`.bak`(バインディング、ジャーナル一覧)はリンクをたどらない。`style edits --apply` はリンクされたライブラリ用語集に書かない。`journal fit` はリンクされたセクションを外部レビュアーのパケットに入れない。

### v1.10.19 (261206)

v1.10.18 の変更に対する 4 回目のレビュー(Codex Sol 6.2、Gemini 4 Neon)で見つかった問題を修正。

- `manuwright run`: リンクされたフォルダー経由のスクリプトは、指定されたパスの計画と実ファイルの計画の両方を確認する。
- 改訂チェック: リンクされた `revision`/`REV<n>` フォルダーは使わない。拡張子なしのセクション名も大文字小文字の違うフォルダーで見つける。論文より上にある revision/REVn フォルダーは数えない。`**強調**` を含む引用は記号を除いて比較する。`revision_scope` はサブ論文の初稿をその論文の改訂フォルダーと比べる。スナップショットは論文内のパスをキーにし、リンク先も記録する。
- 数値: 打ち切りセルも本文と同じ p ラベル文法を使う(`**P** for trend <0.05`)。
- ブラインド再査読は入力やパケットフォルダーへの経路のどこかにリンクがあれば拒否する。大文字 `.MD` の回答書も漏洩を確認する。
- `manuwright approve` は自分が書いたメモだけを置き換え、行の他の文言は残す。複数行引用の古いメモは領収書から見つける。
- 計画: インラインコード内のインデックス(`결과[변수]`)はプレースホルダーではない。Obsidian のコメント付き・空項目付きのインライン著者。リンクされたライブラリフォルダーは読まない。ドキュメント: `response:` 行の代わりに `--verify-hash response=` でもゲートを通る。

### v1.10.18 (261206)

v1.10.17 の変更に対する 3 回目のレビュー(Codex Sol 6.2、Gemini 4 Neon)で見つかった問題を修正。

- `manuwright approve`: 著者の言葉は計画ではなく領収書(`quote`)に残す。承認した計画がフックと verify を通り、再承認もできる。承認行の残りはそのまま。
- `manuwright run`: リンクとリンク先の両方の計画を確認し、確認したファイルを実行する。
- 計画: 日本語・韓国語の直後のプレースホルダーも見つける。二重バッククォートのインラインコードをコードとして読む。
- 数値: セルの `p for trend <0.05` を打ち切り値とする。28 桁を超える値が float の丸めで通らない。
- 改訂チェック: `revision/REVn/` 外の `..._REV2.md` 回答書も論文自身のフォルダーを使う。略語は大文字小文字を問わず文を分けない("et al." は大文字の前でのみ文を終える)。削除には `type: deletion` が必要。リンクや大文字小文字の異なる revision フォルダーを扱う。スナップショットのキーは実際のパス。`revision_scope` は論文ごとのフォルダーを確認する。
- ブラインド再査読はリンクされたパケットフォルダーを拒否し、リンクされた以前の改訂フォルダーを飛ばし、大文字小文字を問わずファイルを対応させる。`library note` はリンクされたノートを表示しない。Obsidian の引用符なしインライン著者と Type のない Bookshelf の著者を読む。リリースワークフローはタグを読めなければジョブを止める。

### v1.10.17 (261206)

v1.10.16 の追加修正の再レビュー(Codex Sol 6.2、Gemini 4 Neon)で見つかった問題を修正。

- `manuwright run`: 単一論文のスクリプトは常にマニフェストの計画を使う(`data/py/analysis_plan.md` が置き換えない)。リンクされたスクリプトは置かれた場所で判断し、論文外を指せば拒否する。
- 数値: p 値と打ち切り値は記述どおりの小数で比較する。15 桁を超える値に float の丸めを使わない。`0%` は 0 でない結果と一致しない。`<5 to 5` では最初の 5 だけを打ち切り値とする。不正なセルで verify が止まらない。
- 計画: インラインコードを一度に読み、コード内の `<!--` が後ろを隠さない。`df['var']` と脚注はプレースホルダーではなく、"after [N]명" はプレースホルダー。再承認では以前の承認文を置き換え、どんな引用文も受け付ける。
- 改訂チェック: 削除箇所の隣の文は削除の主張(`type: deletion`)でのみ変更とみなす。"et al." などの略語で文を分けない。`revision/REVn/` 外の回答書は改訂ファイルの版と論文フォルダーを使う。以前の改訂フォルダーは大文字小文字を問わず探す。スナップショットは各主張が比較するファイルをハッシュする。
- ゲート: `response:` なしで回答書のハッシュだけあれば FAIL。バックアップ、ライブラリのノート、ライブラリのプロフィールフォルダー、ブラインド再査読の出力はリンクを通して書かない。ブラインド再査読はセクションファイルを大文字小文字を問わず探す。Obsidian のインライン・単一文字列の著者を読み、Bookshelf の章に編集者を著者として入れない。
- リリースワークフロー: main の取得に失敗すればリリースを飛ばさずジョブを失敗させる。移動したタグは取り直す。

### v1.10.16 (261206)

v1.10.15 の独立レビュー(Codex Astra 6.2、Gemini 4 Carbon)で見つかった問題を修正。

- 計画と承認: フック、`manuwright approve`、verify が同じプレースホルダー規則を使う。`[EVID:vargas_2020]` で完成した計画が止まらず、テンプレートの角括弧の案内と空のテンプレート表は未記入とみなす。インラインのコメントやコードの後のチェックは承認ではなく、`- []` は未チェック、`approve` は開いている承認行をすべてチェックする。
- 複数論文の解析: `data/<論文>/` 以下のスクリプトにはその論文の解析計画が必要(フックと `manuwright run`)。解析環境は一つの論文フォルダーに属する。フックは `1_x.md`、`10_x.md`、`main_results.md`、`manuscript.md` も対象にする。
- マニフェスト: 既定の `review/state.json` も入力にできない。`*_not_applicable` には理由の記述が必要。査読コメントや改訂ファイルがあれば `response` と `comments` の両方が必要。エンジンのバージョン指定は桁をそろえて比較する。
- 数値: 打ち切り値のセル(`<0.1`、`<5`)は正確な値を裏付けない。値は印字された小数で比較する。0 への丸めや 1 未満の値から整数の件数への一致は認めない。非常に大きい値や小さい値で verify が止まらない。`P for trend`、`p_trend`、短い `|-|-|` 区切りを認識する。
- 改訂: HTML コメントに隠した変更は改訂ではない。主張した変更は追加・変更された文の中にある必要がある。小文字の `[change]` ブロックと HTML コメントは回答書 DOCX に入らない。
- ブラインド再査読: 本文を判定したブラインド判定には引用した根拠が必要。番号のないセクションもパケットに入る。変わったパケットを作り直すと以前の判定は別に移す。リンクはコピーしない。
- ゲート: 一つのブロックに同じキーが二度あれば FAIL。台帳に書かれた論文フォルダー外のパスはハッシュを計算せず拒否する。`revision_claims` は回答書に結び付けられ、Phase 8 テンプレートのコマンドが通る。
- 投稿チェック: インラインコード、AI 使用の開示文、変更履歴ビルドの表を署名前に見つける。
- 個人情報: ライブラリ同期と規則の更新はシンボリックリンクを通して書き込み・読み込みをしない。新しい論文の `.gitignore` は著者プロフィール、非公開の文体ファイル、患者データ、`.env` を git に入れない。エージェント規則にも記載。
- 小さな修正: 参考文献のページ(`1-10`、`1-105`)、ページのない Springer 形式、DOI 接頭辞の重複、相互参照の範囲の順序と長い補足表記、`style preserve` の指数・不等号・複数形、句読点を含まない学習規則、`--project=PATH`、値のない `--only`/`--to`、Obsidian の文字列の著者、PubMed Bookshelf の記録、コメントを除く主張抽出、解析計画テンプレートの欠測データ節。
- リリースワークフロー: main が指すコミットだけにタグを付ける(同時に一つ)。配布物は PyPI トークンのないジョブでビルドする。
- この変更のコードレビュー(Codex Sol 6.2、Gemini 4 Neon)を反映: インラインコード内のテンプレート案内もプレースホルダーとみなし `record-approval` も拒否する。`approve` は承認行で開いたコメントを保つ。`manuwright run` はスクリプトが属する論文の計画を使い、論文フォルダー基準で探す。数値はセルの記述どおりに比較し、`<=` と `<` を区別し、`0.00` と `1%` を受け入れる。文の削除と引用符で囲んだ複数文の引用が通り、引用がなければ expected_terms すべてが変更文に必要。`revision/REVn/` 外の回答書は直前の改訂版と比較する。ブラインド再査読は入力を含むフォルダーを消さない。ゲートは記録された回答書のハッシュを確認する。AI 開示文も変更履歴チェックを通す。シンボリックリンク、Bookshelf の年、Obsidian の文字列著者を補い、リリースワークフローの権限を絞った。

### v1.10.15 (261126)

- `verify --profile submission` に `docx_build` 検査を追加。Word スタイル、セクション・表・補足資料内のコード・数式・画像と列数の合わない表、番号のない表・図のファイル名を承認前に検出するため、提出検査を通過した後に `manuwright build` が止まらない。
- リリースワークフロー: PyPI ジョブだけが失敗した後の再実行で再度公開する (PyPI にあるファイルはスキップ)。

### v1.10.14 (261126)

v1.10.9–v1.10.13 のコードレビューと 2 回目の独立レビュー (Gemini 4 Carbon) による修正。

- 数値: 年の大きさの整数は、日付の文脈でなければ数として検査する。"Total enrollment was 2024."、"| Total | 2024 |"、"2024 MRI-confirmed patients"、"In Korea, 2024 patients"、"in 2019 patients" は検査し、"in 2018–2022"、"a 2020 meta-analysis"、"Smith et al., 2020"、"Smith (2020)"、"the 2016 WHO classification"、"2021/03/12" は除外する。数値前の単独 en dash ("–2.5") はマイナス。"Tables 1 and 2"、"Figures 1–3" は構造。"*p value* < 0.05"、"Adjusted *P* value"、"P for trend" は p 値。
- 計画の承認: 判定規則を 1 つに統一。HTML コメント (閉じていないものを含む)、``` や ~~~ のコードブロック、インラインコード内のチェックは承認ではなく、未チェックの承認行と並ぶチェックも承認ではない。`[ x ]` はフック・verify・approve のすべてで認める。`manuwright approve` はコメント内の例のチェックボックスに触れない。`manuwright run` は名前を変えた分析計画も分析計画として検査する。
- plan-first フック: `data/` 以下の深さを問わずスクリプトと R Markdown・Quarto を検査し、`data/` まで遡って最も近い承認済み分析計画を使う。セクション名そのもののファイル (`drafts/results.md`) のみをブロックし、`drafts/table_2_results.md`・`drafts/discussion_notes.md` はブロックせず、論文より上の drafts フォルダは無視する。strict の文体検査と lint フックが `..` を含むパスを正しく読む。Codex セッションではテンプレートでもセッション・プロンプト・サブエージェントのフックが動く。
- `state` はレビュー受領記録、承認受領記録、dependency、review source にできない (verify が上書きしていた)。
- 改訂主張の検査: 複数論文の構成でプロジェクト基準のセクションパスを解決し、verify と gate が論文の drafts フォルダを渡し、drafts/ のない論文も外部のファイルを読めない。
- ビルド: 出力名の衝突をプロジェクト読み込み時 (レビュー前) に検出する。コメントアウトした引用は検査も番号付けもしない (印刷される参考文献番号がずれていた)。"(EVID:id)" は形式エラー。回答書の参考文献は [CHANGE] ブロックを除く。
- 相互参照: "As shown in Table 1, 12 patients"・"In Figure 2, 30-day mortality" は Table 1・Figure 2 のみを引用する。"Extended Data"・"Supplemental Digital Content" は補足資料とみなす。
- 回答カバレッジ: Markdown 見出し ("# Reviewer 1"、"### Comment 2") の回答書を項目ごとに読む。
- ゲート: `round` は 1 以上、`artifact:` なしで記録された artifact ハッシュは失敗。ブラインド再査読: anchor の引用は revised/ 内にあること、引き上げた判定には検証可能な引用が必要、照合では強調を無視、`--revised .` でも以前の改訂を重ねる。
- `manuwright update` は PyPI で最新リリースを探し (git は任意)、バージョンの位置にオプションが来ると拒否する (`--to --no-agents`)。`manuwright bind` は検証器と同じ CSV シンボリックリンク・重複列・印刷記号の規則を使う。
- `style preserve` は "1,250" を 1 つの数、"<="・">=" を比較記号として読み、複数行の HTML コメントは文として検査しない。段落フローは 1 文の目的・結論段落を残し、見出し・コメント・コードを先に除き、"is a" を背景の手がかりとしない。`style flow` は drafts/ から実行しても論文の学習済みスタイルを見つける。`engine_api` はエンジンの harness を現在のフォルダより先に読み込み、取り消した手動リリースは公開しない。

### v1.10.13 (261126)

- `manuwright gate --max-round` は 1 以上のみ受け付ける。`--max-round 0` は Rule 9 の修正回数の上限を黙って無効にし、`round: 5` も通過していた。今は使い方エラー (exit 2) で止まる。

### v1.10.12 (261126)

単語だけでなく自分の論文の論理構造も学ぶ。

- `manuwright style learn` がセクションごとにコーパスの段落の役割の順序 (緒言: 背景、ギャップ、目的。方法: デザイン、対象、介入、アウトカム、統計。結果: 対象、主要、副次、サブグループ、安全性。考察: 主な結果、比較、機序、強み、限界、意義、結論) と、その順序を守る論文数を記録する。セクションカードに文長・表現・模範段落とともに表示される。
- `manuwright style flow <file>` は原稿の段落の役割を示し、欠けている役割と学んだ順序 (コーパスがなければ基本の順序) とずれた組を報告する。単語の手がかりによる助言で、ゲートには使わない。

### v1.10.11 (261126)

独立レビューの残りの指摘。

- 改訂主張の検査: drafts フォルダを最も内側の `revision/REV<n>/` から求め、なければ現在のフォルダの `drafts/` を使う。エンジンのテンプレート原稿を基準にせず、論文外のセクションは読まない。
- ゲート記録: 記録された artifact ハッシュを `--verify-hash` なしでも常に確認する。数字でない `round` は失敗し、数値のライブ再検査には results フォルダが必要。
- ビルド: 同じ出力名になる 2 つのファイル (`supp_table_1.md` と `supplementary_table_1.md`) があれば一方を上書きせずビルドを止める。提出時の参考文献検査が回答書も含むため、PASS 後にビルドが失敗しない。
- 相互参照: "Supplementary Table 2" を本文の Table 2 とみなさない。"Table 2-1" は両方の番号を数え、巨大な範囲は制限する。
- `style preserve`: 数値と引用が同じで順序が変わった場合 (群の値の入れ替わり) を確認対象として報告する (exit 1)。
- ブラインド再査読: packet に改訂された表・補足資料を含め、REV2 は REV1 の本文と比較する。PARTIALLY→FULLY にも `final_anchor` が必要で、引用した anchor はその改訂ファイルにあること。
- binding は CSV と原稿を 1 回だけ読み、重複する CSV 列名を拒否する。
- `manuwright update` は PyPI にそのリリースがあれば PyPI (`manuwright==X.Y.Z`) からインストールし、git が不要になる。git タグは代替として残る。
- リリースワークフロー: 手動の PyPI 実行はそのバージョンの vX.Y.Z タグのみ受け付け、リリース手順の失敗後の再実行は同じコミットのリリースを完了し、タグジョブが失敗したら公開しない。
- セッション開始時のライブラリ同期は、査読・承認記録のある論文には取り込まない (記録が古くなるため)。
- lint フックが Codex パッチの全ファイルを読む。`lint` は複数行の HTML コメントとコードブロックを無視し、project.json が指定する用語集を使う。回答カバレッジ検査が Markdown 見出し ("# Reviewer 1") を読む。値のないオプション (`update --to`) は使い方を表示する。`style --help` が全サブコマンドを表示する。
- フックランチャー: macOS/Linux では python3 を優先 (py は Windows のみ)。`claude -p` レビューは論文フォルダではなく空のフォルダで実行する。Obsidian の citekey は有効な Evidence ID に変換し、references フォルダは vault 内に限定する。

### v1.10.10 (261126)

パスや表記で plan-first と承認記録を回避できた経路を塞ぐ (独立レビュー第 2 部)。

- plan-first フック: 番号なしのセクションファイル (`drafts/results.md`)、`..` を含むパス (`drafts/revision/../05_results.md`)、R スクリプト、ノートブック、`data/` 直下のスクリプトも承認済み計画が必要。論文より上のフォルダ名が `revision` でも例外にならず、`drafts/.../revision/` のみ例外。HTML コメントやコードブロック内のチェック済み承認行は承認ではない。
- `manuwright run` は分析計画が完成・承認されるまで分析スクリプトを実行しない (フックと同じ検査)。
- テンプレートのチェックアウトでインストール版フックが全イベントをスキップし、Codex `apply_patch` が検査されていなかった。テンプレートの Claude フックが扱う Write/Edit/MultiEdit のみスキップする。
- インストール版 `manuwright verify` は論文フォルダ内の `harness/` ではなく常にエンジンの harness を読み込む。
- `paper_id` はパス区切りのない名前であること。絶対パスや `..` で `~/.manuwright/envs/` 外の Python を選べない。
- 結果 binding は results フォルダ内の通常の CSV を指すこと。results/ 外へのシンボリックリンク CSV は数値の出典ではない。
- 原稿などの入力と同じ `state` パスは拒否する (verify が上書きしていた)。
- 空白または文字列でないレビュアー・承認者・決定根拠は失敗する。
- `journal fit` は論文フォルダ外を指す project.json のパスを読まない (レビューパケットに入りえた)。
- Codex アイコンを PyPI の wheel・sdist に含める。

### v1.10.9 (261126)

誤った原稿が通過しうる検査を修正 (2 件の独立レビューで発見)。

- 数値: 印刷用マイナス (−) と ≤/≥ を認識する。"−2.5" は 2.5 と一致せず、"p ≤ 2.5" は p 値として読む。"P value <"、"*p*-value <"、表見出し "*P*-value" も p 値とみなすため、CSV の p = 0.054 は "P value < 0.05" を裏付けない。
- 数値: "Table 1"・"Figure 2" で始まる行の他の数値も検査する ("Table 1 summarizes 876 patients")。年の大きさの整数は日付の文脈でのみ年とみなす。"We enrolled 2024 patients"、"2,048 patients"、"n = 2019" は検査し、"in 2019 at"、"between 2015 and 2020"、"the 2019 guideline" は除外する。スラッシュ日付は 4 桁の年が必要で、"15/28/12" は数値として検査する。検査対象が増えたため既存の binding は `manuwright bind` の再実行が必要な場合がある。
- 引用: "[evid:x]"、"[EVID :x]"、行内で閉じていないタグ ("[EVID:x.")、改行で分断されたタグを引用 0 件とせず形式エラーとして失敗させる。
- ゲート記録: status PASS なのに PASS・N/A 以外の check が記録されていれば、コマンドがどの check を指定したかに関係なく失敗する。
- `manuwright <コマンド> --help` は init、update、env、run、setup、agents、config などの組み込みコマンドで使い方を表示して終了する (init --help が "--help" フォルダを作り、update --help が更新を実行していた)。`verify --help` などは論文フォルダなしで動く。

### v1.10.8 (261107)

PyPI ページ。

- PyPI のプロジェクトページに著者、キーワード、分類、リポジトリ・マニュアル・変更履歴・Issue へのリンクを表示。
- README の相対リンクと画像は PyPI 上では GitHub を指す(ビルド時に hatch-fancy-pypi-readme で置換、README 自体は変更なし)。

### v1.10.7 (261107)

PyPI からのインストール。

- ManuWright を PyPI に公開: `uv tool install manuwright` または `pip install manuwright`。README とマニュアルの最初のインストール行をこれに変更。特定の git タグからのインストールも引き続き使える。`manuwright update` はどちらでも最新のリリースタグをインストールする。
- リリースワークフローが新しいリリースごとに PyPI にも公開する(公開アクション v1.14.3、metadata 2.5 対応)。

### v1.10.6 (261107)

リスト掲載の準備。

- リリースワークフローに任意の PyPI 公開を追加(trusted publishing、トークン保存なし)。所有者が pypi.org に pending publisher を登録し、リポジトリ変数 `PYPI_PUBLISH` を有効にするまで動かない。`manuwright update` は引き続き git タグからインストールする。
- GitHub Actions をコミット SHA で固定し、tests ワークフローは読み取り権限のみ。
- 非公開の脆弱性報告を案内する `SECURITY.md` と、テスト依存を固定した `requirements-lock.txt` を追加。

### v1.10.5 (261107)

ライセンスと引用ファイル。

- CC BY 4.0 の全文を収めた `LICENSE` を追加(README には既に記載)。パッケージ情報にも `CC-BY-4.0` を記載。
- `CITATION.cff` を追加: GitHub に「Cite this repository」が表示され、Zenodo などのアーカイブが著者と題名を取り込む。
- 検索用のリポジトリトピックを追加。Gemini CLI 拡張ギャラリー用の `gemini-cli-extension` を含む。

### v1.10.4 (261104)

AI 使用の開示。Elsevier の生成 AI ポリシー(2026 年 6 月、Lancet の出版社)と ICMJE に沿って Codex(gpt-6.1-sol)と設計・レビュー。

- `manuwright disclose` は `ai_usage` 記録から著者が確認する文案を出す: 宣言文(Elsevier の書式)、研究に使った AI ごとの Methods の文、AI の助けを得た説明図ごとのキャプション。何も書き込まない。`--check` は記録の構造、プロンプト記録と図のパスを検査する。
- `ai_usage` のツール項目に `use`(writing, references, research, figure, grammar)、`purpose`、`version`、`developer`、`prompts`、`figures` を書ける。既存の記録もそのまま通る。文法チェックのみなら宣言は不要。`used: false` なのにツールや宣言があると失敗。プロンプト記録は `dependencies` に載せ、ビルドには含めず、レビューパケットには `review_sources` で選んだときだけ入る。
- ビルドで宣言を参考文献の後ではなく直前に "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process" の見出しで置く。
- マニュアル v2.9.3、harness guide v1.5.3、`docs/ai_usage.example.json`、README。

### v1.10.3 (261104)

v1.10.2 に対する Codex(gpt-6.1-sol)レビューの反映。

- 対数軸: どの範囲でも範囲内に 2〜7 個の目盛りを置き、1 が見えるときは残し、異なる目盛りが同じ数字に見えないよう桁数を調整する(1.0001-1.0009 の区間で五つの目盛りがすべて 1 と表示される問題、1 桁未満や 20 桁にわたる範囲で目盛りが欠ける問題を修正)。
- NEJM の forest plot にはグリッドを描かず、破線の基準線が見えるようにした。基準線はグリッドの上に描く。
- 折れ線の連結線はすべてのプリセットで 1.2 pt。
- `figure_style.preset` が文字列でない場合、クラッシュではなく設定エラー(終了コード 2)にする。
- マニュアル v2.9.2、harness guide v1.5.2: v1.10.1 で描いた図は描き直しが必要と追記。

### v1.10.2 (261103)

図のプリセット。

- `"figure_style": {"preset": ...}` で `manuwright figure` の見た目を選ぶ: `prism`(新しい既定値: 太い軸を少し離し、黒枠の色付き棒)、`nejm`(細い軸、薄いグリッド、落ち着いた色)、`grey`(グレースケールのプリセット)。プリセットは色と線だけを変え、描く値は変えない。v1.10.1 で描いた図は描き直すまで `figure_style changed` と表示される。
- 対数軸の目盛りを増やした(0.5, 0.75, 1, 1.5, 2 ...)。狭い区間でも目盛りが一つだけにならない。
- マニュアル v2.9.1、harness guide v1.5.1。

### v1.10.1 (261103)

結果から描く図。Codex (gpt-6.1-sol) と設計・レビューした。

- `manuwright figure SPEC.json` は結果 CSV 一つから forest plot・棒グラフ・折れ線グラフを `"figure_style"` のサイズ・解像度・フォント(既定 85/174 mm、600 dpi、Arial 8 pt)で TIFF (LZW)・PNG・PDF・EPS に描く。CSV の値だけを描き、注記は CSV の列を書かれたとおりに表示する。出所記録ファイルに spec・CSV・画像のハッシュと描いた行が残る。
- `verify` が登録された図を検査する: CSV・spec・図スタイル・画像が変わると失敗。結果から描いていない図は revision・submission で `"figures_unbound"` に理由が必要。`manuwright figure --check` は matplotlib なしで動く。
- 図フォルダの spec・出所記録ファイルは相互参照の一覧で図として数えない。
- マニュアル v2.9.0、harness ガイド v1.5.0、README。

### v1.10.0 (261102)

実際の論文を書く臨床医が手作業で行っていた四つの作業。Codex(gpt-6.1-sol)と設計・レビューし、v1.9.4〜v1.9.11 のレビュー修正も含む。

- `manuwright bind` が `review/result_bindings.json` を提案する: 数値をその値を持つ CSV セル一つに結び付け、複数セルにある数値は推測付きで一覧にし、その行の数語を書いた指定で確定する。時点・対象・比較・単位は `review/bindings_overrides.json` の表ごとの既定値からのみ取り、作り出さない。
- project.json の `numeric_allow` はファイルではなく語句を除外する: "12 months" や "Python 3.12" の中の数値だけを除外し、理由が必須。`verify` が件数を示し、どこにも一致しない項目は失敗とする。
- 変更履歴付き原稿: `"tracked_baseline"` があれば `build` が `manuscript_REVn_..._tracked.docx` も作る(すべて承諾 = 改訂版、すべて元に戻す = 投稿版)。任意の二つは `manuwright track-changes OLD.md NEW.md -o OUT.docx`。表は追跡しない。
- P 値の表記が投稿先に従う: AMA 系プリセット(ama、jns-spine、gsj)は `P = .02`、その他は `P = 0.02`。
- マニュアル v2.8.0、harness guide v1.4.0、README。

v1.9.4〜v1.9.11 に対する二つの独立レビュー(Claude、Codex gpt-6.1-sol)を協議して統合した修正。

- setup は推奨レビュアーを保存する前に確認し、原稿の送り先を示す。空にしたレビュアー一覧(レビューオフ)は y を入力しない限りそのまま。
- Windows 更新ウィンドウ: 待機後も ManuWright が動いていればインストールしない。`--no-agents` もそこで守られる。
- `journal list --build` は `--replace` なしに既存の一覧を置き換えない。一覧と用語ファイルのバックアップは上書きしない(以前の別のバックアップは日付名で保存)。
- 分野検出のための文献 PMID は同意したときだけ NCBI に送る(端末・setup の質問、または `--send-pmids`)。論文フォルダ内ではその論文の文献のみ読む。`journal fit`/`suggest` はタイトル由来の検索語を検索前に表示する。
- `journal fit` は `project.json` が宣言するセクションと表を測る。原稿がなければ検索・レビューの前に止まる。
- ライブラリ同期: 新しい用語ルールは同期表の中に入る。論文フォルダ外の用語ファイルには書かない。
- PubMed 要求は 30 秒でタイムアウト。ランキングページの改行や相対アドレスの違いにも対応。PubMed の空応答で `journal profile` が落ちない。
- 「CONSORT에 맞는지」などの報告ガイドライン・引用様式・チェックリストの依頼でジャーナル適合レビューが始まらない。
- `journal profile` と `journal fit` が正式名でも同じプロファイルを見つける(別名をライブラリに保存)。
- マニュアル v2.7.2。

- `assets/logo.svg`、`assets/logo-dark.svg`: ロゴマークのベクター版(明るい背景用、暗い背景用)。

### v1.9.11 (261102)

ジャーナル一覧を自分のコンピューターで自動作成する。

- `manuwright journal list --build` は公開 SCIE ランキングサイトを 1 回検索し（最新年）、分野を自動で見つける：自分の論文の `evidence.md` の PMID と投稿先ジャーナルを読み、それらのジャーナルの主な JCR 分野を選び、広い分野（Surgery、Clinical Neurology）では自分のジャーナルのタイトルに共通する語を含むものだけを残す。分野ごとに上位 50% を残し、各ジャーナルの NLM 略称を NLM Catalog で調べる（キャッシュ）。
- 自分で設定することもできる：`--preset ortho-neuro|ortho|neurosurgery`；`--category "SURGERY:neurosurg,spine"`（任意の分野、タイトル語は任意）；`--exclude`、`--group "Spine=spine,spinal"`、`--top 25`；`--categories neuro` は分野名を表示し、`--add`/`--remove` はジャーナルを 1 誌ずつ変更する。設定は一覧に保存され、次の `--build` も同じ設定で作る。以前の一覧は `list.md.bak` として残り、`--from-html` は保存した結果ページから作る。
- 一覧はライブラリにあるので、後で `manuwright init` で作る論文も含めてすべての論文が使う。`init` は一覧があるかを知らせる。`manuwright setup` が一度作成を提案し（Enter で分野を自動検出、`-` で省略）、`manuwright check` が表示する。
- ランキングデータは各ユーザーのコンピューターで取得し、ManuWright には含めて配布しない。
- マニュアル v2.7.1、critical review protocol v1.2.1、README。

### v1.9.10 (261102)

ジャーナル適合性レビューとジャーナル推薦。setup がレビュアーを自動で選ぶ。

- `manuwright journal fit [ジャーナル]` は原稿を 1 つのジャーナルと照らし合わせる（省略時は `manuwright target` で設定したジャーナル）：そのジャーナルが直近 5 年に同じテーマで掲載した論文数と最近のタイトル、ジャーナル profile の制限（抄録・本文の語数、文献数、表・図）と原稿の比較（OVER を表示）、保存したレビュアーがそのジャーナルの編集者として判断する（scope 適合、論文種別、最近の掲載論文との重複、要件、編集者が求めること；FIT / BORDERLINE / NOT A FIT）。`--no-review` はレビュアーの前で止まる。
- `manuwright journal suggest` は類似論文が最も多く載ったジャーナルの順位（件数、割合、最新年）を示し、`profile/journals.md` にあるジャーナルを表示する。`--review` でレビュアーが適合度順に並べる。Impact Factor は使わない。
- `manuwright journal list --import <ファイル>` は自分のジャーナル一覧（グループ、分野、分野内パーセンタイル）を `~/.manuwright/library/journals/list.md` にこのコンピューターだけに保存する。`suggest --mine` は一覧の全ジャーナルでテーマの論文数を数えてそれだけを順位付けし、`fit`/`suggest` は一覧での位置を示す。
- `manuwright journal profile <ジャーナル> --url <ページ>` はジャーナルの aims & scope、論文種別、制限、要件を `~/.manuwright/library/journals/` に保存し、すべての論文で使う。エージェントが公式ページを読んで埋め、著者が確認して初めて verified になる。
- 論文フォルダで「Spine J に合うか見て」「どのジャーナルに投稿しようか」「is it a fit for Spine J?」と言うとこの手順が始まる。新しい `/journal-review` コマンドと `journal` レビュアー役割。PubMed には検索語だけが送られ、原稿は著者が選んだレビュアーにだけ送られる。
- `manuwright setup` はレビュアーを選ばせなくなった。原稿は Claude が書き、Codex と Antigravity がインストールされていればサブスクリプションでレビューし（Muse CLI も）、最新の中価格帯の DeepSeek、Qwen、Meta Muse モデルが opencode Go にあればそれで、なければ OpenRouter でレビューする（deepseek-v4-pro-0813、qwen3.7-plus、muse-spark-1.3：3 つでレビュー 1 回約 $0.08）。再実行しても、著者が変えたレビュアーは新しい推薦を受け入れたときだけ変わる。`manuwright setup --custom` は従来どおりメニューで選ぶ。
- `manuwright check` と `setup` は Windows で「表示された行でインストール」と案内しなくなった。v1.9.7 から `manuwright update` が自分でインストールする。
- マニュアル v2.7.0（9c ジャーナル適合性、setup）、critical review protocol v1.2.0（6 節）、workflow reference v1.2.0、harness guide v1.3.4、README。

### v1.9.9 (261021)

`manuwright init` は使えないフォルダを説明し、setup はこのコンピューターで見つかったエージェントのレビュアーを示す。

- `init` はシステムフォルダ（Windows、Program Files、/usr、/System など）の中に論文を作らない。管理者 PowerShell は `C:\Windows\System32` で始まるため、そこで `manuwright init my-paper` を実行するとその中に作られるところだった。先に `cd ~\Documents` するか完全なパスを指定するよう案内する。
- 作成できないフォルダ（アクセス拒否、存在しないドライブ）も traceback ではなく同じ案内を短く表示する。
- `manuwright setup` はこのコンピューターにインストールされているエージェントのレビュアーを探し、見つかったものだけを選択肢にする（ないものは not found と表示）。選んだエージェントごとに、その CLI が示す一覧から使うモデルを尋ねる：Claude Code のエイリアス（opus、sonnet、haiku）、`agy models` の一覧、`~/.codex/config.toml` の Codex 既定モデル（Codex には一覧コマンドがない）、CLI 自身の既定、または直接入力。`review.<agent>-model` に保存され、`manuwright models` も同じ一覧を表示する。
- マニュアル v2.6.5：2 節に自分のフォルダで `init` を実行する案内とトラブルシューティング表の 1 行、setup のエージェントレビュアー検索の説明。

### v1.9.8 (261021)

プログラム名を ManuWright と表記する。

- README、マニュアル、ガイド、skill の説明、エージェント規則、プラグインの表示名、CLI のメッセージが ManuWright になった（`--version` は `ManuWright 1.9.8`）。
- コマンドと入力するものは小文字のまま：`manuwright update`、`pip`/`uv` のパッケージ `manuwright`、`~/.manuwright`、プラグインと skill の id。
- エージェント規則の文言（見出し）が変わったため、論文の規則ファイルが一度更新される。自分で書いた・編集したファイルはこれまでどおりそのまま。
- マニュアル v2.6.4、harness guide v1.3.3、AGENTS.md の名前表記ルール。

### v1.9.7 (261010)

Windows: `manuwright update` が更新を最後まで行う。貼り付ける行は不要。

- Windows（uv インストール）では `manuwright update` が PowerShell ウィンドウを開く。ウィンドウは manuwright のプロセスがなくなるまで待ってから新しい版をインストールし、続けて `manuwright agents update` と `manuwright init --refresh-rules --all --auto` を実行する。5 秒たっても manuwright が動いていれば、Claude Code や Codex のセッションを閉じるよう表示する。インストールに失敗すると、実行する 1 行を表示する。
- ウィンドウを開けない場合、`update` は従来どおり 1 行のコマンドを表示する。Windows の自動更新（`--auto`）は新しい版があることを知らせるだけで、セッション中にウィンドウを開かない。
- v1.9.6 以前から更新するときは古い版が更新を実行するため、この 1 行がもう一度表示される。
- マニュアル v2.6.3、README。

### v1.9.6 (261010)

エージェント規則の自動更新を安全にした（コードレビューの反映）。

- 規則ファイルは、manuwright が配布した版そのままで編集されていないコピーのときだけ自動で置き換わる。内容のハッシュで判定する（`docs/agent_bootstrap.sha256`、Windows の改行と BOM は無視）。自分で書いたファイル、manuwright のコピーに行を足したファイル、UTF-8 でないファイル、より新しい manuwright が書いたファイルはそのまま。以前は manuwright の見出しがあるファイルをすべて置き換えたため、追記が次のセッション開始時に失われた。
- 自動更新は削除した規則ファイルを作り直さず、`project.json` が別のエンジン版を固定した論文には触れない。
- 読めない論文フォルダが一つあっても他の更新は止まらない。`manuwright check` は未編集の古いコピーがある論文だけを数え、修正コマンドは `manuwright init --refresh-rules --all --auto`。
- `.bak` は元のバイトのまま保存し、内容の違う以前の `.bak` は日時付きの名前で残す。新しい論文フォルダは git で `*.bak` を無視する。
- `manuwright update --no-agents` は論文規則の更新も省く。`projects.json` はアトミックに書き、読めないときは上書きしない。セッションフックはコマンドと同じコードを使う。
- マニュアル v2.6.2、harness guide v1.3.2、README。

### v1.9.5 (261010)

エージェント規則が自動で更新される。`manuwright update` の後に別の手順は不要で、Windows も同様。

- `manuwright update` が登録済みのすべての論文のエージェント規則を確認なしで更新する（`init --refresh-rules --all --auto`）。
- Claude Code や Codex で論文フォルダを開くと、セッション開始時にその論文の規則を更新し、論文を登録する。`update` がインストール行を表示するだけの Windows や未登録の論文も漏れない。
- 自動更新は manuwright が書いた規則ファイルだけを置き換え（旧ファイルは .bak）、著者が書いた CLAUDE.md はそのまま残して知らせる。そのフォルダで `manuwright init --refresh-rules` を実行すれば置き換える。
- Windows の 1 行：`uv tool install --force ...; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`。
- マニュアル v2.6.1、harness guide v1.3.1、README。

### v1.9.4 (261010)

個人ライブラリを記憶として：論文で教えたことがすべての論文に引き継がれる。追加のみ。

- チャット：「今後は Y ではなく X で」「覚えて ...」「共著者に Dr Kim を追加して」「所属が変わった」「ライブラリを同期して」でエージェントが保存の指示を受ける（論文フォルダのみ）。`manuwright library term --prefer X --avoid Y` は用語規則をライブラリと論文に、`manuwright library note "..." --topic journal|reviewer|writing|method|other` はメモを `library/notes.md` に保存し、論文フォルダのセッション開始ごとに表示する。著者情報は変更行を先に示し、その人の行だけをライブラリのチーム情報と論文の `profile/authors.md` で直す。
- `manuwright library sync` は論文とライブラリの差分を表示し、`--pull` / `--push` は不足する用語規則・文体資料・Style Spec・チーム情報を追加する。上書き・削除はせず、変更するファイルは `.bak` に保存し、衝突する規則や異なるファイルは著者の判断に任せる。
- 自動：`style edits --apply` で承認した規則はライブラリにも入り、論文フォルダでセッションを開くとライブラリの新しい項目が取り込まれる（`manuwright config set library-sync auto|ask|off`）。エンジンのテンプレート clone は同期しない。`manuwright check` に Library sync 行を追加。
- 修正：`style edits --apply` が学習規則だけの用語集を作り project.json に登録しなかったため、チェックが読まなかった。論文に登録された用語集にエンジンの語彙を基に書き込み、登録する。
- エージェント規則（AGENTS/CLAUDE/GEMINI.md）が変わったため、更新後に `manuwright init --refresh-rules --all` を実行する。マニュアル v2.6.0、harness guide v1.3.0。

### v1.9.3 (261007)

コードレビューと合成データによるエンドツーエンド試験(新しい論文フォルダ、合成データ、実際の PubMed 検索、DOCX ビルドまで全段階)からの修正。

- `style preserve` が符号(-1.2 -> 1.2)、比較記号(>=65 -> <65)、大文字 P の p 値(P < .001 -> P > .001)の変更を検出。斜体、P/p、マイナス記号の字形は書式として扱う。
- `claim-strength`: 改行された文を一文として判定し、ある節の hedge が別の節の主張を弱めず、フォルダ指定では計画ファイルを除外。
- `search audit`: PubMed にない DOI の項目を失敗とし(捏造 DOI が黙って通らない)、PMID も DOI もない項目は unchecked と表示。
- `style edits` を再実行しても、チェック済みまたはチャットで承認済みのルールが `Style/pending_style_rules.md` に残る。
- `init --refresh-rules` はテンプレートのチェックアウトに触れない(AGENTS.md と GEMINI.md が置き換わっていた)。
- `academic_style.py check` がフォルダを受け付ける。
- 禁止用語がハイフン複合語の中では一致しない:「MIS」の禁止は "the MIS group" を検出し、"MIS-TLIF" は検出しない。
- 上付き文献番号の雑誌: 番号はピリオド・カンマの後に空白なしで付く("analyses.^1,2^")。
- 返信書を伏せた再査読: 別名の返信書("08_reply_to_reviewers.md")やコメントごとに "Response: ..." と答えるファイルもパケットから除外し、作成後にパケットのファイルが変更・削除・追加されると `blind-review check` が失敗する。
- p 値: *p* に加えて大文字 *P* も許容(Spine、JAMA など)。投稿先雑誌に従い、形式を統一(writing_guide v0.6.1)。

### v1.9.2 (261007)

- マニュアル（v2.5.1、韓国語・英語）：v1.9.1 で新しい論文フォルダから再実行した試験のターミナル画像 6 枚を追加。「서론 써줘」で入るセクションカード、編集後の文章チェック、strict モードのブロック、誇張表現チェック、ブラインド再査読（回答書だけを理由に上げた判定は失敗、続いて PASS）、回答書チェック。同じ内容のテキストブロックを置き換える。
- 修正：「consider」の文末節（", showcasing the realm ..."）に含まれる必須修正の語が弱い指摘に隠れ、strict モードでブロックされなかった。必須修正の規則を先に適用し、重なる部分は高い重要度で一度だけ報告する。

### v1.9.1 (261007)

v1.9.0 に合わせてユーザーマニュアルと README を書き直した。

- マニュアル（`docs/manual.md`、`docs/manual.ko.md` v2.5.0）：6 節「学術文体モード」を新設（基準の出典、カードとチェックの仕組み、チャットでの言い方、3 つのモード、コーパス学習と修正からの学習、事実の保持）。3 節に Claim Strength（値・典型的な根拠・許される表現の表）と `search audit`、8 節に `lint --academic` と `claim-strength`（実際の出力）を追加。11 節「Revision」を新設（コメントの形式、`[CHANGE]` ブロック、回答書を伏せた再査読の段階、response-coverage と revision-claims）。トラブルシューティングに計画書のブロック、strict モード、モードの環境変数、学習した文体、PubMed 接続、ブラインド packet を追加。節番号を振り直し、更新の節から執筆コマンドを外した。
- README（4 言語）：学術文体モードの節を短い要約とチャットでの言い方の表一つにまとめ、マニュアル 6 節へリンク。
- 文書に書いた言い方が実際に動作する："suggest titles"、"make this paragraph academic"、日本語・中国語の執筆依頼（「Introduction を書いて」「重写 Discussion」）でもセクションカードが入る。
- `manuwright search audit` は PubMed への接続失敗を evidence.md がないと誤って報告せず、接続失敗として報告する。

### v1.9.0 (261007)

学術文体モード：草稿を書くたびに適切な例文と測定済みの目標値を書き手に渡し、書かれた文章を検査する。

- セクションスタイルカード（`docs/academic_style/`）：常時有効なコアカードと、セクションごとのカード（title、abstract、introduction、methods、results、discussion、conclusion）。修辞構造（moves）、規則、表現集、避ける表現→推奨表現、high-impact 臨床誌の文体による模範段落を収録。`manuwright style card <section>` で表示する。
- SessionStart フックがコアカードを、UserPromptSubmit フックがセクションの執筆・書き直しの依頼（「Discussion を書いて」、"draft the Discussion"）に対応するセクションカードを注入する。
- `manuwright style learn [論文]` が良い論文のコーパス（自分の論文、landmark、投稿先誌。PDF・DOCX・MD・TXT。既定はライブラリの PDF）をセクションごとに測定する：文長（平均・SD・90 パーセンタイル）、受動態、100 語あたりの we/our と hedging、段落長、複数の論文に共通する表現、文頭パターン、接続語、模範段落。以後すべてのカードに含まれ、90 パーセンタイルが長文の上限になる。プロファイルは `~/.manuwright/library/writing/profile/` にのみ保存され、論文フォルダにはコピーされない。PDF は `pypdf`（新しい依存関係）または `pdftotext` で読む。
- 文章チェック（`scripts/academic_style.py`）：AI 的な表現と単語（delve、pivotal、"it is worth noting"、"plays a crucial role" など）、文末の ", highlighting/underscoring ..." 節、短縮形、チャットの残骸、本文の太字、Introduction/Discussion の箇条書き、長すぎる文、数字で始まる文、修辞疑問、Furthermore/Moreover の連続、Results と Abstract で推定値や *p* のない "significant"。原稿の編集ごとに報告し、`manuwright lint --academic` と `python scripts/academic_style.py check` で直接実行できる。
- `manuwright mode academic|strict|off`（または `config set writing-mode`、`MANUWRIGHT_WRITING_MODE`）：既定は academic。strict は高重要度の指摘を含む原稿の書き込みを書き直すまでブロックし、off はモードを無効にする。`manuwright check` がモードと学習済みプロファイルを表示する。
- 「学術的に直して」の自動起動は、ツール自体についての質問（プログラム、モード、機能、フック、更新）には反応しない。
- 論文のエージェント規則と manuwright スキルが、執筆前にセクションカードを読むよう指示する。既存の論文：`manuwright init --refresh-rules --all`（`manuwright update` が確認する）。
- 測定済みの目標値：`docs/academic_style/reference_profile.json` に、2019〜2022 年（生成 AI 以前）の JAMA Surgery、JAMA Network Open、Lancet、BMJ、Nature の公開ライセンス原著 33 本の文体を収録した：セクションごとの文長（平均、SD、90・95 パーセンタイル）と受動態、動詞・単語・接続語の頻度、3 誌以上の 4 本以上に共通する 3〜4 語の表現、出典 DOI とライセンス。数値のみで、論文本文はリポジトリにない。すべてのセクションカードがこの目標値を表示し、学習済みコーパスがなければ 95 パーセンタイルが長文の上限になる。NEJM・JAMA・Science はライセンスがテキストマイニングを認めないため除外した。
- コアカードを測定値で書き直した：平易な動詞（"showed" は "demonstrated" の約 5 倍、"used" 345 回に対し "utilized" 1 回）、セクションごとの態（Methods 受動態 63%、Results 24%）、"we" は通常、これらの誌に一度も出ない語、Bad/Good 例文、事実・数値・引用を足し引きしていないかの送信前チェック。`writing_guide.md`（v0.6.0）の "Verb Upgrades" を測定に基づく "Verb Choice" 表に置き換え、Results の態の行を修正した。
- 常に文脈の中に（caveman・ponytail のアイデア）：SubagentStart フックがサブエージェントにもコアカードを渡し、論文フォルダではプロンプトごとに 1 行のリマインダーを付け、"academic mode strict" などでチャットからモードを切り替える。
- `manuwright style preserve <旧> <新>`：文体の書き直しで `[EVID:id]`、数値、*p* 値、Table/Figure 参照が一つでも変わると失敗する。`/style-pass` がセクションごとに実行する（style_transform_protocol v0.3.0）。
- 新しい文章チェック：重要性の誇張（"marks a pivotal milestone"）、引用のない曖昧な帰属（"many believe"）、同義語の言い換え、Introduction/Discussion の単調な文のリズム。文末の "-ing" 節は重要性を強調する場合のみ高重要度。一部のパターンは unslop（MIT；`THIRD_PARTY_NOTICES.md`）から採用した。
- 根拠の強さ：evidence.md の項目に `Claim Strength`（speculative、observed、supported、strong）と `Allowed Wording` を記録できる。`manuwright claim-strength drafts`（編集後チェックにも含む）は、引用文の最も強い動詞（hedged、associative、directional、causal）が根拠の許す強さを超えると報告する（claude-scholar の claim schema のアイデア）。新規取り込み項目に 2 つの欄が入る。
- 回答書を伏せた revision 再査読：`manuwright blind-review packet` が回答書なしでレビュアーコメント、元と修正後のセクション、diff をまとめ、`check` がコメントごとの期待値、根拠位置付きのブラインド判定、最終判定、回答書を読んだ後に判定を変えた根拠、新しい問題のタグ（修正による退行は失敗）を確認する。response_alignment 記録の前提となった（academic-research-skills のアイデア、再実装）。
- 著者の修正から学習：`manuwright style edits <AI草稿> <修正版>`（または `--git REV`）が語の置換と削除を数えて `Style/pending_style_rules.md` に提案し（P0 = 2 回以上）、著者がチェックした規則だけが `--apply` で `Style/terminology.md` に入り lint が強制する。
- 根拠の監査：`manuwright search audit` が PMID・DOI のある evidence.md 項目を PubMed から再取得して一致度を評価し（タイトル 0.4、筆頭著者 0.3、年 0.2、誌名 0.1；claude-scholar 参考）、別の論文を指す DOI を失敗とし、撤回・懸念表明・訂正を表示する。
- レビュー反映（コードレビューと非開発者による試用）：カード・リマインダー・サブエージェントカードは論文フォルダ内でのみ表示。チャットでのモード切替は短い命令にのみ反応（質問では切り替わらない）。段落内の AI 的表現をすべて報告し *MUST FIX* と *consider* に区別。学習した文体は 3 本以上で初めてチェックに反映。学術文チェックと strict は原稿セクションのみ（参考文献・回答書・メモは対象外）。誤検出を削減（太字の小見出し、HR/OR/Table/P value、根拠の強さ判定の名詞・形容詞）。`style preserve` は斜体を無視。計画書チェックはチェック済みの選択肢を認め、不足項目を名前で表示。`style card` が韓国語のセクション名も受け付ける。ヘルプに執筆ツールをチャット例と共にまとめた。エラーメッセージを平易に。README に日常の使い方 5 ステップを追加。
- 2 回目のレビュー反映："정리"、"후보"、"추천"、"보완" の依頼でもセクションカードを表示。原稿作成がブロックされたとき正確な理由を表示（何行目のどのプレースホルダー、承認未チェック、空の項目、承認後の計画書変更）。コアカードが「使わない」とする 9 語（leverage、showcase、realm、underscore、intricate、paramount、seamless、holistic、meticulous）は必須修正となり strict モードでブロック。統計用語 "high leverage" は除外。 独立コードレビュー：使える論文がない学習実行は以前に学習した文体を上書きしない。修正規則の承認は完全一致のみ（"used" の承認で "caused by" がチェックされない）。新しい論文の evidence.md のコメント例を項目として読まない。学習した `Style/profile/` を git 対象外にし、`init` が PDF と学習プロファイル用の `.gitignore` を作る。根拠の強さ判定が否定文・差なしの結果（"showed no difference" は報告）、名詞 "causes"、"have shown" を正しく扱う。チャットのモード切替は文頭が依頼のときのみ反応し、MANUWRIGHT_WRITING_MODE が優先される場合は伝える。文献検索の依頼（"학술 검색"）と図表のタイトルはスタイルカードを呼ばない。存在しないファイルと重複 Evidence ID は 1 行のエラー。"plays a key role" は提案、"plays a crucial role" は必須修正。"valuable insights"、"promising avenue"、"transformative"、"foster" を報告。"Fig."、"ref."、"mo." で文を区切らない。番号付き所属は数字始まりの指摘から除外。`style edits --git` は存在しないリビジョンを知らせる。

### v1.8.30 (261006)

- 新コマンド `manuwright check`：最新バージョンか、エージェントごとの manuwright プラグイン（Claude Code・Codex：登録フォルダとバージョン、opencode：スキル）、メインモデル（`claude` のようなエージェント名は指摘）、OpenRouter レビュアー使用時のキー、自動更新、エージェント規則が古い登録済み論文を 1 画面に表示し、✗ ごとに直すコマンドを示す。
- `manuwright init --refresh-rules --all` が登録済みのすべての論文を更新する。`manuwright update` はインストール後にこれを 1 回尋ねる（対話端末のみ）。
- `manuwright setup` は初回に自動更新を推奨する（Enter = on）。
- 修正：Codex の登録元フォルダがまだ存在すると `agents update` が付け替えられなかった（"already added from a different source"）。既存の登録を削除して追加し直すようにした。
- テストが実際の `~/.manuwright` に論文一覧・設定を書き込まない（共通の `MANUWRIGHT_HOME` フィクスチャ）。

### v1.8.29 (261006)

- `manuwright update` はインストールに成功するとエージェントアダプターの更新まで続けて行う：新しくインストールした CLI で `manuwright agents update` を実行し（`--no-agents` で省略）、`manuwright init --refresh-rules` が必要な登録済み論文フォルダの一覧を表示する。
- Windows（uv インストール）：表示される更新コマンドは 1 回の貼り付けでインストールと更新を行う：`uv tool install --force ...; if ($?) { manuwright agents update }`（PowerShell 5・7 の両方で動作）。

### v1.8.28 (261006)

- `manuwright guide`・`rules` が引用されたガイドを漏れなく見つける：ガイド名の直後に韓国語が続く場合（`writing_guide.md에`）、`\b` がハングルを単語文字とみなすため見落としていた。`./docs/x.md`、`engine/docs/x.md`、Windows パス、同じガイドフォルダ内のファイルも、本文と引数の両方で認識する。
- `manuwright guide a b c` で 1 つの名前が誤っていても有効なガイドは表示し、誤った名前は候補とともに報告して非ゼロで終了する。
- CLI が起動するスクリプト・フックも UTF-8 で出力する（`PYTHONIOENCODING`、設定済みならそのまま）。韓国語 Windows の cp949 パイプで失敗しない。
- docs/workflow_reference.md に `manuwright rules`・`manuwright guide` を追加。テストは規則末尾のガイド一覧を、WORKFLOW.md が引用するガイドと先頭まで 1 行ずつ照合する。

### v1.8.27 (261005)

- 新コマンド `manuwright guide [name ...]`：規則はガイドを `docs/<name>.md` として引用するが、論文フォルダには `docs/` がない（ガイドはインストール済みエンジンにある）。`manuwright guide` で一覧、`manuwright guide writing_guide qc_guide` で 1 つ以上を全文表示（`docs/…md` のパスも可、誤字には候補を提示）。表示したガイドの末尾に、そのガイドが引用する他のガイドを示す。
- `manuwright rules`（全体または 1 節）の出力末尾に、その内容が引用するガイドの一覧とすぐ使える `manuwright guide …` コマンドを付け、読み漏れを防ぐ。`docs/` なしで名前だけ書かれたガイドも含む。
- 論文のエージェント規則（AGENTS.md、CLAUDE.md、GEMINI.md）と manuwright スキルに、ガイドの場所と各ステップで該当ガイドを `manuwright guide` で読むよう案内を追加。既存の論文：各論文フォルダで `manuwright init --refresh-rules`。
- CLI が UTF-8 で出力するため、韓国語 Windows（cp949）でエージェントがパイプ経由で規則・ガイド（韓国語、✅ 🔒）を読んでも失敗しない。

### v1.8.26 (261003)

- リリースタグの自動化：`main` で tests が通ると、新しい `release` ワークフローが `harness/__init__.py` のバージョンで `vX.Y.Z` タグと GitHub Release（この変更履歴からノートを作成）を作る。タグが既にあればスキップ。バージョンを上げたマージが手動タグなしで `manuwright update` に届く。
- style-pass フックが貼り付けたターミナルログに反応しない：「学術スタイル」の依頼を探す際、パス・URL・識別子（リポジトリ名 `Academic_writing_...` など）を無視するため、"Restart to apply changes" で終わるインストールログを変換依頼と誤認しない。

### v1.8.25 (261003)

- `manuwright setup`：OpenRouter キーをクリップボードから取り込めるようにした。PowerShell を起動した Windows Terminal では、v1.8.24 以降も貼り付けた文字が非表示のキー入力に届かなかった。キーをコピーして空の入力で Enter を押すと、クリップボードのキーをマスク表示して（OpenRouter キーの形のときのみ、Y/n）確認後に検証・保存する。macOS では pbpaste でクリップボードを読む。

### v1.8.24 (261003)

- `manuwright setup`：Windows（および矢印キーメニューのない端末）ではメインモデルを空の入力欄ではなく番号付きリストから選ぶ。リストと矢印メニューの両方で、各モデルを実行するエージェント CLI のインストール状況（"Claude Code installed"、"Codex not installed"）を表示し、実行できるモデルを先に並べる。モデル id の直接入力も可能。`claude` のようなエージェント名はモデル id ではなく、同じモデルのレビュアーを検出できないため、案内付きで再入力を求める。エージェントレビュアーの入力前にエージェントごとのインストール状況を表示する。
- `manuwright setup`：標準の PowerShell ウィンドウで OpenRouter キーを Ctrl+V で貼り付けても何も表示されなかった。コンソールが Ctrl+V を貼り付けた文字ではなく制御文字としてプログラムに送るため。非表示のキー入力で Ctrl+V を受けると Windows のクリップボードを直接読み、矢印キー・ファンクションキーがキーに混ざらないようにした。

### v1.8.23 (261003)

- Windows：`manuwright agents update`（および Obsidian 接続ステップ、エージェント確認、`opencode models`）はエージェント CLI を PATH 上のフルパスで実行する。`muse` など npm でインストールした CLI は `.cmd` シムで、`shutil.which` は見つけるが Windows の CreateProcess は名前だけでは見つけられず、`FileNotFoundError: [WinError 2]` で停止していた。それでも起動できないプログラムはそのエージェントのエラーとして表示し、残りのエージェントは続行する。

### v1.8.22 (261003)

- `manuwright agents update` は登録済みのパスを更新せず、Claude・Codex の marketplace を現在のエンジンフォルダから再登録する。再インストールで別の Python が選ばれると（`python3.11` → `python3.12` site-packages）削除済みフォルダを指して失敗していた（Claude `ENOENT`、Codex `marketplace root does not contain a supported manifest`）。Codex の `marketplace upgrade` は Git marketplace しか更新しないため、ローカルの marketplace は更新されなかった。
- マニュアル：更新の確認方法（`manuwright --version`、`update --check`、`claude|codex plugin marketplace list`）。

### v1.8.21 (261002)

- Windows（uv インストール）：`manuwright update` は実行中の `manuwright.exe` の中から `uv tool install --force` を実行しない。Windows は実行中の exe を置き換えられず、再インストールの失敗で半分削除されたインストールが残った（`ModuleNotFoundError: No module named 'manuwright'`）。エージェントセッションを閉じて新しいターミナルで実行するコマンドを表示し、同じコマンドで壊れたインストールも修復できる。
- 新しいリリースがなければ `manuwright update` は現在のバージョンを再インストールせず "up to date" と表示する（`--to` 指定時は再インストール）。

### v1.8.20 (261002)

- Windows（非 UTF-8 コードページ、例：韓国語 Windows の cp949）：`manuwright setup` の Obsidian ライブラリ接続確認中にバックグラウンドスレッドから `UnicodeDecodeError` のトレースバックが表示される問題を修正。エージェント CLI（`claude`/`codex`/`agy mcp`、`opencode models`）、`git ls-remote`、`uv pip freeze`、`doctor` のフック確認の出力をシステムのコードページではなく UTF-8 で読む（デコード不能なバイトは置換）。

### v1.8.19 (261001)

- `manuwright init --refresh-rules`（既存の論文フォルダ内で）：エージェント規則ファイル（AGENTS.md、CLAUDE.md、GEMINI.md）だけをインストール済みエンジンに合わせて更新、旧ファイルは `.bak` に保存。`manuwright update` が案内。テンプレートのチェックアウトは `git pull` で。

### v1.8.18 (261001)

- 補足資料：`project.json` に `supplements` リストを追加（例：`drafts/supp_table_1.md`）。表と同様に検査し、`supplementary_<名前>` として別ファイルで出力。`tables` に `supp…` ファイルを入れる、または同じ表番号が 2 回出る場合は拒否（本文の Table N を上書きするため）。

### v1.8.17 (261001)

- `manuwright verify`（status、packet、build も）が現在の論文フォルダの project.json を自動で使用。別の場所でのみ `--project` が必要。

### v1.8.16 (261001)

- チャット承認：著者がチャットで計画を承認（「승인」）すると、エージェントが `manuwright approve <plan> --kind analysis|draft --approved-by 名前 --quote "..."` で記録。チェックボックスに誰が・いつ・どの言葉で承認したかを書き、ハッシュ付き記録を残すので plan-first フックが進行を許可。エージェント自身の判断での承認は引き続き禁止。
- 論文ごとの解析環境：`manuwright env` が `data/requirements.txt`（pandas、numpy、scipy、statsmodels、matplotlib、openpyxl）で uv 管理の Python 3.12 を論文フォルダ外に作り `data/environment.lock.txt` を記録。`manuwright run <script>` で解析スクリプトを実行。システム・Homebrew・pyenv の Python が壊れていても解析可能。
- `manuwright setup` の OpenRouter キー入力で、入力・貼り付けた文字ごとに `*` を表示（Backspace 可）、入力後 `sk-or-v1...abcd (N characters)` の形で受け取ったキーを示してから確認。

### v1.8.15 (261001)

- 個人ライブラリ（`manuwright library`、`~/.manuwright/library/`）：投稿先ジャーナル用・チーム用・個人用に保存する Word スタイルと Word テンプレート（`manuwright target` でそのジャーナル用を推奨）（`docx.reference` でビルド原稿の土台になる）、新しい論文ごとにコピーされるチーム情報、新しい論文の `Style/` にコピーされる文体（自分・landmark・投稿先のアンカー、用語集、style spec）。文体抽出とチーム情報の入力は manuwright skill のエージェント作業。
- Word スタイルと参考文献形式は論文ごと：新しい `manuwright target`（論文フォルダ内で実行）が投稿先ジャーナルとその論文の Word スタイルをメニューで選び、その `project.json` に保存。`manuwright setup` は Word スタイルを尋ねなくなった。`manuwright init` が案内。
- `manuwright setup` で OpenRouter レビュアーを選ぶと API キーを入力（非表示、OpenRouter で確認、`~/.manuwright/secrets.json` に本人のみ読める形で保存、config.json には保存しない）。`OPENROUTER_API_KEY` がなければ `critical_review.py` がこのキーを使用。
- レビュー後の強化：`--replace` は新しいテンプレートを先に準備してから置換、テンプレートが本物の .docx か確認、テンプレートの行・ページ番号を重複させない、`docx.reference` は論文フォルダ内のみ許可し `build.json` に相対パスで記録、`target` で Enter がスタイルを勝手に変えない、OpenRouter キーは本人専用ファイルに原子的に保存、`doctor` が保存済みキーを認識、`writing import` はエンジンの案内・例ファイルを除外。

### v1.8.14 (261001)

- `manuwright setup` にレビュアーごとの課金方式を表示：エージェントは "Claude Code (subscription)" など、OpenRouter は "pay per use"、opencode は "opencode Go subscription"。レビュアーの役割とメインモデルが執筆モデルであることを 1 行で案内。

### v1.8.13 (261001)

- `manuwright setup` でモデルを入力せずメニューで選択：メインモデルは一覧、エージェント・OpenRouter・opencode のモデルは矢印キーのチェックリスト（Space で選択、数字キーで推奨セット、Esc で現状維持）。POSIX 端末がない場合は番号選択。「独立でない」判定が `claude-opus-5-5` と `anthropic/claude-opus-5.5` を同一モデルとして扱う。

### v1.8.12 (261001)

- レビュアー推奨モデル：`manuwright setup` が OpenRouter（balanced、budget、strong）と opencode（Go、Go budget）の推奨セットを番号で提示。GLM、Kimi、MiniMax、DeepSeek、Qwen、Xiaomi MiMo、Meituan LongCat の最新モデルを実際の一覧で確認し、レビュー 1 回の概算費用を表示。入力した ID には近い候補を提案。`manuwright models` でセットを表示。既定の OpenRouter モデルは balanced セットに変更。無料・contributor 版はプロンプト保存の可能性があるため除外。

### v1.8.11 (261001)

- Obsidian 接続時の端末フリーズを修正：エージェントの状態確認（`codex`/`claude`/`agy mcp …`）を端末から切り離して実行。エージェント CLI が端末を raw モードのまま残し Enter が効かなくなる問題を解消。質問前に端末を復元し、Ctrl-C/Ctrl-D は「いいえ」として扱う。

### v1.8.10 (260930)

- ジャーナル別参考文献形式：`project.json` の `"journal"`（または `format-references --journal`）で 14 プリセット — ICMJE/Vancouver、AMA（JAMA）、NEJM、Lancet、Spine、The Spine Journal、BJJ、JBJS、Neurospine、J Neurosurg Spine、Global Spine J、CORR、Asian Spine J、Eur Spine J。著者数の打ち切り、ページ・号・月・DOI 形式、CORR のアルファベット順、隣接引用のまとめ（`[1–3]`、Word 上付き）。`--fetch` が PubMed の完全な書誌をキャッシュ。

### v1.8.9 (260930)

一括リリース：

- `manuwright setup`：メインモデル、レビュアーとそのモデル、Word スタイル、自動更新、Obsidian ライブラリを一度に設定する対話型コマンド。
- DOCX スタイルを設定可能に：`manuwright config set docx.<キー> <値>` で既定スタイルを保存（フォント、サイズ、見出し・小見出しサイズ、行間、余白、行番号 continuous/page/off、ページ番号 center/right/off）。`project.json` の `"docx"` ブロックが論文（投稿先ジャーナル）ごとに上書き。適用スタイルは `build.json` に記録。どちらもなければ出力は従来どおり。
- `manuwright obsidian install`：Obsidian プラグインを GitHub の最新リリースから選択した vault にインストール（先に確認、有効化、MCP アクセスは任意、上書きしない）。プラグインがなければ `agents install` が提案。
- Obsidian 連携を任意（推奨）と明記。プラグインがない場合、`agents install` は 1 行の推奨案内のみ表示。
- v1.8.8 後の CI 修正：ホームディレクトリのない環境でもレビュアー設定を読めるように。Windows で POSIX パス文字列を比較していたテストを修正。

### v1.8.8 (260930)

1 つのまとめリリース（著者の要望により、修正ごとではなくまとめてバージョンを上げる）：

- **任意のレビュアー、任意のモデル。** `critical_review.py --reviewers agent[:model]` が `openrouter:<id>`、`claude`、`codex`、`opencode`、`muse`、`agy` を受け付け、それぞれモデルを指定可能。ローカル CLI は空の一時フォルダで読み取り専用/plan モードで動作し、テキストのみで回答するよう指示（そうしないと Antigravity がシェルツールを使おうとして headless で自動拒否され、出力が空になった）。デモ原稿で試験：Codex、opencode（kimi-k3）、Muse、Antigravity、OpenRouter の 4 モデルがすべて完全なレビューを返した。
- **設定。** `manuwright config set main-model|review.reviewers|review.openrouter-models|review.<agent>-model ...`（および `unset`）。レビューは既定でこの設定を使う。main モデルと同じモデルのレビュアーは `not_independent` と表示。
- **Obsidian 連携。** `manuwright obsidian status|connect` が「Academic Paper Citation Manager」の MCP サーバー（`rag-obsidian`）を Claude Code、Codex、opencode、Antigravity、Muse に登録（先に確認し、接続済みはスキップ、編集する JSON はバックアップ）。プラグインがあれば `manuwright agents install` が接続を提案。`manuwright evidence import-obsidian <citekey>` は vault ノート（CSL 項目と AI 要約）を `abstract-only` の根拠項目にする。この Mac で確認：Codex、Muse、opencode が MCP でライブラリを呼び出した。Claude Code は接続済み、Antigravity は初回の MCP 呼び出しを対話的に許可する必要がある。
- マニュアル：投稿段階（バインディング、チェックリスト、レビュー回数、stale、ビルド）、Obsidian・レビュアーの節を追加。
- 414 tests 通過。

### v1.8.7 (260930)

- **PubMed 取り込みの参考文献文字列**：`search_pubmed.py` が "et al.." と書き、タイトルと誌名の間のピリオドが抜けていた（"...: A meta-analysis J Back Musculoskelet Rehabil"）ため、ビルドされたすべての参考文献リストに現れていた。修正しテストを追加（旧テストは二重ピリオドを前提にしていた）。合成デモ論文の最初の DOCX パッケージを目視確認中に発見。

### v1.8.6 (260930)

2 回目のエンドツーエンド試験：4 つのエージェントがセクションを分担（Codex が Methods、Antigravity が Results、Muse が Introduction、opencode が Discussion）。Claude が Title/Abstract/Conclusion を書き、draft profile は PASS。Codex が独立した semantic reviewer を担当（1 回目 13 件、2 回目に 12 件解決、1 件は Rule 9 に従いユーザーへ）。途中で見つけて直したエンジンの問題：

- 編集時の lint hook が論文独自の用語集を無視し、承認済み計画が選んだ用語（"MIS"）を禁止語として指摘し続けた。最も近い `project.json` の `terminology` を `verify` と同様に読むよう修正。
- `init` で作る manifest には `ai_usage.json`/`checklist.json` が含まれ、これら投稿用の記録ができる前は `verify --profile draft` と `packet` が "No such file" で停止していた。存在するまでスキップするよう修正。submission profile は引き続きブロック。
- `manuwright search "<query>"` がドキュメントどおり動作（`search` サブコマンドを省略可）。
- スクリーンショット付きユーザーマニュアルを新設：`docs/manual.md`、`docs/manual.ko.md`。
- 406 tests 通過。

### v1.8.5 (260930)

合成臨床試験データでのエンドツーエンド試験（init、解析計画、承認、解析、表、検査）で発見：

- **テンプレートの hook が `cd` 後に黙って無効になる問題**：`.claude/settings.json` が `sh scripts/hooks/run.sh ...` を相対パスで呼んでいた。エージェントがシェルで移動するとすべての hook が exit 127 で失敗し、Claude Code はこれを非ブロッキングのエラーとして扱うため、plan-first の書き込みが許可されていた。hook コマンドを `$CLAUDE_PROJECT_DIR` 基準に固定。無関係なフォルダから gate を実行する回帰テストを追加。
- `verify` が "one or more declared artifacts are missing" の代わりに欠けているファイル名を表示。
- 同じ試験で確認：計画承認前は解析スクリプトをブロック、`record-approval` 後は許可。draft plan 未承認で Results セクションをブロック。表の数値 50 個が結果 CSV と一致。誤った平均（61.2）を最も近い実際の値（60.4）とともに検出。
- 403 tests 通過。

### v1.8.4 (260930)

- **新しい README**：人気のエージェントツールのリポジトリ形式に刷新。ロゴ、一行紹介、バッジ、導入前/導入後、仕組み、エージェント別インストール、コマンド、ワークフロー、FAQ（英・韓・日・中）。旧 README の内容はそのまま `docs/guide/overview*.md` へ、変更履歴は `CHANGELOG*.md` へ移動。
- **ロゴ**：チェックマークで切り抜いた万年筆のペン先（職人 + 検証）。Antigravity で制作。`assets/logo.png`（メイン）、`assets/logo-alt.png`（ペン先からチェックが伸びる版）。それぞれ透明なダークモード版と元画像を同梱。
- WORKFLOW Rule 12 のバージョン・変更履歴の更新先を plugin manifest、README のインストールタグ、`CHANGELOG*.md` に変更。

### v1.8.3 (260930)

- テスト分離：インストール版テストが一時プロジェクトを実際の `~/.manuwright/projects.json` に登録していた。一時的な `MANUWRIGHT_HOME` を使うよう修正。エンジン変更なし。

### v1.8.2 (260930)

- **`paperflow` を `manuwright` に改名**（"manuscript" + "-wright"、playwright のように「作る職人」）。`paperflow` は PyPI と GitHub で既に使われていた。コマンド `manuwright`、パッケージ `manuwright/`、plugin `manuwright@manuwright`、skill `manuwright`・`manuwright-verify`、設定フォルダ `~/.manuwright`、環境変数 `MANUWRIGHT_*`。以下の過去の項目はリリース当時の名前のまま。
- v1.8.0/1.8.1 からの移行：旧インストール（各エージェントの `paperflow` plugin・skill、`uv tool uninstall paperflow`）を先に削除し、`manuwright` をインストールして `manuwright agents install` を実行。プロジェクト一覧と設定を残すには `~/.paperflow` を `~/.manuwright` に移動。

### v1.8.1 (260930)

- **Codex の強制を修正**：Codex は `apply_patch` でファイルを書き、patch を `tool_input.command` に入れる（`file_path` なし）。そのため plan-first ゲートが Codex で動作していなかった。gate・lint hook が patch 内のすべてのファイルパスを読むよう修正し、hook matcher に `apply_patch` を明記。v1.8.0 インストール後の実際の Codex セッションで発見。
- `doctor` の pytest 警告はソース checkout でのみ表示。`paperflow agents` の出力が子プロセスの出力と混ざらないように修正。
- 401 tests 通過（Codex patch テスト +3）。

### v1.8.0 (260930)

マイルストーン：**2 方式の配布**。同じエンジンを clone して使うテンプレート（A、従来どおり）としても、Claude Code・Codex・Antigravity・opencode・Muse 用アダプター付きのインストール型 `paperflow` CLI（B）としても使える。v1.7.6〜v1.7.10 をまとめ、以下を追加：

- README「インストール：2 つの方式」節、`docs/migration_guide.md`（コピーしたフォルダの任意・非破壊移行、A 方式の更新ファイル一覧）。
- `docs/distribution_plan.md` を実装済みに更新。
- `paperflow update` はリリースタグ `vX.Y.Z` を更新チャネルとして使う。

### v1.7.10 (260930)

- **フェーズ 4、エージェントアダプター**：1 つのインストールに Claude Code・Codex 用 plugin（skill `paperflow`・`paperflow-verify`、セッション規則・plan-first ゲート・lint・style の hook）、Antigravity（`agy`）用のルート `plugin.json`、Muse・opencode 用 skill を同梱。`paperflow agents install|update [--only ...] [--dry-run]` が各エージェントのネイティブコマンドを実行。インストール済みエンジンフォルダを plugin ルートとして使うため、アダプターは常に CLI と同じバージョン。plugin hook は `paperflow hook <name>` を呼び、独自 hook を持つテンプレート checkout では何もしない。plugin と CLI のバージョン差を警告し、自動更新が有効ならバックグラウンドでアダプターを更新。
- `paperflow init` が共通の `docs/agent_bootstrap.md` の規則を `CLAUDE.md`/`AGENTS.md`/`GEMINI.md` に書き込む。
- 398 tests 通過（アダプター +8）。`claude plugin validate`・`agy plugin validate`・`muse skills validate` で検証。

### v1.7.9 (260930)

- **フェーズ 3、セットアップと更新**：`paperflow init`（エンジンのテンプレートから論文フォルダを作成、上書き・承認チェックなし）、`paperflow rules [keyword]`、`paperflow update [--check|--to]`（タグ付きリリースを再インストール、ログ記録、1 コマンドでロールバック）、任意の `paperflow config set auto-update on`。自動更新は patch リリースのみ・1 日 1 回まで。登録済みプロジェクトがエンジンを固定しているか、有効な semantic review / human signoff がある場合は適用せず待機。
- manifest の `engine` 固定（例：`">=1.8,<1.9"`）。不一致なら `verify` が `engine_pin` BLOCKED。
- 390 tests 通過（lifecycle +10）。

### v1.7.8 (260930)

- Windows CI 修正：v1.7.5 のテスト 2 件がスナップショットキーを `/` で比較していた。キーは OS の区切り文字を使う。期待値を `Path` で生成するよう修正。エンジン変更なし。

### v1.7.7 (260930)

- **インストール型 CLI、フェーズ 2（プレビュー）**：`pyproject.toml` でエンジンを `paperflow` としてパッケージ化（`uv tool install git+...@tag`）。`paperflow doctor|status|verify|packet|build|record-approval` は `python -m harness` と同等。`paperflow citations|numbers|gate|lint|verify-all|search|...` は各スクリプトを同じオプションで実行し、省略されたプロジェクトパスを現在のフォルダから補う。wheel は許可リストのみ（コード・用語集・WORKFLOW・docs・gate テンプレート）。PDF・profile・原稿・データは含まない。
- `check_gate.py` / `verify_all.py`：プロジェクトルート用 `--base-dir` を追加（既定値は変更なし）。
- CI が wheel をビルド・インストールし、パッケージ外でインストール版テストを実行。380 tests 通過（インストール専用 +3）。

### v1.7.6 (260930)

- **配布計画**（`docs/distribution_plan.md`）：1 つのリポジトリで 2 方式。A は従来どおり clone して使うテンプレート。B（v1.8.0 予定）はインストール型 `paperflow` CLI と Claude Code・Codex・Antigravity（`agy`）・opencode・Muse 向けの薄いアダプター。更新は自動で確認し、適用は明示的に行う。任意の自動更新は論文の有効なレビューを stale にしない。Codex（gpt-6-astra）とレビューし、Spec Kit・OpenSpec・caveman・ponytail と比較。
- **フェーズ 1 互換性契約**（`tests/test_compat_contract.py`、22 tests）：全スクリプトがインストールなし・無関係な cwd（空白・非 ASCII パス）・`PYTHONPATH` なしで動作。従来の citation/number の既定パスはエンジン基準のまま。gate hook はイベント cwd から編集ファイルを解決。1 プロセス内の 2 つの manifest は独立。
- 379 tests 通過。

### v1.7.5 (260929)

Claude + Codex（gpt-6-astra）共同レビューによる改善。

- **提出記録をフィールド単位で検証**：チェックリスト項目ごとに一意の id が必要、PASS には原稿内の位置、NOT_APPLICABLE には理由が必要、その他のステータスは失敗。以前は `{"status":"PASS"}` だけで通過していた。AI 使用時は `tools` の各項目に `tool` と `role` が必要。
- **abstract の同一性**：manifest の `abstract` は公開 `artifacts` に含まれる必要があり、公開される abstract ファイルは必ず宣言する。別ファイルの検査や無言のスキップを防ぐ。
- **プロジェクト用語集・Style Spec**：manifest に任意キー `terminology`・`style_spec` を追加。lint はプロジェクト用語集を使い、`style_metrics` が `check_style.py` を実行し、両ファイルが review snapshot に入る。
- **失敗理由の表示**：harness の `detail` に `False` ではなく最初の問題（ファイル・行・値）を表示。packet にチェックリスト・AI 記録を含め、ハッシュのみの `omitted_sources` を一覧表示。
- **事前点検**：`doctor` が `python_supported` を報告し、Claude gate hook を実際に実行し（`hooks.ok`）、`warnings` を出力。hook のエラーは黙って通過せず WARNING を出力。Python がない場合 `run.sh` が警告。`requirements-dev.txt` を新設（CI で使用）。
- **コンテキスト削減**：フォルダツリー・ファイル役割表・コマンド一覧・PubMed オプションを毎セッション読み込まれる `WORKFLOW.md`（56 KB → 30 KB）から `docs/workflow_reference.md` へ移動。コマンド例は `python scripts/...` 形式に統一。`/verify` の例に `--cross-check` を追加。
- 357 tests 通過。`docs/harness_guide.md` v1.0.5。

### v1.7.4 (260908)

- **`profile/` テンプレートを同梱**：`profile/example_authors.md`（責任著者・共著者・funding 定型文・IRB/臨床試験登録の placeholder 骨格）と `profile/example_journals.md`（13 誌の完成例 — 本文引用形式、著者 cutoff、page range、ORCID 方針、投稿チェックリスト）。コピーして `profile/authors.md`・`profile/journals.md` として使い、その 2 ファイルは引き続き gitignored。
- `.gitignore`：`profile/` → `profile/*` と否定パターン。git は親ディレクトリが除外されているとその配下のファイルを再包含できないため、従来のパターンではテンプレートを追加できなかった。実際の profile ファイルは引き続き無視される（実証確認済み）。
- **テスト移植性の修正**：`test_cli_verify_hash_resolves_relative_paths_from_project_root` がこのテンプレートリポジトリにしか存在しない `drafts/05_results.md` をハッシュしていたため、`drafts/` を論文ごとに分ける実プロジェクトでは常に失敗していた。ハーネス自身が同梱するファイルをハッシュするよう変更。

### v1.7.3 (260908)

- 韓国語 Windows で v1.7.2 を検証：344 テスト、CI 9/9、実 CLI による合成エラー注入シナリオ 37 件 — v1.7.1 の draft/revision 25 件に加え、`numeric_scope`（numeric_artifacts/除外なしで結果以外のセクションに数値、空の理由、結果ファイルの除外試行、バインド済みファイルの除外試行）・`revision_scope`（REVn があるのに元セクションを列挙、CHANGE 対象が artifacts にない、REV2 レターに REV1 artifacts）の新規 12 件。すべて設計どおりブロック/通過。
- `docs/project.example.json`：v1.7.2 の新フィールド `numeric_exemptions` キーをテンプレート manifest に追加。
- README ko/ja/zh：v1.7.2 の changelog 項目をローカライズ（英語のみだった）。ヘッダー → v1.7.3；`harness/__init__.py`（doctor）→ 1.7.3；`docs/harness_guide.md` → v1.0.3。

### v1.7.2 (260907)

- revision claim と各セクションの最新版を実際の投稿ファイルにバインド（`revision_scope`）。
- 数値チェック対象から漏れた原稿ファイルを拒否；結果以外のセクションの除外は `numeric_exemptions` に明示的な理由が必要（`numeric_scope`）。
- ヘッダーに数字が含まれていても p 値の表カラムを区切り行から認識；ヘッダーの数字チェックは維持。
- doctor のバージョンを同期し、submission scope の回帰テストを追加。

### v1.7.1 (260908)

**v1.7.0（PR #1）merge 後の検証 — 欠陥 4 件修正、ドキュメント同期**

- **v1.7.0 では CI が一度も実行されていなかった。** `.github/workflows/tests.yml` の OS マトリクス行が setup-python の `with:` 配下に誤って入り、すべての実行が YAML 解析段階で失敗（0 秒）。3 OS × 3 Python のマトリクスが実際に実行されるようになった（main で 9/9 成功）。
- **Windows cp949:** 新規の `test_harness.py` / `test_review_regressions.py` が `encoding='utf-8'` なしでファイルを読み、韓国語 Windows で 3 件失敗 — 停止していた CI に隠れていた。修正；333 テスト成功。
- **ビルドのファイル名:** `harness build` が UTC 日付を付与し（KST 00〜09 時は前日の `_YYMMDD`）、revision パッケージに `_REVn` も付けていなかった（Rule 5）。初回投稿は `manuscript_YYMMDD.docx`、revision は `manuscript_REV1_YYMMDD.docx` / `response_letter_REV1_…` / `table_N_REV1_…` に。合成 REV1 ビルドテストを追加；`docs/harness_guide.md` v1.0.1。
- **`CLAUDE.md` が `WORKFLOW.md` を import**（`@WORKFLOW.md`）— 「先に読め」という指示に頼らず、Claude Code が共有ルールを自動読み込み。`WORKFLOW.md`/README に残っていた「CLAUDE.md がコアルールファイル」という参照を `WORKFLOW.md` に修正。
- 合成プロジェクトで実 CLI によるエンドツーエンド検証：draft プロファイル 12 件・revision プロファイル 13 件のエラー注入シナリオ（未登録引用、`todo` evidence、CSV にない数値、承認後の plan 変更、ghost revision、未回答/placeholder 回答、REV2↔REV1 baseline）がすべて設計どおりブロックされた；DOCX 構造は `docs/docx_guide.md` と一致。

### v1.7.0 (260906)

- F01–F09 を修正：引用 status/重複 ID、p 値の境界、placeholder、ゲート identity、plan の完全性、revision baseline、reviewer fallback。
- 共有 WORKFLOW.md と標準 AGENTS.md・GEMINI.md ブートストラップを追加。
- manifest ベースの検証プロファイル、context-bound な結果値、content-bound な承認、review packet/state、ゲート付き DOCX パッケージングを追加。
- セットアップ・移行・残る制限は [shared engine guide](docs/harness_guide.md) を参照。

### v1.6.4 (2026-08-30)

**ハーネス全体レビュー（Claude Fable）— 欠陥 16 件修正、回帰テスト 33 件**

- **ゲートの false-PASS / false-FAIL / クラッシュ（HIGH）:** `check_citations.py` が不正・非 ASCII の `[EVID:…]` タグ（`o'brien_2021`、`müller_2020`）をトークン 0 件で PASS させていたのを FAIL に；`search_pubmed.py` は生成 id を slugify し姓全体を使用。`check_numbers.py`：results CSV 行の余剰フィールドでクラッシュしない；原稿の `p<0.001` が CSV セル `<0.001` と一致（同等またはより緩い bound）；大文字 `P<0.05` も p 比較として認識；`L4-5`・`C5-6`・`COVID-19`・`ICD-10` の接尾数字は構造表記として除外；ROUND_HALF_UP も許容（2.675 → 2.68）。
- **強制 hook が実際に有効に:** hook を新設 `scripts/hooks/run.sh`（`py` があれば py、無ければ `python3`）経由で実行 — 従来 macOS/Linux では全 hook が exit 127 となり Rule 7・8 の強制が無音で無効だった。`enforce_gates.py` は承認チェックボックスが**存在しない** plan も未承認扱い（Rule 9 の文言が実際には強制されていなかった）。
- **`check_gate.py`:** artifact パスをスラッシュ非依存で比較（`drafts\05_results.md` == `drafts/05_results.md`、`--verify-hash`/`--cross-check` 含む）；複数ブロックの gate ファイルを `artifact:` 単位で分割し `--artifact` で選択 — 前ブロックの FAIL が後ブロックの PASS に隠れない；複数ブロックで `--artifact` 無しなら loud FAIL。`_TEMPLATE.GATE.md` に記載。
- **`check_response_coverage.py`:** 引用形の角括弧（`[12]`、`[3-5]`、`[EVID:id]`）を placeholder として扱わない — 文献引用付きの反論が通る。
- **細部:** `check_abstract.py` half-up 丸め；`format_references.py` の author-year モードで `author_year_keyword` id を許容（`evidence_guide.md` v0.3.1 と整合）；`compile_response_docx.py` が "# Response to Reviewers" を "Response: to Reviewers" に壊さない；`check_citations`/`check_numbers`/`check_coverage` でコードフェンス後の行番号が正確；`check_coverage.py` は markdown 表の行を個別集計；`check_abbreviations.py` の allowlist が `COVID-19` を語幹で一致；`lint_manuscript.py` はイタリック `*p* = .02` を捕捉し "group = 30" は誤検出しない。
- テスト 262 → 295。

### v1.6.3 (2026-07-02)

**機械的な投稿エラーチェッカー 3 種（advisory 優先）**

- **`scripts/check_crossrefs.py`** — 本文の "Table N"/"Figure N" 言及を実際の `table_*.md`・figure legend 項目と照合：broken reference（これまで何も捕捉できなかった desk-reject 要因）・未引用 table/figure・初出順序。"Tables 1 and 2"・"Figure 2-4"・"Fig. 1A" に対応；コードフェンス/HTML コメントは無視；inventory が無い場合は全件誤検出せず loud にスキップ。既定 advisory、`--fail-on-broken`/`--fail-on-unreferenced`/`--fail-on-order` でゲート化。
- **`scripts/check_abbreviations.py`** — 略語の初出定義 audit。abstract/本文は独立 scope（ジャーナルは両方要求）。`ABBREV_UNDEFINED`/`ABBREV_DEFINED_AFTER_USE`/`ABBREV_REDEFINED`/常時 advisory の `ABBREV_SINGLE_USE`。意図的に advisory — 検出は大文字のみ（2-6 字、`-数字`、複数形 s）、統計略語は既定許可（CI、SD、OR、HR...）+ `--allow` で拡張；`--strict` は定義問題のみゲート化。
- **`scripts/check_response_coverage.py`** — ghost-revision ゲートの裏面：response letter は**すべての**査読コメントに答えたか？ `Reviewer #N:`/`Comment N)`/`Response:` 構造を解析し、未回答・空回答・`[placeholder]` を遮断、`--comments` で元コメントファイルと照合（`COMMENT_UNANSWERED` は失敗；元が解析不能なら警告、`--strict` で失敗）。既定 fail — コメント漏れは二値的欠陥。
- 設計原則（著者フィードバック反映）：機械化は二値的事実のみ、判断は人間+LLM。ドキュメント更新（`CLAUDE.md`、`docs/qc_guide.md` §3.7/§4.2、`docs/revision_guide.md`）。テスト 40 件（計 262）。

### v1.6.2 (2026-07-02)

**Abstract Keywords の強制**

- `drafts/02_abstract.md` 末尾の `**Keywords:**` 行が lint も規則もなく見落とされやすかった。3 層で強制: (1) テンプレートに要件と例を明示、(2) `docs/writing_guide.md` § 02. Abstract に Keywords ルール（3–6 個 MeSH 推奨、セミコロン区切り）を追加、(3) `scripts/lint_manuscript.py` が abstract ファイルを検出し `KEYWORDS_MISSING`/`KEYWORDS_EMPTY`/`KEYWORDS_TOO_FEW`/`KEYWORDS_TOO_MANY` を発火 — PostToolUse の `lint_on_edit` フックが既に編集時に lint を表面化するため、abstract に触れた瞬間に空の Keywords が検出される。`;` と `,` の両方を区切りとして許容。テスト 7 件（計 222）。

### v1.6.1 (2026-06-30)

**`/editor-review` が `/critical-review` と同じレビュアーピッカーを使用**

- editorial desk-screen が `/critical-review` と同一のモデル選択 UX を提供: 同じプール（OpenRouter 4種 `scripts/critical_models.txt` + ローカル Claude + Codex）に対する `AskUserQuestion` レビュアーピッカー、role のみ異なる（`--role editor`、プロンプト `editor.txt`）。`Claude` のみ選択で単一 Opus サブエージェント（キー不要）。Codex は `codex:codex-rescue` で実行（critical_review.py のモデルではない — スクリプトは OpenRouter + ローカル Claude のみ）。コマンド + protocol §5 更新；v1.6.0 で changelog には記載があるのにヘッダーが v1.5.10 のままだった ja/zh README も修正。

### v1.6.0 (2026-06-29)

**Editorial desk-screen — high-impact ジャーナル編集長評価（`/editor-review`）**

- 機械的 QC・reviewer 批判を越えた新評価: **high-impact tier の編集長・臨床編集者による desk-screen**。論文の分野を特定し、その分野の high-impact ジャーナルが実際に掲載する水準でベンチマークして **臨床的妥当性**（practice を変えるか？ p ではなく MCID/effect？）・**scope/novelty fit**・**方法・分析の妥当性** を判定 → `SEND FOR PEER REVIEW`/`BORDERLINE`/`DESK REJECT` + 競争力のための **具体的な追加検証**、または bar が無理なら現実的な下位ジャーナル。
- 正本プロンプト `scripts/critical_prompts/editor.txt`（single source）。単一 Opus サブエージェント（キー不要）**または** `scripts/critical_review.py --role editor` のマルチモデル panel；medical-kag/PubMed で実際の high-impact 文献をベンチマーク（任意）。`/editor-review` で公開、`docs/critical_review_protocol.md` §5 に文書化。判定型（advisory）— grounded ゲートの代替ではない。テスト追加。

### v1.5.10 (2026-06-28)

**テストカバレッジ強化 第2ラウンド（MEDIUM ギャップ）**

- 全レビューの残りカバレッジギャップにテストを追加: `search_pubmed.py` の純粋フォーマッタ（`format_citation` の著者数分岐、`guess_study_design` ラダー）; `check_abstract.py`（abstract が本文より高精度 → fail、整数一致、複数ファイル body 集約、issue に comparator 保持）; `check_numbers.py`（p 値 `>` comparator の pass/fail、heading/`Table N`/`Figure N`/年に対する `is_structural_number`）; `check_style.py`（`mean_sentence_length`/`paragraph_count` tolerance、`split_sentences` の略語/小数保護）; `check_citations.py`（`require_citations`、`fail_abstract_only` トグル）; `format_references.py`（`smith_2020a` の曖昧性解消、`--convert` 書き込みパス）; `check_coverage.py`（`--fail-on-unrealized`）。計 214 テスト（以前 170）。

### v1.5.9 (2026-06-28)

**enforcement パスのテストカバレッジ強化**

- 全レビューのカバレッジ分析で、いくつかの *enforcement 契約* が未テストで、回帰により黙って無効化され得ることが判明。追加したテスト: `verify_all.py` の最上位 `OVERALL: PASS` 判定と `--cross-check`（および `--evidence`/`--results`）の `check_gate.py` への受け渡し; `check_coverage.py` の `--fail-on-over-citation`/`--fail-on-unknown`/`--fail-on-uncited-verified` 終了コード（既定 advisory vs blocking）; `check_revision_claims.py` の `--strict` エスカレーション（original 欠落は既定 warning、`--strict` では failure）。計 170 テスト（以前 163）。

### v1.5.8 (2026-06-28)

**`[EVID:id]` 正規表現の統一（全レビューの整合性修正）**

- `extract_claims.py` は独自の permissive な `[EVID:([^\]]+)]` パターンを使い、`check_citations.py`（およびそれを再利用する `check_coverage.py`・`format_references.py`）は restrictive な `[A-Za-z0-9_.-]+` を使っていた。有効な slugified id は両方とも同一にマッチするが、drift により malformed タグが抽出されても検証/変換されない不整合があった。今後 `extract_claims.py` は `check_citations.py` の正本 `EVID_RE` を import し、4 スクリプトが single source を共有。有効 id の挙動変化なし；163 tests green。

### v1.5.7 (2026-06-28)

**全コード監査で見つかったバグ修正**

- **Gate cross-check が live FAIL なら必ずゲート FAIL**（`check_gate.py`）— 従来は cross-check 次元が live 再実行で FAIL かつ台帳も FAIL を記録していると「一致」とみなして失敗を追加せず、その次元を `--require-check` にしていない場合に**壊れた成果物が通過**し得た。今後 live の決定的失敗は台帳と無関係に常にゲート FAIL。
- **plan-first フックが相対 cwd で fail-open しなくなった**（`hooks/enforce_gates.py`、`hooks/lint_on_edit.py`）— 相対/欠落 `cwd` がパスを `drafts/05_results.md`（先頭スラッシュ無し）に正規化 → `"/drafts/"`/`"/data/.../py/"` チェックが外れ Rule 7/8 ゲートをスキップ。チェック前に先頭スラッシュを強制。（latent: 本番は常に絶対 cwd を送る。）
- 回帰テスト +2（計 163）。

### v1.5.6 (2026-06-28)

**Abstract↔本文の数値整合性 + medical-kag synthesis ワークフロー**

- **`scripts/check_abstract.py`** — abstract に書かれたすべての数値が本文セクションにも現れるか（丸め許容）を確認し、査読者が頻繁に指摘する abstract 限定の数値を検出。`check_numbers.py`（数値↔`results/*.csv`）を補完；p 値トークンは既定で除外（`--include-p-values` で含める）。Rule 3 / QC Round 1 の Abstract↔Methods↔Results↔Tables 整合性を自動化。テスト 5 件。
- **medical-kag synthesis → Discussion/Limitations ワークフロー**（`docs/medical_kag_protocol.md`）— `compare_interventions` / `conflict synthesize` の出力は豊富だが noisy（bibliometric outcome、空値、KG 正規化名）→ 臨床 outcome のフィルタ・全数値/引用の grounding・ゲート通過の方法 + Discussion/Limitations の骨子を文書化。

### v1.5.5 (2026-06-28)

**CI: すべての push/PR でテストを実行**

- **`.github/workflows/tests.yml`** — GitHub Actions が `main` への push と PR ごとに pytest スイート全体を Python 3.10/3.11/3.12 で実行 → 検証スクリプトを壊す変更をマージ前に検出。README 上部にステータスバッジを表示。

### v1.5.4 (2026-06-28)

**MCP 非依存の reference formatter（Phase 7）**

- **`scripts/format_references.py`** — 作成時の `[EVID:id]` タグを投稿用の参考文献リストと本文引用に変換。`knowledge/evidence.md` のみを読む（medical-kag 不要）。2 つのスタイル：**numbered**（Vancouver — `[EVID:id]` → `[N]` を初出順、リストもその順で採番）と **author-year**（`(Author, Year)`、アルファベット順リスト）。`--convert` はタグ置換後を `*_formatted.md` に出力（in-place しない）；evidence.md に無い引用は変換せず報告（さらに exit 非ゼロ）。接続時は medical-kag `reference` ツールと相互補完。テスト 7 件（計 156）。

### v1.5.3 (2026-06-28)

**Coverage audit を過剰引用中心に再フォーカス（orphan=無駄 フレーミングを廃止）**

- **過剰引用の検出** — `check_coverage.py` が 1 文に `--max-citations-per-sentence`（既定 4）を超える `[EVID:id]` 引用を検出（引用の詰め込み/padding）。これと**未登録引用**が本当の品質シグナル → `--fail-on-over-citation` / `--fail-on-unknown` が意味のあるブロッキングフラグ。
- **orphan/未引用を中立に再定義** — 登録済みだが未引用の参照は通常のキュレーション（必要なものだけ引用）であり、**無駄ではない**。従来の "verified work unused" 表現を削除し、未引用 ref・未実現 draft_plan 項目は中立情報として報告。`--fail-on-uncited-verified` / `--fail-on-unrealized` は strict full-use ポリシー専用で既定 off。coverage テスト 8 件（スイート全体 149）。

### v1.5.2 (2026-06-27)

**引用 coverage / orphan audit**

- **`scripts/check_coverage.py`** — `knowledge/evidence.md` に対する Phase 6 QC 監査：**orphan reference**（登録済みだが一度も引用されない。verified-but-uncited は「無駄になった作業」として表示）、セクション別の**引用密度**、**unknown citation**（引用されているが未登録）、さらに `--draft-plan` 指定時は**未実現 claim**（Claim→Citation マッピングで計画されたが本文で未引用）をレポート。デフォルトは advisory、`--fail-on-orphan-verified` / `--fail-on-unrealized` / `--fail-on-unknown` で各次元をブロッキング化。`check_citations.py` のパーサを再利用し両者を lockstep に維持。テスト 7 件（計 148）。

### v1.5.1 (2026-06-26)

**翻訳 README のドキュメント表パリティ**

- 韓国語/日本語/中国語 README の File Roles 表に欠けていた行を `README.md` と一致するよう追加：`docs/debate_protocol.md`・`docs/critical_review_protocol.md`（3言語すべて）、`scripts/critical_review.py`（ja/zh）。ドキュメントのみの変更、コード変更なし。

### v1.5.0 (2026-06-26)

**Gate cross-check（台帳 ↔ live）+ ドキュメント/バージョン自動同期ポリシー**

- **Gate cross-check**（`scripts/check_gate.py --cross-check LABEL=PATH`）— 決定的な次元（`citation` / `numbers` / `revision_claims`）について正本 checker をその場で再実行し、台帳の記録ステータスがどちらの方向であれ実際と一致しない場合はゲートを FAIL にする — stale/偽の `PASS` を検出し、ソース到達不可なら loud FAIL。`scripts/verify_all.py` が転送し、正本ゲートコマンド（`review/gates/_TEMPLATE.GATE.md`、`docs/verification_protocol.md` v0.3.0、CLAUDE.md）に組み込み。回帰テスト +6（計 141）。
- **ドキュメント/バージョン同期 + 自動 commit-push ポリシー**（CLAUDE.md Rule 12）— harness のコード/バグ変更時にバージョンを bump し、影響を受けるドキュメントを更新し、自動でコミット/プッシュ（機微・破壊的なケースには STOP 条件を明記）。

### v1.4.1 (2026-06-24)

**Template gate の強化 + `/verify` freshness 転送**

- **Template-aware plan gates** — `scripts/hooks/enforce_gates.py` は、未解決の `analysis_plan.md` / `draft_plan.md` テンプレートや未チェックの承認欄を承認済み plan として扱わず、`Write|Edit|MultiEdit` すべてに適用されます。正当な citation-style `[N]` テキストは誤検出しないよう保守的に判定します。
- **Fresh `/verify` gate checks** — `scripts/verify_all.py` が `--verify-hash` を `check_gate.py` に転送します。README/CLAUDE/slash-command の例にも freshness 入力を含めました。
- **Windows/template hygiene** — PubMed コマンド例を `python scripts/search_pubmed.py` に統一し、ルート直下の生成 DOCX 成果物を ignore し、hook と freshness 転送の挙動を回帰テストで保護します。

### v1.4.0 (2026-06-24)

**引用スタンス＋エビデンス比較表（GraphRAG ベース）**

- **引用スタンス**（`/cite-stance [claim|section]`）— 引用された各出典が主張に対してどう関係するか（支持 / 対立 / 言及）を分類し、Discussion のバランスを保つ。対立するエビデンスが存在するのに引用されていない場合は「一方的（one-sided）」としてフラグを立てる（省略によるオーバークレームのガード）。新規の Citation-Stance verifier（`docs/verifier_prompt_templates.md`）を追加し、medical-kag の `conflict` が欠落している対立点を浮かび上がらせ、evidence.md へフォールバックする。Scite 流で、主張ごとに特化している。
- **エビデンス比較表**（`/evidence-table [topic|ids]`）— Discussion または PRISMA supplement 向けに「組み入れた研究のまとめ（summary of included studies）」表（study / design / n / intervention / outcome / result / LoE）を組み立てる。`scripts/evidence_table.py` が決定論的なフォーマッタであり、medical-kag の構造化データを主とし、evidence.md へフォールバックする。Elicit 流。テストを追加。

### v1.3.0 (2026-06-24)

**引用アシスト — 候補提示＋主張ごとの検証（GraphRAG ベース）**

- **引用候補の提示**（`/suggest-citation [claim]`）— ドラフト中の主張を入力すると、medical-kag ナレッジグラフ（GraphRAG）を介して最適な `[EVID:id]` 候補を取得し、MCP が利用できない場合は `knowledge/evidence.md` ＋ `scripts/search_pubmed.py` へフォールバックする。最終的に採用するのは著者であり、新規の出典は引用可能になる前に evidence.md へ（PMID/DOI を検証して）登録されるため、grounding が保たれる。
- **主張ごとの検証レポート**（`/verify-claims [section]`）— `scripts/extract_claims.py` が `[EVID:id]` タグ付きの文をすべて抽出し、続いて Semantic-Citation Verifier が各文を SUPPORTED / PARTIAL / UNSUPPORTED に分類して `review/claim_verification.md` に出力する（`check_citations.py` の存在チェックより踏み込んだ、Phase 6 QC の「主張マップ」）。新規の `docs/citation_assist_protocol.md` を追加。いずれの操作も evidence.md へグレースフルに縮退する。テストを追加。

### v1.2.0 (2026-06-22)

**medical-kag MCP 統合 — evidence.md と並走するナレッジグラフ**

- **Grounding を保持した KAG 統合** — `medical-kag-remote` MCP（脊椎外科向けの knowledge-augmented graph）を、上流の探索／分析／整形エンジンとして接続する一方、`knowledge/evidence.md` は唯一の正典となる引用台帳であり続ける。グラフが提示したものは、引用される前に必ず `[EVID:id]`（PMID/DOI を検証済み）として登録されるため、引き続き `check_citations.py` がすべてをゲートする。新規の `docs/medical_kag_protocol.md` が各ツールをフェーズに対応づける — 探索＋構造化抽出（Phase 1）、主張と Discussion のための evidence-chain／intervention-comparison／GRADE 統合（Phase 3-4）、conflict／overclaim ガード（Phase 6）、ジャーナル形式の参考文献リスト（Phase 7）。
- **追加的＋フォールバック** — この MCP は決して依存先ではない。利用できない場合（例：未認証のリモートセッション）、ワークフローは `scripts/search_pubmed.py` ＋手動の evidence.md へとグレースフルに縮退する。CLAUDE.md（Rule 1、STOP signals、Phase 1、Quick Commands）＋ Codex パリティのための AGENTS.md に組み込み済み。

### v1.1.2 (2026-06-21)

**修正 — hook が UTF-8 で stdin を読み取る（Windows での韓国語意図）**

- `UserPromptSubmit` / `PreToolUse` / `PostToolUse` の各 hook が、stdin を UTF-8 に再構成するようになった。Windows（既定は cp949）では Claude Code が出力する JSON ペイロードが誤ってデコードされ、非 ASCII のプロンプト（例：韓国語の自動トリガー「학술적으로 바꿔줘」）がマッチに失敗して何も起きなかった。エンドツーエンドの UTF-8 stdin テストを追加。

### v1.1.1 (2026-06-21)

**スタイルの強制 — 計測可能なゲート＋Codex パリティ**

- **決定論的なスタイルメトリクス** — `scripts/check_style.py`（`extract` / `check --spec`）が単語数、平均文長、段落数、引用密度、hedging を計測し、Style Spec の目標値からの逸脱を検出する — いわば「スタイル版 check_numbers」。`lint_on_edit.py`（Style Spec が存在する場合、各草稿編集時に `[STYLE-METRIC]` の逸脱を提示）および Phase 5/6 のゲートに組み込まれている。テストを追加。
- **Codex パリティ＋キャリブレーション** — hook は Claude Code 専用であるため、`AGENTS.md` は Claude 以外のランタイムに対し、style-pass（`check_style.py` ＋ Style-Conformance verifier）を明示的に実行するよう指示するようになった。Style Spec テンプレートには before→after のキャリブレーション例を追加（few-shot は抽象的なルールよりも変換をうまく導く）。

### v1.1.0 (2026-06-21)

**スタイル変換 — 粗削りの草稿から、整ったジャーナルスタイルへ確実に**

- **Style Spec ＋ Style-Conformance Verifier** — 1 つの手本（`Style/own/` または `Style/target_journal/`）を、常時ロードされるコンパクトな `drafts/style_spec.md`（`docs/style_spec_template.md`）に束ね、セクション単位で変換したうえで、各セクションを独立した **Style-Conformance Verifier** で spec と照合する（auto-fix ループ、最大 2 回；`docs/verifier_prompt_templates.md` ＋ `verification_protocol.md`）。これにより lint では届かない全体的なスタイル層（構造、文の長さ、hedging、主張の強さ、参考文献形式）に到達する。新コマンド `/style-pass` ＋ `docs/style_transform_protocol.md`。
- **意図による自動トリガー** — `UserPromptSubmit` hook（`scripts/hooks/style_intent.py`）が「make it academic / 학술적으로 바꿔줘」を検出して style-pass プロトコルを注入するため、コマンドを覚えていなくても変換が起動する。SessionStart でもアクティブな Style Spec を提示するようになった。Advisory ＋ fail-open。テストを追加。

### v1.0.3 (2026-06-20)

**クロスランタイム批判的レビュー＋モデル選択**

- **Claude-CLI reviewer** — `scripts/critical_review.py --include-claude` はローカルの `claude -p`（ヘッドレス）をシェル経由で呼び出すため、Claude Code 以外の呼び出し元（Codex や素のシェル）でも Claude の敵対的レビューを取り込める。`OPENROUTER_API_KEY` は OpenRouter モデルが実際に要求された場合にのみ必要となった。`docs/critical_review_protocol.md` ＋ `AGENTS.md` に文書化。
- **モデルプールの拡張＋約2個を選択** — `scripts/critical_models.txt` に MiniMax M3、GLM 5.2、Qwen3-Max、DeepSeek V4 Pro を追加；`/critical-review` はこれらを個別の `AskUserQuestion` 選択肢として提示し、約2個の選択（コスト＋盲点の多様性）を推奨したうえで `--models <selected>` を実行する。

### v1.0.2 (2026-06-20)

**プロセス強制＋CLAUDE.md の圧縮**

- **Plan-first 強制（hooks）** — `.claude/settings.json` にコミット済みの hooks を追加：PreToolUse の `Write|Edit|MultiEdit` ゲート（`scripts/hooks/enforce_gates.py`）は、完了・承認済みの `drafts/.../draft_plan.md` なしのセクション執筆（Rule 8）や、完了・承認済みの `data/.../analysis_plan.md` なしの分析スクリプト作成（Rule 7）を **ブロック** し、SessionStart hook（`scripts/hooks/session_contract.py`）は毎セッションでワークフロー contract を注入する。Revision は対象外、マルチ論文サブフォルダにも対応、fail open、UTF-8 セーフ。（Windows は `py`；macOS/Linux は `python3`。）
- **`/verify`** — `scripts/verify_all.py` が check_citations ＋ check_numbers（＋任意で check_gate）を 1 コマンドで実行し、ゲートの PASS を記録する前に確認する。文書化された freshness チェックを維持するため `--verify-hash` を転送し、hook と freshness 転送の挙動は回帰テストで保護されている。
- **CLAUDE.md を 808 → 696 行に圧縮（約 14%）** — マルチ論文/Revision の構造ツリーと、Phase 2 の Notes／検定選択／style-priority／ゲート配置の重複を、各正本ドキュメントへのポインタに集約。MUST-FOLLOW ルールは一つも削除していない。

### v1.0.1 (2026-06-20)

**リリース後の堅牢化＋圧縮ツール**

- **当日中の堅牢化（コードレビュー＋プロジェクト監査）** — `check_gate.py` の freshness 検査が、ファイル以外のパス（ディレクトリ/不存在）でクラッシュせずクリーンに失敗するようになり、相対パスをリポジトリの `ROOT` を基点に解決し、空白/プレースホルダのダイジェストを明確なメッセージで拒否し、PASS 出力に `provenance_verified` / `provenance_unverified` を報告。Phase 8 の verifier セットを整合（Logic は Draft 専用；Revision は Revision-claims ＋ Response-alignment を追加）し、ゲートコマンドに `--require-check constraint` を付与；「3 verifiers」を「4」に修正；Critical Rules を 9/10/11 に再採番；`lint_manuscript.py` が存在しない `.md` 引数をスキップ（最初の lint テストを追加）；`check_numbers.py` が明示的な p 値を要求（0〜1 の任意の割合ではない）；`search_pubmed.py` の evidence エントリに Evidence ID ＋ Source Status を追加；チェッカーの FAIL 出力に `failure_code` を追加；テストを 77 件に拡張。
- **Concision Pass** — `docs/writing_guide.md` にジャーナルの語数制限向け圧縮パス（Phase 5）を追加：シニアの英文校正から抽出した 10 個の Before→After パターンに加え、過剰圧縮を防ぐガードレール（primary-outcome の定義、統計仕様、適格基準、主要な限界は本文に残すか Supplement へ移すこと—決して暗黙に削除しない）。

### v1.0.0 (2026-06-20)

**検証の堅牢化（superpowers に着想）**

- **Gate freshness / provenance** — `check_gate.py` に `provenance:` ブロック（成果物/evidence/results の sha256）、`--verify-hash LABEL=PATH`（検証済みファイルが PASS 後に変更された場合にゲートを *stale* として失敗させる）、`--compute-hash PATH` を追加。並行検証によって生じた stale-PASS の抜け穴を塞ぎ、後方互換（opt-in フラグ）。`review/gates/_TEMPLATE.GATE.md` と `docs/verification_protocol.md`（v0.2.0）が文書化し、pytest カバレッジを 70 テストに拡張。
- **Parallel verifiers + Constraint-first** — 4 つのセクションゲート verifier が凍結された成果物に対して並行実行され、修正は Constraint（仕様）違反を優先し、いずれかの編集後はすべての PASS を破棄して再実行（`docs/verification_protocol.md`）。
- **STOP signals** — verifier が見逃す人間レベルのショートカットを防ぐ CLAUDE.md anti-rationalization テーブル（§10）。
- **Socratic draft-plan brainstorming** — `docs/draft_plan_template.md` の Step 0（一度に 1 問ずつ；`/paper-debate` とは別物で、その R0 準備として供給）、CLAUDE.md Phase 3 と Rule 8 に接続。
- **Reviewer-response triage** — `docs/revision_guide.md` がコメントごとに accept/partial/rebut の姿勢を割り当て、`[CHANGE]` ＋ ghost-revision と連動；Phase 8 の verifier セットを Constraint を含むよう整合。
- **Command `use-when` lines** を `.claude/commands/*.md` に追加；TodoWrite を非権威的な QC/ゲート追跡として文書化（CLAUDE.md Rule 4）。

### v0.9.3 (2026-06-19)

**共著者コラボレーションとマルチモデル批判的レビュー**

- **`/paper-debate`** を追加（`docs/debate_protocol.md`、`.claude/commands/paper-debate.md`）— 執筆前の Claude–Codex 共著者ディベート（分析計画・draft plan・論証構造・査読者応答）。合意上限 3、ディベートログは `review/debates/`、Codex 不可時は Claude 単独フォールバック。
- **`/critical-review`** を追加（`docs/critical_review_protocol.md`、`.claude/commands/critical-review.md`）— 執筆後に Claude サブエージェント・Codex・OpenRouter モデル（既定 `minimax/minimax-m3`、`z-ai/glm-5.2`）による敵対的レビュー。合意度 × 重大度で統合・順位付け、レポートは `review/critical/`。
- `scripts/critical_review.py`（OpenRouter 呼び出し。1 モデルの失敗は skip し致命的でない）、`scripts/critical_models.txt`（モデルリスト外部化）、`scripts/critical_prompts/`（スクリプト・Claude サブ・Codex が共有する単一正本プロンプト `manuscript.txt`/`response.txt`）を追加。
- critical-review プロンプトを **senior reviewer / editor-in-chief レベル** に — 表層的欠陥ではなく設計の妥当性・データが結論を支持するか・出版価値を問う。
- `build_prompt` を `str.format` から `str.replace` に変更 — プロンプトや対象テキストの波括弧（JSON・LaTeX 例）が置換を壊さない。回帰テストを追加。
- `docs/writing_guide.md` に **AI-Draft De-bloat** セクションを追加 — AI の痕跡（表層的 `-ing` 分析・AI 語彙・signposting）を除去、衝突パターン（hedging/copula/passive）は除外。
- OpenRouter アクセスは `.claude/settings.local.json` の `OPENROUTER_API_KEY`（gitignored）。キーが無い場合は OpenRouter のみ skip し他のレビュアーで続行。
- CLAUDE.md に両コマンドを統合（Collaboration コマンド、Phase 2/3/4/8 ディベート、Round 6 二層批判的レビュー、File Roles、構造ツリー）。

### v0.9.2 (2026-06-18)

**検証ハーネスの堅牢化**（バグ修正 + ドキュメント整合性）

- `check_numbers.py`：パーセンテージ（例：42.5%）でクラッシュしなくなった；無関係な値（例：count 0）のみで裏付けられた p 値を拒否；桁区切り（1,234）を処理し、ISO 日付とインライン `code` 区間を無視。
- `check_gate.py`：インライン `# ...` コメントを除去し、文書化された gate テンプレートが通過し、round-overflow エスカレーションが動作するようにした。
- `requirements.txt`（python-docx）と `tests/` pytest スイートを追加（`pytest` で実行）。
- ドキュメント：verifier セットを Constraint / Citation / Data / Logic に修正（Revision は Revision-claims と Response-alignment を追加）；response compiler の説明を修正（書式を再現し、reference .docx を読み込まない）。

### v0.9.1 (2026-06-18)

**多言語 README と Author Response DOCX の完成**

- 英語、韓国語、日本語、中国語 README を検証ハーネス scripts と DOCX response workflow に合わせて同期。
- Author response Markdown template と `compile_response_docx.py` の使用方法を追加。
- citation evidence、numeric grounding、phase gate、revision claim の deterministic checker を文書化。
- hallucination control、redundancy control、logic check、revision alignment のための LLM verifier prompt-template を文書化。

### v0.9.0 (2026-06-16)

**検証ハーネス** — 各 produce step 後の inline produce→verify→fix→re-verify gate（新規 `docs/verification_protocol.md`）

- 各 produce step（Phase 3/4/8）後の inline 検証ゲート — end-loaded の手動 QC を produce→verify→fix→re-verify ループに置き換え。
- Verifier サブエージェント：Constraint（指示遵守）、Citation（evidence.md との citation grounding）、Data（results CSV との数値）、Logic（セクション横断の論理/重複）。Revision gate は Revision-claims と Response-alignment を追加。
- 自律修正ループ（最大 2 回リトライ）後にユーザーへエスカレーション。
- `[EVID:author_year]` citation tags と results-CSV-as-single-source grounding。
- ゲート台帳（`review/gates/`）が `status: PASS` 記録まで進行を停止。
- `evidence.md` エントリに Source Status フィールドを追加；Phase 6 QC を最終確認パスに軽量化。
- プログラム的 citation checker：`python scripts/check_citations.py drafts/03_introduction.md --evidence knowledge/evidence.md`
- プログラム的 number checker：`python scripts/check_numbers.py drafts/05_results.md drafts/table_1.md --results results`
- プログラム的 phase gate checker：`python scripts/check_gate.py review/gates/phase_04_draft.GATE.md --artifact drafts/05_results.md --require-check constraint --require-check citation --require-check numbers --require-check logic --verify-hash artifact=drafts/05_results.md`
- プログラム的 ghost-revision checker：`python scripts/check_revision_claims.py drafts/revision/REV1/response_letter_REV1.md --strict`
- LLM semantic verifier schema：logic、redundancy、semantic citation support、revision-response alignment のための `docs/verifier_prompt_templates.md`

### v0.8.1 (2026-06-16)

**Response Letter 書式ルール** — `docs/revision_guide.md` 内部バージョン v0.3.0 → v0.4.0

- response letter 形式を最小限書式の標準に再構成：
  - **「Comment x.x」** と **「Response」** の語のみ bold；その他の書式はすべて除去（見出し、色、インデント、表、箇条書き/番号付きリストなし）
  - 引用した修正原稿テキストは *italic* で表記
  - 応答は散文で記述（番号付き/箇条書きなし）し、感謝 → 立場 → 論拠 → 対応を 1 段落で流す
  - 修正箇所は lead-in 配置を使用 — 先に箇所を述べ、次に修正テキストを引用（末尾の「(See ...)」なし）
  - ハイフン・emダッシュは使用しない
  - 説得力のある、査読者を納得させるトーン
- 原稿修正の **minimal change principle**（最小変更原則）を追加 — 各コメントに対応するために必要な最小限の文修正のみを行い、冗長にならず簡潔に保つ
- 「執筆中」チェックリストを新しい書式ルールに合わせて更新

### v0.8.0 (2026-06-16)

**Style Workflow、Linting、Agent Instructions**

- writing-style 資料を、`knowledge/` 配下の参考エビデンスとは分離したトップレベルの `Style/` ワークフローに昇格。
- style-anchor 抽出ルール、PDF-to-MD mirror ルール、出版社の汎用ファイル名処理のための `Style/style_guide.md` を追加。
- `Style/terminology.md` を、脊椎外科・臨床試験・AI/radiomics・報告コンテキストにわたる preferred/forbidden 用語のプロジェクト用語 registry に拡張。
- outline → evidence-bound draft → style pass → QC の drafting を強制する `docs/drafting_protocol.md` と `docs/section_templates.md` を追加。
- `scripts/lint_manuscript.py` を追加し、Windows 上で `python scripts/lint_manuscript.py drafts --quiet` により manuscript linting が通過するよう draft/table テンプレートを更新。
- agent 起動指示として `AGENTS.md` を追加し、`CLAUDE.md` を権威ある source of truth とする。
- 著作権付き PDF と非公開の style-anchor 要約をローカルに保ちつつ、公開ワークフローファイルと例は commit 可能なまま残すよう `.gitignore` を更新。

### v0.7.1 (2026-05-15)

**用語 & テンプレート**

- `Style/terminology.md` を追加 — BESS/脊椎外科の分野標準用語 registry
  - 手技名、器具、アウトカム指標、研究デザイン、統計、合併症にわたる 60 以上の用語の正/誤の使い分け
  - よくある誤り一覧（creatine phosphokinase vs creatinine kinase；assessor-blind vs double-blind；VAS vs NRS など）
- `docs/draft_plan_template.md` を追加 — 完全な 10 項目 draft plan テンプレート
  - Claim→Citation Mapping テーブル（Introduction/Methods/Discussion）
  - 承認チェックリスト（Phase 4 の前に全 10 項目が完了している必要あり）
- CLAUDE.md Phase 1：プロジェクト設定時に journals フォーマット確認と Style anchor レビューを追加
- CLAUDE.md：File Roles テーブル、Phase 3 ワークフロー、Quick Commands をテンプレート参照に更新
- 修正：`profile/journals.md` の citation 例を修正 — TSJ は et al. の前に 6 著者を表示（3 ではない）；BJJ は BJJ ポリシーに従い全 8 著者を et al. なしで列挙

### v0.7.0 (2026-05-14)

**Citation 品質 & Style 一貫性**

- `Style/` を追加 — own、landmark、target-journal の style anchors
  - 2018 Spine — うつ病 & 慢性腰痛の横断研究（KNHANES）
  - 2020 Spine J — Biportal endoscopic vs microscopic laminectomy RCT
  - 2023 Spine J — Biportal endoscopic vs microscopic discectomy RCT
  - 2024 Neurospine — BESS safety profile：2 件の RCT のプール解析
  - 2025 Bone Joint J — ENDOBH 多施設 RCT（6 病院）
  - 各ファイル：完全な citation、主要用語テーブル、methods boilerplate、データ付き key claims
- CLAUDE.md Rule 8：draft_plan.md の必須項目 10 として **Claim→Citation Mapping** を追加
  - 執筆開始前に ~20 個の key claims を citations に対応付け
  - Intro background（5–8）、methods rationale（2–3）、discussion comparisons（5–8）
- CLAUDE.md：Phase Completion Criteria 3→4 を更新（draft_plan 必須項目 9 → 10）
- `profile/journals.md`（local only, gitignored）を追加 — 8 つの対象ジャーナルの検証済み citation 形式
  - The Spine Journal：bracket [N]、6 著者の後に et al.
  - Spine (Phila Pa 1976)：superscript、citation に "(Phila Pa 1976)" 必須
  - Bone Joint J：全著者列挙、Vol-B(issue) 形式
  - Neurospine：superscript、3 著者の後に et al.
  - その他：J Neurosurg Spine、Global Spine J、Clin Orthop Relat Res、Asian Spine J
- `profile/authors.md`（local only, gitignored）に 5 名の共著者の ORCID を追加

### v0.6.0 (2026-04-18)

**Writing Guide 大規模リファクタ** — `docs/writing_guide.md` 内部バージョン v0.3.0 → v0.4.0

- CLAUDE.md（orchestrator）と writing_guide.md（rules）の **役割分離**
  - CLAUDE.md「Natural Academic Writing Style」セクションを pointer のみに圧縮（約 115 行を削除）
  - すべての writing style ルール、テーブル、例を writing_guide.md に統合
- **新セクション：Style Reference Tables** を writing_guide.md に
  - Voice & Tense by Section（6 セクション：Abstract/Intro/Methods/Results/Discussion/Conclusion）
  - Transition Words（but → nonetheless）
  - Verb Upgrades（showed → demonstrated）
  - Common Corrections（elderly → older adult など）
  - Statistical Notation（italic *p*、範囲に en-dash、決して *p* = 0.000 としない）
  - Hedging Language（Discussion 向け 4 レベルガイド：Strong/Moderate/Weak/Very weak）
- **新セクション：Writing Principles (4 Pillars)** を writing_guide.md に
  - Clarity、Conciseness、Objectivity、Consistency を拡張した例とともに
- **General Principles を 6 つの新ルールで拡張**：
  - 原稿本文での bold 禁止
  - 略語の define-once ルール
  - 統計手法ではなく臨床所見を文の主語に
  - 同義語の混用禁止（dural tear ↔ durotomy など）と draft_plan.md での用語選択
  - 数値書式の一貫性（小数、単位）
  - 文頭の数字禁止（綴るか再構成する）
- **Results セクション**：非有意 p 値の省略ガイドライン（primary outcome は例外）を追加
- **Discussion セクション**：3 つの新サブセクション
  - 具体的な数値/p 値なし（文献比較は例外）
  - 非有意結果に対する方向性のある trend の枠組み付けなし
  - 中立的トーンと禁止する誇張表現リスト
- **Tables セクション**：2 つの新 Tips
  - Methods Statistics と Table 脚注の役割分離
  - 事前指定された感度分析のための Supplementary Table

**ファイル間の整合性修正**

- CLAUDE.md Phase 2：`docs/statistical_analysis_guide.md` と `analysis_plan.md` 必須項目（endpoint hierarchy、検定、多重比較、欠測データ）への明示的参照
- CLAUDE.md Phase 6 QC：ラウンドごとの責任注記（Claude / Dr. Editor / Dr. Statistician）と CRITICAL vs RECOMMENDED の明記
- CLAUDE.md Phase 3→4 Completion Criteria：`draft_plan.md` の必須 9 項目すべてを列挙するよう拡張
- `docs/revision_guide.md`：ラウンドごとの再実行チェックリストと投稿前チェックリストを備えた新「QC Re-run for Revision」セクション
- `docs/evidence_guide.md`：Search Log のクエリ例を実際の PubMed 構文（field tags `[tiab]`/`[MeSH]`、boolean AND/OR/NOT、引用符付きフレーズ）に更新

### v0.5.2 (2026-04-15)

- すべてのドキュメントにわたるファイル間の不整合を修正
- figure 形式ワークフローを更新：draft は PNG（300 DPI）、最終投稿は LZW 圧縮の TIFF（600+ DPI）、PPT/ベクターをオプションに
- `save_figure()` テンプレートを更新：`draft=True`（PNG）/ `final=True`（TIFF LZW）のパラメータ分割
- CLAUDE.md の revision 構造と File Roles テーブルに `review/reviewer_comments_REV{N}.md` を追加
- `analysis_plan.md` の placeholder を `[FROM CLAUDE.md]` からユーザーフレンドリーな `[연구 설계 입력]` に修正
- `revision_guide.md` のファイル構造を CLAUDE.md に整合（R1→REV1 命名規則）
- `qc_guide.md` の QC log と Final Sign-off に Round 4 テンプレートを追加
- `statistical_analysis_guide.md` の figure 出力形式に TIFF を含めるよう更新
- `checklist_guide.md` の figure 投稿要件を更新（TIFF LZW 600+ DPI）

### v0.5.1 (2026-04-15)

- Analysis Plan Mandatory（Critical Rule #7）を追加 — 統計分析の実行前に `analysis_plan.md` を作成し承認を得る必要あり
  - マルチ論文の場合は論文ごとの analysis plan（`data/paper{N}_xxx/analysis_plan.md`）
  - 必須内容：研究課題、選択/除外基準、変数定義、検定選択の根拠、有意水準
- Draft Plan Mandatory（Critical Rule #8）を追加 — いずれかのセクション執筆前に `drafts/draft_plan.md` を作成し承認を得る必要あり
  - 必須内容：キーメッセージ、トーン/ボイス、必須参考文献、エビデンスギャップ、table/figure 計画、introduction/discussion アウトライン、limitation points
  - マルチ論文の場合は論文ごとの draft plan
- Model Selection by Phase（Critical Rule #9）を追加 — コスト効率的なモデルガイダンス
  - Opus 推奨：Analysis Plan、Draft Plan、Revision（戦略的フェーズ）
  - Sonnet デフォルトで Opus オプション：執筆、Style Polish、QC（計画ベースの実行）
  - Draft Plan 作成には Plan Mode（`/plan`）を推奨
- ワークフローのフェーズを番号付け直し（7 → 8 フェーズ）：Analysis と Drafting の間に Phase 3（Draft Plan）を追加
- Phase Completion Criteria を draft_plan.md 承認ゲートで更新

### v0.5.0 (2026-04-14)

- QC Round 2（Reference Verification）を 4 つの新サブチェックで強化：
  - 2.5 Placeholder Reference Detection — 偽/仮の citation（[ref1]、[TBD]、[X] など）を検出
  - 2.6 Order of Appearance Check — citation 番号が Vancouver スタイルの順序に従うか検証
  - 2.7 Reference Format Consistency — 全参考文献にわたる書誌スタイルの統一性を確認
  - 2.8 Citation Distribution Check — セクション別の citation バランス、自己引用率、新しさ
- Reference List Integrity（2.4）を強化 — 番号の連続性と重複番号チェックを追加
- QC Log テンプレートを Round 2 の強化セクションで更新
- File Versioning ルール（Critical Rule #5）を追加 — 日付ベースのデフォルト（`_YYMMDD`）、`_v1`、`_REV1`、`_FINAL`
- Multi-Paper Organization（Critical Rule #6）を追加 — data、results、drafts、output、review の論文ごとのサブフォルダ
- Multi-Paper Project 構造図を追加（docs/knowledge/scripts は共有、論文ごとに分離フォルダ）
- Revision フォルダ構造を追加 — `drafts/revision/REV{N}/`、`output/revision/REV{N}/`
- Recommended Workflow に Phase 7（Revision）を QC 再実行要件とともに追加
- Phase Completion Criteria に Submit → Revision パスを追加
- File Roles テーブルに revision フォルダのエントリを更新

### v0.4.0 (2026-04-09)

- `docs/revision_guide.md` を追加 — レビュアー対応・revision ガイド
- `docs/figure_guide.md` を追加 — 出版品質の figure 作成ガイド
- `drafts/00_cover_letter.md` を追加 — 簡潔な cover letter テンプレート
- CLAUDE.md を更新：プロジェクト構造、file roles、revision と figures の Quick Commands
- プロジェクト構造から Spine GraphRAG のプロジェクト固有参照を削除

### v0.3.0 (2026-03-09)

- `docs/statistical_analysis_guide.md` の大幅な書き直し（v0.2.1 → v0.3.0）
  - Statistical Parsimony、Analysis Hierarchy、Clinical Significance、Subgroup Analysis、Sensitivity Analysis
  - Methods Statistical Section Checklist（ICMJE/SAMPL 準拠の 10 必須項目）
- 統計的整合性のため `docs/writing_guide.md`、`docs/expert_roles.md`、`docs/qc_guide.md` を更新

### v0.2.5 (2026-03-09)

- `scripts/search_pubmed.py` を追加 — NCBI E-utilities API を使用した PubMed 検索ツール（MCP 不要、外部パッケージ不要）
- スラッシュコマンドを追加：`/search-evidence [query]`、`/import-doi [doi]`

### v0.2.4 (2026-03-04)

- LF 改行正規化のための `.gitattributes` を追加
- `.DS_Store`、ローカル設定、IDE 設定の `.gitignore` ルールを追加

### v0.2.3 (2026-02-15)

- DOCX 変換ルールのための `docs/docx_guide.md` を追加
- 日付サフィックス付き output ファイル、title page と table の DOCX ファイルを分離

### v0.2.2 (2026-02-10)

- evidence guide を evidence registry から分離
- 詳細な要約方法を備えた `docs/evidence_guide.md` を追加

### v0.2.1 (2026-02-07)

- 各種の構造的修正とテンプレート改善

### v0.2 (2026-02-03)

- 統計分析ガイドを追加
- Table/Figure/Results の重複防止ルールを追加

### v0.1 (Initial)

- 基本的なプロジェクト構造
- writing guide、expert roles、checklists、QC guide
