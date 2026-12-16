<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
    <img src="assets/logo.png" width="220" alt="ManuWright, the careful senior author">
  </picture>
</p>

<h1 align="center">ManuWright</h1>

<p align="center">
  <em>登録していない論文は、決して引用させない人。</em>
</p>

<p align="center">
  <a href="https://github.com/grotyx/Academic_writing_c_claudecode/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/grotyx/Academic_writing_c_claudecode/tests.yml?style=flat-square&color=111111&label=tests" alt="Tests"></a>
  <img src="https://img.shields.io/github/v/tag/grotyx/Academic_writing_c_claudecode?style=flat-square&color=111111&label=release" alt="Release">
  <img src="https://img.shields.io/badge/python-3.10%2B-111111?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/works%20with-5%20agents-111111?style=flat-square" alt="Works with 5 agents">
  <img src="https://img.shields.io/badge/license-CC%20BY%204.0-111111?style=flat-square" alt="CC BY 4.0">
</p>

<p align="center">
  <strong>計画が先 &middot; 引用はすべて登録済みの根拠から &middot; 数値はすべてデータから &middot; 投稿前にゲート</strong><br>
  <sub>AI エージェント向けの医学論文執筆ワークフロー。Claude Code、Codex、Antigravity、opencode、Muse が 1 つの検証エンジンを共有。</sub>
</p>

<p align="center">
  <sub><a href="README.md">English</a> &middot; <a href="README.ko.md">한국어</a> &middot; <a href="README.zh.md">中文</a></sub>
</p>

---

どの研究室にも一人はいる、あの先輩著者を思い浮かべてほしい。ペンを手に草稿を読む。一文に丸をつけて静かに尋ねる。*「これはどの論文に書いてある？」* 数値に丸をつける。*「どの表？」* 彼が署名するまで、何も研究室の外には出ない。

ManuWright は、その人を AI エージェントの中に入れる。

## 導入前 / 導入後

計画が固まる前に、エージェントに Results を書かせたとする。

ManuWright がなければ、エージェントは滑らかな文章を書き、もっともらしいが存在しない論文を引用し、読んでもいない平均値を丸めて書き込む。

ManuWright があれば：

```text
BLOCKED by workflow gate (Rule 8): drafts/draft_plan.md has not been approved.
Create the draft plan first, get author approval, then draft sections.
```

計画が承認された後も、すべての主張はチェッカーを通過しなければならない。

```text
$ manuwright citations drafts/03_introduction.md
GATE FAIL
citation: EVID:smith_2021
reason: citation id not found in knowledge/evidence.md

$ manuwright numbers drafts/05_results.md
GATE FAIL
number: 54.3
reason: number not found in results CSV files
```

## 仕組み

```text
 evidence.md   ┐
 results/*.csv ┼──▶ approved plan ──▶ draft ──▶ gates ──▶ QC ×3 ──▶ signed build
 style spec    ┘                                  ├ citations
                          ▲                       ├ numbers
                    hooks block                   └ semantic review (independent)
                    writes without it
```

| 保証すること | 強制する場所 |
|---|---|
| 承認済み draft plan の前にセクションを、承認済み analysis plan の前に解析コードを書けない | エージェントの hook（Claude Code、Codex）と `manuwright verify` |
| すべての `[EVID:id]` が検証済みの出典として `knowledge/evidence.md` に登録されている | `manuwright citations` |
| 報告するすべての数値が `results/*.csv` に存在する | `manuwright numbers` と result binding |
| 出典・計画・エンジンが変わるとレビューは stale になる | すべての記録に sha256 スナップショット |
| 投稿には人の署名、AI 使用の開示、完了したチェックリストが必要 | `manuwright verify --profile submission` |
| 文章がチャットボットではなく high-impact 臨床誌のように読める | 学術文体モード: 草稿ごとのスタイルカード、編集ごとの文章チェック（`strict` はブロック） |

エンジンは承認やレビューを作り出さない。人が下した判断を記録するだけである。

