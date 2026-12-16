# 变更记录

### v1.11.27 (261216)

- 一行安装的 Windows 版已在实机上测试。README 和手册删去"尚未测试"，并注明 Windows 需在普通(非管理员)PowerShell 中运行。

### v1.11.26 (261212)

- WORKFLOW.md 的 plan-first 规则改为附带理由、只写一次。Rule 7、8 原先把同一要求重复三四次（“반드시”“NEVER”“拒绝”），现在是一句带理由的话（看过结果后才选定的分析不能报告为预先计划；计划前写的文字大多要重写）。仅靠大写强调的“MUST FOLLOW”“MANDATORY”“3 rounds CRITICAL”“ALWAYS”改为普通措辞。引用诚信与门控规则以及 STOP 表未变。

### v1.11.25 (261212)

- 四个“Dr.”角色（Researcher A、Researcher B、Statistician、Editor）改为 `docs/expert_roles.md` 中的审阅视角（lens）：临床、方法、统计、编辑四份清单，只写要检查什么、要回答哪些问题，去掉了虚构的从业年限和角色扮演。编辑视角的句长、语态和 hedging 不再用固定规则，而是遵循实测的章节卡片。由写作模型自己应用的视角属于自我审阅，不是独立审阅。WORKFLOW.md、overview、章节模板和统计指南随之更新。
- `init --refresh-rules` 保留多个文件时使用复数（“them”）提示。

### v1.11.24 (261212)

- 来自 v1.11.22-v1.11.23 审查的修正。论文中未经编辑的 `GEMINI.md` 仅在存在 `AGENTS.md` 时才删除，因此不会有论文失去 Antigravity 的规则；被锁定的文件下次再试，且不掩盖其他更新的提示；不再对已删除的文件错误地提示有 `.bak`。
- 删除了指南、模板和 drafting protocol 中的模型推荐（“推荐 Opus”“用 Opus 计划，用 Sonnet 撰写”），改为指向 Rule 11（按能力选择）和 Rule 9（优先使用不同公司的 verifier）。规则文件写 Antigravity 而非 Gemini CLI。修改过的指南提升了各自的版本号。

### v1.11.23 (261212)

- 移除了 `GEMINI.md`：Antigravity 读取 `AGENTS.md`。`manuwright init` 不再生成它；规则刷新（update、会话开始、`init --refresh-rules`）会删除论文中由 ManuWright 写入且未经编辑的副本，编辑过的副本保留。引擎仓库的 `GEMINI.md` 也已删除。
- 精简规则文件：`AGENTS.md` 不再重述稿件工作流，而是指向 `WORKFLOW.md`；Rule 9 的钩子段落只说明钩子强制什么，细节见 `docs/harness_guide.md`；删除了 Rule 4 中的 TodoWrite 提示。

### v1.11.22 (261212)

- medical-kag MCP 已从工作流中移除。删除了 `docs/medical_kag_protocol.md`；`/suggest-citation`、`/verify-claims`、`/cite-stance`、`/evidence-table` 和 `docs/citation_assist_protocol.md` 读取 `knowledge/evidence.md`，并在已连接时读取 Obsidian 文献库（RefWright，`rag-obsidian`）。Rule 1 和 STOP 表改为说明文献库与 `manuwright evidence import-obsidian`。
- 引擎的发布规则（文档、版本、CHANGELOG、commit 与 push）从 `WORKFLOW.md` Rule 12 移到 `CLAUDE.md` 的 "Working on the engine"，论文文件夹中的代理不再通过 `manuwright rules` 收到它。`AGENTS.md` 指向该处。`GEMINI.md` 说明 Antigravity 可作为独立 verifier，并删除了 Phase 2、3 的模型推荐。

### v1.11.21 (261209)

- 修复库路径含韩文等组合字符(如 `OneDrive-개인`)时 `manuwright check` 把已连接的 Obsidian 文献库报告为未连接的问题:macOS 以 NFD 列出库,代理以 NFC 保存。现在路径统一按 NFC 比较。

### v1.11.20 (261209)

- 一个文件夹中放多篇论文(每篇一个 `project.<论文>.json`,文件在 `drafts/<论文>/`、`data/<论文>/`、`results/<论文>/` …):在论文子文件夹内无需 `--project` 即可找到该论文的配置,在上层文件夹则列出配置文件。`gate --cross-check numbers` 读取被检查文件自己的配置(豁免列表、`results`)。该论文 Methods 和 Results 的验证会附上 `data/<论文>/py/*.py` 及环境记录。

### v1.11.19 (261209)

- 修复在没有 `project.json` 的文件夹(复制模板使用的旧论文)中 `manuwright init --refresh-rules` 会新建论文(生成 project.json、空白写作计划、.gitignore、GEMINI.md)的问题。现在不做任何更改,并指向迁移指南。

### v1.11.18 (261209)

第三次端到端测试(v1.11.17,写作 Claude Sonnet,验证 Codex gpt-6.1-terra 和 Antigravity gemini-4-neon-low)发现的修复。
- `manuwright build --draft` 命令也只用已写好的章节生成预览(v1.11.17 只修了函数)。
- 从文献库导入的条目保留 PubMed 的完整首字母(`Chin BZ`,而不是 `Chin B`),并说明在有人读过全文之前 Source Status 保持 abstract-only。
- 关卡 `round` 表示修改并重新验证的次数(0 = 第一次判定)。超过 2 时,`verify` 也像 `manuwright gate` 一样判为不通过,除非条目记录了作者本人的 `author_decision:`。
- `gate --cross-check numbers` 应用论文的 `numeric_exemptions` 和 `numeric_allow`,不再与 `verify` 的判定矛盾。
- 清单中只剩 BLOCKED 项(如资助等作者信息)时为 BLOCKED 而不是 FAIL,并列出剩余项的名称。
- `critical-review --role verifier --out` 生成可直接追加到台账的 `gate_entry.md`;Methods 和 Results 的验证还会附上 `data/py/*.py` 和 `data/environment.lock.txt`。验证者提示: 被引研究的数字对照 evidence.md 检查,被引研究自己的术语不算问题。
- 数字检查把时间点表述("at 12 months"、表头 `| 12 months |`)和量表范围("VAS, 0 to 10")视为标签而不是结果。
- `manuwright target --journal` 接受期刊名称("The Spine Journal");`check_abstract` 接受含表格的 drafts 文件夹;`bind --help` 显示手动绑定格式;`run` 的帮助说明脚本必须是论文内的文件。

### v1.11.17 (261209)

v1.11.14-v1.11.16 代码审查发现的修复。
- `manuwright approve` 不再使 Phase 3 计划关卡失效: Markdown 文件的关卡哈希去掉整行批准(勾选、批准人和时间、追加的行)以及末尾空行。旧台账记录的普通哈希在文件未变时仍然匹配。
- 修订中的 `build --draft` 保留预览标记(`_DRAFT_REV1_YYMMDD`),并只用已写好的章节生成。
- `[AUTHOR TO SUPPLY]` 等 `[AUTHOR ...]` 占位符在 `manuscript_lint` 中算作未解决占位符(与验证者提示的承诺一致)。
- 有表格但章节尚未写的草稿 `verify` 把 `crossrefs` 报为 BLOCKED 而不是 FAIL。
- Constraint verifier 收到的是论文的术语登记表(`project.json` `terminology`,否则 `Style/terminology.md`),而不是引擎默认表。
- `citations`、`abbreviations`、`crossrefs`、`coverage` 共用一条文件夹规则(`harness.paths.section_files`): 跳过链接;没有编号章节的文件夹(多论文的 `drafts/`)是用法错误,而不是静默通过。
- `gates` 检查只判定项目声明的文件,把台账路径按同一键比较,并读取 `review/<paper>/gates/`。
- `bind` 优先绑定单独位于一个单元格的数字,其次才是复合单元格的一部分。

### v1.11.16 (261209)

一行安装结束时提示文献库密钥步骤: 文献库检索和摘要需要在 Obsidian 设置 > RefWright > API key 中填入 OpenRouter 密钥(没有密钥时可以添加和引用文献，但不会建立检索索引)。第二次端到端测试遇到了这个问题。

### v1.11.15 (261209)

修复第二次端到端测试(一行安装、在 Obsidian 中新建 RefWright 文献库、用文献库工具检索文献，再一直写到合著者用 DOCX)中发现的问题。`evidence import-obsidian` 注明摘要来自 PMC 全文还是 PubMed 摘要，并把 Claim Strength 和 Limitations 留作 TODO，不再写"未审阅全文"(验证器曾把这句话读成证据不足)。`manuwright check` 只列出未连接文献库的代理。`p_raw`、`p_value_holm`、`pvalue_adj`、`P (Holm)` 等结果列也视为 p 值列。`manuwright citations`・`coverage` 接受 drafts 文件夹。`doctor` 显示 `agy`。告知 Verifier: 只有作者能填写的占位符(`[AUTHOR TO SUPPLY]`: 姓名、单位、资助)不是判定理由；稿件自己标明为事后或计划外的分析不算 constraint 违规(数字照常检查)。

### v1.11.14 (261209)

修复端到端测试(一行安装后，用合成队列论文从文献检索走到 DOCX；Claude Code 写作，Codex・Antigravity 验证)中发现的问题。`manuwright verify` 现在读取门控台账: 任一产出物的最新记录不是 PASS，或 PASS 之后文件有改动，即为 `gates` FAIL(此前 7 个门控 FAIL 的稿件仍判为 PASS)。draft 配置可检查尚未写完章节的论文(计划、表格)并列出缺失章节。计划门控(对 `drafts/draft_plan.md` 运行 `critical-review --role verifier`)只运行引用 Verifier；所有 Verifier 都被告知未写章节、批准记录、Step 0 和之前的门控记录不是判定理由；格式不符的回复保存为 `<model>.unusable.md`。门控哈希忽略计划的批准勾选，门控后再批准不会使记录过期。新命令 `manuwright build --draft`(供合著者传阅的预览，`_DRAFT_` 文件，非投稿版)和 `manuwright target --journal <id>`。`manuwright bind` 可分别绑定 `均值 (SD)` 单元格中的数字。清单条目可记为 FAIL 或 BLOCKED(显示为未满足，而非无效)。`abbreviations`・`crossrefs` 接受文件夹，且不把结构化摘要的标题当作缩写。术语表不再一律禁止 "equivalence trial"、"non-inferiority trial" 和 "equivalent"。`manuwright init` 把术语表和门控台账模板复制到论文文件夹，论文文件夹的代理规则改为提示 `manuwright` 命令而非 `python -m harness`。提示钩子不再响应后台任务通知。

### v1.11.13 (261209)

一行安装会询问订阅了哪种 AI(1 Claude、2 ChatGPT、3 Google Gemini，可多选，回车 = Claude，其他回答会重新询问)，只安装所选工具(Claude Code、Codex、Antigravity `agy` 官方安装脚本)，VS Code 扩展和登录提示也只针对所选工具。更新、连接和检查也只针对所选工具(`--only`)，因此电脑上遗留的旧代理不会中断安装。Codex 安装到 `~/.local`，Windows 未选 Claude Code 时跳过 Git。独立审稿无需设置：未选择审稿人时，由本机订阅 CLI 中不属于写作模型的那些审稿，默认模型为 Codex `gpt-6.2-sol`、Antigravity `gemini-4-neon-high`；只有一个 CLI 时加入同一 CLI 的第二个模型(`gpt-6.2-astra`、`gemini-4-carbon-high`)，同一公司的审稿人会记录在 `run.json`。`critical-review --role verifier` 用这些模型运行 `verifier_prompt_templates.md` 的四个门控 Verifier：Claude 写作，Codex 或 Antigravity 验证(Rule 9、`verification_protocol.md` §4，仅 Draft 门控)。无人选择的审稿人会先列出名称并等待作者的 `--yes`；`--writer` 指明写作方，审稿人所属公司按模型名称判断；verifier 缺少计划、分析计划、证据和结果 CSV 时不会启动，项目规则自动附上，未给出全部四个判定的回复视为失败。Windows 上审稿 CLI 以完整路径(npm `.cmd`)调用，Antigravity 从文件读取提示(命令行长度限制)。`check --setup` 读取 VS Code 自身的扩展列表并检查所查代理的扩展；Antigravity 文献库登记只有在启用且指向此 vault 时才算已连接。

### v1.11.12 (261209)

在已装有部分工具的电脑上使用一行安装：Node.js 低于 18（无法运行 RefWright 的文献库 bridge）时保留原有版本，另装一个新版本，MCP 注册优先使用它（`manuwright obsidian connect` 和 RefWright 0.11.11 的连接按钮）。比安装程序更新的 ManuWright 保持不变，不会降级。

### v1.11.11 (261208)

面向初次使用者的一行安装。`install/install.sh`(macOS，已在空的主目录中从头到尾测试)与 `install/install.ps1`(Windows，尚未在实机运行)安装 uv、Node.js、Claude Code、ManuWright、VS Code 及 Claude Code 扩展、Obsidian 及 RefWright(新建文献库 vault，开启 MCP)，并全部连接，再用 VS Code 打开第一个论文文件夹。macOS 无需管理员密码，可重复运行。引擎：`obsidian install --new-vault PATH --email ADDR`；MCP bridge 文件出现前即可识别插件；注册使用 `node` 绝对路径并修复旧注册；插件文件取自发布直链(无 GitHub API 次数限制)；新增 `check --setup`；不经登录 shell 启动的智能体中 hook 也能找到 `manuwright`。

### v1.11.10 (261208)

修复：发布后立即运行 `manuwright update`。v1.11.9 的 `--refresh-package manuwright` 不够(PyPI 的包索引可能比 JSON API 晚几分钟)：现在 uv 以 `--refresh` 运行，若从 PyPI 安装仍失败，则从同一版本的 git 标签安装。

### v1.11.9 (261208)

工作坊演练中发现的更多修复。

- 隐藏回复信的复审：指向稿件中已有文字的回复("已在 Results 中报告，无需修改")现在也能通过。数据包的 `original/` 还包含本次修订未改动的章节，依据可以引用为 `original/05_results.md: "..."`；有修订版的章节仍须从 `revised/` 引用。
- 发布后立即运行 `manuwright update` 不再因 "no version of manuwright==X.Y.Z" 失败：uv 会刷新 manuwright 的包索引缓存。

### v1.11.8 (261208)

将工作坊练习论文从 `init` 演练到 revision 时发现的修复。

- 由 `manuwright init` 创建的论文中，`verify --profile draft` 不再因 "No such file or directory: review/result_bindings.json" 而 BLOCKED。在 `manuwright bind --write` 写出该文件之前，`result_bindings` 在 draft 配置中为 NOT_APPLICABLE，在其他配置中为 BLOCKED，并提示该命令。
- `manuwright abstract <正文>` 检查论文的摘要(project.json 的 `abstract`，否则 `drafts/02_abstract.md`)，而不是引擎中的文件。
- `manuwright abbreviations` 不再把 `[EVID:id]` 标签中的 `EVID` 报告为未定义缩写。
- AI 使用记录尚无 `disclosure` 时，`manuwright disclose` 仍显示建议文本(建议文本正是用来填写该项的)；`--check` 对这样的记录仍判为失败。
- Codex 不再报告 "hook returned invalid user prompt submit JSON output"：每次提示附加的学术模式提醒以普通文字开头，而不是 `[`。

### v1.11.7 (261207)

修复:在新论文文件夹中 `manuwright status` 不再以 BLOCKED("declared artifacts are missing")结束;它把尚未撰写的章节列为 `missing_artifacts`,只有在没有缺失文件时才输出依赖文件哈希。`verify`、`packet` 和 `build` 仍拒绝含未撰写章节的 manifest。Obsidian 插件改用现名 RefWright(`--help`、`obsidian` 提示、用户手册、harness guide、README;README 注明旧名 Academic Paper Citation Manager)。

### v1.11.6 (261207)

文档:`docs/harness_guide.md` 将按版本累积的段落改为按主题整理的现行规则 "Rules the checks apply"(路径与链接、计划优先钩子、计划与批准、数字、结果绑定、引用、修订声明、门禁台账、盲审、state、构建、文体工具、资料库、发布),并去掉章节标题中的版本号。`CLAUDE.md` 增加文档导航表和引擎开发规则。`docs/workflow_reference.md` 的目录结构加入用户手册和 harness guide。

### v1.11.5 (261207)

文档:用户手册(英、韩)第 8 节列出单项检查(`crossrefs`、`abbreviations`、`abstract`、`coverage`、`response-coverage`、`extract-claims`、`evidence-table`),并在故障排除中说明 "passes through a link; use the file itself" 的含义与解决方法。

### v1.11.4 (261207)

针对 v1.10.16 至 v1.11.3 云端审查的修复。

- 计划优先钩子:没有 project.json 或 WORKFLOW.md 的论文,在其上级文件夹或 `drafts/` 中打开会话时仍受拦截(以含有 `data/` 或 `drafts/` 的文件夹为论文)。`00_cover_letter.md` 与带日期的笔记(`20240501_meeting.md`)不是章节。
- 门禁:仅以空行分隔的区块不再因 `phase` 重复而 FAIL;只在 `artifact:` 中写回复信的修订门禁重新通过 `revision_claims` 交叉检查。
- `manuwright bind` 保留 `source.file` 写成 `./results/x.csv` 或带 `\` 的手写绑定。
- 移动或重命名论文文件夹后仍沿用其分析环境(仅当记录的文件夹中仍有另一篇论文时才拒绝)。
- 计划:韩文模板提示按原文逐字匹配,`[주요 비교: A vs B]` 这类已填写的方括号内容不再视为占位符。
- `revision-claims` 将论文外或链接后的章节报告为 FAIL,而非 traceback;辅助导入不再每次调用都增加 `sys.path`;`revision_numbers` 合并为一个。

### v1.11.3 (261206)

路径整合第二阶段。今后的规则:工具在论文(或库)中写入或检查的路径上若有链接,一律以"请放置实际文件"拒绝,不再逐个情况跟随。

- `manuwright init` 不经由链接写入;`manuwright env` 不经由被链接的 `data/` 写 `requirements.txt`、`environment.lock.txt`。
- 库:Word 模板不复制到被链接的 `templates/`;`library writing add|import` 不经由链接写入并跳过被链接的源文件;新论文不登记被链接的 `Style/terminology.md`。
- Obsidian 导入跳过被链接的笔记;`check_style` 只在论文内查找 `style_spec.md`;库同步只把论文内的文件视为审阅/签署记录。
- `compile_response_docx.py` 写入该论文的 `output/[paper2/]revision/REVn/`;`build` 对 `Revision/rev1/` 也加 `_REVn_`;`track-changes --project custom.json` 读取该清单。
- `init` 识别经由链接的系统文件夹(macOS `/etc` -> `/private/etc`);检查文件夹时也读取 `.MD` 文件。

### v1.11.2 (261206)

修复 Codex Sol 6.2、Gemini 4 Neon 对 v1.11.1 的再审阅意见。

- 路径:链接、文件或不存在的文件夹之后的 `..`(`a/link/../x.md`)在所有地方都视为链接;Python 3.13 及以上版本中链接循环同样报错;保留工作文件夹中的 `..`;macOS 上大小写不同的论文文件夹视为同一论文;Windows 目录联接在所有检查中都视为链接。
- 修订:无轮次的回复信使用最新轮次;`section:` 中的文件名先在回复信的轮次文件夹中查找;`drafts/paper2/revision/` 中的回复信使用 `drafts/paper2/`;相对 `section:` 不会越出论文文件夹;经由链接的章节路径被拒绝;修订检查、`revision_scope` 与快照不再在检查前解析被链接的 drafts/revision 文件夹;门控的 `revision_claims` 复核也能找到 `Drafts/`。
- 快照:对修订检查读取的每个 drafts 文件夹的全部修订文件夹做哈希。
- 清单:以 `\` 或经由链接写的图,其来源文件位置也不能作为状态文件。
- 计划:`approve` 与 `record-approval` 拒绝本身是或经由链接的计划;计划优先钩子与 `manuwright run` 一样只管论文直下 `data/` 中的脚本;链接循环报告为错误而不是崩溃。
- 盲审:重建失败(非 UTF-8 文件)时保留之前的数据包;`check` 拒绝被链接的数据包文件夹。
- 编辑 lint 按书写位置读取被链接的章节;`journal fit` 读取 `\` 路径,不统计经由链接的 `drafts/` 中的表。

### v1.11.1 (261206)

修复 Codex Sol 6.2、Gemini 4 Neon 对 v1.11.0 的审阅意见。

- 修复安装版中 `manuwright init --refresh-rules` 因 `No module named 'harness'` 中止的问题。
- 路径:按操作系统的方式跟随链接后的 `..`(计划优先钩子、`manuwright run`、绑定和盲审数据包此前可能漏判);`..` 指向与书写不同位置的清单路径报错;链接循环报错;论文文件夹自身的别名视为论文;保留 `C:/`、`//server/share/`;仅大小写不同的重复项和链接的 drafts 文件夹在修订文件中报错;内容相同的 `.bak` 保留不重写;Windows 联接与链接一样跳过。
- 计划:钩子与 `manuwright run` 使用同一计划规则。改名的清单计划在论文自身脚本中取代 `data/analysis_plan.md`;`data/paper2/data/x.py` 使用 paper2 的计划;没有 project.json 时以工作文件夹为论文范围;两者都拒绝经链接到达的计划或计划文件夹;也读取用 `\` 书写的计划名。
- strict 文体模式和编辑 lint 判断链接的实际目标,且只看论文自身的 `drafts/`。
- 修订:`drafts/revision/` 中的回复信以 `drafts/` 为基准;带轮次的文件优先于回复信旁的旧副本;`section:` 路径接受 `\` 和任意大小写,拒绝链接;修订的图也需要回复信;无轮次的回复信把所有修订文件夹纳入快照。
- 清单:状态文件不能位于参考文献元数据或图来源记录将写入的位置;链接文件夹后的文件以两个名字记录;`harness packet` 不再把声明的链接列为遗漏来源。
- 盲审:读取全部输入后才清除;只清除以前数据包建立的文件;`check` 把链接或链接的 `packet.json` 报告为 FAIL 而不是崩溃。

### v1.11.0 (261206)

在对 v1.10.19 全部代码进行路径审计(Codex Sol 6.2、Gemini 4 Neon)后,把所有路径规则集中到一个模块。此前四轮审阅在同一规则的多个副本中反复发现类似缺陷。

- 新的 `harness/paths.py`:钩子、harness、检查器和 CLI 共用。统一书写路径的写法,求出请求位置和实际位置,不区分大小写地判断论文文件夹下的位置。文件必须位于论文内且路径上没有链接。修订文件夹和节文件不区分大小写查找,是链接则报错。按扩展名(不区分大小写)只取普通文件。备份不跟随链接。
- 计划优先钩子和 `manuwright run`:同时判断书写路径和实际路径;只看论文文件夹下的文件夹(`~/data/` 下的论文不算 data/);也识别 `Drafts/`、`DATA/`、`.MD`;`run` 与钩子一样使用脚本旁的计划。
- 修订:按声明路径和实际路径判断修订产物(`./`、链接、大小写);子论文文件与其自身文件夹比较;忽略论文上层的 drafts、revision 文件夹;没有轮次的回复信与磁盘上最新修订比较。
- 快照键在所有系统上使用 `/`(此前在 Windows 上记录的审阅会被判为过期一次);包含 `.CSV`/`.MD`;声明的链接记录两个名字。状态文件不能与任何输入重叠。
- 计划、批准凭据、参考文献元数据和图的来源记录不经链接读取。`abstract` 使用已验证清单的 `numeric_allow`;`numeric_allow` 和门台账接受 `\` 与 `..` 写法;绑定拒绝路径中的链接。
- 盲审:拒绝数据包内的链接,不把以前的回复信当作原文基准,不清除不是自己建立的文件夹;`/tmp` 与 `/private/tmp` 视为同一文件夹。
- 写入:`.bak`(绑定、期刊列表)不跟随链接;`style edits --apply` 不写入链接的库术语表;`journal fit` 不把链接的节放进外部审阅数据包。

### v1.10.19 (261206)

修复对 v1.10.18 变更的第四次审阅(Codex Sol 6.2、Gemini 4 Neon)发现的问题。

- `manuwright run`:经由链接文件夹调用的脚本,同时检查所请求路径和实际文件的计划。
- 修订检查:不使用链接的 `revision`/`REV<n>` 文件夹;不带扩展名的节名也能在大小写不同的文件夹中找到;论文上层名为 revision/REVn 的文件夹不算修订文件夹;带 `**强调**` 的引文去掉标记后比较。`revision_scope` 用子论文自己的修订文件夹判断其初稿。快照以论文内路径为键,并记录链接指向的文件。
- 数值:截断单元格与正文使用同一 p 标签语法(`**P** for trend <0.05`)。
- 盲审在通往输入或数据包文件夹的路径上任何位置有链接时拒绝;大写 `.MD` 回复信也检查泄露。
- `manuwright approve` 只替换自己写的备注,保留该行其他文字;多行引文的旧备注通过凭据找到。
- 计划:行内代码中的索引(`결과[변수]`)不是占位符。Obsidian 带注释或空项的行内作者。不读取链接的库文件夹。文档:用 `--verify-hash response=` 代替 `response:` 行也能通过门。

### v1.10.18 (261206)

修复对 v1.10.17 变更的第三次审阅(Codex Sol 6.2、Gemini 4 Neon)发现的问题。

- `manuwright approve`:作者原话保存在批准凭据(`quote`)中而不是计划里,因此已批准的计划能通过钩子和 verify,也可以再次批准;批准行的其余内容保持不变。
- `manuwright run`:同时检查链接本身和其指向文件的计划,并运行所检查的那个文件。
- 计划:紧跟在韩文后面的占位符也能找到;双反引号行内代码按代码读取。
- 数值:单元格中的 `p for trend <0.05` 视为截断值;超过 28 位的值不会因浮点舍入而通过。
- 修订检查:`revision/REVn/` 之外名为 `..._REV2.md` 的回复信也使用论文自己的文件夹;缩写不区分大小写都不切分句子("et al." 只在大写字母前结束句子);删除必须写明 `type: deletion`;处理链接或大小写不同的 revision 文件夹;快照键使用实际路径;`revision_scope` 检查每篇论文自己的文件夹。
- 盲审拒绝链接的数据包文件夹,跳过链接的旧修订文件夹,并不区分大小写配对文件。`library note` 不输出链接的笔记文件。读取 Obsidian 无引号的行内作者和没有 Type 的 Bookshelf 作者。发布工作流读不到标签时停止作业。

### v1.10.17 (261206)

修复 v1.10.16 后续修改再次审阅(Codex Sol 6.2、Gemini 4 Neon)发现的问题。

- `manuwright run`:单论文脚本始终使用清单中的计划(`data/py/analysis_plan.md` 不再取代它);链接的脚本按其所在位置判断,指向论文之外则拒绝。
- 数值:p 值和截断值按书写的小数比较;超过 15 位的值不使用浮点舍入;`0%` 不匹配非零结果;`<5 to 5` 只把第一个 5 视为截断值;格式错误的单元格不会使 verify 崩溃。
- 计划:一次扫描读取行内代码,代码中的 `<!--` 不会遮住后文;`df['var']` 和脚注不是占位符,"after [N]명" 是;再次批准时替换旧的批准说明,并接受任何引文。
- 修订检查:删除处旁边的句子只在删除声明(`type: deletion`)中算作改动;"et al." 等缩写不切分句子;`revision/REVn/` 之外的回复信使用修订文件的版本和论文文件夹;不区分大小写查找之前的修订文件夹;快照对每条声明所比较的文件计算哈希。
- 关卡:只有回复信哈希而没有 `response:` 时判为 FAIL。备份、资料库笔记、资料库作者资料文件夹和盲审输出不通过链接写入;盲审不区分大小写查找章节文件。读取 Obsidian 行内和单字符串作者;Bookshelf 章节不把编辑列为作者。
- 发布工作流:读取 main 失败时让作业失败而不是跳过发布;重新获取被移动的标签。

### v1.10.16 (261206)

修复 v1.10.15 独立审阅(Codex Astra 6.2、Gemini 4 Carbon)发现的问题。

- 计划与批准:钩子、`manuwright approve` 和 verify 使用同一占位符规则。`[EVID:vargas_2020]` 不再阻挡已完成的计划,模板自带的方括号提示和空的模板表格视为未填写。行内注释或代码之后的勾选不算批准,`- []` 视为未勾选,`approve` 勾选所有未勾选的批准行。
- 多论文分析:`data/<论文>/` 下的脚本需要该论文自己的分析计划(钩子和 `manuwright run`)。分析环境只属于一个论文文件夹。钩子也拦截 `1_x.md`、`10_x.md`、`main_results.md` 和 `manuscript.md`。
- 清单:默认的 `review/state.json` 也不能是输入;`*_not_applicable` 需要书面理由;有审稿意见或修订文件时必须同时提供 `response` 和 `comments`;引擎版本约束补齐位数后比较。
- 数值:截断值单元格(`<0.1`、`<5`)不支持精确值;按打印的小数比较;四舍五入到 0 或把小于 1 的值当作整数计数不算匹配;极大或极小的值不会使 verify 崩溃;识别 `P for trend`、`p_trend` 和短的 `|-|-|` 分隔行。
- 修订:藏在 HTML 注释里的改动不算修订;声称的改动必须位于新增或改动的句子中;小写 `[change]` 块和 HTML 注释不会进入回复信 DOCX。
- 盲审:判定了正文的盲审结论需要引用依据;无编号的章节也会打包;重建已变化的数据包时旧结论会被移开;不复制链接。
- 关卡:同一块中重复的键判为 FAIL;台账中位于论文文件夹之外的路径不计算哈希直接拒绝;`revision_claims` 绑定到回复信,Phase 8 模板命令可以通过。
- 投稿检查:签字前发现行内代码、AI 使用声明文本和修订追踪构建中的表格。
- 隐私:资料库同步和规则刷新不再通过符号链接读写;新论文的 `.gitignore` 将作者资料、私有文体文件、患者数据和 `.env` 排除在 git 之外;代理规则中也写明。
- 小修复:参考文献页码(`1-10`、`1-105`)、无页码的 Springer 格式、重复的 DOI 前缀、交叉引用范围顺序和较长的补充材料标签、`style preserve` 的指数、不等号和复数标签、不含标点的学习规则、`--project=PATH`、缺值的 `--only`/`--to`、Obsidian 字符串作者、PubMed Bookshelf 记录、提取论断时跳过注释、分析计划模板加入缺失数据一节。
- 发布工作流:只为 main 指向的提交打标签(一次一个);发布包在没有 PyPI 令牌的作业中构建。
- 采纳本次变更的代码审阅(Codex Sol 6.2、Gemini 4 Neon):行内代码中的模板提示也算占位符,`record-approval` 同样拒绝;`approve` 保留批准行上开启的注释;`manuwright run` 使用脚本所属论文的计划并按论文文件夹查找;数值按单元格原文比较,区分 `<=` 与 `<`,接受 `0.00` 和 `1%`;纯删除和带引号的多句引用可以通过,未引用时所有 expected_terms 必须在改动句中;`revision/REVn/` 之外的回复信与上一修订版比较;盲审不会清除含有输入的文件夹;关卡检查记录的回复信哈希;AI 声明也经过修订追踪检查;补充符号链接、Bookshelf 年份和 Obsidian 字符串作者的处理,并收窄发布工作流权限。

### v1.10.15 (261126)

- `verify --profile submission` 新增 `docx_build` 检查:在签署前发现 Word 样式问题、章节/表格/补充材料中的代码、公式、图片和列数不一致的表格,以及没有编号的表格或图片文件名,因此通过提交检查后 `manuwright build` 不再中断。
- 发布工作流: 仅 PyPI 任务失败后重跑会再次发布 (PyPI 已有的文件会跳过)。

### v1.10.14 (261126)

来自 v1.10.9–v1.10.13 代码评审和第二次独立评审 (Gemini 4 Carbon) 的修复。

- 数字: 年份大小的整数除非处于日期语境,否则按计数检查。"Total enrollment was 2024."、"| Total | 2024 |"、"2024 MRI-confirmed patients"、"In Korea, 2024 patients"、"in 2019 patients" 会检查;"in 2018–2022"、"a 2020 meta-analysis"、"Smith et al., 2020"、"Smith (2020)"、"the 2016 WHO classification"、"2021/03/12" 不检查。数字前的单独 en dash ("–2.5") 是负号。"Tables 1 and 2"、"Figures 1–3" 是结构。"*p value* < 0.05"、"Adjusted *P* value"、"P for trend" 是 p 值。
- 计划批准: 统一为一条规则。HTML 注释 (包括未闭合的)、``` 或 ~~~ 代码块、行内代码中的勾选不算批准,与未勾选的批准行并存的勾选也不算;`[ x ]` 在钩子、verify 和 approve 中一致认可。`manuwright approve` 不会勾选注释中的示例复选框。`manuwright run` 把改名的分析计划仍按分析计划检查。
- plan-first 钩子: 检查 `data/` 下任意深度的脚本以及 R Markdown/Quarto 文件,并向上到 `data/` 使用最近的已批准分析计划;只拦截以章节命名的文件 (`drafts/results.md`),不拦截 `drafts/table_2_results.md`、`drafts/discussion_notes.md`;忽略论文上层名为 drafts 的文件夹。strict 文风检查和 lint 钩子正确读取含 `..` 的路径。在 Codex 会话中,模板检出里的会话、提示和子代理钩子也会运行。
- `state` 不能是评审回执、批准回执、dependency 或 review source (verify 会覆盖它)。
- 修订声明检查: 多论文布局能解析项目相对的章节路径,verify 和 gate 传入论文的 drafts 文件夹,没有 drafts/ 的论文也不能读取外部文件。
- 构建: 加载项目时 (评审前) 即检测输出文件名冲突;注释掉的引用既不检查也不编号 (此前会使印刷的参考文献编号错位);"(EVID:id)" 作为格式错误失败;回复信的参考文献跳过 [CHANGE] 块。
- 交叉引用: "As shown in Table 1, 12 patients"、"In Figure 2, 30-day mortality" 只引用 Table 1 和 Figure 2;"Extended Data"、"Supplemental Digital Content" 视为补充材料。
- 回复覆盖: 用 Markdown 标题 ("# Reviewer 1"、"### Comment 2") 写的回复信逐条解析。
- 门控: `round` 必须为 1 或以上;没有 `artifact:` 而记录的 artifact 哈希会失败。盲审复核: anchor 引文必须在 revised/ 内,提升的判定需要可核对的引文,比对时忽略强调标记,`--revised .` 也会叠加此前的修订。
- `manuwright update` 从 PyPI 查找最新版本 (git 可选),版本位置出现选项时拒绝 (`--to --no-agents`)。`manuwright bind` 采用与验证器相同的 CSV 符号链接、重复列和印刷符号规则。
- `style preserve` 把 "1,250" 读作一个数字,把 "<="、">=" 读作比较符号,多行 HTML 注释不按正文检查。段落流程保留单句的目的和结论段落,先去掉标题、注释和代码,不再把 "is a" 当作背景线索;`style flow` 在 drafts/ 下运行也能找到论文学到的风格。`engine_api` 先于当前文件夹加载引擎的 harness;取消的手动发布不会发布。

### v1.10.13 (261126)

- `manuwright gate --max-round` 只接受 1 或以上。`--max-round 0` 曾悄悄关闭 Rule 9 的修正轮数上限,使 `round: 5` 也能通过;现在以用法错误 (exit 2) 停止。

### v1.10.12 (261126)

不仅学习用词,也学习你论文的逻辑结构。

- `manuwright style learn` 按章节记录语料中段落功能的常见顺序 (引言:背景、空白、目的;方法:设计、对象、干预、结局、统计;结果:对象、主要、次要、亚组、安全性;讨论:主要发现、比较、机制、优势、局限、意义、结论) 以及保持该顺序的论文数。章节卡片在句长、短语和范例段落旁显示它。
- `manuwright style flow <file>` 列出稿件的段落功能,报告缺少的功能以及与学到的顺序 (没有语料时用基本顺序) 不一致的配对。这是基于词语线索的建议,不用于门控。

### v1.10.11 (261126)

独立评审的其余问题。