## 学術文体モード

エージェントが最初の草稿から、チャットボットの文体ではなく医学誌の文体で書くようにする。基準は 2019〜2022 年（生成 AI 以前）の JAMA Surgery、JAMA Network Open、Lancet、BMJ、Nature の公開ライセンス原著 33 本から測定した値である。配布するのは数値だけで（`docs/academic_style/reference_profile.json`）、論文本文は GitHub に置かない。例えば "used" は 345 回、"utilized" は 1 回で、delve、underscore、"plays a crucial role" は一度も現れなかった。

チャットで頼むだけでよい。

| こう言うと | 起きること |
|---|---|
| 「Introduction を書いて」「Discussion を書き直して」 | そのセクションのカード（構成、表現集、模範段落、測定目標）を読んで書く |
| 「直して」 | 編集のたびに文章チェックの結果が出て、エージェントが直す。*MUST FIX* は AI 的表現、*consider* は提案なのでそのままでもよい |
| 「このフォルダで私の文体を学んで」 | 良い論文 3 本以上（自分の論文や投稿先誌の論文）を測定し、すべてのカードにその文体を加える |
| 「私の修正から学んで」 | 草稿の直し方から規則を提案。承認した規則だけを適用 |
| 「誇張表現をチェックして」「参考文献を再確認して」 | 根拠より強い表現、撤回論文と誤った DOI |
| "academic mode strict" / "off" / "on" | `strict` は AI 的な文をブロック、既定の `academic` は報告のみ、`off` は両方停止 |