- 修订声明检查: 从最内层的 `revision/REV<n>/` 找到 drafts 文件夹,否则使用当前文件夹的 `drafts/`;不再以引擎的模板稿件为基准,也不读取论文之外的章节。
- 门控记录: 已记录的 artifact 哈希无需 `--verify-hash` 也始终核对;非数字的 `round` 失败;数字实时复核需要存在的 results 文件夹。
- 构建: 两个声明文件会生成同名输出 (`supp_table_1.md` 与 `supplementary_table_1.md`) 时停止构建,而不是一个覆盖另一个;提交时的参考文献检查包括回复信,PASS 之后构建不再失败。
- 交叉引用: "Supplementary Table 2" 不再算作正文 Table 2;"Table 2-1" 计入两个编号;超大范围被限制。
- `style preserve`: 数字和引用相同但顺序改变 (组间数值互换) 时报告以供核对 (exit 1)。
- 盲审复核: packet 包含修订的表格和补充材料,REV2 与 REV1 文本比较;PARTIALLY→FULLY 也需要 `final_anchor`,引用的 anchor 必须在该修订文件中。
- binding 每个 CSV 和稿件只读一次,并拒绝重复的 CSV 列名。
- `manuwright update` 在 PyPI 已有该版本时从 PyPI 安装 (`manuwright==X.Y.Z`),不再需要 git;git 标签作为备用。
- 发布工作流: 手动 PyPI 运行只接受该版本的 vX.Y.Z 标签;发布步骤失败后重跑会为同一提交补完发布;标签任务失败时不发布。
- 会话开始时的库同步不会拉取到已有评审或签署记录的论文 (否则记录会过期)。
- lint 钩子读取 Codex 补丁的每个文件;`lint` 忽略多行 HTML 注释和代码块,并使用 project.json 指定的术语表;回复覆盖检查识别 Markdown 标题 ("# Reviewer 1");缺少值的选项 (`update --to`) 显示用法;`style --help` 列出全部子命令。
- 钩子启动器: macOS/Linux 优先 python3 (py 仅用于 Windows);`claude -p` 评审在空文件夹而非论文文件夹中运行;Obsidian citekey 转为有效的 Evidence ID,references 文件夹限制在 vault 内。

### v1.10.10 (261126)

堵住通过路径或写法绕过 plan-first 和批准记录的途径 (独立评审第二部分)。

- plan-first 钩子: 无编号的章节文件 (`drafts/results.md`)、含 `..` 的路径 (`drafts/revision/../05_results.md`)、R 脚本、notebook 以及直接位于 `data/` 下的脚本也需要已批准的计划。论文上层文件夹名为 `revision` 不再豁免,只有 `drafts/.../revision/` 豁免。HTML 注释或代码块中勾选的批准行不算批准。
- `manuwright run` 在分析计划完成并批准前不运行分析脚本 (与钩子相同的检查)。
- 在模板检出中,已安装的钩子跳过所有事件,Codex `apply_patch` 从未被检查;现在只跳过模板自身 Claude 钩子处理的 Write/Edit/MultiEdit。
- 已安装的 `manuwright verify` 始终加载引擎自己的 harness,而不是论文文件夹中的 `harness/` 文件夹。
- `paper_id` 必须是不含路径分隔符的名称;绝对路径或 `..` 不能再选中 `~/.manuwright/envs/` 之外的 Python。
- 结果 binding 必须指向 results 目录内的普通 CSV;从 results/ 外链接进来的 CSV 不是数字来源。
- 与稿件等输入相同的 `state` 路径被拒绝 (verify 曾覆盖它)。
- 审稿人、批准人和决定依据为空白或不是文本时失败。
- `journal fit` 不再读取指向论文文件夹之外的 project.json 路径 (它们可能进入评审包)。
- Codex 图标包含在 PyPI wheel 和 sdist 中。

### v1.10.9 (261126)

修复可能让错误稿件通过的检查 (两份独立评审发现)。

- 数字: 识别印刷用减号 (−) 和 ≤/≥。"−2.5" 不再匹配 2.5,"p ≤ 2.5" 按 p 值读取。"P value <"、"*p*-value <" 和表头 "*P*-value" 也视为 p 值,因此 CSV 中 p = 0.054 不能支持 "P value < 0.05"。
- 数字: 以 "Table 1"、"Figure 2" 开头的行中其他数字也会检查 ("Table 1 summarizes 876 patients")。年份大小的整数仅在日期语境中视为年份:"We enrolled 2024 patients"、"2,048 patients"、"n = 2019" 会检查,"in 2019 at"、"between 2015 and 2020"、"the 2019 guideline" 仍豁免。斜杠日期需四位年份,"15/28/12" 按数字检查。检查的数字变多,已有 binding 可能需要重新运行 `manuwright bind`。
- 引用: "[evid:x]"、"[EVID :x]"、行内未闭合的标签 ("[EVID:x.") 和跨行断开的标签不再计为 0 条引用,而是作为格式错误失败。
- 门控记录: status 为 PASS 但记录的 check 中有 PASS、N/A 以外的状态时失败,无论命令指定了哪些 check。
- `manuwright <命令> --help` 对 init、update、env、run、setup、agents、config 等内置命令只打印用法并退出 (此前 init --help 会创建 "--help" 文件夹,update --help 会执行更新)。`verify --help` 等无需论文文件夹。

### v1.10.8 (261107)

PyPI 页面。

- PyPI 项目页显示作者、关键词、分类以及仓库、手册、更新日志和 Issue 链接。
- README 中的相对链接和图片在 PyPI 上指向 GitHub（构建时由 hatch-fancy-pypi-readme 替换，README 文件本身不变）。

### v1.10.7 (261107)

从 PyPI 安装。

- ManuWright 已发布到 PyPI：`uv tool install manuwright` 或 `pip install manuwright`。README 和手册的首个安装命令改为此方式；按 git 标签安装仍然可用。无论哪种方式安装，`manuwright update` 都安装最新发布标签。
- 发布工作流在每次新发布时同时上传 PyPI（发布 action v1.14.3，支持 metadata 2.5）。

### v1.10.6 (261107)

为上架做准备。

- 发布工作流新增可选的 PyPI 发布（trusted publishing，不存储令牌）；在所有者于 pypi.org 登记 pending publisher 并设置仓库变量 `PYPI_PUBLISH` 之前不会运行。`manuwright update` 仍从 git 标签安装。
- GitHub Actions 固定到提交 SHA；tests 工作流仅使用只读权限。
- 新增说明私密漏洞报告方式的 `SECURITY.md`，以及固定测试依赖的 `requirements-lock.txt`。

### v1.10.5 (261107)

许可证与引用文件。

- 新增包含 CC BY 4.0 全文的 `LICENSE`（README 中已注明）；包元数据也声明 `CC-BY-4.0`。
- 新增 `CITATION.cff`：GitHub 显示 "Cite this repository"，Zenodo 等存档可读取作者和标题。
- 添加便于检索的仓库主题，包括用于 Gemini CLI 扩展库的 `gemini-cli-extension`。

### v1.10.4 (261104)

AI 使用声明。依据 Elsevier 生成式 AI 政策（2026 年 6 月，The Lancet 的出版商）和 ICMJE，与 Codex（gpt-6.1-sol）共同设计和评审。

- `manuwright disclose` 根据 `ai_usage` 记录给出供作者审阅的文字：声明（Elsevier 模板）、每项研究用途的 Methods 句子、每张 AI 辅助说明图的图注。不写入任何文件。`--check` 检查记录结构、提示词记录路径和图路径。
- `ai_usage` 工具条目可填写 `use`（writing、references、research、figure、grammar）、`purpose`、`version`、`developer`、`prompts`、`figures`。旧记录仍然有效。仅语法检查无需声明；`used: false` 却有工具或声明时判为失败；提示词记录须列入 `dependencies`，不会复制到构建产物中，只有在 `review_sources` 中选择时才进入评审包。
- 构建时把声明放在参考文献正前方（原在其后），标题为 "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process"。
- 手册 v2.9.3、harness guide v1.5.3、`docs/ai_usage.example.json`、README。

### v1.10.3 (261104)

根据 Codex（gpt-6.1-sol）对 v1.10.2 的评审修正。

- 对数轴：任何范围都在范围内显示 2 到 7 个刻度，可见时保留 1，并调整位数，使不同刻度不会显示为同一个数（修正 1.0001-1.0009 区间五个刻度都显示为 1 的问题，以及不足一个数量级或跨 20 个数量级时缺少刻度的问题）。
- NEJM forest plot 不再绘制网格，虚线参考线清晰可见；参考线画在网格之上。
- 折线图连接线在所有预设中为 1.2 pt。
- `figure_style.preset` 不是文本时报告配置错误（退出码 2），而不是崩溃。
- 手册 v2.9.2、harness guide v1.5.2：注明用 v1.10.1 绘制的图需要重绘。

### v1.10.2 (261103)

图形预设。

- `"figure_style": {"preset": ...}` 选择 `manuwright figure` 的外观：`prism`（新默认：粗坐标轴略微分开，黑色描边的彩色柱）、`nejm`（细坐标轴、浅网格、柔和配色）或 `grey`（灰度预设）。预设只改变颜色和线条，不改变绘制的数值。用 v1.10.1 绘制的图在重绘前会显示 `figure_style changed`。
- 对数轴显示更多刻度（0.5、0.75、1、1.5、2 ...），窄区间不再只有一个刻度。
- 手册 v2.9.1，harness guide v1.5.1。

### v1.10.1 (261103)

从结果绘制的图，与 Codex (gpt-6.1-sol) 共同设计和审查。

- `manuwright figure SPEC.json` 从一个结果 CSV 绘制森林图、柱状图或折线图，按 `"figure_style"` 的尺寸、分辨率和字体（默认 85/174 mm、600 dpi、Arial 8 pt）输出 TIFF (LZW)、PNG、PDF 或 EPS。只绘制 CSV 中的值；注释按原样显示 CSV 的一列。来源记录文件保存 spec、CSV、图像哈希和所绘制的行。
- `verify` 检查已登记的图：CSV、spec、图样式或图像改变即失败；非由结果绘制的图在 revision 和 submission 中需要在 `"figures_unbound"` 写明理由。`manuwright figure --check` 不需要 matplotlib。
- 图文件夹中的 spec 和来源记录文件不再在交叉引用清单中计为图。
- 手册 v2.9.0、harness 指南 v1.5.0、README。

### v1.10.0 (261102)

撰写真实论文的临床医生过去需手工完成的四件事,与 Codex(gpt-6.1-sol)共同设计和审查,并包含对 v1.9.4–v1.9.11 审查的修复。

- `manuwright bind` 提议 `review/result_bindings.json`:把每个数字绑定到含有该值的唯一 CSV 单元格;出现在多个单元格的数字附带猜测列出,并通过写明该行几个词的覆盖项确定;时间点、人群、比较和单位只取自 `review/bindings_overrides.json` 的按表默认值,绝不编造。
- project.json 中的 `numeric_allow` 豁免的是短语而非文件:只跳过 "12 months"、"Python 3.12" 中的数字,每条都需要理由;`verify` 报告数量,找不到匹配的条目判为失败。
- 修订追踪稿:设置 `"tracked_baseline"`(投稿构建的 manuscript_*.md)后,`build` 还会生成 `manuscript_REVn_..._tracked.docx`(全部接受 = 修订稿,全部拒绝 = 投稿稿)。任意两个文件可用 `manuwright track-changes OLD.md NEW.md -o OUT.docx`。表格不追踪。
- P 值写法遵循目标期刊:AMA 系预设(ama、jns-spine、gsj)为 `P = .02`,其余为 `P = 0.02`。
- 手册 v2.8.0、harness guide v1.4.0、README。

对 v1.9.4–v1.9.11 的两份独立审查(Claude、Codex gpt-6.1-sol)经讨论后合并的修复。

- setup 在保存推荐审稿者之前先询问,并说明稿件发往何处。已清空的审稿者列表(关闭审稿)除非输入 y 否则保持关闭。
- Windows 更新窗口:等待后 ManuWright 仍在运行时不安装;`--no-agents` 在该窗口中同样生效。
- `journal list --build` 没有 `--replace` 时不会替换已有列表;列表和术语文件的备份不会被覆盖(更早的不同备份以日期命名保留)。
- 用于识别领域的参考文献 PMID 只有在同意后才发送到 NCBI(终端或 setup 提问,或 `--send-pmids`);在论文文件夹内只读取该论文的参考文献。`journal fit`/`suggest` 在检索前显示由标题生成的检索词。
- `journal fit` 读取 `project.json` 声明的章节和表格;找不到稿件时在检索和审稿之前停止。
- 资料库同步:新的措辞规则写入同步表格本身;不写入论文文件夹之外的术语文件。
- PubMed 请求 30 秒超时;排名页面换行或相对地址变化时仍能正确读取;PubMed 空响应不再使 `journal profile` 崩溃。
- “CONSORT에 맞는지”等报告规范、引文格式和清单请求不再触发期刊适配审查。
- `journal profile` 与 `journal fit` 使用期刊全名时能找到同一份资料(别名保存在资料库中)。
- 手册 v2.7.2。

- `assets/logo.svg`、`assets/logo-dark.svg`:标志的矢量版本(用于浅色和深色背景)。

### v1.9.11 (261102)

期刊列表在你自己的电脑上自动生成。

- `manuwright journal list --build` 查询一次公开的 SCIE 排名网站（最新年份），并自动识别你的领域：读取你各篇论文 `evidence.md` 中的 PMID 和目标期刊，选取这些期刊的主要 JCR 学科；对于宽泛的学科（Surgery、Clinical Neurology），只保留标题含有你的期刊共同词语的期刊。每个学科保留前 50%，并在 NLM Catalog 中查找每本期刊的 NLM 缩写（有缓存）。
- 也可以自己设置：`--preset ortho-neuro|ortho|neurosurgery`；`--category "SURGERY:neurosurg,spine"`（任意学科，标题词可选）；`--exclude`、`--group "Spine=spine,spinal"`、`--top 25`；`--categories neuro` 列出学科名称，`--add`/`--remove` 修改单本期刊。设置保存在列表中，下次 `--build` 会沿用；之前的列表保留为 `list.md.bak`；`--from-html` 可从保存的结果页生成。
- 列表位于个人库中，因此所有论文都会使用，包括之后用 `manuwright init` 创建的论文；`init` 会提示是否已有列表。`manuwright setup` 会提议生成一次（回车自动识别领域，`-` 跳过），`manuwright check` 会显示它。
- 排名数据在每位用户自己的电脑上获取，不随 ManuWright 分发。
- 手册 v2.7.1、critical review protocol v1.2.1、README。

### v1.9.10 (261102)

期刊适合性评审与期刊推荐；setup 自动选择审稿人。

- `manuwright journal fit [期刊]` 将稿件与一本期刊对照（省略时为 `manuwright target` 设定的期刊）：该刊近 5 年同主题发表的文章数和最近的标题；稿件与期刊 profile 中限制（摘要和正文字数、参考文献、表和图）的比较（标出 OVER）；再由你保存的审稿人以该刊编辑的身份判断（scope 适合度、文章类型、与其近期文章的重复、要求、编辑会要求什么；FIT / BORDERLINE / NOT A FIT）。`--no-review` 在审稿人之前停止。
- `manuwright journal suggest` 按发表类似文章最多的期刊排序（篇数、比例、最近年份），并标出你 `profile/journals.md` 中的期刊；`--review` 让审稿人按适合度排序。不使用影响因子。
- `manuwright journal list --import <文件>` 将你自己的期刊列表（分组、学科、学科内百分位）保存在 `~/.manuwright/library/journals/list.md`，仅在本机；`suggest --mine` 统计列表中每本期刊的同主题文章数并只对它们排序，`fit`/`suggest` 显示期刊在列表中的位置。
- `manuwright journal profile <期刊> --url <页面>` 将期刊的 aims & scope、文章类型、限制和要求保存在 `~/.manuwright/library/journals/`，供所有论文使用。由代理阅读官方页面填写，作者确认后才算 verified。
- 在论文文件夹中说“看看适不适合 Spine J”、“投哪本期刊好？”或“is it a fit for Spine J?”即可启动。新增 `/journal-review` 命令和 `journal` 审稿角色。PubMed 只收到检索词，稿件只发给你选定的审稿人。
- `manuwright setup` 不再让你挑选审稿人：由 Claude 写作；已安装时 Codex 和 Antigravity 用订阅审稿（Muse CLI 也是）；最新的中等价位 DeepSeek、Qwen、Meta Muse 模型若 opencode Go 提供则用它，否则用 OpenRouter（deepseek-v4-pro-0813、qwen3.7-plus、muse-spark-1.3：三个合计每次评审约 $0.08）。再次运行时，只有你接受新推荐才会替换你改过的审稿人；`manuwright setup --custom` 保留原来的菜单。
- `manuwright check` 和 `setup` 不再提示 Windows 用户“用输出的命令行安装”：自 v1.9.7 起 `manuwright update` 会自行安装。
- 手册 v2.7.0（9c 期刊适合性、setup）、critical review protocol v1.2.0（第 6 节）、workflow reference v1.2.0、harness guide v1.3.4、README。

### v1.9.9 (261021)

`manuwright init` 会说明无法使用的文件夹，setup 会列出本机找到的代理审稿人。

- `init` 不会在系统文件夹（Windows、Program Files、/usr、/System 等）中创建论文。以管理员身份打开的 PowerShell 从 `C:\Windows\System32` 开始，在那里运行 `manuwright init my-paper` 会把论文建在其中；现在会提示先 `cd ~\Documents` 或给出完整路径。
- 无法创建的文件夹（拒绝访问、驱动器不存在）也会给出同样的简短提示，而不是 traceback。
- `manuwright setup` 会在本机查找已安装的代理审稿人，只提供找到的那些（未找到的会注明 not found）。对选中的每个代理，再从该 CLI 报告的列表中选择模型：Claude Code 别名（opus、sonnet、haiku）、`agy models` 列出的模型、`~/.codex/config.toml` 中的 Codex 默认模型（Codex 没有列表命令）、CLI 自身默认值，或手动输入。保存为 `review.<agent>-model`；`manuwright models` 显示同样的列表。
- 手册 v2.6.5：第 2 节说明在自己的文件夹中运行 `init`，故障排除表增加一行，并说明 setup 的代理审稿人查找。

### v1.9.8 (261021)

程序名称写作 ManuWright。

- README、手册、指南、skill 说明、代理规则、插件显示名称和 CLI 消息现在都写作 ManuWright（`--version` 显示 `ManuWright 1.9.8`）。
- 命令和需要输入的内容仍为小写：`manuwright update`、`pip`/`uv` 包名 `manuwright`、`~/.manuwright`，以及插件和 skill 的 id。
- 代理规则的文字（标题）有变化，因此论文的规则文件会更新一次；你自己写或改过的文件仍会保留。
- 手册 v2.6.4、harness guide v1.3.3、AGENTS.md 名称写法规则。

### v1.9.7 (261010)

Windows：`manuwright update` 自行完成更新，无需粘贴命令。