論文フォルダの中でのみ動作する。文体を直しても事実は変わらない：引用、数値、*p* 値、Table/Figure 参照が変わると `manuwright style preserve` が失敗する。手順：[マニュアル 6 節](docs/manual.md#6-academic-writing-mode)（英語）。

**教えたことは蓄積される。** 「今後は utilized ではなく used で」「覚えて：Spine は P を大文字」「共著者に Dr Kim を追加して」と言うと、エージェントが個人ライブラリ（`~/.manuwright/library`：用語規則、メモ、チーム情報）に追加し、上書きはしない。新しい論文は最初からこれを持ち、作成済みの論文もセッションを開くと新しい項目だけを取り込む。自分の修正から承認した規則もここに蓄積される。同期は `manuwright library sync --pull`（論文の規則を送るときは `--push`）。

## インストール

方法は 2 つ、エンジンは 1 つ。どちらかを選ぶ。

**A. テンプレート（インストール不要）。** リポジトリを clone して、その中で書く。Claude Code は `.claude/` を、Codex と Antigravity は `AGENTS.md` を読む。

```sh
git clone https://github.com/grotyx/Academic_writing_c_claudecode my-paper
```

**いちばん簡単: 1 行ですべてインストール。** 初めての人向け。どの AI を契約しているか(Claude、ChatGPT、Google Gemini)を尋ね、そのツール(Claude Code、Codex、Antigravity)だけを入れる。uv、Node.js、ManuWright、VS Code と対応する拡張、Obsidian と RefWright(新しいライブラリ vault、MCP オン)を入れて接続し、最初の論文フォルダーを作って VS Code で開く。macOS は管理者パスワード不要、再実行しても安全(既にあるものは飛ばす)。Windows は通常の(管理者ではない)PowerShell で実行し、実機で検証済み。

```sh
# macOS: Terminal
curl -fsSL https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.27/install/install.sh | bash
```

```powershell
# Windows: PowerShell (not as administrator)
[Net.ServicePointManager]::SecurityProtocol='Tls12'; iex ([Text.Encoding]::UTF8.GetString((iwr https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.27/install/install.ps1 -UseBasicParsing).RawContentStream.ToArray()))
```

**B. インストール型エンジン。** すべての論文で使う CLI 1 つと、エージェントごとのアダプター。

```sh
uv tool install manuwright
# または: pip install manuwright  |  特定のタグ: uv tool install git+https://github.com/grotyx/Academic_writing_c_claudecode@v1.11.27
manuwright agents install --dry-run     # preview, then run without --dry-run
manuwright setup                        # picks the main model and reviewers for you; updates, Obsidian
manuwright init my-paper
manuwright target                      # inside the paper: target journal + Word style
```

| エージェント | `manuwright agents install` が追加するもの | plan-first の強制 |
|---|---|---|
| Claude Code | plugin `manuwright@manuwright`：skill + hook | hook が書き込みを止める |
| Codex | plugin `manuwright@manuwright`：skill + hook（初回に一度信頼） | hook が `apply_patch` を止める |
| Antigravity（`agy`） | skill 入りの plugin | `manuwright verify` |
| opencode | `~/.config/opencode/skills` の skill | `manuwright verify` |
| Muse | ユーザー skill | `manuwright verify` |

**更新。** `manuwright update` が最新リリースをインストールし、続けてエージェントアダプターも更新する（`manuwright agents update`、省略は `--no-agents`）。続けて登録済みのすべての論文のエージェント規則を確認なしで更新する（`manuwright init --refresh-rules --all --auto`、ManuWright が書いたまま編集されていない AGENTS.md/CLAUDE.md だけを変更し .bak を保存、自分で書いた・編集したファイルや別のエンジン版を固定した論文はそのまま）。Claude Code や Codex で論文フォルダを開くとセッション開始時にその論文の規則も更新されるため、Windows や未登録の論文も漏れない。`manuwright check` はバージョン、エージェントごとのプラグイン、メインモデル、OpenRouter キー、自動更新、論文の規則が最新かを 1 画面で示し、✗ ごとに直すコマンドを表示する。`manuwright config set auto-update on` で patch の自動更新を有効にできる。1 日 1 回確認し、論文の現在のレビューを無効にする更新は適用しない。Windows（uv インストール）では実行中の `manuwright.exe` を置き換えられないため、`manuwright update` は新しい PowerShell ウィンドウを開き、そのウィンドウが ManuWright の終了を待ってから新しい版のインストールとエージェントアダプター・論文の規則の更新まで続けて行う。ウィンドウを開けない場合は同じ手順を 1 行（`uv tool install --force ...; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`）で表示するので、新しい PowerShell ウィンドウに貼り付ける。テンプレート利用者は `git pull`、または[移行ガイド](docs/migration_guide.md)を参照。

**アンインストール。** `claude plugin uninstall manuwright@manuwright`、`codex plugin remove manuwright@manuwright`、`agy plugin uninstall manuwright`、`muse skills uninstall manuwright`、最後に `uv tool uninstall manuwright`。

## コマンド

| コマンド | 内容 |
|---|---|
| `manuwright init [folder]` | 論文フォルダを開始：manifest、計画テンプレート（未承認）、根拠リスト、エージェント規則 |
| `manuwright rules [keyword]` | ワークフロー規則の全体または 1 節を表示 |
| `manuwright check` | バージョン・エージェントプラグイン・メインモデル・キー・自動更新・更新が必要な論文をまとめて点検し、修正コマンドを表示 |
| `manuwright mode academic\|strict\|off` | 学術文体モード: スタイルカード + 編集ごとの文章チェック。`strict` は AI 的な文章の書き込みをブロック |
| `manuwright style learn <論文>` / `style card <section>` | 良い論文のコーパス（自分の文体、landmark、投稿先誌）を測定 / セクションのスタイルカードを表示 |
| `manuwright bind [--write]` | 結果バインディングの提案: 本文の数値を結果 CSV のセルに結び付ける。表の文脈と複数セルにある数値は `review/bindings_overrides.json` で指定し、推測では埋めない |
| `manuwright track-changes OLD.md NEW.md -o OUT.docx` | 改訂を Word の変更履歴ファイルに（`"tracked_baseline"` があれば `build` が作成） |
| `manuwright figure SPEC.json [--check]` | 結果 CSV から forest・棒・折れ線グラフを描き、出所の記録を残す。CSV・spec・スタイル・画像が変わると `verify` が失敗にする |
| `manuwright disclose [--check]` | `ai_usage` 記録から AI 使用の開示文を提案(参考文献直前の宣言、Methods の文、キャプション)し、記録を検査 |
| `manuwright claim-strength drafts` | 引用文の表現が根拠の `Claim Strength`（speculative、observed、supported、strong）より強すぎないか検査 |
| `manuwright search audit` | evidence.md の各項目を PubMed と再照合：タイトル・著者・年・誌名の加重一致度、DOI 不一致、撤回、懸念表明、訂正 |
| `manuwright blind-review packet` / `check` | 回答書を伏せたまま先に判定を記録する revision 再査読（回答書の説得に引きずられない） |
| `manuwright journal fit [ジャーナル]` / `suggest` | 投稿前：このジャーナルに合うか（同じテーマの掲載記録、語数・文献数の制限、そのジャーナルの編集者の視点でのレビュー）、または同様の研究が多く載るジャーナルの推薦；`journal list --build` は自分の分野（参考文献から自動検出、または `--preset`/`--category`）の上位 50% ジャーナル一覧を自分のコンピューターに作る |
| `manuwright style edits <ai> <edited>` / `--apply` | AI 草稿を自分が直した方法から規則を学習；チェックした規則だけが `Style/terminology.md` に入る |
| `manuwright style flow <file>` | 原稿の段落の順序 (背景・ギャップ・目的、主な結果・比較・限界 ...) を自分の論文から学んだ順序 (なければ一般的な順序) と比較 |
| `manuwright library term` / `note` / `sync [--pull\|--push]` | 用語規則やメモを論文をまたいで保持；論文と個人ライブラリを同期（追加のみ） |
| `manuwright guide [name ...]` | 規則が引用するエンジンのガイド（`docs/<name>.md`）の一覧または内容を表示 |
| `manuwright verify --project project.json --profile draft\|revision\|submission` | その段階のすべての検査を実行 |
| `manuwright citations \| numbers \| abstract \| crossrefs \| lint ...` | 1 つのファイルに 1 つのチェッカーを実行 |
| `manuwright gate` / `verify-all` | フェーズゲートの記録を実際の検査結果と照合 |
| `manuwright search "<query>"` | PubMed を検索し根拠エントリを表示 |
| `manuwright packet` / `build` | ローカルのレビュー packet / ゲート通過が必要な DOCX ビルド |
| `manuwright update`、`agents install\|update`、`config` | リリース、エージェントアダプター、自動更新、main モデルとレビュアーのモデル |
| `manuwright obsidian status\|connect`、`evidence import-obsidian <citekey>` | 任意（推奨）：Obsidian「[RefWright](https://github.com/grotyx/rag-obsidian)」ライブラリを全エージェントに接続；vault の文献を `evidence.md` へ取り込み |

テンプレートには Claude Code 用の slash command も含まれる：`/verify`、`/search-evidence`、`/import-doi`、`/style-pass`、`/verify-claims`、`/suggest-citation`、`/cite-stance`、`/evidence-table`、`/paper-debate`、`/critical-review`、`/editor-review`。

## Obsidian ライブラリ（任意・推奨）

文献を Obsidian で管理しているなら、同じ作者のプラグイン **[RefWright](https://github.com/grotyx/rag-obsidian)**（旧名「Academic Paper Citation Manager」、[Obsidian コミュニティプラグイン](https://community.obsidian.md/plugins/academic-paper-citation-manager)）を併用してください。PubMed 取り込み、AI 要約、MeSH タグ、`[@citekey]` 引用を備え、ノートそのものがデータベースです。このプラグインの MCP サーバーにより、すべてのエージェントが執筆中にライブラリを検索できます。

```sh
manuwright obsidian install          # plugin into a vault, offers MCP access (skip if installed)
manuwright obsidian connect          # register its MCP server (rag-obsidian) with each agent
manuwright evidence import-obsidian <citekey>
```

vault は文献を探す場所で、引用できるのは `knowledge/evidence.md` に登録した項目だけです。取り込んだノートは CSL フィールドが引用情報に、プラグインの AI 要約が要約欄になり、`[EVID:<citekey>]` として引用し、全文を読むまで `abstract-only` のままです。エージェントが使う間は Obsidian を開き、MCP アクセスをオンにしておいてください。手順：[マニュアル 3b 節](docs/manual.md#3b-your-obsidian-library-optional-recommended)（英語）。

<p align="center"><img src="docs/images/manual/43_obsidian_import_evidence.png" width="720" alt="Obsidian ライブラリの文献を evidence.md に取り込む"></p>

## ワークフロー

| フェーズ | 人とエージェントが行うこと | ゲート |
|---|---|---|
| 1 準備 | テーマ、投稿先、研究デザイン；参考文献の登録 | `evidence.md` で出典を検証 |
| 2 解析 | 解析計画、スクリプト、結果 CSV、表 | スクリプト前に計画を承認 |
| 3 原稿計画 | キーメッセージ、主張と引用の対応、構成 | セクション前に計画を承認 |
| 4 執筆 | Methods、Results、Introduction、Discussion、Conclusion、Abstract | セクションごとに引用・数値・論理・制約を検査 |
| 5 文体 | 自分の論文 exemplar に基づく投稿先の文体 | 測定可能な文体指標 |
| 6 QC | 最低 3 回；チェックリスト（CONSORT、STROBE、PRISMA、CARE） | `review/qc_log.md` に記録 |
| 7 仕上げ | DOCX 原稿、タイトルページ、表 | submission profile PASS + 人の署名 |
| 8 改訂 | 回答書、改訂セクション | すべての変更主張とすべての査読コメントを検査 |

規則の全文：[WORKFLOW.md](WORKFLOW.md)。以前の README にあった内容（機能、プロジェクト構成、文書一覧）：[docs/guide/overview.ja.md](docs/guide/overview.ja.md)。

## FAQ

**論文を代わりに書いてくれる？** 決められた規則の中でエージェントが草稿を書くのを手伝う。メッセージを決め、計画を承認し、署名するのは著者である。人と共著者によるレビューは引き続き必須。

**自分の PC の外に出るものはある？** 検査はすべてローカルで動く。他のモデルに文章を送ること（外部レビュー、PubMed 検索）は、そのコマンドを実行したときだけ起こる。

**実際の原稿はどこに置く？** 非公開のフォルダやリポジトリに置く。このテンプレートの公開 clone には置かない。`manuwright init` がそのフォルダを作る。

**なぜ「ManuWright」？** manuscript + *wright*。wright は「作る人」を意味する古い言葉（playwright 劇作家、shipwright 船大工）。原稿を丁寧に組み上げる人。

## ドキュメント

[ユーザーマニュアル（英語）](docs/manual.md) &middot; [Harness ガイド](docs/harness_guide.md) &middot; [Workflow reference](docs/workflow_reference.md) &middot; [検証プロトコル](docs/verification_protocol.md) &middot; [執筆ガイド](docs/writing_guide.md) &middot; [QC ガイド](docs/qc_guide.md) &middot; [配布設計](docs/distribution_plan.md) &middot; [変更履歴](CHANGELOG.ja.md)

## 著者

**Professor Sang-Min Park, M.D., Ph.D.**, Department of Orthopaedic Surgery, Seoul National University Bundang Hospital, Seoul National University College of Medicine. <https://sangmin.me/>

## ライセンス

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。Copyright (c) 2026 Sang-Min Park, Seoul National University Bundang Hospital。出典を明記すれば、どのような目的でも共有・改変できる。 全文: [LICENSE](LICENSE)。引用には [CITATION.cff](CITATION.cff)(GitHub の「Cite this repository」)を使う。