- Windows（uv 安装）上 `manuwright update` 会打开一个 PowerShell 窗口。该窗口等到没有 manuwright 进程在运行后安装新版本，然后运行 `manuwright agents update` 和 `manuwright init --refresh-rules --all --auto`。5 秒后 manuwright 仍在运行时，窗口会提示关闭 Claude Code 或 Codex 会话。安装失败时，窗口会显示要运行的那一行命令。
- 无法打开窗口时，`update` 会像以前一样输出一行命令。Windows 上的自动更新（`--auto`）只提示有新版本，不会在会话中打开窗口。
- 从 v1.9.6 或更早版本升级时，由于是旧版本执行这次更新，仍会再输出一次这行命令。
- 手册 v2.6.3、README。

### v1.9.6 (261010)

让代理规则的自动更新更安全（代码审查修复）。

- 只有当规则文件是 manuwright 发布过的某个版本且未经编辑的副本时才会自动替换，按内容哈希判断（`docs/agent_bootstrap.sha256`，忽略 Windows 换行和 BOM）。你自己写的文件、在 manuwright 副本上添加过内容的文件、非 UTF-8 文件以及由更新版本 manuwright 写的文件都会保留。此前所有带 manuwright 标题的文件都会被替换，添加的内容会在下次会话开始时丢失。
- 自动更新不再重建你删除的规则文件，也不再改动 `project.json` 固定了其他引擎版本的论文。
- 某个论文文件夹无法读取时不再中断其他论文的更新；`manuwright check` 只统计含未编辑旧副本的论文，修复命令为 `manuwright init --refresh-rules --all --auto`。
- `.bak` 按原始字节保存；内容不同的旧 `.bak` 以带日期的名称保留。新论文文件夹在 git 中忽略 `*.bak`。
- `manuwright update --no-agents` 也会跳过论文规则更新。`projects.json` 以原子方式写入，无法读取时不会覆盖。会话钩子与命令使用同一段代码。
- 手册 v2.6.2、harness guide v1.3.2、README。

### v1.9.5 (261010)

代理规则自动更新；`manuwright update` 之后无需额外步骤，Windows 也一样。

- `manuwright update` 不再询问，直接更新所有已登记论文的代理规则（`init --refresh-rules --all --auto`）。
- 在 Claude Code 或 Codex 中打开论文文件夹时，会话开始时会更新该论文的规则并登记该论文。`update` 只输出安装命令的 Windows 以及从未登记的论文也不会遗漏。
- 自动更新只替换 manuwright 写的规则文件（旧文件保留为 .bak）；作者自己写的 CLAUDE.md 保持不动并给出提示。在该文件夹运行 `manuwright init --refresh-rules` 时才按要求替换。
- Windows 一行命令：`uv tool install --force ...; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`。
- 手册 v2.6.1，harness guide v1.3.1，README。

### v1.9.4 (261010)

把个人文献库当作记忆：在论文中教过的内容会延续到所有论文，只追加。

- 对话："以后用 X，不要用 Y""记住 ...""添加共同作者 Dr Kim""她的单位变了""同步我的文献库"会让代理收到保存指示（仅在论文文件夹中）。`manuwright library term --prefer X --avoid Y` 把用词规则存入文献库和本论文；`manuwright library note "..." --topic journal|reviewer|writing|method|other` 把笔记存入 `library/notes.md`，并在论文文件夹每次会话开始时显示。作者信息先展示要改的行，再只修改该人的行（文献库团队信息和论文的 `profile/authors.md`）。
- `manuwright library sync` 显示论文与文献库的差异；`--pull` / `--push` 追加缺少的用词规则、文体资料、Style Spec 和团队信息。从不覆盖或删除，被修改的文件保留 `.bak`，冲突的规则或不同的文件交由作者决定。
- 自动：用 `style edits --apply` 批准的规则也会进入文献库；在论文文件夹打开会话时会取回文献库的新增项（`manuwright config set library-sync auto|ask|off`）。引擎模板 clone 不同步。`manuwright check` 新增 Library sync 一行。
- 修复：`style edits --apply` 生成的用词表只含学习到的规则且未登记到 project.json，检查从未读取它；现在写入论文已登记的用词表（以引擎词汇为基础）并登记。
- 代理规则（AGENTS/CLAUDE/GEMINI.md）已变更：更新后运行 `manuwright init --refresh-rules --all`。手册 v2.6.0，harness guide v1.3.0。

### v1.9.3 (261007)

来自代码审查和合成数据端到端测试(新论文文件夹、合成数据、真实 PubMed 检索、直至 DOCX 构建的全部阶段)的修复。

- `style preserve` 能发现符号(-1.2 -> 1.2)、比较符号(>=65 -> <65)以及大写 P 的 p 值(P < .001 -> P > .001)的改动;斜体、P/p 和减号字形仍视为格式。
- `claim-strength`:换行的句子按一句判定;一个分句中的 hedge 不再削弱另一分句的主张;指定文件夹时跳过计划文件。
- `search audit`:PubMed 不认识的 DOI 条目判为失败(编造的 DOI 不再悄悄通过),既无 PMID 也无 DOI 的条目标为 unchecked。
- 重新运行 `style edits` 时,`Style/pending_style_rules.md` 中已勾选或已在聊天中批准的规则会保留。
- `init --refresh-rules` 不再改动模板仓库文件夹(此前会替换 AGENTS.md 和 GEMINI.md)。
- `academic_style.py check` 接受文件夹。
- 禁用术语不再匹配连字符复合词内部:禁用 "MIS" 只标记 "the MIS group",不标记 "MIS-TLIF"。
- 上标引用的期刊:编号紧跟句号或逗号之后,前面不留空格("analyses.^1,2^")。
- 隐去回复信的复审:名称不同的回复信("08_reply_to_reviewers.md")或逐条以 "Response: ..." 作答的文件也不会进入审阅包;审阅包生成后若有文件被修改、删除或新增,`blind-review check` 会失败。
- p 值:除 *p* 外也接受大写 *P*(Spine、JAMA 等);遵循目标期刊并全文统一(writing_guide v0.6.1)。

### v1.9.2 (261007)

- 手册（v2.5.1，韩文和英文）：加入用 v1.9.1 在新论文文件夹中再次运行得到的 6 张终端图片："서론 써줘" 载入的章节卡片、编辑后的文字检查、strict 模式的阻止、夸大表述检查、盲审复核（仅因回复信而提高的判定失败，随后 PASS）和回复信检查。它们替代了内容相同的文本块。
- 修复："consider" 级句末从句（", showcasing the realm ..."）中的必须修改词被较弱的提示掩盖，strict 模式未能阻止。现在先应用必须修改的规则，重叠部分按较高等级只报告一次。

### v1.9.1 (261007)

按 v1.9.0 重写用户手册和 README。

- 手册（`docs/manual.md`、`docs/manual.ko.md` v2.5.0）：新增第 6 节"学术文体模式"（基准来源、卡片与检查的工作方式、对话用语、三种模式、语料学习与从修改中学习、事实保持）；第 3 节增加 Claim Strength（取值、典型证据和允许表述的表格）与 `search audit`；第 8 节增加 `lint --academic` 和 `claim-strength`（真实输出）；新增第 11 节"Revision"（意见格式、`[CHANGE]` 块、隐藏回复信的复审阶段、response-coverage 和 revision-claims）；故障排除增加计划被阻止、strict 模式、模式环境变量、学习的文体、PubMed 连接和盲审 packet。重新编号各节，更新一节不再列出写作命令。
- README（4 种语言）：学术文体模式一节精简为简短摘要和一张对话用语表，并链接到手册第 6 节。
- 文档中给出的用语现已生效："suggest titles"、"make this paragraph academic"，以及日文和中文的写作请求（"Introduction を書いて"、"重写 Discussion"）都会载入章节卡片。
- `manuwright search audit` 将 PubMed 连接失败报告为连接失败，而不是误报 evidence.md 不存在。

### v1.9.0 (261007)

学术文体模式：每次起草时都把合适的范例和量化目标交给写作者，并检查写出的文字。

- 章节风格卡片（`docs/academic_style/`）：一张始终启用的核心卡片，以及每个章节一张卡片（title、abstract、introduction、methods、results、discussion、conclusion），包含修辞结构（moves）、规则、表达库、应避免→建议的表达，以及以高影响力临床期刊文体写成的范例段落。用 `manuwright style card <section>` 显示。
- SessionStart 钩子注入核心卡片；当你要求起草或改写某一章节（如 "draft the Discussion"）时，UserPromptSubmit 钩子注入该章节卡片。
- `manuwright style learn [论文]` 按章节测量一组好论文（你自己的、经典论文、目标期刊；PDF、DOCX、MD、TXT；默认是文献库中的 PDF）：句长（均值、SD、第 90 百分位）、被动语态、每 100 词的 we/our 与 hedging、段落长度、多篇论文共有的表达、句首模式、过渡词和范例段落。此后每张卡片都包含这些内容，第 90 百分位作为长句上限。该档案只保存在 `~/.manuwright/library/writing/profile/`，不会复制到论文文件夹。读取 PDF 需要 `pypdf`（新依赖）或 `pdftotext`。
- 文字检查（`scripts/academic_style.py`）：AI 腔表达和词汇（delve、pivotal、"it is worth noting"、"plays a crucial role" 等）、句末的 ", highlighting/underscoring ..." 从句、缩写形式、聊天残留、正文加粗、Introduction/Discussion 中的列表、过长句子、以数字开头的句子、反问句、连续使用 Furthermore/Moreover，以及 Results 和 Abstract 中没有估计值或 *p* 的 "significant"。每次编辑稿件后报告，也可用 `manuwright lint --academic` 和 `python scripts/academic_style.py check` 直接运行。
- `manuwright mode academic|strict|off`（或 `config set writing-mode`、`MANUWRIGHT_WRITING_MODE`）：默认 academic；strict 在改写之前阻止写入含高严重度问题的稿件文字；off 关闭该模式。`manuwright check` 显示模式和已学习的档案。
- "改成学术风格" 的自动触发不再对关于工具本身的问题（程序、模式、功能、钩子、更新）作出反应。
- 论文代理规则和 manuwright 技能会提示代理在起草前读取章节卡片。已有论文：`manuwright init --refresh-rules --all`（`manuwright update` 会询问）。
- 量化目标：`docs/academic_style/reference_profile.json` 收录 2019–2022 年（生成式 AI 之前）JAMA Surgery、JAMA Network Open、Lancet、BMJ 和 Nature 的 33 篇开放许可原创研究的文体：各章节句长（均值、SD、第 90 和第 95 百分位）与被动语态、动词/词汇/过渡词频率、在 3 个以上期刊的 4 篇以上论文中共有的 3–4 词表达，以及来源 DOI 和许可证。仅含数字，仓库中没有论文原文。每张章节卡片都显示这些目标；没有学习语料时，第 95 百分位作为长句上限。NEJM、JAMA 和 Science 的许可不允许文本挖掘，因此未纳入。
- 根据测量结果重写核心卡片：平实动词（"showed" 约为 "demonstrated" 的 5 倍，"used" 345 次而 "utilized" 1 次）、按章节的语态（Methods 被动 63%，Results 24%）、"we" 属正常用法、这些期刊中从未出现的词、Bad/Good 例句，以及发送前检查是否增删了事实、数字或引用。`writing_guide.md`（v0.6.0）用基于测量的 "Verb Choice" 表替换 "Verb Upgrades"，并修正 Results 语态一行。
- 始终在上下文中（借鉴 caveman 和 ponytail）：SubagentStart 钩子把核心卡片交给子代理；在论文文件夹中每次提问附一行提醒；可用 "academic mode strict" 等在对话中切换模式。
- `manuwright style preserve <旧> <新>`：文体改写若改变任何 `[EVID:id]`、数字、*p* 值或 Table/Figure 引用即失败；`/style-pass` 对每个章节运行（style_transform_protocol v0.3.0）。
- 新的文字检查：夸大重要性（"marks a pivotal milestone"）、无引用的模糊归属（"many believe"）、同义词轮换、Introduction/Discussion 中单调的句子节奏。句末 "-ing" 从句仅在强调重要性时为高严重度。部分模式改编自 unslop（MIT；`THIRD_PARTY_NOTICES.md`）。
- 证据强度：evidence.md 条目可记录 `Claim Strength`（speculative、observed、supported、strong）和 `Allowed Wording`。`manuwright claim-strength drafts`（编辑后检查也包含）在引用句最强的动词（hedged、associative、directional、causal）超出证据允许的强度时报告（借鉴 claude-scholar 的 claim schema）。新导入的条目包含这两个字段。
- 隐藏回复信的修订复审：`manuwright blind-review packet` 在不含回复信的情况下打包审稿意见、原始与修订章节及 diff；`check` 要求每条意见的预期、带定位的盲审判定、最终判定、阅读回复信后改变判定的依据，以及标记的新问题（修订引入的退化即失败）。现为记录 response_alignment 的前提（借鉴 academic-research-skills，重新实现）。
- 从作者修改中学习：`manuwright style edits <AI草稿> <修改稿>`（或 `--git REV`）统计词语替换和删除，写入 `Style/pending_style_rules.md`（P0 = 2 次以上）；只有作者勾选的规则才会通过 `--apply` 进入 `Style/terminology.md` 并由 lint 强制执行。
- 证据审核：`manuwright search audit` 重新从 PubMed 获取带 PMID 或 DOI 的 evidence.md 条目并评分（标题 0.4、第一作者 0.3、年份 0.2、期刊 0.1；参考 claude-scholar），DOI 指向其他记录时判为失败，并标记撤稿、关注声明和勘误。
- 审查修复（代码审查和非开发者试用）：卡片、提醒和子代理卡片仅在论文文件夹中出现；对话中的模式切换只响应简短的命令（提问不会关闭模式）；段落中的 AI 腔全部报告，并区分 *MUST FIX* 与 *consider*；学习的文体需 3 篇以上论文才影响检查；学术文字检查和 strict 只作用于稿件章节（不含参考文献、回复信和笔记）；减少误报（加粗小标题、HR/OR/Table/P value、证据强度判定中的名词和形容词）；`style preserve` 忽略斜体；计划检查认可已勾选的选项并按名称指出缺失项；`style card` 接受韩文章节名；帮助中将写作工具与对话示例归为一组；错误信息更易懂；README 增加五步日常用法。
- 第二轮审查修复："정리"、"후보"、"추천"、"보완" 请求也会显示章节卡片；起草被阻止时给出确切原因（哪一行的哪个占位符、未勾选批准、哪些项目为空、批准后计划被修改）；核心卡片称为从不使用的 9 个词（leverage、showcase、realm、underscore、intricate、paramount、seamless、holistic、meticulous）改为必须修改，strict 模式会阻止；统计术语 "high leverage" 除外。 独立代码审查：找不到可用论文的学习不再覆盖之前学到的文体；批准修改规则需精确匹配（批准 "used" 不再勾选 "caused by"）；新论文 evidence.md 中注释掉的示例不再被读作条目；学习得到的 `Style/profile/` 不纳入 git，`init` 会为 PDF 和学习档案写入 `.gitignore`；证据强度判定正确处理否定句和无差异结果（"showed no difference" 视为报告）、名词 "causes" 和 "have shown"；对话中的模式切换仅在句首即为请求时生效，并在 MANUWRIGHT_WRITING_MODE 优先时说明；文献检索请求（"학술 검색"）和图表标题不再触发风格卡片；缺失文件和重复 Evidence ID 给出一行错误；"plays a key role" 为建议，"plays a crucial role" 为必须修改；报告 "valuable insights"、"promising avenue"、"transformative"、"foster"；"Fig."、"ref."、"mo." 不再断句；带编号的单位不再算数字开头；`style edits --git` 会指出不存在的修订版本。

### v1.8.30 (261006)

- 新命令 `manuwright check`：在一屏中显示是否为最新版本、各代理的 manuwright 插件（Claude Code 和 Codex：登记文件夹与版本；opencode：技能）、主模型（会标出 `claude` 这类代理名称）、使用 OpenRouter 评审者时的密钥、自动更新，以及代理规则过期的已登记论文，并为每个 ✗ 给出修复命令。
- `manuwright init --refresh-rules --all` 刷新所有已登记论文；`manuwright update` 安装后会询问一次（仅交互式终端）。
- `manuwright setup` 首次运行时推荐开启自动更新（Enter = on）。
- 修复：当 Codex 原登记文件夹仍存在时，`agents update` 无法重新指向（"already added from a different source"）；现在会先删除旧登记再添加。
- 测试不再向真实的 `~/.manuwright` 写入论文登记或设置（共享 `MANUWRIGHT_HOME` fixture）。

### v1.8.29 (261006)

- `manuwright update` 安装成功后会接着刷新代理适配器：用新安装的 CLI 运行 `manuwright agents update`（`--no-agents` 跳过），并列出需要运行 `manuwright init --refresh-rules` 的已登记论文文件夹。
- Windows（uv 安装）：输出的更新命令一次粘贴即可完成安装和刷新：`uv tool install --force ...; if ($?) { manuwright agents update }`（PowerShell 5 和 7 均可）。

### v1.8.28 (261006)

- `manuwright guide`/`rules` 无遗漏地找到被引用的指南：指南名称后紧跟韩文时（`writing_guide.md에`），`\b` 把韩文视为单词字符而漏掉。现在 `./docs/x.md`、`engine/docs/x.md`、Windows 路径以及同一指南文件夹内的文件，在正文和参数中都能识别。
- `manuwright guide a b c` 中有一个名称错误时，仍会打印有效的指南，再报告错误名称（附候选）并以非零退出。
- CLI 启动的脚本和钩子也以 UTF-8 输出（`PYTHONIOENCODING`，已设置则保留），在韩文 Windows 的 cp949 管道中不再失败。
- docs/workflow_reference.md 加入 `manuwright rules` 和 `manuwright guide`；测试逐行核对规则末尾的指南列表与 WORKFLOW.md 引用的指南（包括第一项）。

### v1.8.27 (261005)

- 新命令 `manuwright guide [name ...]`：规则以 `docs/<name>.md` 引用指南，但论文文件夹中没有 `docs/`（指南位于已安装的引擎中）。`manuwright guide` 列出指南，`manuwright guide writing_guide qc_guide` 完整打印一个或多个（也接受 `docs/…md` 路径，拼写错误会给出候选）。打印的指南末尾会列出它引用的其他指南。
- `manuwright rules`（全部或一节）的输出末尾附上该内容引用的指南列表和可直接使用的 `manuwright guide …` 命令，避免遗漏；也包括未带 `docs/` 前缀、只写名称的指南。
- 论文的代理规则（AGENTS.md、CLAUDE.md、GEMINI.md）和 manuwright 技能中加入指南位置说明，并要求每一步用 `manuwright guide` 阅读相应指南。已有论文：在每个论文文件夹中运行 `manuwright init --refresh-rules`。
- CLI 以 UTF-8 输出，因此在韩文 Windows（cp949）上代理通过管道读取规则和指南（韩文、✅ 🔒）时不再失败。

### v1.8.26 (261003)

- 发布标签自动化：`main` 上的 tests 通过后，新的 `release` 工作流按 `harness/__init__.py` 的版本创建 `vX.Y.Z` 标签和 GitHub Release（说明取自本变更记录），标签已存在则跳过。版本提升的合并无需手动打标签即可进入 `manuwright update`。
- style-pass 钩子不再对粘贴的终端日志作出反应：查找"学术风格"请求时忽略路径、URL 和标识符（如仓库名 `Academic_writing_...`），因此以 "Restart to apply changes" 结尾的安装日志不会被误认为改写请求。

### v1.8.25 (261003)

- `manuwright setup`：OpenRouter 密钥可以从剪贴板读取。在运行 PowerShell 的 Windows Terminal 中，即使在 v1.8.24 之后，粘贴的文本仍无法到达隐藏的密钥输入。复制密钥后在空输入处按 Enter，setup 会以遮蔽形式显示剪贴板中的密钥（仅当其形如 OpenRouter 密钥时，Y/n），确认后再验证并保存。macOS 上通过 pbpaste 读取剪贴板。

### v1.8.24 (261003)

- `manuwright setup`：在 Windows（以及没有方向键菜单的终端）上，主模型改为从编号列表中选择，而不是空白输入。列表和方向键菜单都会标明运行各模型的代理 CLI 是否已安装（"Claude Code installed"、"Codex not installed"），并把可运行的模型排在前面；仍可直接输入模型 id。输入 `claude` 这样的代理名称会被拒绝并给出提示，因为它不是模型 id，无法标记使用同一模型的评审者。代理评审者输入前会列出每个代理的安装状态。
- `manuwright setup`：在经典 PowerShell 窗口中用 Ctrl+V 粘贴 OpenRouter 密钥时什么也不显示，因为控制台把 Ctrl+V 作为控制字符而不是粘贴的文本发送给程序。现在隐藏的密钥输入在收到 Ctrl+V 时直接读取 Windows 剪贴板，方向键和功能键也不会混入密钥。

### v1.8.23 (261003)

- Windows：`manuwright agents update`（以及 Obsidian 连接步骤、代理检查、`opencode models`）按 PATH 中的完整路径运行代理 CLI。`muse` 等通过 npm 安装的 CLI 是 `.cmd` 包装文件，`shutil.which` 能找到，但 Windows CreateProcess 仅凭名称找不到，导致 `FileNotFoundError: [WinError 2]` 中断。仍无法启动的程序会作为该代理的错误报告，其余代理继续执行。

### v1.8.22 (261003)

- `manuwright agents update` 不再刷新已登记的路径，而是从当前引擎文件夹重新添加 Claude、Codex marketplace。重装时选中了另一个 Python（`python3.11` → `python3.12` site-packages）会使其指向已删除的文件夹而失败（Claude `ENOENT`，Codex `marketplace root does not contain a supported manifest`）。Codex 的 `marketplace upgrade` 只刷新 Git marketplace，本地 marketplace 从未被更新。
- 手册：如何检查更新是否成功（`manuwright --version`、`update --check`、`claude|codex plugin marketplace list`）。

### v1.8.21 (261002)

- Windows（uv 安装）：`manuwright update` 不再在运行中的 `manuwright.exe` 内执行 `uv tool install --force`。Windows 无法替换正在运行的 exe，重装失败会留下被删一半的安装（`ModuleNotFoundError: No module named 'manuwright'`）。现在会输出命令，需关闭代理会话后在新终端运行；同一命令也能修复损坏的安装。
- 没有新版本时，`manuwright update` 显示 "up to date"，不再重装当前版本（指定 `--to` 时仍会重装）。

### v1.8.20 (261002)

- Windows（非 UTF-8 代码页，例如韩文 Windows 的 cp949）：修复 `manuwright setup` 检查 Obsidian 库连接时后台线程打印 `UnicodeDecodeError` 回溯的问题。代理 CLI（`claude`/`codex`/`agy mcp`、`opencode models`）、`git ls-remote`、`uv pip freeze` 及 `doctor` 钩子检查的输出改为按 UTF-8 读取（无法解码的字节被替换），不再使用系统代码页。

### v1.8.19 (261001)

- `manuwright init --refresh-rules`（在已有论文文件夹内）：仅把代理规则文件（AGENTS.md、CLAUDE.md、GEMINI.md）更新到已安装引擎版本，旧文件保存为 `.bak`；`manuwright update` 会提示。模板仓库文件夹请用 `git pull`。

### v1.8.18 (261001)

- 补充材料：`project.json` 新增 `supplements` 列表（如 `drafts/supp_table_1.md`），像表格一样检查，并单独生成 `supplementary_<名称>` 文件。若在 `tables` 中放入 `supp…` 文件或同一表号出现两次则拒绝（否则会覆盖正文 Table N）。

### v1.8.17 (261001)

- `manuwright verify`（以及 status、packet、build）自动使用当前论文文件夹的 project.json；仅在其他位置需要 `--project`。

### v1.8.16 (261001)

- 聊天批准：作者在聊天中批准计划（"승인"）时，代理用 `manuwright approve <plan> --kind analysis|draft --approved-by 姓名 --quote "..."` 记录；勾选框写明谁、何时、以何话批准并生成哈希回执，plan-first 钩子随即放行。代理仍不得自行批准。
- 每篇论文的分析环境：`manuwright env` 用 `data/requirements.txt`（pandas、numpy、scipy、statsmodels、matplotlib、openpyxl）在论文文件夹外建立 uv 管理的 Python 3.12，并写入 `data/environment.lock.txt`；`manuwright run <script>` 用它运行分析脚本。系统、Homebrew 或 pyenv 的 Python 损坏也不影响分析。
- `manuwright setup` 输入 OpenRouter 密钥时每输入或粘贴一个字符显示一个 `*`（可退格），输入后以 `sk-or-v1...abcd (N characters)` 形式显示收到的密钥再进行校验。

### v1.8.15 (261001)

- 个人库（`manuwright library`，`~/.manuwright/library/`）：按目标期刊、团队或个人保存的 Word 样式与 Word 模板（`manuwright target` 推荐该期刊的样式）（通过 `docx.reference` 作为生成稿件的基础）、复制到每篇新论文的团队信息、复制到新论文 `Style/` 的写作风格（本人/经典/目标期刊锚点、术语表、style spec）。风格提取和团队信息填写由 manuwright skill 中的代理完成。
- Word 样式与参考文献格式按论文设置：新命令 `manuwright target`（在论文文件夹内运行）通过菜单选择目标期刊和该论文的 Word 样式并保存到其 `project.json`；`manuwright setup` 不再询问 Word 样式；`manuwright init` 会提示。
- `manuwright setup` 选择 OpenRouter 审稿者时询问 API 密钥（隐藏输入，经 OpenRouter 校验，以仅本人可读方式保存在 `~/.manuwright/secrets.json`，不写入 config.json）；未设置 `OPENROUTER_API_KEY` 时 `critical_review.py` 使用该密钥。
- 审查后加固：`--replace` 先准备新模板再替换（避免丢失原文件）；确认模板为真正的 .docx；不重复模板自带的行号/页码；`docx.reference` 只允许在论文文件夹内，`build.json` 记录相对路径；`target` 中回车不会擅自更换样式；OpenRouter 密钥以仅本人可读方式原子写入；`doctor` 识别已保存的密钥；`writing import` 跳过引擎说明和示例文件。

### v1.8.14 (261001)

- `manuwright setup` 标明各审稿者的计费方式：代理审稿者标为 "Claude Code (subscription)" 等，OpenRouter 为 "pay per use"，opencode 为 "opencode Go subscription"；并用一行说明审稿者的作用及主模型即写作模型。

### v1.8.13 (261001)

- `manuwright setup` 改为菜单选择模型而非手动输入：主模型从列表选，代理审稿者、OpenRouter 与 opencode 模型用方向键勾选清单（空格勾选，数字键套用推荐组合，Esc 保持当前）。无 POSIX 终端时按编号选择。"非独立"判定将 `claude-opus-5-5` 与 `anthropic/claude-opus-5.5` 视为同一模型。

### v1.8.12 (261001)

- 审稿推荐模型：`manuwright setup` 以编号提供 OpenRouter（balanced、budget、strong）和 opencode（Go、Go budget）推荐组合，包含 GLM、Kimi、MiniMax、DeepSeek、Qwen、小米 MiMo、美团 LongCat 最新模型，按实时列表核对并显示单次审稿估算费用；手动输入的 ID 会提示相近名称。`manuwright models` 列出组合。默认 OpenRouter 模型改为 balanced 组合。免费与 contributor 版本因可能保留提示词而排除。

### v1.8.11 (261001)

- 修复连接 Obsidian 时终端卡住：代理状态检查（`codex`/`claude`/`agy mcp …`）与终端分离运行，代理 CLI 不再让终端停留在 raw 模式导致回车无效；提问前恢复终端，Ctrl-C/Ctrl-D 视为"否"。

### v1.8.10 (260930)

- 期刊参考文献格式：`project.json` 中的 `"journal"`（或 `format-references --journal`）支持 14 个预设 — ICMJE/Vancouver、AMA（JAMA）、NEJM、Lancet、Spine、The Spine Journal、BJJ、JBJS、Neurospine、J Neurosurg Spine、Global Spine J、CORR、Asian Spine J、Eur Spine J。作者截断、页码/期号/月份/DOI 格式、CORR 按字母排序、相邻引用合并（`[1–3]`、Word 上标）。`--fetch` 缓存 PubMed 完整书目。

### v1.8.9 (260930)

合并发布：

- `manuwright setup`：一次交互式设置主模型、审稿者及其模型、Word 样式、自动更新和 Obsidian 库。
- DOCX 样式可配置：用 `manuwright config set docx.<键> <值>` 保存默认样式（字体、字号、标题/小标题字号、行距、页边距、行号 continuous/page/off、页码 center/right/off）；`project.json` 中的 `"docx"` 块按论文（目标期刊）覆盖。实际样式记录在 `build.json`。两者都没有时输出不变。
- `manuwright obsidian install`：从 GitHub 最新版本将 Obsidian 插件安装到所选 vault（先询问、启用插件、MCP 访问可选、不覆盖）。缺少插件时 `agents install` 会提示安装。
- Obsidian 集成标注为可选（推荐）；无插件时 `agents install` 仅打印一行建议。
- v1.8.8 之后的 CI 修复：在没有主目录的环境中也能读取评审设置；修复在 Windows 上比较 POSIX 路径字符串的测试。

### v1.8.8 (260930)

一次合并发布（按作者要求，修复合并后再升版本，而非每次修复都升）：

- **任意评审者、任意模型。** `critical_review.py --reviewers agent[:model]` 接受 `openrouter:<id>`、`claude`、`codex`、`opencode`、`muse`、`agy`，均可指定模型。本地 CLI 在空的临时目录中以只读/plan 模式运行，并被要求仅以文字作答（否则 Antigravity 会尝试调用 shell 工具，在 headless 模式下被自动拒绝并返回空输出）。在示例稿件上测试：Codex、opencode（kimi-k3）、Muse、Antigravity 与 4 个 OpenRouter 模型均返回完整评审。
- **设置。** `manuwright config set main-model|review.reviewers|review.openrouter-models|review.<agent>-model ...`（及 `unset`）。评审默认使用这些设置；与 main 写作模型相同的评审者被标记为 `not_independent`。
- **Obsidian 集成。** `manuwright obsidian status|connect` 为 Claude Code、Codex、opencode、Antigravity、Muse 注册「Academic Paper Citation Manager」的 MCP 服务器（`rag-obsidian`）（先询问，跳过已连接者，修改 JSON 前备份）。检测到插件时 `manuwright agents install` 会提示连接。`manuwright evidence import-obsidian <citekey>` 将 vault 笔记（CSL 字段与 AI 摘要）转为 `abstract-only` 证据条目。本机已验证：Codex、Muse、opencode 通过 MCP 调用了文献库；Claude Code 已连接；Antigravity 需在交互会话中允许首次 MCP 调用。
- 手册：新增投稿阶段（绑定、检查清单、评审轮次、stale、构建）以及 Obsidian 与评审者章节。
- 414 个测试通过。

### v1.8.7 (260930)

- **PubMed 导入的参考文献字符串**：`search_pubmed.py` 会写出 "et al.."，且标题与期刊名之间缺少句点（"...: A meta-analysis J Back Musculoskelet Rehabil"），导致所有构建出的参考文献列表都带有该问题。已修复并添加测试（旧测试曾以双句点为前提）。在目视检查合成示例论文首个 DOCX 包时发现。

### v1.8.6 (260930)

第二次端到端测试：四个智能体分写章节（Codex 写 Methods、Antigravity 写 Results、Muse 写 Introduction、opencode 写 Discussion），Claude 写 Title/Abstract/Conclusion，draft profile 达到 PASS，Codex 担任独立 semantic reviewer（第一轮 13 条意见，第二轮解决 12 条，1 条按 Rule 9 交给用户）。过程中发现并修复的引擎问题：

- 编辑时的 lint hook 忽略论文自己的术语表，持续把获批计划选定的术语（"MIS"）判为禁用词。现与 `verify` 一样读取最近的 `project.json` 中的 `terminology`。
- `init` 生成的 manifest 包含 `ai_usage.json`/`checklist.json`；在这些投稿记录生成之前，`verify --profile draft` 与 `packet` 会以 "No such file" 中止。现在在文件出现前跳过它们；submission profile 仍会阻止。
- `manuwright search "<query>"` 按文档工作（可省略 `search` 子命令）。
- 新增带截图的用户手册：`docs/manual.md`、`docs/manual.ko.md`。
- 406 个测试通过。

### v1.8.5 (260930)

在合成临床试验数据上的端到端测试（init、分析计划、批准、分析、表格、检查）中发现：

- **模板 hook 在 `cd` 后静默失效**：`.claude/settings.json` 用相对路径调用 `sh scripts/hooks/run.sh ...`。智能体在 shell 中切换目录后，所有 hook 以 exit 127 失败，而 Claude Code 将其视为非阻断错误，于是 plan-first 写入被放行。hook 命令现以 `$CLAUDE_PROJECT_DIR` 为基准。新增从无关目录运行 gate 的回归测试。
- `verify` 现在列出缺失的文件名，而不是 "one or more declared artifacts are missing"。
- 同一测试中确认：计划批准前分析脚本被阻止，`record-approval` 后放行；draft plan 未批准时 Results 章节被阻止；表中 50 个数字与结果 CSV 一致；错误均值（61.2）被检出，并给出最接近的真实值（60.4）。
- 403 个测试通过。

### v1.8.4 (260930)

- **全新 README**：采用热门智能体工具仓库的风格：Logo、一句话介绍、徽章、使用前/后、工作方式、按智能体安装、命令、工作流、FAQ（英/韩/日/中）。旧 README 内容原样移至 `docs/guide/overview*.md`，变更记录移至 `CHANGELOG*.md`。
- **Logo**：被对勾切开的钢笔笔尖（工匠 + 验证），由 Antigravity 制作。`assets/logo.png`（主）、`assets/logo-alt.png`（对勾从笔尖延伸出的版本），各含透明深色模式版本与原图。
- WORKFLOW Rule 12 将版本与变更记录的更新对象改为 plugin manifest、README 安装标签与 `CHANGELOG*.md`。

### v1.8.3 (260930)

- 测试隔离：安装版测试曾把临时项目登记到真实的 `~/.manuwright/projects.json`，现改用临时 `MANUWRIGHT_HOME`。引擎无变更。

### v1.8.2 (260930)

- **将 `paperflow` 更名为 `manuwright`**（"manuscript" + "-wright"，如 playwright，意为「制作的工匠」）。`paperflow` 在 PyPI 与 GitHub 上已被占用。命令 `manuwright`、包 `manuwright/`、plugin `manuwright@manuwright`、skill `manuwright` 与 `manuwright-verify`、设置目录 `~/.manuwright`、环境变量 `MANUWRIGHT_*`。以下旧条目保留发布时的名称。
- 从 v1.8.0/1.8.1 升级：先移除旧安装（各智能体中的 `paperflow` plugin 与 skill，`uv tool uninstall paperflow`），再安装 `manuwright` 并运行 `manuwright agents install`。如需保留项目登记与设置，将 `~/.paperflow` 移至 `~/.manuwright`。

### v1.8.1 (260930)

- **Codex 强制修复**：Codex 用 `apply_patch` 写文件，并把 patch 放在 `tool_input.command`（无 `file_path`），因此 plan-first 门禁在 Codex 中从未生效。现在 gate 与 lint hook 会读取 patch 中的所有文件路径，hook matcher 显式包含 `apply_patch`。于安装 v1.8.0 后的真实 Codex 会话中发现。
- `doctor` 仅在源码 checkout 中提示缺少 pytest。`paperflow agents` 的输出不再与子进程输出交错。
- 401 个测试通过（Codex patch 测试 +3）。

### v1.8.0 (260930)

里程碑：**双轨分发**。同一引擎既可作为 clone 即用的模板（A，保持不变），也可作为带有 Claude Code、Codex、Antigravity、opencode、Muse 适配器的安装式 `paperflow` CLI（B）。汇总 v1.7.6 至 v1.7.10，并新增：

- README「安装：两种方式」一节；`docs/migration_guide.md`（复制文件夹的可选、非破坏性迁移，以及 A 方式的更新文件清单）。
- `docs/distribution_plan.md` 标记为已实现。
- `paperflow update` 以发布标签 `vX.Y.Z` 作为更新通道。

### v1.7.10 (260930)

- **阶段 4，智能体适配器**：一次安装即包含 Claude Code 与 Codex 的 plugin（skill `paperflow`、`paperflow-verify`，以及会话规则、plan-first 门禁、lint、style 的 hook）、供 Antigravity（`agy`）使用的根目录 `plugin.json`，以及供 Muse 与 opencode 使用的 skill。`paperflow agents install|update [--only ...] [--dry-run]` 调用各智能体的原生命令，并以已安装的引擎目录作为 plugin 根目录，因此适配器版本始终与 CLI 一致。plugin hook 调用 `paperflow hook <name>`；在已运行自身 hook 的模板 checkout 中保持静默；plugin 与 CLI 版本不一致时发出警告；开启自动更新时在后台刷新适配器。
- `paperflow init` 将共享的 `docs/agent_bootstrap.md` 规则写入 `CLAUDE.md`/`AGENTS.md`/`GEMINI.md`。
- 398 个测试通过（适配器 +8）。已用 `claude plugin validate`、`agy plugin validate`、`muse skills validate` 验证。

### v1.7.9 (260930)

- **阶段 3，设置与更新**：`paperflow init`（用引擎模板创建论文文件夹，不覆盖、不勾选审批）、`paperflow rules [keyword]`、`paperflow update [--check|--to]`（重新安装带标签的版本，记录日志，一条命令回滚），以及可选的 `paperflow config set auto-update on`。自动更新仅应用 patch 版本、每天最多一次；若已登记项目固定了引擎或持有有效的 semantic review / human signoff，则不应用并等待。
- manifest `engine` 固定（例：`">=1.8,<1.9"`），不匹配时 `verify` 报告 `engine_pin` BLOCKED。
- 390 个测试通过（lifecycle +10）。

### v1.7.8 (260930)

- Windows CI 修复：v1.7.5 的两个测试用 `/` 比较快照键，而快照键使用操作系统分隔符。改为用 `Path` 生成期望值。引擎无变更。

### v1.7.7 (260930)

- **安装式 CLI，阶段 2（预览）**：`pyproject.toml` 将引擎打包为 `paperflow`（`uv tool install git+...@tag`）。`paperflow doctor|status|verify|packet|build|record-approval` 等同于 `python -m harness`；`paperflow citations|numbers|gate|lint|verify-all|search|...` 以相同参数运行各脚本，省略项目路径时按当前文件夹补全。wheel 仅含允许清单（代码、术语表、WORKFLOW、docs、gate 模板），不含 PDF、profile、稿件或数据。
- `check_gate.py` / `verify_all.py`：新增项目根目录参数 `--base-dir`（默认值不变）。
- CI 构建并安装 wheel，在包外运行安装版测试。380 个测试通过（另有 3 个仅安装版测试）。

### v1.7.6 (260930)

- **分发计划**（`docs/distribution_plan.md`）：一个仓库提供两种方式。A 保持现有的 clone 即用模板。B（计划 v1.8.0）提供安装式 `paperflow` CLI，以及面向 Claude Code、Codex、Antigravity（`agy`）、opencode、Muse 的轻量适配器。更新自动检查、显式应用；可选的自动更新绝不会让论文的有效评审变为 stale。已与 Codex（gpt-6-astra）评审，并与 Spec Kit、OpenSpec、caveman、ponytail 对比。
- **阶段 1 兼容性契约**（`tests/test_compat_contract.py`，22 个测试）：所有脚本无需安装、在无关 cwd（含空格与非 ASCII 路径）且无 `PYTHONPATH` 时可运行；旧的 citation/number 默认路径仍以引擎为基准；gate hook 按事件 cwd 解析被编辑文件；同一进程中的两个 manifest 互不干扰。
- 379 个测试通过。

### v1.7.5 (260929)

来自 Claude + Codex（gpt-6-astra）联合评审的改进。

- **逐字段校验提交记录**：每个检查清单条目需唯一 id，PASS 需稿件位置，NOT_APPLICABLE 需理由，其他状态判为失败。此前仅有 `{"status":"PASS"}` 即可通过。使用 AI 时，`tools` 每一项需 `tool` 与 `role`。
- **abstract 一致性**：manifest 的 `abstract` 必须属于发布的 `artifacts`，且发布的 abstract 文件必须声明，避免检查错误文件或静默跳过。
- **项目术语表与 Style Spec**：manifest 新增可选键 `terminology`、`style_spec`。lint 使用项目术语表，`style_metrics` 运行 `check_style.py`，两个文件进入 review snapshot。
- **可操作的失败信息**：harness `detail` 显示前几个问题（文件、行、值），而非 `False`。packet 包含检查清单与 AI 记录，并列出仅以哈希存在的 `omitted_sources`。
- **预检**：`doctor` 报告 `python_supported`，实际运行 Claude gate hook（`hooks.ok`），并输出 `warnings`。hook 出错时输出 WARNING 而不是静默通过；无 Python 时 `run.sh` 发出警告。新增 `requirements-dev.txt`（CI 使用）。
- **精简上下文**：目录树、文件角色表、命令目录与 PubMed 选项从每次会话加载的 `WORKFLOW.md`（56 KB → 30 KB）移至 `docs/workflow_reference.md`。命令示例统一为 `python scripts/...`。`/verify` 示例加入 `--cross-check`。
- 357 个测试通过。`docs/harness_guide.md` v1.0.5。

### v1.7.4 (260908)

- **随附 `profile/` 模板**：`profile/example_authors.md`（通讯作者、共同作者、funding 套语、IRB/临床试验注册的 placeholder 骨架）与 `profile/example_journals.md`（13 种期刊的完整示例 — 正文引用格式、作者 cutoff、页码范围、ORCID 政策、投稿清单）。复制为 `profile/authors.md`、`profile/journals.md` 使用，这两个文件仍然 gitignored。
- `.gitignore`：`profile/` → `profile/*` 加否定模式。git 无法重新包含父目录已被排除的文件，因此旧模式下模板根本无法提交。真实的 profile 文件仍被忽略（已实证确认）。
- **测试可移植性修复**：`test_cli_verify_hash_resolves_relative_paths_from_project_root` 此前哈希仅存在于本模板仓库的 `drafts/05_results.md`，导致按论文划分 `drafts/` 的真实项目必然失败。现改为哈希 harness 自身随附的文件。

### v1.7.3 (260908)

- 在韩文 Windows 上验证 v1.7.2：344 个测试、CI 9/9、通过真实 CLI 的 37 个合成错误注入场景 — v1.7.1 的 25 个 draft/revision 场景之外，新增 `numeric_scope`（非结果章节含数字但无 numeric_artifacts/豁免、空理由、试图豁免结果文件、试图豁免已绑定文件）与 `revision_scope`（存在 REVn 却列出原始章节、CHANGE 目标不在 artifacts 中、REV2 信函搭配 REV1 artifacts）12 个。全部按设计拦截/通过。
- `docs/project.example.json`：在模板 manifest 中加入 v1.7.2 新字段 `numeric_exemptions`。
- README ko/ja/zh：本地化 v1.7.2 changelog 条目（此前仅有英文）。页眉 → v1.7.3；`harness/__init__.py`（doctor）→ 1.7.3；`docs/harness_guide.md` → v1.0.3。

### v1.7.2 (260907)

- 将 revision claim 与各节最新版本绑定到实际投稿文件（`revision_scope`）。
- 拒绝未纳入数值检查的稿件文件；非结果章节的排除须在 `numeric_exemptions` 中给出明确理由（`numeric_scope`）。
- 即使表头含数字也能通过分隔行识别 p 值列；表头数字检查保持不变。
- 同步 doctor 版本，并新增 submission scope 回归测试。

### v1.7.1 (260908)

**v1.7.0（PR #1）合并后验证 — 修复 4 项缺陷，文档同步**

- **v1.7.0 的 CI 从未真正运行。** `.github/workflows/tests.yml` 中 OS 矩阵行被错误嵌套在 setup-python 的 `with:` 之下，所有运行在 YAML 解析阶段即失败（0 秒）。现在 3 OS × 3 Python 矩阵真正执行（main 上 9/9 通过）。
- **Windows cp949:** 新增的 `test_harness.py` / `test_review_regressions.py` 读取文件时未指定 `encoding='utf-8'`，在韩文 Windows 上 3 项失败 — 被失效的 CI 掩盖。已修复；333 个测试通过。
- **构建文件名:** `harness build` 使用 UTC 日期（KST 00–09 时会得到前一天的 `_YYMMDD`），且 revision 包缺少 `_REVn`（Rule 5）。现在首次投稿为 `manuscript_YYMMDD.docx`，revision 为 `manuscript_REV1_YYMMDD.docx` / `response_letter_REV1_…` / `table_N_REV1_…`。新增合成 REV1 构建测试；`docs/harness_guide.md` v1.0.1。
- **`CLAUDE.md` 现在导入 `WORKFLOW.md`**（`@WORKFLOW.md`）— Claude Code 自动加载共享规则，而非依赖"先读一遍"的指令。`WORKFLOW.md`/README 中残留的"CLAUDE.md 是核心规则文件"引用已改为 `WORKFLOW.md`。
- 在合成项目上通过真实 CLI 端到端验证：draft 配置 12 个、revision 配置 13 个错误注入场景（未登记引用、`todo` evidence、CSV 中不存在的数值、批准后修改 plan、ghost revision、未回复/占位符回复、REV2↔REV1 基线）均按设计被拦截；DOCX 结构符合 `docs/docx_guide.md`。

### v1.7.0 (260906)

- 修复 F01–F09：引用 status/重复 ID、p 值边界、占位符、门禁 identity、plan 完整性、revision 基线与 reviewer fallback。
- 新增共享 WORKFLOW.md 以及标准 AGENTS.md、GEMINI.md 引导文件。
- 新增基于 manifest 的验证配置、context-bound 结果值、content-bound 批准、review packet/state 以及带门禁的 DOCX 打包。
- 设置、迁移与剩余限制见 [shared engine guide](docs/harness_guide.md)。

### v1.6.4 (2026-08-30)

**框架全面评审（Claude Fable）— 修复 16 项缺陷，新增 33 个回归测试**

- **门禁 false-PASS / false-FAIL / 崩溃（HIGH）:** `check_citations.py` 此前对畸形或非 ASCII 的 `[EVID:…]` 标签（`o'brien_2021`、`müller_2020`）以 0 token 报 PASS，现改为 FAIL；`search_pubmed.py` 对生成的 id 做 slugify 并使用完整姓氏。`check_numbers.py`：results CSV 行多出字段不再崩溃；正文 `p<0.001` 可匹配 CSV 单元格 `<0.001`（相同或更宽松的界）；大写 `P<0.05` 识别为 p 比较；`L4-5`、`C5-6`、`COVID-19`、`ICD-10` 等后缀数字视为结构标记而非结果；同时接受 ROUND_HALF_UP（2.675 → 2.68）。
- **强制 hook 真正生效:** hook 通过新增 `scripts/hooks/run.sh`（有 `py` 用 py，否则 `python3`）运行 — 此前在 macOS/Linux 上所有 hook 均 exit 127，Rule 7/8 强制被静默关闭。`enforce_gates.py` 现对**完全没有**审批复选框的 plan 也按未审批处理（Rule 9 的措辞此前并未真正执行）。
- **`check_gate.py`:** artifact 路径比较不区分斜杠（`drafts\05_results.md` == `drafts/05_results.md`，含 `--verify-hash`/`--cross-check`）；多块 gate 文件按 `artifact:` 拆分并由 `--artifact` 选择 — 前一块的 FAIL 不再被后一块的 PASS 掩盖；多块且未给 `--artifact` 时 loud FAIL。`_TEMPLATE.GATE.md` 已记录。
- **`check_response_coverage.py`:** 引用形方括号（`[12]`、`[3-5]`、`[EVID:id]`）不再视为 placeholder — 引用文献的反驳可通过。
- **细节:** `check_abstract.py` half-up 舍入；`format_references.py` 的 author-year 模式接受 `author_year_keyword` id（与 `evidence_guide.md` v0.3.1 对齐）；`compile_response_docx.py` 不再把 "# Response to Reviewers" 改写成 "Response: to Reviewers"；`check_citations`/`check_numbers`/`check_coverage` 代码围栏后的行号正确；`check_coverage.py` 对 markdown 表格逐行计数；`check_abbreviations.py` allowlist 以词干匹配 `COVID-19`；`lint_manuscript.py` 能捕获斜体 `*p* = .02` 且不再误报 "group = 30"。
- 测试 262 → 295。

### v1.6.3 (2026-07-02)

**三个机械性投稿错误检查器（advisory 优先）**

- **`scripts/check_crossrefs.py`** — 将正文 "Table N"/"Figure N" 提及与实际 `table_*.md`·figure legend 条目对照：broken reference（此前无任何机制捕捉的 desk-reject 诱因）·未被引用的 table/figure·首次提及顺序。支持 "Tables 1 and 2"·"Figure 2-4"·"Fig. 1A"；忽略代码围栏/HTML 注释；inventory 缺失时 loud 跳过而非全部误报。默认 advisory，`--fail-on-broken`/`--fail-on-unreferenced`/`--fail-on-order` 门禁化。
- **`scripts/check_abbreviations.py`** — 缩写首次使用定义 audit，abstract/正文独立 scope（期刊两者都要求）。发出 `ABBREV_UNDEFINED`/`ABBREV_DEFINED_AFTER_USE`/`ABBREV_REDEFINED`/始终 advisory 的 `ABBREV_SINGLE_USE`。刻意 advisory — 仅检测大写（2-6 字母、`-数字`、复数 s），统计缩写默认允许（CI、SD、OR、HR...）+ `--allow` 扩展；`--strict` 仅门禁定义问题。
- **`scripts/check_response_coverage.py`** — ghost-revision 门禁的另一面：回复信是否回答了**所有**审稿意见？解析 `Reviewer #N:`/`Comment N)`/`Response:` 结构，拦截缺失/空/`[placeholder]` 回复，`--comments` 与原始意见文件交叉核对（`COMMENT_UNANSWERED` 失败；原文件不可解析则警告，`--strict` 下失败）。默认 fail — 漏答意见是二值性缺陷。
- 设计原则（吸纳作者反馈）：机械化仅用于二值事实，判断留给人+LLM。文档更新（`CLAUDE.md`、`docs/qc_guide.md` §3.7/§4.2、`docs/revision_guide.md`）。40 个测试（共 262）。

### v1.6.2 (2026-07-02)

**Abstract Keywords 强制**

- `drafts/02_abstract.md` 末尾的 `**Keywords:**` 行既无 lint 也无明确规则，容易漏填。三层强制：(1) 模板中说明要求与示例；(2) `docs/writing_guide.md` § 02. Abstract 增加 Keywords 规则（3–6 个 MeSH 首选，分号分隔）；(3) `scripts/lint_manuscript.py` 识别 abstract 文件并触发 `KEYWORDS_MISSING`/`KEYWORDS_EMPTY`/`KEYWORDS_TOO_FEW`/`KEYWORDS_TOO_MANY` —— PostToolUse `lint_on_edit` 钩子已经在编辑时暴露 lint，因此一旦触碰 abstract，空 Keywords 立即被捕获。`;` 与 `,` 均可作为分隔符。7 个测试（共 222）。

### v1.6.1 (2026-06-30)

**`/editor-review` 使用与 `/critical-review` 相同的评审者选择器**

- editorial desk-screen 现在提供与 `/critical-review` 相同的模型选择 UX：对同一池（OpenRouter 4 个 `scripts/critical_models.txt` + 本地 Claude + Codex）的 `AskUserQuestion` 评审者选择器，仅 role 不同（`--role editor`，提示 `editor.txt`）。仅选 `Claude` 即单个 Opus 子代理（无需密钥）。Codex 通过 `codex:codex-rescue` 编排（并非 critical_review.py 的模型 —— 该脚本仅处理 OpenRouter + 本地 Claude）。更新命令 + protocol §5；同时修正 v1.6.0 中 changelog 已列而头部仍为 v1.5.10 的 ja/zh README。

### v1.6.0 (2026-06-29)

**Editorial desk-screen — high-impact 期刊主编评估（`/editor-review`）**

- 超越机械式 QC 与 reviewer 批判的新评估：**high-impact tier 主编 / 临床编辑 desk-screen**。识别论文所属领域，并以该领域 high-impact 期刊实际刊文水准做基准，判定 **临床有效性**（能否改变实践？是 MCID/effect 而非仅 p？）、**scope/novelty 契合度**、**方法与分析充分性** → `SEND FOR PEER REVIEW`/`BORDERLINE`/`DESK REJECT` + 为具备竞争力的 **具体补充验证**，或当门槛不现实时给出现实的下层期刊。
- 正本提示 `scripts/critical_prompts/editor.txt`（single source）。单个 Opus 子代理（无需密钥）**或** `scripts/critical_review.py --role editor` 多模型 panel；可选 medical-kag/PubMed 对真实 high-impact 文献做基准。以 `/editor-review` 暴露，记录于 `docs/critical_review_protocol.md` §5。判定型（advisory）— 不替代 grounded 门。新增测试。

### v1.5.10 (2026-06-28)

**测试覆盖强化 第二轮（MEDIUM 缺口）**

- 为全量审查的剩余覆盖缺口补充测试：`search_pubmed.py` 纯格式化函数（`format_citation` 作者数分支、`guess_study_design` 阶梯）；`check_abstract.py`（abstract 比正文更精确 → fail、整数匹配、多文件 body 聚合、issue 保留 comparator）；`check_numbers.py`（p 值 `>` comparator 的 pass/fail、对 heading/`Table N`/`Figure N`/年份的 `is_structural_number`）；`check_style.py`（`mean_sentence_length`/`paragraph_count` 容差、`split_sentences` 缩写/小数保护）；`check_citations.py`（`require_citations`、`fail_abstract_only` 开关）；`format_references.py`（`smith_2020a` 消歧、`--convert` 写入路径）；`check_coverage.py`（`--fail-on-unrealized`）。共 214 个测试（此前 170）。

### v1.5.9 (2026-06-28)

**enforcement 路径的测试覆盖强化**

- 全量审查的覆盖分析发现若干 *enforcement 契约* 没有测试，回归时可能被悄然停用。新增测试：`verify_all.py` 顶层 `OVERALL: PASS` 判定及其 `--cross-check`（以及 `--evidence`/`--results`）向 `check_gate.py` 的转发；`check_coverage.py` 的 `--fail-on-over-citation`/`--fail-on-unknown`/`--fail-on-uncited-verified` 退出码（默认 advisory vs 阻塞）；`check_revision_claims.py` 的 `--strict` 升级（缺失 original 默认为 warning，`--strict` 下为 failure）。共 170 个测试（此前 163）。

### v1.5.8 (2026-06-28)

**统一 `[EVID:id]` 正则（全量审查一致性修复）**

- `extract_claims.py` 使用了自有的宽松模式 `[EVID:([^\]]+)]`，而 `check_citations.py`（及复用它的 `check_coverage.py`、`format_references.py`）使用受限模式 `[A-Za-z0-9_.-]+`。有效的 slugified id 在两者下匹配一致，但该 drift 意味着畸形标签可能被抽取却未被校验/转换。现在 `extract_claims.py` 从 `check_citations.py` 导入正本 `EVID_RE`，四个脚本共享单一来源。对有效 id 无行为变化；163 tests green。

### v1.5.7 (2026-06-28)

**全量代码审计发现的缺陷修复**

- **Gate cross-check 在任何 live FAIL 时都使门 FAIL**（`check_gate.py`）— 此前若某 cross-check 维度在 live 重跑中 FAIL 且台账也记录 FAIL，门会视为"一致"而不追加失败，于是在该维度未同时作为 `--require-check` 时，**已损坏的产出物仍可能通过**。现在 live 确定性失败始终使门 FAIL，与台账无关。
- **plan-first 钩子不再在相对 cwd 下 fail-open**（`hooks/enforce_gates.py`、`hooks/lint_on_edit.py`）— 相对/缺失 `cwd` 会把路径归一化为 `drafts/05_results.md`（无前导斜杠），导致 `"/drafts/"`/`"/data/.../py/"` 检查不匹配而跳过 Rule 7/8 门。现在在检查前强制加前导斜杠。（latent：生产环境始终发送绝对 cwd。）
- 回归测试 +2（共 163）。

### v1.5.6 (2026-06-28)

**Abstract↔正文数字一致性 + medical-kag synthesis 工作流**

- **`scripts/check_abstract.py`** — 检查 abstract 中陈述的每个数字是否也出现在正文章节中（允许四舍五入），捕捉审稿人常指出的"仅出现在摘要"的数字。与 `check_numbers.py`（数字↔`results/*.csv`）互补；默认排除 p 值标记（`--include-p-values` 可纳入）。将 Rule 3 / QC Round 1 的 Abstract↔Methods↔Results↔Tables 一致性自动化。5 个测试。
- **medical-kag synthesis → Discussion/Limitations 工作流**（`docs/medical_kag_protocol.md`）— `compare_interventions` / `conflict synthesize` 输出丰富但 noisy（文献计量 outcome、空值、KG 归一化名称）→ 记录如何过滤到临床 outcome、为每个数字/引用做 grounding、并通过门，附 Discussion/Limitations 骨架。

### v1.5.5 (2026-06-28)

**CI：每次 push/PR 运行测试**

- **`.github/workflows/tests.yml`** — GitHub Actions 在每次 push 到 `main` 及 PR 时运行完整 pytest 套件，覆盖 Python 3.10/3.11/3.12，从而在合并前捕获破坏验证脚本的更改。README 顶部显示状态徽章。

### v1.5.4 (2026-06-28)

**不依赖 MCP 的 reference formatter（Phase 7）**

- **`scripts/format_references.py`** — 将撰写时的 `[EVID:id]` 标签转换为可投稿的参考文献列表与正文引用，仅读取 `knowledge/evidence.md`（无需 medical-kag）。两种风格：**numbered**（Vancouver — `[EVID:id]` → `[N]` 按首次出现顺序，列表同序编号）与 **author-year**（`(Author, Year)`，按字母排序列表）。`--convert` 将替换标签后的内容写入同级 `*_formatted.md`（不就地修改）；evidence.md 中不存在的引用保持不变并报告（且使退出码非零）。在已连接时与 medical-kag `reference` 工具互补。7 个测试（共 156）。

### v1.5.3 (2026-06-28)

**Coverage 审计重新聚焦于过度引用（弃用 orphan=浪费 的框定）**

- **过度引用检测** — `check_coverage.py` 现在标记单句中 `[EVID:id]` 引用数超过 `--max-citations-per-sentence`（默认 4）的情况（引用堆砌/padding）。它与**未登记引用**才是真正的质量信号 → `--fail-on-over-citation` / `--fail-on-unknown` 是有意义的阻塞标志。
- **将 orphan/未引用 重新定义为中立** — 已登记但未引用的参考是正常策展（只引用必要的），**并非浪费**。移除原先 "verified work unused" 的措辞；未引用 ref 与未实现 draft_plan 项作为中立信息报告。`--fail-on-uncited-verified` / `--fail-on-unrealized` 仅用于严格 full-use 策略，默认关闭。coverage 测试共 8 个（套件 149）。

### v1.5.2 (2026-06-27)

**引用 coverage / orphan 审计**

- **`scripts/check_coverage.py`** — 针对 `knowledge/evidence.md` 的 Phase 6 QC 审计：报告 **orphan reference**（已登记但从未被引用；verified-but-uncited 标记为"浪费的工作"）、各章节**引用密度**、**unknown citation**（被引用但未登记），以及在使用 `--draft-plan` 时报告**未实现 claim**（在 Claim→Citation 映射中计划但正文未引用）。默认 advisory，`--fail-on-orphan-verified` / `--fail-on-unrealized` / `--fail-on-unknown` 可使各维度变为阻塞。复用 `check_citations.py` 解析器以保持二者 lockstep。7 个测试（共 148）。

### v1.5.1 (2026-06-26)

**翻译 README 文档表对齐**

- 在韩文/日文/中文 README 的 File Roles 表中补齐缺失行，使其与 `README.md` 一致：`docs/debate_protocol.md`、`docs/critical_review_protocol.md`（三种语言均补），以及 `scripts/critical_review.py`（ja/zh）。仅文档变更，无代码变更。

### v1.5.0 (2026-06-26)

**门交叉校验（台账 ↔ live）+ 文档/版本自动同步策略**

- **门交叉校验**（`scripts/check_gate.py --cross-check LABEL=PATH`）— 对确定性维度（`citation` / `numbers` / `revision_claims`）就地重跑正本 checker，若台账记录的状态在任一方向上与实际不一致则使门 FAIL — 捕捉 stale/伪 `PASS`，源不可达时 loud FAIL。由 `scripts/verify_all.py` 转发，并接入正本门命令（`review/gates/_TEMPLATE.GATE.md`、`docs/verification_protocol.md` v0.3.0、CLAUDE.md）。新增 6 个回归测试（共 141）。
- **文档/版本同步 + 自动 commit-push 策略**（CLAUDE.md Rule 12）— harness 代码/缺陷变更时 bump 版本、更新受影响文档并自动提交/推送（对敏感或破坏性情形给出 STOP 条件）。

### v1.4.1 (2026-06-24)

**Template gate 加固 + `/verify` freshness 转发**

- **Template-aware plan gates** — `scripts/hooks/enforce_gates.py` 不再把未完成的 `analysis_plan.md` / `draft_plan.md` 模板或未勾选的审批项视为已批准 plan，并覆盖 `Write|Edit|MultiEdit`。合法的 citation-style `[N]` 文本会被保守处理，避免误报。
- **Fresh `/verify` gate checks** — `scripts/verify_all.py` 会把 `--verify-hash` 转发给 `check_gate.py`；README/CLAUDE/slash-command 示例也加入了 freshness 输入。
- **Windows/template hygiene** — PubMed 命令示例统一为 `python scripts/search_pubmed.py`，根目录生成的 DOCX 产物加入 ignore，并用回归测试覆盖新的 hook 与 freshness 转发行为。

### v1.4.0 (2026-06-24)

**引用立场 + 证据对比表（基于 GraphRAG）**

- **引用立场**（`/cite-stance [claim|section]`）—— 对每一个被引用的来源进行分类，判断它与某条 claim 的关系（支持 / 反驳 / 仅提及），从而让 Discussion 保持论证均衡；当存在反驳性证据却未被引用时，标记为“一边倒”（防止因遗漏而过度宣称的护栏）。新增 Citation-Stance verifier（`docs/verifier_prompt_templates.md`）；medical-kag 的 `conflict` 用于浮现缺失的反方证据，evidence.md 作为回退。Scite 风格，针对具体 claim。
- **证据对比表**（`/evidence-table [topic|ids]`）—— 汇总生成一张“纳入研究汇总”表（研究 / 设计 / n / 干预 / 结局 / 结果 / LoE），可用于 Discussion 或 PRISMA 补充材料。`scripts/evidence_table.py` 为确定性格式化工具；以 medical-kag 的结构化数据为主，evidence.md 作为回退。Elicit 风格。已补充测试。

### v1.3.0 (2026-06-24)

**引用辅助 —— 推荐 + 逐条 claim 核验（基于 GraphRAG）**

- **引用推荐**（`/suggest-citation [claim]`）—— 给定一条草稿 claim，通过 medical-kag 知识图谱（GraphRAG）检索出最匹配的 `[EVID:id]` 候选；当 MCP 不可用时，回退到 `knowledge/evidence.md` + `scripts/search_pubmed.py`。最终由作者选定，且新的来源必须先注册进 evidence.md（经 PMID/DOI 核验）才能被引用，从而保持 grounding 不被破坏。
- **逐条 claim 核验报告**（`/verify-claims [section]`）—— `scripts/extract_claims.py` 会抽取每一句带 `[EVID:id]` 标记的句子，随后由 Semantic-Citation Verifier 将每条分类为 SUPPORTED / PARTIAL / UNSUPPORTED，写入 `review/claim_verification.md`（一份 Phase 6 QC 阶段的“claim 地图”，比 `check_citations.py` 仅做存在性检查更为深入）。新增 `docs/citation_assist_protocol.md`；两项操作均可优雅降级到 evidence.md。已补充测试。

### v1.2.0 (2026-06-22)

**medical-kag MCP 集成 —— 知识图谱与 evidence.md 并行**

- **保持 grounding 的 KAG 集成** —— `medical-kag-remote` MCP（一个面向脊柱外科的知识增强图谱）作为上游的发现/分析/格式化引擎接入，而 `knowledge/evidence.md` 仍然是唯一权威的引用台账：图谱检索到的任何内容，都必须先注册为 `[EVID:id]`（经 PMID/DOI 核验）才能被引用，因此 `check_citations.py` 依然对所有引用进行把关。新增的 `docs/medical_kag_protocol.md` 将各工具映射到对应阶段 —— 发现 + 结构化抽取（Phase 1），用于 claim 和 Discussion 的证据链 / 干预对比 / GRADE 综合（Phase 3-4），冲突 / 过度声明防护（Phase 6），以及符合期刊格式的参考文献列表（Phase 7）。
- **附加式 + 回退机制** —— 该 MCP 绝不构成依赖：当它不可用时（例如未认证的远程会话），工作流会降级为 `scripts/search_pubmed.py` + 手动维护 evidence.md。已接入 CLAUDE.md（Rule 1、STOP 信号、Phase 1、Quick Commands）+ AGENTS.md，以保持与 Codex 的一致性。

### v1.1.2 (2026-06-21)

**修复 —— hooks 以 UTF-8 读取 stdin（Windows 上的韩语意图）**

- `UserPromptSubmit` / `PreToolUse` / `PostToolUse` hooks 现在会将 stdin 重新配置为 UTF-8。在 Windows 上（默认 cp949），Claude Code 输出的 JSON 负载会被错误解码，因此非 ASCII 的提示词 —— 例如韩语自动触发语句“학술적으로 바꿔줘” —— 会静默地匹配失败。新增了一个端到端的 UTF-8 stdin 测试。

### v1.1.1 (2026-06-21)

**风格强制执行 —— 可度量的门 + 与 Codex 对齐**

- **确定性风格度量** —— `scripts/check_style.py`（`extract` / `check --spec`）测量字数、平均句长、段落数、引用密度和模糊化措辞，并标记出与 Style Spec 目标值的偏差 —— 即“面向风格的 check_numbers”。它已接入 `lint_on_edit.py`（当存在 Style Spec 时，在每次初稿编辑时浮现 `[STYLE-METRIC]` 偏差）以及 Phase 5/6 的门。已新增测试。
- **与 Codex 对齐 + 校准** —— `AGENTS.md` 现在会指示非 Claude 的运行时显式运行风格转换流程（`check_style.py` + Style-Conformance verifier），因为这些 hooks 仅在 Claude Code 中可用。Style Spec 模板新增了一个 before→after 的校准示例（相比抽象规则，少量示例能更好地引导转换）。

### v1.1.0 (2026-06-21)

**风格转换 —— 粗糙初稿 → 契合期刊风格，稳定可靠**

- **Style Spec + Style-Conformance Verifier** —— 将一篇范例（`Style/own/` 或 `Style/target_journal/`）绑定为一份紧凑、始终加载的 `drafts/style_spec.md`（`docs/style_spec_template.md`），随后逐章节转换，并由一个独立的 **Style-Conformance Verifier** 对照该规范逐章节核验（自动修复循环，最多 2 次；`docs/verifier_prompt_templates.md` + `verification_protocol.md`）。这触及 lint 无法覆盖的整体风格层面（结构、句长、模糊化措辞、论断强度、参考文献格式）。新增 `/style-pass` 命令 + `docs/style_transform_protocol.md`。
- **按意图自动触发** —— 一个 `UserPromptSubmit` hook（`scripts/hooks/style_intent.py`）会识别“make it academic / 学术化改写”一类意图并注入 style-pass 协议，使转换无需记住命令即可触发。SessionStart 现在还会显示当前生效的 Style Spec。建议性 + fail-open（出错时放行）。已新增测试。

### v1.0.3 (2026-06-20)

**跨运行时 critical review + 模型选择**

- **Claude-CLI 评审者** — `scripts/critical_review.py --include-claude` 会调用本地的 `claude -p`（headless 模式），使得非 Claude-Code 的调用方（Codex 或普通 shell）也能引入 Claude 的对抗式评审。`OPENROUTER_API_KEY` 现在仅在实际请求某个 OpenRouter 模型时才需要。相关说明见 `docs/critical_review_protocol.md` 与 `AGENTS.md`。
- **更大的模型池 + 选约 2 个** — `scripts/critical_models.txt` 现在提供 MiniMax M3、GLM 5.2、Qwen3-Max 和 DeepSeek V4 Pro；`/critical-review` 将它们作为各自独立的 `AskUserQuestion` 选项呈现，并建议选择约 2 个（兼顾成本与盲点多样性），随后运行 `--models <selected>`。

### v1.0.2 (2026-06-20)

**流程强制执行 + CLAUDE.md 精简**

- **计划优先强制执行（hooks）** — `.claude/settings.json` 新增已提交的 hooks：一个 PreToolUse 的 `Write|Edit|MultiEdit` 门（`scripts/hooks/enforce_gates.py`），在缺少已完成/已批准的 `drafts/.../draft_plan.md` 时**阻止**撰写章节（Rule 8），在缺少已完成/已批准的 `data/.../analysis_plan.md` 时**阻止**创建分析脚本（Rule 7）；以及一个 SessionStart hook（`scripts/hooks/session_contract.py`），在每次会话注入工作流契约。Revision 不受限制；支持多论文子文件夹；fail open（出错时放行）；UTF-8 安全。（Windows 用 `py`；macOS/Linux 用 `python3`。）
- **`/verify`** — `scripts/verify_all.py` 在记录门 PASS 之前，用单条命令运行 check_citations + check_numbers（+ 可选的 check_gate），并转发 `--verify-hash` 以保持文档化的 freshness 检查生效。hook 行为与 freshness 转发均由回归测试覆盖。
- **CLAUDE.md 精简 808 → 696 行（约 14%）** — 将 Multi-Paper/Revision 结构树以及 Phase-2 Notes / 检验选择 / 风格优先级 / 门布置等重复内容收缩为指向其正本文档的指针；未移除任何 MUST-FOLLOW 规则。

### v1.0.1 (2026-06-20)

**发布后加固 + 精简工具**

- **当日加固（代码评审 + 项目审计）** — `check_gate.py` 的时效性检查现在对非文件路径（目录/缺失）会干净地失败而不再崩溃，将相对路径锚定到仓库 `ROOT`，以清晰的提示拒绝空白/占位的摘要值，并在 PASS 输出中报告 `provenance_verified` / `provenance_unverified`；Phase 8 的 verifier 集合已对齐（Logic 仅用于 Draft；Revision 增加 Revision-claims + Response-alignment），门命令中加入 `--require-check constraint`；“3 个 verifier”更正为“4 个”；Critical Rules 重新编号为 9/10/11；`lint_manuscript.py` 会跳过不存在的 `.md` 参数（新增首批 lint 测试）；`check_numbers.py` 要求显式的 p 值（而非任意 0–1 之间的比例）；`search_pubmed.py` 的 evidence 条目新增 Evidence ID 与 Source Status；checker 的 FAIL 输出新增 `failure_code`；测试扩展至 77 个。
- **精简通道（Concision Pass）** — `docs/writing_guide.md` 新增面向期刊字数限制的压缩通道（Phase 5）：从资深英文编辑提炼出的 10 组 Before→After 模式，外加一条过度压缩的护栏（将主要结局定义、统计规格、入选标准与关键局限保留在正文中或移至 Supplement——切勿无声删除）。

### v1.0.0 (2026-06-20)

**验证加固（受 superpowers 启发）**

- **门时效性 / provenance** — `check_gate.py` 新增 `provenance:` 区块（产出物/evidence/results 的 sha256）、`--verify-hash LABEL=PATH`（当被验证文件在 PASS 之后发生变更时，将该门判定为 *stale* 并失败）以及 `--compute-hash PATH`。堵住了并行验证所打开的 stale-PASS 漏洞；向后兼容（可选启用的 flag）。`review/gates/_TEMPLATE.GATE.md` 与 `docs/verification_protocol.md`（v0.2.0）对其进行了文档化；pytest 覆盖扩展至 70 个测试。
- **并行 verifier + Constraint 优先** — 四个章节门 verifier 针对冻结的产出物并发执行；修复时优先处理 Constraint（spec）违规；任何编辑之后，所有 PASS 均作废并重新执行（`docs/verification_protocol.md`）。
- **STOP 信号** — CLAUDE.md anti-rationalization 表格（§10），防范 verifier 遗漏的、人类层面的偷懒。
- **苏格拉底式 draft-plan 头脑风暴** — `docs/draft_plan_template.md` Step 0（每次一个问题；与 `/paper-debate` 不同，作为其 R0 准备提供输入），并接入 CLAUDE.md Phase 3 + Rule 8。
- **审稿人回复分诊** — `docs/revision_guide.md` 为每条意见指定 accept/partial/rebut 立场，绑定到 `[CHANGE]` + ghost-revision；Phase 8 的 verifier 集合对齐为包含 Constraint。
- 为 `.claude/commands/*.md` 添加 **命令 `use-when` 行**；将 TodoWrite 文档化为非权威的 QC/门追踪手段（CLAUDE.md Rule 4）。

### v0.9.3 (2026-06-19)

**合著者协作与多模型批判性评审**

- 新增 **`/paper-debate`**（`docs/debate_protocol.md`、`.claude/commands/paper-debate.md`）— 写作前的 Claude–Codex 合著者辩论（分析计划、draft plan、论证结构、审稿人回应）。共识上限 3，辩论日志位于 `review/debates/`，Codex 不可用时回退为 Claude 单独执行。
- 新增 **`/critical-review`**（`docs/critical_review_protocol.md`、`.claude/commands/critical-review.md`）— 写作后由 Claude 子代理、Codex、OpenRouter 模型（默认 `minimax/minimax-m3`、`z-ai/glm-5.2`）进行对抗性评审。按共识度 × 严重度合并排序，报告位于 `review/critical/`。
- 新增 `scripts/critical_review.py`（OpenRouter 调用；单个模型失败则跳过，不致命）、`scripts/critical_models.txt`（模型列表外部化）、`scripts/critical_prompts/`（脚本、Claude 子代理与 Codex 共享的单一正本提示 `manuscript.txt`/`response.txt`）。
- 将 critical-review 提示提升至 **senior reviewer / editor-in-chief 级别** — 追问设计是否稳健、数据是否支持结论、是否值得发表，而非仅停留在表层缺陷。
- `build_prompt` 由 `str.format` 改为 `str.replace` — 提示或目标文本中的花括号（JSON、LaTeX 示例）不会破坏替换。新增回归测试。
- 在 `docs/writing_guide.md` 新增 **AI-Draft De-bloat** 章节 — 去除 AI 痕迹（空洞的 `-ing` 分析、AI 词汇、signposting），排除会冲突的模式（hedging/copula/passive）。
- OpenRouter 访问通过 `.claude/settings.local.json` 中的 `OPENROUTER_API_KEY`（gitignored）；缺少密钥时仅跳过 OpenRouter，其余评审者继续。
- CLAUDE.md 集成两个命令（Collaboration 命令、Phase 2/3/4/8 辩论、Round 6 双层批判性评审、File Roles、结构树）。

### v0.9.2 (2026-06-18)

**验证哈尼斯加固**（错误修复 + 文档一致性）

- `check_numbers.py`：不再因百分比（例如 42.5%）而崩溃；拒绝仅由无关值（例如 count 0）支撑的 p 值；处理千位分隔符（1,234），并忽略 ISO 日期和内联 `code` 区段。
- `check_gate.py`：剥离内联 `# ...` 注释，使文档化的 gate 模板能够通过，且 round-overflow 升级机制正常工作。
- 新增 `requirements.txt`（python-docx）和 `tests/` pytest 测试套件（用 `pytest` 运行）。
- 文档：将 verifier 集合更正为 Constraint / Citation / Data / Logic（Revision 增加 Revision-claims 与 Response-alignment）；更正 response compiler 描述（它复现格式，不读取参考 .docx）。

### v0.9.1 (2026-06-18)

**多语言 README 与 Author Response DOCX 完成**

- 将英文、韩文、日文、中文 README 与验证哈尼斯 scripts 和 DOCX response workflow 同步。
- 添加 Author response Markdown template 与 `compile_response_docx.py` 用法。
- 文档化 citation evidence、numeric grounding、phase gate、revision claim 的 deterministic checker。
- 文档化用于 hallucination control、redundancy control、logic check、revision alignment 的 LLM verifier prompt-template。

### v0.9.0 (2026-06-16)

**验证哈尼斯** — 在每个 produce step 后执行 inline produce→verify→fix→re-verify gate

- 在每个 produce step 后设置 inline 验证 gate（Phase 3/4/8）— 以 produce→verify→fix→re-verify 循环取代集中于末端的手动 QC。
- Verifier 子代理：Constraint（指令合规性）、Citation（与 evidence.md 对照的 citation grounding）、Data（与 results CSV 对照的数字）、Logic（跨章节逻辑/冗余）；Revision gate 增加 Revision-claims 与 Response-alignment。
- 自主修正循环（最多 2 次重试），之后升级给用户。
- `[EVID:author_year]` citation tags 与「results CSV 作为单一正本」的 grounding。
- gate ledger（`review/gates/`）在记录 `status: PASS` 之前阻止进度推进。
- `evidence.md` 条目新增 Source Status 字段；Phase 6 QC 减轻为一次最终确认 pass。
- 程序化 citation checker：`python scripts/check_citations.py drafts/03_introduction.md --evidence knowledge/evidence.md`
- 程序化 number checker：`python scripts/check_numbers.py drafts/05_results.md drafts/table_1.md --results results`
- 程序化 phase gate checker：`python scripts/check_gate.py review/gates/phase_04_draft.GATE.md --artifact drafts/05_results.md --require-check constraint --require-check citation --require-check numbers --require-check logic --verify-hash artifact=drafts/05_results.md`
- 程序化 ghost-revision checker：`python scripts/check_revision_claims.py drafts/revision/REV1/response_letter_REV1.md --strict`
- LLM semantic verifier schema：`docs/verifier_prompt_templates.md`，用于 logic、redundancy、semantic citation support 与 revision-response alignment。

### v0.8.1 (2026-06-16)

**Response Letter 格式规则** — `docs/revision_guide.md` 内部版本 v0.3.0 → v0.4.0

- 将 response letter 格式改为最小化格式标准：
  - 仅对 **"Comment x.x"** 与 **"Response"** 加粗；移除其他所有格式（无标题、颜色、缩进、表格或项目符号/编号列表）
  - 引用的修改后稿件文本以 *斜体* 呈现
  - response 以连续散文撰写（无编号/逐项要点），在单一段落中按 致谢 → 立场 → 理由 → 行动 的顺序展开
  - 修改位置采用前置说明 — 先陈述位置，再引用修改后文本（不再使用结尾的「(See ...)」）
  - 不使用连字符或破折号
  - 具说服力、能说服审稿人的语气
- 为稿件修改新增 **最小改动原则** — 仅做应对每条意见所需的最小句子改动，使修订简洁而非冗长
- 更新「during writing」检查清单以匹配新的格式规则

### v0.8.0 (2026-06-16)

**Style Workflow、Linting 与 Agent Instructions**

- 将 writing-style 材料提升至顶层 `Style/` workflow，与 `knowledge/` 下的 reference evidence 分离。
- 新增 `Style/style_guide.md`，用于 style-anchor 提取规则、PDF-to-MD mirror rules，以及出版商通用文件名处理。
- 将 `Style/terminology.md` 扩展为项目术语 registry，涵盖脊柱外科、试验、AI/radiomics 与报告语境中的 preferred/forbidden terms。
- 新增 `docs/drafting_protocol.md` 与 `docs/section_templates.md`，以强制执行 outline → evidence-bound draft → style pass → QC 的撰写流程。
- 新增 `scripts/lint_manuscript.py` 并更新 draft/table 模板，使 manuscript linting 在 Windows 上以 `python scripts/lint_manuscript.py drafts --quiet` 通过。
- 新增 `AGENTS.md` 作为 agent 启动指令，以 `CLAUDE.md` 为权威的 source of truth。
- 更新 `.gitignore`，使受版权保护的 PDF 和私有 style-anchor 摘要保持 local，而公开的 workflow 文件与示例仍可提交。

### v0.7.1 (2026-05-15)

**术语与模板**

- 新增 `Style/terminology.md` — 面向 BESS/脊柱外科的领域标准术语 registry
  - 涵盖术式名称、器械、评价指标、研究设计、统计、并发症等 60+ 术语的正确 vs 错误用法
  - 常见错误清单（creatine phosphokinase vs creatinine kinase；assessor-blind vs double-blind；VAS vs NRS 等）
- 新增 `docs/draft_plan_template.md` — 完整的 10 项 draft plan 模板
  - Claim→Citation Mapping 表（Introduction/Methods/Discussion）
  - Approval checklist（进入 Phase 4 之前 10 项必须全部完成）
- CLAUDE.md Phase 1：在项目设置时新增 journals 格式检查与 Style anchor 复查
- CLAUDE.md：更新 File Roles 表、Phase 3 workflow 与 Quick Commands 以引用模板
- 修复：更正 `profile/journals.md` 的 citation 示例 — TSJ 现为 et al. 前列出 6 位作者（而非 3 位）；BJJ 现按 BJJ 政策列出全部 8 位作者且不加 et al.

### v0.7.0 (2026-05-14)

**Citation 质量与风格一致性**

- 新增 `Style/` — own、landmark 与 target-journal style anchors
  - 2018 Spine — Depression & chronic LBP 横断面研究（KNHANES）
  - 2020 Spine J — Biportal endoscopic vs microscopic laminectomy RCT
  - 2023 Spine J — Biportal endoscopic vs microscopic discectomy RCT
  - 2024 Neurospine — BESS safety profile：2 项 RCT 的 pooled analysis
  - 2025 Bone Joint J — ENDOBH 多中心 RCT（6 家医院）
  - 每个文件：完整 citation、关键术语表、methods boilerplate、带数据的 key claims
- CLAUDE.md Rule 8：将 **Claim→Citation Mapping** 作为 draft_plan.md 的必需第 10 项
  - 写作开始前将约 20 个 key claims 与 citations 对应
  - Intro background（5–8）、methods rationale（2–3）、discussion comparisons（5–8）
- CLAUDE.md：更新 Phase Completion Criteria 3→4（draft_plan 必需项由 9 → 10）
- 新增 `profile/journals.md`（local only，gitignored）— 8 种目标期刊的已验证 citation 格式
  - The Spine Journal：bracket [N]，6 位作者后加 et al.
  - Spine (Phila Pa 1976)：superscript，citation 中需包含「(Phila Pa 1976)」
  - Bone Joint J：列出全部作者，Vol-B(issue) 格式
  - Neurospine：superscript，3 位作者后加 et al.
  - 另含：J Neurosurg Spine、Global Spine J、Clin Orthop Relat Res、Asian Spine J
- 在 `profile/authors.md`（local only，gitignored）中为 5 位合著者新增 ORCID

### v0.6.0 (2026-04-18)

**Writing Guide 重大重构** — `docs/writing_guide.md` 内部版本 v0.3.0 → v0.4.0

- CLAUDE.md（orchestrator）与 writing_guide.md（rules）之间的 **角色分离**
  - CLAUDE.md「Natural Academic Writing Style」章节收缩为仅指针（移除约 115 行）
  - 所有写作风格规则、表格与示例统一整合至 writing_guide.md
- **新章节：Style Reference Tables**（位于 writing_guide.md）
  - Voice & Tense by Section（6 个章节：Abstract/Intro/Methods/Results/Discussion/Conclusion）
  - Transition Words（but → nonetheless）
  - Verb Upgrades（showed → demonstrated）
  - Common Corrections（elderly → older adult 等）
  - Statistical Notation（斜体 *p*、范围用 en-dash、绝不使用 *p* = 0.000）
  - Hedging Language（4 级指南：Discussion 的 Strong/Moderate/Weak/Very weak）
- **新章节：Writing Principles (4 Pillars)**（位于 writing_guide.md）
  - Clarity、Conciseness、Objectivity、Consistency，并配以扩充的示例
- **General Principles 扩充** 6 条新规则：
  - 稿件正文不使用粗体
  - 缩写仅定义一次规则
  - 以临床发现而非统计方法作为句子主语
  - 不混用同义词（dural tear ↔ durotomy 等），并在 draft_plan.md 中进行术语选择
  - 数值格式一致性（小数、单位）
  - 句首不使用数字（拼写或重构）
- **Results 章节**：新增非显著 p 值省略指南（primary outcome 例外）
- **Discussion 章节**：三个新子章节
  - 不使用具体数字/p 值（文献比较例外）
  - 非显著结果不使用方向性趋势表述
  - 中性语气，并附被禁止的夸张用语清单
- **Tables 章节**：2 条新 Tips
  - Methods Statistics 与 Table footnote 的角色分离
  - 预设敏感性分析使用 Supplementary Table

**跨文件一致性修复**

- CLAUDE.md Phase 2：显式引用 `docs/statistical_analysis_guide.md` + `analysis_plan.md` 必需项（endpoint hierarchy、tests、multiple comparison、missing data）
- CLAUDE.md Phase 6 QC：逐轮责任标注（Claude / Dr. Editor / Dr. Statistician），并标记 CRITICAL vs RECOMMENDED
- CLAUDE.md Phase 3→4 Completion Criteria：扩充为列出全部 9 个 `draft_plan.md` 必需项
- `docs/revision_guide.md`：新增「QC Re-run for Revision」章节，含逐轮 re-run 清单与提交前清单
- `docs/evidence_guide.md`：Search Log 查询示例更新为实际 PubMed 语法（field tags `[tiab]`/`[MeSH]`、boolean AND/OR/NOT、带引号短语）

### v0.5.2 (2026-04-15)

- 修复所有文档之间的跨文件不一致
- 更新 figure 格式 workflow：draft 用 PNG（300 DPI），最终提交用带 LZW 压缩的 TIFF（600+ DPI），PPT/vector 作为可选
- 更新 `save_figure()` 模板：拆分为 `draft=True`（PNG）/ `final=True`（TIFF LZW）参数
- 在 CLAUDE.md revision 结构与 File Roles 表中新增 `review/reviewer_comments_REV{N}.md`
- 将 `analysis_plan.md` 占位符由 `[FROM CLAUDE.md]` 改为更友好的 `[연구 설계 입력]`
- 使 `revision_guide.md` 文件结构与 CLAUDE.md 对齐（R1→REV1 命名约定）
- 在 `qc_guide.md` 的 QC log 与 Final Sign-off 中新增 Round 4 模板
- 更新 `statistical_analysis_guide.md` 的 figure 输出格式以包含 TIFF
- 更新 `checklist_guide.md` 的 figure 提交要求（TIFF LZW 600+ DPI）

### v0.5.1 (2026-04-15)

- 新增 Analysis Plan Mandatory（Critical Rule #7）— 运行任何统计分析前必须创建并批准 `analysis_plan.md`
  - 多论文项目的逐篇 analysis plan（`data/paper{N}_xxx/analysis_plan.md`）
  - 必需内容：研究问题、纳入/排除标准、变量定义、检验选择理由、显著性水平
- 新增 Draft Plan Mandatory（Critical Rule #8）— 撰写任何章节前必须创建并批准 `drafts/draft_plan.md`
  - 必需内容：核心信息、tone/voice、必要参考文献、证据缺口、table/figure 计划、introduction/discussion 大纲、limitation 要点
  - 多论文项目的逐篇 draft plan
- 新增 Model Selection by Phase（Critical Rule #9）— 经济高效的模型指引
  - 推荐 Opus：Analysis Plan、Draft Plan、Revision（战略性阶段）
  - 默认 Sonnet、可选 Opus：Drafting、Style Polish、QC（基于计划的执行）
  - 推荐使用 Plan Mode（`/plan`）创建 Draft Plan
- workflow 阶段重新编号（7 → 8 个阶段）：在 Analysis 与 Drafting 之间新增 Phase 3（Draft Plan）
- 更新 Phase Completion Criteria，加入 draft_plan.md 批准 gate

### v0.5.0 (2026-04-14)

- 增强 QC Round 2（Reference Verification），新增 4 项子检查：
  - 2.5 Placeholder Reference Detection — 检测假/临时 citation（[ref1]、[TBD]、[X] 等）
  - 2.6 Order of Appearance Check — 验证 citation 编号是否遵循 Vancouver 风格顺序
  - 2.7 Reference Format Consistency — 检查所有 reference 的书目风格一致性
  - 2.8 Citation Distribution Check — 分节 citation 平衡、self-citation 率、时效性
- 强化 Reference List Integrity（2.4）— 新增编号连续性与重复编号检查
- 更新 QC Log 模板，加入 Round 2 增强章节
- 新增 File Versioning 规则（Critical Rule #5）— 日期默认（`_YYMMDD`）、`_v1`、`_REV1`、`_FINAL`
- 新增 Multi-Paper Organization（Critical Rule #6）— data、results、drafts、output、review 的逐篇子文件夹
- 新增 Multi-Paper Project 结构图（共享 docs/knowledge/scripts，逐篇独立文件夹）
- 新增 Revision 文件夹结构 — `drafts/revision/REV{N}/`、`output/revision/REV{N}/`
- 在 Recommended Workflow 中新增 Phase 7（Revision），含 QC re-run 要求
- 更新 Phase Completion Criteria，加入 Submit → Revision 路径
- 更新 File Roles 表，加入 revision 文件夹条目

### v0.4.0 (2026-04-09)

- 新增 `docs/revision_guide.md` - 审稿人回复与 revision 指南
- 新增 `docs/figure_guide.md` - 出版级 figure 生成指南
- 新增 `drafts/00_cover_letter.md` - 简洁的 cover letter 模板
- 更新 CLAUDE.md：项目结构、file roles、revision 与 figures 的 Quick Commands
- 从项目结构中移除 Spine GraphRAG 项目专属引用

### v0.3.0 (2026-03-09)

- 重大重写 `docs/statistical_analysis_guide.md`（v0.2.1 → v0.3.0）
  - Statistical Parsimony、Analysis Hierarchy、Clinical Significance、Subgroup Analysis、Sensitivity Analysis
  - Methods Statistical Section Checklist（依 ICMJE/SAMPL 的 10 项必需内容）
- 更新 `docs/writing_guide.md`、`docs/expert_roles.md`、`docs/qc_guide.md` 以保持统计一致性

### v0.2.5 (2026-03-09)

- 新增 `scripts/search_pubmed.py` - 使用 NCBI E-utilities API 的 PubMed 搜索工具（无 MCP、无外部包）
- 新增斜杠命令：`/search-evidence [query]`、`/import-doi [doi]`

### v0.2.4 (2026-03-04)

- 新增 `.gitattributes`，用于 LF 行尾规范化
- 新增针对 `.DS_Store`、本地设置、IDE config 的 `.gitignore` 规则

### v0.2.3 (2026-02-15)

- 新增 `docs/docx_guide.md`，用于 DOCX 转换规则
- 日期后缀的输出文件，分离的 title page 与 table DOCX 文件

### v0.2.2 (2026-02-10)

- 将 evidence guide 与 evidence registry 分离
- 新增 `docs/evidence_guide.md`，含详细的摘要撰写说明

### v0.2.1 (2026-02-07)

- 各类结构修复与模板改进

### v0.2 (2026-02-03)

- 新增 Statistical Analysis Guide
- 新增 Table/Figure/Results 冗余预防规则

### v0.1 (Initial)

- 基础项目结构
- writing guide、expert roles、checklists、QC guide
