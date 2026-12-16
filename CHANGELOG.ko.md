# 변경 이력

### v1.11.27 (261216)

- 한 줄 설치의 Windows 판을 실제 PC 에서 시험했다. README 와 매뉴얼의 "아직 시험하지 않았다"를 지우고, Windows 는 일반(관리자 아님) PowerShell 에서 실행한다고 적었다.

### v1.11.26 (261212)

- WORKFLOW.md 의 plan-first 규칙을 이유와 함께 한 번씩만 적는다. Rule 7·8 은 같은 요구를 서너 번("반드시", "NEVER", "거부") 반복했는데, 이제 이유를 담은 한 문장이다(결과를 본 뒤 고른 분석은 사전 계획이라고 보고할 수 없고, 계획 전에 쓴 문장은 대부분 다시 쓰게 된다). 대문자로만 강조하던 "MUST FOLLOW", "MANDATORY", "3 rounds CRITICAL", "ALWAYS" 는 일반 문장으로 바꿨다. 인용 정직성·게이트 규칙과 STOP 표는 그대로다.

### v1.11.25 (261212)

- 네 "Dr." 페르소나(Researcher A, Researcher B, Statistician, Editor)를 `docs/expert_roles.md` 의 검토 관점(lens)으로 바꿨다. 임상·방법·통계·편집 네 가지 체크리스트에 무엇을 확인하고 어떤 질문에 답할지만 적고, 지어낸 경력 연수와 역할극은 뺐다. 편집 관점의 문장 길이·태·hedging 기준은 고정 규칙 대신 측정된 섹션 카드를 따른다. 글을 쓴 모델이 적용한 관점은 자기 검토이지 독립 검토가 아니다. WORKFLOW.md, overview, 섹션 초안 틀, 통계 가이드도 맞췄다.
- `init --refresh-rules` 가 파일을 둘 이상 남길 때 복수형("them")으로 안내한다.

### v1.11.24 (261212)

- v1.11.22-v1.11.23 검토에서 나온 수정. 논문의 손대지 않은 `GEMINI.md` 는 `AGENTS.md` 가 있을 때만 지운다. 그래서 Antigravity 용 규칙이 사라지는 논문이 없다. 잠긴 파일은 다음에 다시 시도하고 다른 갱신 안내는 그대로 전한다. 지운 파일에 `.bak` 이 있다는 잘못된 안내를 고쳤다.
- 안내서·템플릿·drafting protocol 의 모델 권장("Opus 권장", "Plan 은 Opus, 작성은 Sonnet")을 지우고 Rule 11(능력으로 선택)과 Rule 9(다른 회사 verifier 우선)를 가리키게 했다. 규칙 파일은 Gemini CLI 대신 Antigravity 를 적는다. 바뀐 안내서는 자체 버전을 올렸다.

### v1.11.23 (261212)

- `GEMINI.md` 를 없앴다. Antigravity 는 `AGENTS.md` 를 읽는다. `manuwright init` 은 더 이상 만들지 않고, 규칙 갱신(update, 세션 시작, `init --refresh-rules`)은 ManuWright 가 만든 뒤 손대지 않은 논문의 사본을 지운다. 고친 사본은 그대로 둔다. 엔진 저장소의 `GEMINI.md` 도 지웠다.
- 규칙 파일을 줄였다. `AGENTS.md` 는 원고 워크플로를 다시 적지 않고 `WORKFLOW.md` 를 가리킨다. Rule 9 의 훅 문단은 훅이 무엇을 강제하는지만 적고 상세는 `docs/harness_guide.md` 로 넘긴다. Rule 4 의 TodoWrite 안내는 지웠다.

### v1.11.22 (261212)

- medical-kag MCP 를 워크플로에서 뺐다. `docs/medical_kag_protocol.md` 를 지웠고, `/suggest-citation`·`/verify-claims`·`/cite-stance`·`/evidence-table` 과 `docs/citation_assist_protocol.md` 는 `knowledge/evidence.md` 와, 연결돼 있으면 Obsidian 라이브러리(RefWright, `rag-obsidian`)를 읽는다. Rule 1 과 STOP 표는 라이브러리와 `manuwright evidence import-obsidian` 을 안내한다.
- 엔진 릴리스 규칙(문서, 버전, CHANGELOG, commit·push)을 `WORKFLOW.md` Rule 12 에서 `CLAUDE.md` 의 "Working on the engine" 으로 옮겼다. 이제 논문 폴더의 에이전트는 `manuwright rules` 로 이 규칙을 받지 않는다. `AGENTS.md` 는 그곳을 가리킨다. `GEMINI.md` 는 Antigravity 가 독립 verifier 가 될 수 있다고 적고, Phase 2·3 의 모델 권장은 지웠다.

### v1.11.21 (261209)

- 볼트 경로에 한글 같은 조합 문자(`OneDrive-개인` 등)가 있으면 `manuwright check` 가 연결된 Obsidian 라이브러리를 연결되지 않았다고 보고하던 문제를 고쳤다. macOS 는 볼트 경로를 NFD 로, 에이전트는 NFC 로 저장한다. 이제 경로를 NFC 로 맞춰 비교한다.

### v1.11.20 (261209)

- 한 폴더에 논문 여러 편(논문마다 `project.<논문>.json`, 파일은 `drafts/<논문>/`·`data/<논문>/`·`results/<논문>/` …): 논문 하위 폴더 안에서는 `--project` 없이 그 논문의 설정을 찾고, 상위 폴더에서는 설정 파일 목록을 보여 준다. `gate --cross-check numbers` 는 검사하는 파일의 설정(면제 목록, `results`)을 읽는다. 그 논문의 Methods·Results 검증에는 `data/<논문>/py/*.py` 와 환경 기록이 함께 간다.

### v1.11.19 (261209)

- `project.json` 이 없는 폴더(템플릿을 복사해 쓰던 예전 논문)에서 `manuwright init --refresh-rules` 가 새 논문을 만들던 문제(project.json, 빈 원고 계획, .gitignore, GEMINI.md 생성)를 고쳤다. 이제 아무것도 바꾸지 않고 이전 가이드를 알려 준다.

### v1.11.18 (261209)

세 번째 끝-대-끝 시험(v1.11.17, 작성 Claude Sonnet, 검증 Codex gpt-6.1-terra 와 Antigravity gemini-4-neon-low)에서 나온 수정.
- `manuwright build --draft` 명령도 쓴 섹션만으로 미리보기를 만든다(v1.11.17 은 함수만 고쳤다).
- 라이브러리에서 가져온 항목이 PubMed 이니셜을 그대로 둔다(`Chin B` 가 아니라 `Chin BZ`). Source Status 는 사람이 전문을 읽을 때까지 abstract-only 로 남는다고 적는다.
- 게이트 `round` 는 수정·재검증 횟수다(0 = 첫 판정). 2 를 넘으면 `verify` 도 `manuwright gate` 처럼 불통과시킨다. 저자 자신의 `author_decision:` 이 적혀 있으면 예외.
- `gate --cross-check numbers` 가 논문의 `numeric_exemptions`·`numeric_allow` 를 적용해 `verify` 와 판정이 어긋나지 않는다.
- 체크리스트에 BLOCKED 항목(연구비 같은 저자 정보)만 남으면 FAIL 이 아니라 BLOCKED 이고, 남은 항목을 이름과 함께 보여 준다.
- `critical-review --role verifier --out` 이 원장에 그대로 붙일 `gate_entry.md` 를 만든다. Methods·Results 검증에는 `data/py/*.py` 와 `data/environment.lock.txt` 가 함께 간다. 검증기 지시: 인용 논문의 수치는 evidence.md 와 대조하고, 인용 논문 자신의 용어는 지적하지 않는다.
- 숫자 검사는 시점 표현("at 12 months", 표 머리글 `| 12 months |`)과 척도 범위("VAS, 0 to 10")를 결과가 아닌 표지로 본다.
- `manuwright target --journal` 이 저널 이름("The Spine Journal")을 받는다. `check_abstract` 가 drafts 폴더(표 포함)를 받는다. `bind --help` 가 수동 연결 형식을 보여 주고, `run` 도움말은 스크립트가 논문 안의 파일이어야 한다고 알려 준다.

### v1.11.17 (261209)

v1.11.14-v1.11.16 코드 리뷰에서 나온 수정.
- `manuwright approve` 가 Phase 3 계획 게이트를 낡게 만들지 않는다: Markdown 파일의 게이트 해시에서 승인 줄 전체(체크, 승인자·시각, 덧붙인 줄)와 끝의 빈 줄을 뺀다. 예전 원장의 단순 해시도 파일이 그대로면 맞는다.
- revision 에서 `build --draft` 도 미리보기 표시를 유지하고(`_DRAFT_REV1_YYMMDD`), 지금까지 쓴 섹션만으로 만든다.
- `[AUTHOR TO SUPPLY]` 같은 `[AUTHOR ...]` 자리표시자는 `manuscript_lint` 에서 미해결 자리표시자다(검증기 지시문이 약속한 대로).
- 표는 있고 섹션을 아직 안 쓴 초고 `verify` 는 `crossrefs` 를 FAIL 이 아니라 BLOCKED 로 낸다.
- Constraint verifier 에 엔진 기본본이 아니라 논문의 용어 등록부(`project.json` `terminology`, 없으면 `Style/terminology.md`)를 보낸다.
- `citations`·`abbreviations`·`crossrefs`·`coverage` 가 폴더 규칙 하나(`harness.paths.section_files`)를 쓴다: 링크는 건너뛰고, 번호 섹션이 없는 폴더(논문 여러 편의 `drafts/`)는 조용한 통과가 아니라 사용 오류다.
- `gates` 검사는 이 논문이 선언한 파일만 보고, 원장 경로를 하나의 키로 비교하며, `review/<paper>/gates/` 도 읽는다.
- `bind` 는 한 칸에 홀로 있는 숫자를 복합 칸의 일부보다 먼저 연결한다.

### v1.11.16 (261209)

한 줄 설치가 끝날 때 라이브러리 키 단계를 안내한다: 라이브러리 검색·요약에는 Obsidian 설정 > RefWright > API key 에 OpenRouter 키가 필요하다(없으면 문헌 추가·인용은 되지만 검색 색인이 만들어지지 않는다). 두 번째 끝-대-끝 시험에서 이 문제를 만났다.

### v1.11.15 (261209)

두 번째 끝-대-끝 시험(한 줄 설치, Obsidian 에 새 RefWright 라이브러리, 라이브러리 도구로 문헌, 이어서 공저자용 DOCX 까지)에서 나온 문제를 고쳤다. `evidence import-obsidian` 이 요약이 PMC 전문에서 왔는지 PubMed 초록에서 왔는지 적고, "전문을 보지 않았다"는 문장 대신 Claim Strength 와 Limitations 를 TODO 로 남긴다(검증기가 그 문장을 근거 부족으로 읽었다). `manuwright check` 는 라이브러리에 연결되지 않은 에이전트만 적는다. `p_raw`, `p_value_holm`, `pvalue_adj`, `P (Holm)` 같은 결과 열도 p 값 열로 본다. `manuwright citations`·`coverage` 가 drafts 폴더를 받는다. `doctor` 가 `agy` 를 보여 준다. Verifier 에게 저자만 채울 수 있는 자리표시자(`[AUTHOR TO SUPPLY]`: 이름·소속·연구비)는 판정 사유가 아니고, 원고가 사후·계획 밖이라고 밝힌 분석은 constraint 위반이 아니라고 알린다(수치는 그대로 검사).

### v1.11.14 (261209)

끝-대-끝 시험(한 줄 설치 후 가상 코호트 논문을 문헌 검색부터 DOCX 까지, 글은 Claude Code, 검증은 Codex·Antigravity)에서 나온 문제를 고쳤다. `manuwright verify` 가 게이트 원장을 읽는다: 어떤 산출물의 마지막 기록이 PASS 가 아니거나 PASS 뒤에 파일이 바뀌면 `gates` FAIL 이다(전에는 게이트 7개가 FAIL 인 원고가 PASS 로 나왔다). draft 프로필은 섹션을 아직 안 쓴 논문도 검사하고(계획, 표) 빠진 섹션을 알려 준다. 계획 게이트(`drafts/draft_plan.md` 에 `critical-review --role verifier`)는 인용 Verifier 하나만 돌고, 모든 Verifier 에 아직 안 쓴 섹션·승인 기록·Step 0·이전 게이트 기록은 판정 사유가 아니라고 알린다. 형식이 맞지 않는 답은 `<모델>.unusable.md` 로 남는다. 게이트 해시는 계획서의 승인 체크를 무시해, 게이트 뒤에 승인해도 낡은 기록이 되지 않는다. 새 명령 `manuwright build --draft`(공저자 회람용 미리보기, `_DRAFT_` 파일, 제출본 아님)와 `manuwright target --journal <id>`. `manuwright bind` 가 `평균 (SD)` 칸의 숫자를 각각 묶는다. 체크리스트 항목에 FAIL·BLOCKED 를 적을 수 있다(무효가 아니라 미충족으로 표시). `abbreviations`·`crossrefs` 가 폴더를 받고 구조화 초록 머리말을 약어로 보지 않는다. 용어 목록이 "equivalence trial", "non-inferiority trial", "equivalent" 를 일괄 금지하지 않는다. `manuwright init` 이 용어 목록과 게이트 원장 템플릿을 논문 폴더에 복사하고, 논문 폴더의 에이전트 규칙은 `python -m harness` 대신 `manuwright` 명령을 안내한다. 프롬프트 훅은 백그라운드 작업 알림에 반응하지 않는다.

### v1.11.13 (261209)

한 줄 설치가 어떤 AI 를 구독하는지 묻는다(1 Claude, 2 ChatGPT, 3 Google Gemini, 여러 개 가능, Enter = Claude, 그 밖의 답은 다시 묻는다). 고른 것만 설치하고(Claude Code, Codex, Antigravity `agy` 공식 설치 스크립트) VS Code 확장과 로그인 안내도 그것만 보여 준다. 업데이트·연결·점검도 고른 도구만 한다(`--only`). 그래서 컴퓨터에 남은 예전 에이전트가 설치를 멈추지 못한다. Codex 는 `~/.local` 에 설치하고, Windows 는 Claude Code 를 고르지 않으면 Git 을 건너뛴다. 독립 검토는 설정이 필요 없다: 검토자를 고르지 않으면 이 컴퓨터의 구독 CLI 중 글쓴 모델의 것이 아닌 것이 검토하고, 기본 모델은 Codex `gpt-6.2-sol`, Antigravity `gemini-4-neon-high` 이다. CLI 가 하나뿐이면 같은 CLI 의 두 번째 모델(`gpt-6.2-astra`, `gemini-4-carbon-high`)이 더해진다. 같은 회사 검토자는 `run.json` 에 표시된다. `critical-review --role verifier` 는 `verifier_prompt_templates.md` 의 네 게이트 Verifier 를 그 모델로 돌린다. Claude 가 쓰고 Codex 나 Antigravity 가 검증한다(Rule 9, `verification_protocol.md` §4, Draft 게이트만). 아무도 고르지 않은 검토자는 이름을 보여 주고 저자의 `--yes` 를 기다린다. `--writer` 로 글쓴 쪽을 알리고, 검토자의 회사는 모델 이름으로 판단한다. verifier 는 계획·분석 계획·근거·결과 CSV 없이는 시작하지 않고 프로젝트 규칙은 스스로 붙이며, 네 판정이 다 없는 답은 실패로 친다. Windows 에서는 검토 CLI 를 전체 경로(npm `.cmd`)로 부르고, Antigravity 는 프롬프트를 파일로 읽는다(명령줄 길이 제한). `check --setup` 은 VS Code 자체 확장 목록을 읽어 점검 대상 에이전트의 확장을 확인하고, Antigravity 라이브러리 등록은 켜져 있고 이 vault 를 가리킬 때만 연결로 본다.

### v1.11.12 (261209)

일부 도구가 이미 깔린 컴퓨터에서의 한 줄 설치. Node.js 가 18 보다 오래됐으면(RefWright 라이브러리 bridge 가 돌지 않음) 기존 것은 그대로 두고 새 버전을 따로 넣으며, MCP 등록은 그것을 먼저 쓴다(`manuwright obsidian connect`, RefWright 0.11.11 의 연결 버튼). 설치 도우미보다 더 새 ManuWright 는 낮추지 않고 그대로 둔다.

### v1.11.11 (261208)

처음 쓰는 사람을 위한 한 줄 설치. `install/install.sh`(macOS, 빈 홈 폴더에서 처음부터 끝까지 시험함)와 `install/install.ps1`(Windows, 아직 실제 PC 에서 실행하지 않음)이 uv, Node.js, Claude Code, ManuWright, VS Code 와 Claude Code 확장, Obsidian 과 RefWright(새 라이브러리 vault, MCP 켬)를 설치해 연결하고 첫 논문 폴더를 VS Code 로 연다. macOS 는 관리자 암호가 필요 없고 다시 실행해도 안전하다. 엔진: `obsidian install --new-vault PATH --email ADDR`. MCP bridge 파일이 생기기 전에도 플러그인을 인식한다. 등록에 `node` 절대 경로를 쓰고 예전 등록은 고쳐 다시 한다. 플러그인 파일을 릴리스 직접 링크에서 받는다(GitHub API 횟수 제한 없음). `check --setup` 추가. 로그인 셸 없이 시작한 에이전트에서도 hook 이 `manuwright` 를 찾는다.

### v1.11.10 (261208)

수정: 릴리스 직후 `manuwright update`. v1.11.9 의 `--refresh-package manuwright` 로는 부족했다(PyPI 의 패키지 색인이 JSON API 보다 몇 분 늦을 수 있다). 이제 uv 를 `--refresh` 로 실행하고, 그래도 PyPI 설치가 실패하면 같은 릴리스를 git 태그에서 설치한다.

### v1.11.9 (261208)

워크샵 리허설에서 찾은 추가 수정.

- 답변서를 가린 재검토: 이미 원고에 있는 문장을 가리키는 답변("Results에 이미 보고함, 수정 없음")도 통과할 수 있다. 패킷의 `original/` 에 이번 수정에서 바뀌지 않은 섹션도 들어가고, 근거를 `original/05_results.md: "..."` 로 인용할 수 있다. 수정본이 있는 섹션은 지금처럼 `revised/` 에서 인용해야 한다.
- 릴리스 직후 `manuwright update` 가 "no version of manuwright==X.Y.Z" 로 실패하지 않는다. uv 가 manuwright 의 패키지 색인 캐시를 새로 읽는다.

### v1.11.8 (261208)

워크샵 실습 논문을 `init` 부터 revision 까지 리허설하며 찾은 수정.

- `manuwright init` 으로 만든 논문에서 `verify --profile draft` 가 "No such file or directory: review/result_bindings.json" 으로 BLOCKED 되지 않는다. `manuwright bind --write` 로 파일을 만들기 전까지 `result_bindings` 는 draft 프로필에서 NOT_APPLICABLE, 나머지 프로필에서 BLOCKED 이고 그 명령을 알려 준다.
- `manuwright abstract <본문>` 이 엔진 폴더의 파일이 아니라 논문의 초록(project.json 의 `abstract`, 없으면 `drafts/02_abstract.md`)을 검사한다.
- `manuwright abbreviations` 가 `[EVID:id]` 태그의 `EVID` 를 정의 안 된 약어로 보고하지 않는다.
- `manuwright disclose` 가 AI 사용 기록에 `disclosure` 가 아직 없어도 제안문을 보여 준다(제안문이 그 칸을 채우는 것이므로). `--check` 는 그런 기록을 여전히 실패로 본다.
- Codex 에서 "hook returned invalid user prompt submit JSON output" 이 더 나오지 않는다. 프롬프트마다 붙는 학술 모드 안내가 `[` 대신 일반 글자로 시작한다.

### v1.11.7 (261207)

수정: 새 논문 폴더에서 `manuwright status` 가 BLOCKED("declared artifacts are missing")로 끝나지 않는다. 아직 쓰지 않은 섹션을 `missing_artifacts` 로 보여 주고, 빠진 파일이 없을 때만 의존 파일 해시를 낸다. `verify`·`packet`·`build` 는 여전히 쓰지 않은 섹션이 있는 manifest 를 거부한다. Obsidian 플러그인을 현재 이름 RefWright 로 부른다(`--help`, `obsidian` 메시지, 매뉴얼, harness guide, README; README 에는 옛 이름 Academic Paper Citation Manager 를 병기).

### v1.11.6 (261207)

문서: `docs/harness_guide.md` 의 버전별 기록 문단을 주제별 현재 규칙 "Rules the checks apply"(경로·링크, 계획 우선 훅, 계획·승인, 숫자, 결과 연결, 인용, 수정 주장, 게이트 원장, 블라인드 리뷰, state, 빌드, 문체 도구, 라이브러리, 릴리스)로 바꾸고 섹션 제목에서 버전 번호를 뺐다. `CLAUDE.md` 에 문서 안내표와 엔진 작업 규칙을 넣었다. `docs/workflow_reference.md` 폴더 구조에 매뉴얼과 harness guide 를 추가했다.

### v1.11.5 (261207)

문서: 사용자 매뉴얼(영·한) 8절에 단독 검사(`crossrefs`, `abbreviations`, `abstract`, `coverage`, `response-coverage`, `extract-claims`, `evidence-table`)를 정리하고, 문제 해결 표에 "passes through a link; use the file itself" 메시지의 뜻과 해결법을 추가했다.

### v1.11.4 (261207)

v1.10.16~v1.11.3 클라우드 리뷰 수정.

- 계획 우선 훅: project.json·WORKFLOW.md 가 없는 논문도 상위 폴더나 `drafts/` 에서 연 세션에서 계속 막는다(`data/`·`drafts/` 를 가진 폴더를 논문으로 본다). `00_cover_letter.md` 와 날짜 메모(`20240501_meeting.md`)는 섹션이 아니다.
- 게이트: 빈 줄로만 나눈 블록이 `phase` 중복으로 FAIL 하지 않는다. 답변서를 `artifact:` 로만 적은 수정 게이트가 `revision_claims` 교차 검증을 다시 통과한다.
- `manuwright bind` 가 `source.file` 을 `./results/x.csv` 나 `\` 로 적은 수기 연결을 유지한다.
- 논문 폴더를 옮기거나 이름을 바꿔도 분석 환경을 그대로 쓴다(기록된 폴더에 다른 논문이 있을 때만 거부).
- 계획서: 한국어 템플릿 안내문은 글자 그대로만 찾는다. `[주요 비교: A vs B]` 같은 완성된 괄호 내용은 미완성이 아니다.
- `revision-claims` 는 논문 밖이나 링크 뒤의 섹션을 traceback 대신 FAIL 로 보고한다. 보조 import 가 호출마다 `sys.path` 를 늘리지 않는다. `revision_numbers` 를 하나로 합쳤다.

### v1.11.3 (261206)

경로 통합 2단계. 이제부터 규칙: 논문(또는 라이브러리) 안에서 도구가 쓰거나 검사하는 경로에 링크가 있으면 경우마다 따라가지 않고 "실제 파일을 두세요"로 거부한다.

- `manuwright init`은 링크를 거쳐 쓰지 않는다(깨진 `drafts/draft_plan.md` 링크가 논문 밖에 파일을 만들지 않는다). `manuwright env`는 링크된 `data/`를 거쳐 `requirements.txt`·`environment.lock.txt`를 쓰지 않는다.
- 라이브러리: Word 템플릿을 링크된 `templates/`로 복사하지 않는다. `library writing add|import`는 라이브러리 안의 링크를 거쳐 쓰지 않고 링크된 원본 파일은 건너뛴다. 새 논문은 링크된 `Style/terminology.md`를 등록하지 않는다.
- Obsidian 가져오기는 링크된 노트를 건너뛴다. `check_style`은 논문 안에서만(`Drafts/` 포함) `style_spec.md`를 찾는다. 라이브러리 동기화는 논문 안의 파일일 때만 semantic review·signoff 기록으로 본다.
- `compile_response_docx.py`는 엔진 폴더가 아니라 그 논문의 `output/[paper2/]revision/REVn/`에 쓴다. `build`는 `Revision/rev1/`에서도 `_REVn_`을 붙인다. `track-changes --project custom.json`은 그 매니페스트를 읽는다.
- `init`은 링크로 이어진 시스템 폴더(macOS `/etc` -> `/private/etc`)도 알아본다. 폴더를 검사하는 lint·학술 문체·주장 강도 검사는 `.MD` 파일도 읽는다.

### v1.11.2 (261206)

v1.11.1에 대한 Codex Sol 6.2, Gemini 4 Neon 재리뷰 지적을 고쳤다.

- 경로: 링크·파일·없는 폴더 뒤의 `..`(`a/link/../x.md`)는 어디서나 링크로 본다(경로, 매니페스트, 게이트 원장, 선언된 계획, `section:`). Python 3.13 이상에서도 링크 루프는 오류다. 작업 폴더의 `..`를 보존한다. macOS에서 대소문자가 다른 논문 폴더도 같은 논문이다. Windows 정션은 파일 열거뿐 아니라 모든 검사에서 링크다.
- 개정: 회차 없는 답변서는 최신 회차를 본다. `section:`의 파일명은 답변서의 회차 폴더에서 먼저 찾는다. `drafts/paper2/revision/`의 답변서는 `drafts/paper2/`를 쓴다. 상대 `section:`은 논문 위로 올라가지 않는다. 링크를 거친 섹션 경로는 거부한다. 개정 검사, `revision_scope`, 스냅샷은 링크된 drafts·revision 폴더를 검사 전에 풀지 않는다. 게이트의 `revision_claims` 재검증도 `Drafts/`를 찾는다.
- 스냅샷: 개정 검사가 읽는 모든 drafts 폴더(현재 회차, 하위 논문 포함)의 모든 개정 폴더를 해시하므로, 새 개정 섹션이 생기면 이전 리뷰가 stale이 된다.
- 매니페스트: `\`로 적거나 링크를 거친 그림도 출처 파일 자리를 상태 파일로 쓸 수 없다.
- 계획: `approve`와 `record-approval`은 링크이거나 링크를 거친 계획을 거부한다. 계획 우선 훅은 `manuwright run`처럼 논문 바로 아래 `data/`의 스크립트만 막는다. `manuwright run`과 게이트 검사는 링크 루프에서 멈추지 않고 오류로 보고한다.
- 블라인드 재검토: 재생성이 실패해도(UTF-8이 아닌 파일) 이전 패킷이 그대로 남는다. `check`는 링크된 패킷 폴더를 거부한다.
- 편집 lint는 링크된 섹션을 적힌 섹션과 논문으로 읽는다. `journal fit`은 `\` 경로를 읽고 링크된 `drafts/`의 표를 세지 않는다.

### v1.11.1 (261206)

v1.11.0에 대한 Codex Sol 6.2, Gemini 4 Neon 리뷰 지적을 고쳤다.

- 설치본에서 `manuwright init --refresh-rules`가 `No module named 'harness'`로 멈추던 문제를 고쳤다.
- 경로: 링크 뒤의 `..`를 운영체제와 같은 방식으로 따라간다(계획 우선 훅, `manuwright run`, 바인딩, 블라인드 패킷이 이를 놓칠 수 있었다). 적힌 것과 다른 곳으로 가는 `..`가 든 매니페스트 경로는 오류다. 링크 루프는 오류다. 논문 폴더 자체의 별칭은 논문으로 본다. 적힌 경로의 `C:/`, `//server/share/`를 보존한다. 대소문자만 다른 중복과 링크된 drafts 폴더는 개정 파일에서 오류다. 내용이 같은 `.bak`은 다시 쓰지 않고 그대로 둔다. Windows 정션도 링크처럼 건너뛴다.
- 계획: 훅과 `manuwright run`이 같은 계획 규칙을 쓴다. 이름을 바꾼 매니페스트 계획이 논문 자체 스크립트에서 `data/analysis_plan.md`를 대신한다. `data/paper2/data/x.py`는 paper2의 계획을 쓴다. project.json이 없으면 작업 폴더가 논문 범위다. 링크를 거친 계획이나 계획 폴더는 둘 다 거부한다. `\`로 적은 계획 이름도 읽는다.
- strict 문체 모드와 편집 lint는 링크의 실제 대상과 논문 자체의 `drafts/`만 판정한다.
- 개정: `drafts/revision/`의 답변서는 `drafts/`를 기준으로 본다. 회차가 붙은 파일을 답변서 옆의 옛 사본보다 먼저 쓴다. `section:` 경로는 `\`와 대소문자를 받고 링크는 거부한다. 개정된 그림도 답변서가 필요하다. 회차 없는 답변서는 모든 개정 폴더를 스냅샷에 넣는다.
- 매니페스트: 상태 파일은 참고문헌 메타데이터나 그림 출처 기록이 쓰일 자리에 둘 수 없다. 링크된 폴더 뒤의 파일은 두 이름으로 기록한다. `harness packet`은 선언된 링크를 누락 소스로 표시하지 않는다.
- 블라인드 재검토: 모든 입력을 읽은 뒤에야 지운다. 이전 패킷이 만든 파일만 지운다. `check`는 링크나 링크된 `packet.json`을 멈추지 않고 FAIL로 보고한다.

### v1.11.0 (261206)

v1.10.19 코드 전체를 대상으로 한 경로 감사(Codex Sol 6.2, Gemini 4 Neon) 후 모든 경로 규칙을 모듈 하나로 모았다. 그동안 네 번의 리뷰에서 같은 규칙의 여러 복사본마다 비슷한 버그가 계속 새로 나왔다.

- 새 `harness/paths.py`: 훅, 하네스, 검사기, CLI가 함께 쓴다. 적힌 경로를 한 가지 표기로 맞추고, 요청한 위치와 실제 위치를 둘 다 구하고, 논문 폴더 아래 위치를 대소문자와 관계없이 판정한다. 파일은 경로 중간에 링크 없이 논문 안에 있어야 한다. 개정 폴더와 섹션 파일은 대소문자와 관계없이 찾고, 링크면 오류다. 확장자는 대소문자와 관계없이 일반 파일만 고른다. 백업은 링크를 따라가지 않는다.
- 계획 우선 훅과 `manuwright run`: 적힌 경로와 실제 경로를 모두 판정한다(drafts/나 다른 논문 스크립트로 가는 링크). 논문 폴더 아래 폴더만 본다(`~/data/` 아래 논문은 data/가 아니다). `Drafts/`, `DATA/`, `.MD`도 인식한다. `run`은 훅처럼 스크립트 옆의 계획을 쓴다.
- 개정: 개정 산출물을 선언 경로와 실제 경로로 판정한다(`./`, 링크, 대소문자). 하위 논문 파일은 그 논문 폴더와 비교한다. 논문 위쪽의 drafts·revision 폴더는 무시한다. 회차 없는 답변서는 디스크의 최신 개정과 비교한다.
- 스냅샷 키는 모든 운영체제에서 `/`를 쓴다(Windows에서 이전에 기록한 리뷰는 한 번 낡은 것으로 판정된다). `.CSV`/`.MD`를 포함하고, 선언된 링크는 두 이름을 모두 기록한다. 상태 파일은 어떤 입력과도 겹칠 수 없다.
- 계획, 승인 영수증, 참고문헌 메타데이터, 그림 출처 기록은 링크로 읽지 않는다. `abstract` 검사는 검증된 매니페스트의 `numeric_allow`를 쓴다. `numeric_allow`와 게이트 원장은 `\`와 `..` 표기를 받는다. 바인딩은 경로 중간의 링크도 거부한다.
- 블라인드 재검토: 패킷 안의 링크를 거부하고, 이전 답변서를 원문 기준으로 쓰지 않으며, 자기가 만들지 않은 폴더는 지우지 않는다. `/tmp`와 `/private/tmp` 표기를 같은 폴더로 본다.
- 쓰기: `.bak` 파일(바인딩, 저널 목록)은 링크를 따라가지 않는다. `style edits --apply`는 링크된 라이브러리 용어집에 쓰지 않는다. `journal fit`은 링크된 섹션을 외부 리뷰어 패킷에 넣지 않는다.

### v1.10.19 (261206)

v1.10.18 변경분의 네 번째 리뷰(Codex Sol 6.2, Gemini 4 Neon)에서 나온 문제를 고쳤다.

- `manuwright run`: 링크된 폴더를 거쳐 부른 스크립트는 요청한 경로의 계획과 실제 파일의 계획을 모두 확인한다.
- 개정 검사: 링크된 `revision`/`REV<n>` 폴더는 쓰지 않는다. 확장자 없이 적은 섹션도 대소문자가 다른 폴더에서 찾는다. 논문 위쪽에 있는 revision/REVn 폴더는 개정 폴더로 치지 않는다. `**강조**`가 든 인용문은 강조 기호를 빼고 비교한다. `revision_scope`는 하위 논문의 최초 초안을 그 논문의 개정 폴더와 비교한다. 스냅샷은 논문 안 경로로 키를 만들고 링크가 가리키는 파일도 기록한다.
- 수치: 검출한계 셀도 본문과 같은 p 라벨 문법을 쓴다(`**P** for trend <0.05`).
- 블라인드 재검토는 입력이나 패킷 폴더로 가는 경로 중 어디에든 링크가 있으면 거부한다. 대문자 `.MD` 답변서도 누출을 검사한다.
- `manuwright approve`는 자신이 쓴 메모만 바꾸고 줄의 다른 문구는 둔다. 여러 줄 인용이 든 예전 메모는 영수증으로 찾는다.
- 계획: 인라인 코드 안의 인덱싱(`결과[변수]`)은 자리표시자가 아니다. Obsidian 인라인 저자 목록의 주석과 빈 항목을 처리한다. 링크된 라이브러리 폴더는 읽지 않는다. 문서: `response:` 줄 대신 `--verify-hash response=`를 주어도 게이트가 통과한다.

### v1.10.18 (261206)

v1.10.17 변경분의 세 번째 리뷰(Codex Sol 6.2, Gemini 4 Neon)에서 나온 문제를 고쳤다.

- `manuwright approve`: 저자의 말 원문은 계획이 아니라 영수증(`quote`)에 남긴다. 그래서 승인한 계획이 훅과 verify를 통과하고 다시 승인할 수도 있다. 승인 줄의 나머지 내용은 그대로 둔다.
- `manuwright run`: 링크와 링크가 가리키는 파일 양쪽의 계획을 모두 확인하고, 확인한 그 파일을 실행한다.
- 계획: 한글 바로 뒤에 붙은 자리표시자도 찾는다. 이중 백틱 인라인 코드를 코드로 읽는다.
- 수치: 셀의 `p for trend <0.05`를 검출한계로 본다. 28자리를 넘는 값이 float 반올림으로 통과하지 않는다.
- 개정 검사: `revision/REVn/` 밖에 있는 `..._REV2.md` 답변서도 논문 자신의 폴더를 쓴다. 약어는 대소문자와 관계없이 문장을 나누지 않는다("et al."은 대문자 앞에서만 문장을 끝낸다). 삭제는 `type: deletion`이 있어야 한다. 링크되었거나 대소문자가 다른 revision 폴더를 처리한다. 스냅샷 키는 실제 경로로 정규화한다. `revision_scope`는 논문마다 자기 폴더를 확인한다.
- 블라인드 재검토는 링크된 패킷 폴더를 거부하고, 링크된 이전 개정 폴더를 건너뛰며, 대소문자와 관계없이 파일을 짝짓는다. `library note`는 링크된 노트 파일을 출력하지 않는다. Obsidian의 따옴표 없는 인라인 저자 목록과 Type이 없는 Bookshelf 저자를 읽는다. 릴리스 워크플로는 태그를 읽지 못하면 작업을 멈춘다.

### v1.10.17 (261206)

v1.10.16 후속 수정의 재리뷰(Codex Sol 6.2, Gemini 4 Neon)에서 나온 문제를 고쳤다.

- `manuwright run`: 단일 논문 스크립트는 항상 매니페스트의 계획을 쓴다(`data/py/analysis_plan.md`가 대신하지 않는다). 링크된 스크립트는 놓인 위치로 판단하고, 논문 밖을 가리키면 거부한다.
- 수치: p값과 검출한계는 적힌 소수 그대로 비교한다. 15자리를 넘는 값은 float 반올림을 쓰지 않는다. `0%`는 0이 아닌 결과와 맞지 않는다. `<5 to 5`에서는 첫 5만 검출한계로 본다. 잘못된 셀 때문에 verify가 멈추지 않는다.
- 계획: 인라인 코드를 한 번에 읽어 코드 안의 `<!--`가 뒤를 가리지 않는다. `df['var']`와 각주는 자리표시자가 아니고 "after [N]명"은 자리표시자다. 다시 승인하면 이전 승인 문구를 바꾸고, 어떤 인용 문구든 받는다.
- 개정 검사: 삭제 자리 옆 문장은 삭제 주장(`type: deletion`)에서만 변경으로 본다. "et al." 같은 약어는 문장을 나누지 않는다. `revision/REVn/` 밖의 답변서는 개정 파일의 차수와 논문 폴더를 쓴다. 이전 개정 폴더는 대소문자와 관계없이 찾는다. 스냅샷은 각 주장이 비교하는 파일을 해시한다.
- 게이트: `response:` 없이 답변서 해시만 있으면 FAIL. 백업, 라이브러리 노트, 라이브러리 프로필 폴더, 블라인드 재검토 출력은 링크를 따라 쓰지 않는다. 블라인드 재검토는 섹션 파일을 대소문자와 관계없이 찾는다. Obsidian 인라인·단일 문자열 저자를 읽고, Bookshelf 챕터에 편집자를 저자로 넣지 않는다.
- 릴리스 워크플로: main 조회가 실패하면 릴리스를 건너뛰지 않고 작업을 실패시킨다. 옮겨진 태그는 새로 받는다.

### v1.10.16 (261206)

v1.10.15 독립 리뷰(Codex Astra 6.2, Gemini 4 Carbon)에서 나온 문제를 고쳤다.

- 계획과 승인: 훅·`manuwright approve`·verify가 같은 자리표시자 규칙을 쓴다. `[EVID:vargas_2020]` 때문에 완성된 계획이 막히지 않고, 템플릿의 대괄호 안내문과 빈 템플릿 표는 미작성으로 본다. 인라인 주석·코드 뒤의 체크는 승인이 아니고, `- []`는 미체크이며, `approve`는 열린 승인 줄을 모두 체크한다.
- 여러 논문 분석: `data/<논문>/` 아래 스크립트는 그 논문의 분석 계획이 있어야 한다(훅과 `manuwright run`). 분석 환경은 한 논문 폴더에만 속한다. 훅은 `1_x.md`, `10_x.md`, `main_results.md`, `manuscript.md`도 막는다.
- 매니페스트: 기본 `review/state.json`도 입력이 될 수 없다. `*_not_applicable`에는 사유를 글로 적어야 한다. 리뷰어 코멘트나 개정 파일이 있으면 `response`와 `comments`가 둘 다 필요하다. 엔진 버전 핀은 자릿수를 맞춰 비교한다.
- 수치: 검출한계 셀(`<0.1`, `<5`)은 정확한 값을 뒷받침하지 않는다. 값은 인쇄된 소수로 비교한다. 0으로 반올림되거나 1 미만 값이 정수 건수로 맞춰지지 않는다. 아주 크거나 작은 값으로 verify가 죽지 않는다. `P for trend`, `p_trend`, 짧은 `|-|-|` 표 구분선을 인식한다.
- 개정: HTML 주석 안에 숨긴 변경은 개정이 아니다. 주장한 변경은 새로 추가되거나 바뀐 문장 안에 있어야 한다. 소문자 `[change]` 블록과 HTML 주석은 답변서 DOCX에 들어가지 않는다.
- 블라인드 재검토: 원고를 판정한 블라인드 판정은 인용한 근거가 필요하다. 번호 없는 섹션도 패킷에 들어간다. 바뀐 패킷을 다시 만들면 이전 판정은 따로 옮겨진다. 링크는 복사하지 않는다.
- 게이트: 한 블록에 같은 키가 두 번 있으면 FAIL. 원장에 적힌 논문 폴더 밖 경로는 해시 계산 없이 거부한다. `revision_claims`는 답변서에 묶여서 Phase 8 템플릿 명령이 통과한다.
- 제출 검사: 인라인 코드, AI 사용 고지문, 변경 추적 빌드의 표를 서명 전에 찾는다.
- 개인정보: 라이브러리 동기화와 규칙 갱신은 심볼릭 링크를 따라 쓰거나 읽지 않는다. 새 논문의 `.gitignore`가 저자 프로필, 비공개 문체 파일, 환자 데이터, `.env`를 git 밖에 둔다. 에이전트 규칙에도 적었다.
- 작은 수정: 참고문헌 페이지(`1-10`, `1-105`), 페이지 없는 Springer 참고문헌, DOI 접두사 중복, 교차참조 범위 순서와 긴 보충자료 표기, `style preserve`의 지수·부등호·복수형 표기, 구두점 없는 학습 규칙, `--project=PATH`, 값 없는 `--only`/`--to`, Obsidian 문자열 저자, PubMed Bookshelf 기록, 주석을 건너뛰는 주장 추출, 분석 계획 템플릿의 결측치 섹션.
- 릴리스 워크플로: main이 가리키는 커밋만 태그한다(한 번에 하나씩). 배포 파일은 PyPI 토큰이 없는 작업에서 빌드한다.
- 이 변경의 코드 리뷰(Codex Sol 6.2, Gemini 4 Neon) 반영: 인라인 코드 안의 템플릿 안내문도 자리표시자로 보고 `record-approval`도 거부한다. `approve`는 승인 줄에서 열린 주석을 보존한다. `manuwright run`은 스크립트가 속한 논문의 계획을 쓰고 논문 폴더 기준으로 찾는다. 수치는 셀에 적힌 그대로 비교하고, `<=`와 `<`를 구분하며, `0.00`과 `1%`를 받아들인다. 문장 삭제와 따옴표로 묶은 여러 문장 인용이 통과하고, 인용이 없으면 expected_terms 모두가 바뀐 문장에 있어야 한다. `revision/REVn/` 밖의 답변서는 직전 개정본과 비교한다. 블라인드 재검토는 입력이 든 폴더를 지우지 않는다. 게이트는 기록된 답변서 해시를 확인한다. AI 고지문도 변경 추적 검사를 거친다. 심볼릭 링크 처리, Bookshelf 연도, Obsidian 문자열 저자를 보완하고 릴리스 워크플로 권한을 줄였다.

### v1.10.15 (261126)

- `verify --profile submission` 에 `docx_build` 검사를 추가했다. Word 스타일, 섹션·표·보충자료 안의 코드·수식·이미지와 칸 수가 맞지 않는 표, 번호 없는 표·그림 파일 이름을 서명 전에 잡으므로, 제출 검사를 통과한 뒤 `manuwright build` 가 멈추지 않는다.
- 릴리스 워크플로: PyPI 작업만 실패한 뒤 다시 돌리면 다시 배포한다(PyPI 에 이미 있는 파일은 건너뛴다).

### v1.10.14 (261126)

v1.10.9–v1.10.13 코드리뷰와 두 번째 독립 리뷰(Gemini 4 Carbon)에서 나온 수정.

- 숫자: 연도 크기의 정수는 날짜 문맥이 아니면 숫자로 검사한다. "Total enrollment was 2024.", "| Total | 2024 |", "2024 MRI-confirmed patients", "In Korea, 2024 patients", "in 2019 patients" 는 검사하고, "in 2018–2022", "a 2020 meta-analysis", "Smith et al., 2020", "Smith (2020)", "the 2016 WHO classification", "2021/03/12" 는 제외한다. 숫자 앞의 단독 en dash("–2.5")는 빼기 기호다. "Tables 1 and 2", "Figures 1–3" 은 구조다. "*p value* < 0.05", "Adjusted *P* value", "P for trend" 는 p 값이다.
- 계획 승인: 판정 규칙을 하나로 통일. HTML 주석(닫히지 않은 것 포함), ``` 또는 ~~~ 코드 블록, 인라인 코드 안의 체크는 승인이 아니고, 체크 안 된 승인 줄이 함께 있어도 승인이 아니다. `[ x ]` 는 훅·verify·approve 모두에서 인정한다. `manuwright approve` 는 주석 안의 예시 체크박스를 건드리지 않는다. `manuwright run` 은 이름을 바꾼 분석 계획도 분석 계획으로 검사한다.
- plan-first 훅: `data/` 아래 깊이와 상관없이 스크립트와 R Markdown·Quarto 파일을 검사하고, `data/` 까지 올라가며 가장 가까운 승인된 분석 계획을 쓴다. 섹션 이름 그대로인 파일(`drafts/results.md`)만 막고 `drafts/table_2_results.md`, `drafts/discussion_notes.md` 는 막지 않으며, 논문 위쪽의 drafts 폴더는 무시한다. strict 문체 검사와 lint 훅이 `..` 경로를 바르게 읽는다. Codex 세션에서는 템플릿 저장소에서도 세션·프롬프트·서브에이전트 훅이 돈다.
- `state` 는 리뷰 영수증, 승인 영수증, dependency, review source 가 될 수 없다(verify 가 덮어썼다).
- 수정 주장 검사: 여러 논문 구조에서 프로젝트 기준 섹션 경로를 찾고, verify 와 gate 가 논문의 drafts 폴더를 넘기며, drafts/ 가 없는 논문도 밖의 파일을 읽지 못한다.
- 빌드: 출력 이름 충돌을 프로젝트를 읽을 때(검토 전) 잡는다. 주석 처리한 인용은 검사도 번호 매기기도 하지 않는다(인쇄된 참고문헌 번호가 밀렸다). "(EVID:id)" 는 형식 오류로 실패한다. 답변서 참고문헌은 [CHANGE] 블록을 제외한다.
- 교차 참조: "As shown in Table 1, 12 patients", "In Figure 2, 30-day mortality" 는 Table 1, Figure 2 만 인용한다. "Extended Data", "Supplemental Digital Content" 는 보충자료로 본다.
- 답변 커버리지: Markdown 제목("# Reviewer 1", "### Comment 2")으로 쓴 답변서를 항목별로 읽는다.
- 게이트: `round` 는 1 이상이어야 하고, `artifact:` 없이 기록된 artifact 해시는 실패한다. 블라인드 재심사: anchor 인용은 revised/ 안에 있어야 하고, 올라간 판정에는 확인 가능한 인용이 필요하며, 인용 대조 때 강조 표시는 무시하고, `--revised .` 도 이전 revision 을 겹친다.
- `manuwright update` 는 PyPI 에서 최신 릴리스를 찾고(git 선택 사항), 버전 자리에 옵션이 오면(`--to --no-agents`) 거부한다. `manuwright bind` 는 검증기와 같은 CSV 심볼릭 링크·중복 열·인쇄 기호 규칙을 쓴다.
- `style preserve` 는 "1,250" 을 한 숫자로, "<=", ">=" 를 비교 기호로 읽고, 여러 줄 HTML 주석은 문장으로 검사하지 않는다. 문단 흐름은 한 문장짜리 목적·결론 문단을 살리고, 제목·주석·코드를 먼저 지우며, "is a" 를 배경 단서로 보지 않는다. `style flow` 는 drafts/ 에서 실행해도 논문의 학습 스타일을 찾는다. `engine_api` 는 엔진 harness 를 현재 폴더보다 먼저 불러오고, 취소된 수동 릴리스는 배포하지 않는다.

### v1.10.13 (261126)

- `manuwright gate --max-round` 는 1 이상만 받는다. `--max-round 0` 은 Rule 9 의 수정 횟수 제한을 조용히 꺼서 `round: 5` 도 통과했다. 이제 사용법 오류(exit 2)로 멈춘다.

### v1.10.12 (261126)

단어뿐 아니라 내 논문의 논리 구조도 배운다.

- `manuwright style learn` 이 섹션별로 코퍼스의 문단 역할 순서(서론: 배경, 공백, 목적. 방법: 설계, 대상, 중재, 결과변수, 통계. 결과: 대상, 일차, 이차, 하위군, 안전성. 고찰: 주요 결과, 비교, 기전, 강점, 한계, 의의, 결론)와 그 순서를 지킨 논문 수를 기록한다. 섹션 카드에 문장 길이·표현·본보기 문단과 함께 나온다.
- `manuwright style flow <file>` 은 원고의 문단 역할을 보여 주고, 빠진 역할과 배운 순서(배운 코퍼스가 없으면 기본 순서)와 어긋난 쌍을 알려 준다. 단어 단서로 판단하는 조언이며 게이트에는 쓰지 않는다.

### v1.10.11 (261126)

독립 리뷰의 나머지 지적 사항.

- 수정 주장 검사: drafts 폴더를 가장 안쪽 `revision/REV<n>/` 에서 찾고, 없으면 현재 폴더의 `drafts/` 를 쓴다. 엔진의 템플릿 원고를 기준으로 삼지 않고, 논문 밖의 섹션 파일은 읽지 않는다.
- 게이트 기록: 기록된 artifact 해시를 `--verify-hash` 없이도 항상 확인한다. `round` 가 숫자가 아니면 실패하고, 숫자 live 재검사는 results 폴더가 있어야 한다.
- 빌드: 출력 이름이 같은 두 파일(`supp_table_1.md` 와 `supplementary_table_1.md`)이 있으면 하나가 덮이지 않고 빌드가 멈춘다. 제출 참고문헌 검사가 답변서도 보므로 PASS 뒤에 빌드가 실패하지 않는다.
- 교차 참조: "Supplementary Table 2" 를 본문 Table 2 로 보지 않는다. "Table 2-1" 은 두 번호를 모두 세고, 지나치게 큰 범위는 잘라 본다.
- `style preserve`: 숫자·인용은 같은데 순서가 바뀌면(군별 값 뒤바뀜) 검토 대상으로 알린다(exit 1).
- 블라인드 재심사: packet 에 수정된 표·보충자료를 넣고, REV2 는 REV1 본문과 비교한다. PARTIALLY→FULLY 도 `final_anchor` 가 필요하고, 인용한 anchor 문장은 그 수정 파일에 있어야 한다.
- binding 은 CSV·원고를 한 번씩만 읽고, CSV 열 이름이 중복되면 거부한다.
- `manuwright update` 는 PyPI 에 그 버전이 있으면 PyPI(`manuwright==X.Y.Z`)에서 설치하므로 git 이 필요 없다. git 태그는 대체 경로로 남는다.
- 릴리스 워크플로: 수동 PyPI 실행은 그 버전의 vX.Y.Z 태그만 받고, 릴리스 단계가 실패한 뒤 다시 돌리면 같은 커밋의 릴리스를 마무리하며, 태그 작업이 실패하면 배포하지 않는다.
- 세션 시작 라이브러리 동기화는 검토·서명 기록이 있는 논문에는 가져오지 않는다(기록이 stale 이 된다).
- lint 훅이 Codex 패치의 모든 파일을 본다. `lint` 는 여러 줄 HTML 주석·코드 블록을 건너뛰고 project.json 이 지정한 용어집을 쓴다. 답변 커버리지 검사가 Markdown 제목("# Reviewer 1")을 읽는다. 값이 빠진 옵션(`update --to`)은 사용법을 보여 준다. `style --help` 가 모든 하위 명령을 보여 준다.
- 훅 실행기: macOS/Linux 는 python3 우선(py 는 Windows 에서만). `claude -p` 리뷰는 논문 폴더가 아닌 빈 폴더에서 돈다. Obsidian citekey 는 올바른 Evidence ID 로 바뀌고 references 폴더는 vault 안으로 제한된다.

### v1.10.10 (261126)

경로나 표기로 plan-first 와 승인 기록을 우회하던 길을 막음 (독립 리뷰 2부).

- plan-first 훅: 번호 없는 섹션 파일(`drafts/results.md`), `..` 경로(`drafts/revision/../05_results.md`), R 스크립트, 노트북, `data/` 바로 아래 스크립트도 승인된 계획이 있어야 한다. 논문 위쪽 폴더 이름이 `revision` 이어도 더는 예외가 아니며 `drafts/.../revision/` 만 예외다. HTML 주석이나 코드 블록 안의 체크된 승인 줄은 승인이 아니다.
- `manuwright run` 은 분석 계획이 완성·승인되기 전에는 분석 스크립트를 실행하지 않는다(훅과 같은 검사).
- 템플릿 저장소에서 설치된 훅이 모든 이벤트를 건너뛰어 Codex `apply_patch` 가 검사되지 않았다. 이제 템플릿의 Claude 훅이 처리하는 Write/Edit/MultiEdit 만 건너뛴다.
- 설치된 `manuwright verify` 는 논문 폴더 안의 `harness/` 폴더가 아니라 항상 엔진의 harness 를 불러온다.
- `paper_id` 는 경로 구분자가 없는 이름이어야 한다. 절대경로나 `..` 로 `~/.manuwright/envs/` 밖의 Python 을 고를 수 없다.
- 결과 binding 은 results 폴더 안의 일반 CSV 를 가리켜야 한다. results/ 밖을 가리키는 심볼릭 링크 CSV 는 숫자 출처가 아니다.
- 원고 등 입력 파일과 같은 `state` 경로는 거부한다(verify 가 덮어썼다).
- 검토자·승인자·결정 근거가 공백이거나 문자열이 아니면 실패한다.
- `journal fit` 은 논문 폴더 밖을 가리키는 project.json 경로를 읽지 않는다(리뷰 묶음으로 나갈 수 있었다).
- Codex 아이콘이 PyPI wheel·sdist 에 포함된다.

### v1.10.9 (261126)

틀린 원고가 통과할 수 있던 검사 수정 (독립 리뷰 두 건에서 발견).

- 숫자: 인쇄용 빼기 기호(−)와 ≤/≥ 를 인식한다. "−2.5" 가 2.5 와 맞지 않고, "p ≤ 2.5" 는 p 값으로 읽는다. "P value <", "*p*-value <", 표 머리글 "*P*-value" 도 p 값으로 보므로 CSV 의 p = 0.054 가 "P value < 0.05" 를 뒷받침하지 못한다.
- 숫자: "Table 1", "Figure 2" 로 시작하는 줄의 다른 숫자도 검사한다("Table 1 summarizes 876 patients"). 연도 크기 정수는 날짜 문맥에서만 연도다. "We enrolled 2024 patients", "2,048 patients", "n = 2019" 는 검사하고, "in 2019 at", "between 2015 and 2020", "the 2019 guideline" 은 제외한다. 슬래시 날짜는 네 자리 연도가 있어야 하므로 "15/28/12" 는 숫자로 검사한다. 검사 대상 숫자가 늘었으므로 기존 binding 은 `manuwright bind` 를 다시 돌려야 할 수 있다.
- 인용: "[evid:x]", "[EVID :x]", 줄 안에서 닫히지 않은 태그("[EVID:x."), 줄바꿈으로 끊긴 태그를 인용 0건으로 세지 않고 형식 오류로 실패 처리한다.
- 게이트 기록: status PASS 인데 기록된 check 중 PASS·N/A 가 아닌 것이 있으면, 명령이 어떤 check 를 지정했든 실패한다.
- `manuwright <명령> --help` 는 init, update, env, run, setup, agents, config 등 내장 명령에서 사용법만 출력하고 끝난다(init --help 가 "--help" 폴더를 만들고, update --help 가 업데이트를 실행했다). `verify --help` 등은 논문 폴더 없이도 동작한다.

### v1.10.8 (261107)

PyPI 페이지.

- PyPI 프로젝트 페이지에 저자, 키워드, 분류, 저장소·매뉴얼·변경 기록·이슈 링크가 나온다.
- README 의 상대 링크와 이미지가 PyPI 에서는 GitHub 를 가리킨다(빌드할 때 hatch-fancy-pypi-readme 로 바꾸며, README 파일 자체는 그대로).

### v1.10.7 (261107)

PyPI 설치.

- ManuWright 가 PyPI 에 올라갔다: `uv tool install manuwright` 또는 `pip install manuwright`. README 와 매뉴얼의 첫 설치 줄을 이것으로 바꿨다. 특정 git 태그로 설치하는 방법도 그대로 된다. `manuwright update` 는 어느 쪽으로 설치했든 최신 릴리스 태그를 설치한다.
- 릴리스 워크플로가 새 릴리스마다 PyPI 에도 올린다(배포 액션 v1.14.3, metadata 2.5 지원).

### v1.10.6 (261107)

목록 등록 준비.

- 릴리스 워크플로에 PyPI 배포를 선택 기능으로 추가했다(trusted publishing, 토큰 저장 없음). 소유자가 pypi.org 에 pending publisher 를 등록하고 저장소 변수 `PYPI_PUBLISH` 를 켤 때까지는 동작하지 않는다. `manuwright update` 는 계속 git 태그에서 설치한다.
- GitHub Actions 를 커밋 SHA 로 고정하고, tests 워크플로는 읽기 권한만 쓴다.
- 비공개 취약점 신고를 안내하는 `SECURITY.md`, 테스트 의존성을 고정한 `requirements-lock.txt` 추가.

### v1.10.5 (261107)

라이선스와 인용 파일.

- CC BY 4.0 전문을 담은 `LICENSE` 추가(README 에는 이미 적혀 있었다). 패키지 정보에도 `CC-BY-4.0` 을 적었다.
- `CITATION.cff` 추가: GitHub 에 "Cite this repository" 가 나오고, Zenodo 같은 보관소가 저자와 제목을 가져간다.
- 검색용 저장소 태그 추가. Gemini CLI 확장 갤러리용 `gemini-cli-extension` 포함.

### v1.10.4 (261104)

AI 사용 고지. Elsevier 생성형 AI 정책(2026년 6월, Lancet 출판사)과 ICMJE 를 따라 Codex(gpt-6.1-sol)와 설계·검토.

- `manuwright disclose` 는 `ai_usage` 기록으로 저자가 검토할 문구를 제안한다: 고지문(Elsevier 양식), 연구에 쓴 AI 마다 Methods 문장, AI 도움을 받은 설명용 그림마다 캡션 문구. 아무것도 쓰지 않는다. `--check` 는 기록 구조, 프롬프트 기록 경로, 그림 경로를 검사한다.
- `ai_usage` 도구 항목에 `use`(writing, references, research, figure, grammar), `purpose`, `version`, `developer`, `prompts`, `figures` 를 적을 수 있다. 기존 기록도 그대로 통과한다. 문법 교정만 썼다면 고지문이 없어도 되고, `used: false` 인데 도구나 고지문이 있으면 실패한다. 프롬프트 기록은 `dependencies` 에 올려야 하며 빌드에는 넣지 않고, 검토 패킷에는 `review_sources` 로 고를 때만 들어간다.
- 빌드에서 고지문을 참고문헌 뒤가 아니라 바로 앞에 "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process" 제목으로 넣는다.
- 매뉴얼 v2.9.3, harness guide v1.5.3, `docs/ai_usage.example.json`, README.

### v1.10.3 (261104)

v1.10.2 에 대한 Codex(gpt-6.1-sol) 리뷰 반영.

- 로그축: 어떤 범위든 눈금 2~7개를 범위 안에 표시하고, 1 이 보이면 남기며, 서로 다른 눈금이 같은 숫자로 보이지 않게 자릿수를 맞춘다(1.0001-1.0009 구간에서 눈금 다섯 개가 모두 1 로 찍히던 문제, 한 자릿수 미만이나 20자릿수에 걸친 범위의 눈금 누락 수정).
- NEJM forest plot 에는 격자를 그리지 않아 점선 기준선이 잘 보인다. 기준선은 격자 위에 그린다.
- 선그래프 연결선은 모든 프리셋에서 1.2 pt.
- `figure_style.preset` 이 문자열이 아니면 충돌 대신 설정 오류(종료 코드 2)로 알린다.
- 매뉴얼 v2.9.2, harness guide v1.5.2: v1.10.1 로 그린 그림은 다시 그려야 한다는 안내 추가.

### v1.10.2 (261103)

그림 프리셋.

- `"figure_style": {"preset": ...}` 로 `manuwright figure` 의 모양을 고른다: `prism`(새 기본값: 굵은 축을 살짝 띄우고 검은 테두리의 색 막대), `nejm`(가는 축, 옅은 격자, 차분한 색), `grey`(흑백 프리셋). 프리셋은 색과 선만 바꾸고 그리는 값은 바꾸지 않는다. v1.10.1 로 그린 그림은 다시 그릴 때까지 `figure_style changed` 로 표시된다.
- 로그축 눈금을 더 촘촘히 표시한다(0.5, 0.75, 1, 1.5, 2 ...). 좁은 구간에서도 눈금이 하나만 나오지 않는다.
- 매뉴얼 v2.9.1, harness guide v1.5.1.

### v1.10.1 (261103)

결과에서 그리는 그림. Codex(gpt-6.1-sol)와 설계·검토했다.

- `manuwright figure SPEC.json` 이 결과 CSV 하나에서 forest plot, 막대그래프, 선그래프를 `"figure_style"` 의 크기·해상도·글꼴(기본 85/174 mm, 600 dpi, Arial 8 pt)로 TIFF(LZW)·PNG·PDF·EPS 로 그린다. CSV 값만 그리고, 주석은 CSV 열을 적힌 그대로 표시한다. 출처 기록 파일에 spec·CSV·이미지 해시와 그린 행이 남는다.
- `verify` 가 등록된 그림을 검사한다: CSV·spec·그림 스타일·이미지가 바뀌면 실패. 결과에서 그리지 않은 그림은 revision·submission 에서 `"figures_unbound"` 에 이유가 필요하다. `manuwright figure --check` 는 matplotlib 없이 된다.
- 그림 폴더의 spec·출처 기록 파일은 더 이상 교차참조 목록에서 그림으로 세지 않는다.
- 매뉴얼 v2.9.0, harness 가이드 v1.5.0, README.

### v1.10.0 (261102)

실제 논문을 쓰는 임상의가 손으로 하던 네 가지. Codex(gpt-6.1-sol)와 설계·검토했고, v1.9.4~v1.9.11 리뷰 수정도 포함.

- `manuwright bind` 가 `review/result_bindings.json` 을 제안한다: 숫자를 그 값이 든 CSV 칸 하나에 연결하고, 여러 칸에 있는 숫자는 추측과 함께 목록으로 보여 주며 그 줄의 몇 단어를 적은 지정으로 정한다. 시점·대상·비교·단위는 `review/bindings_overrides.json` 의 표별 기본값에서만 가져오고 지어내지 않는다. `--write` 는 바뀌지 않은 섹션의 연결을 유지하고 파일을 등록한다.
- project.json 의 `numeric_allow` 는 파일이 아니라 문구를 예외로 둔다: "12 months", "Python 3.12" 안의 숫자만 빠지고 항목마다 이유가 필요하다. `verify` 가 개수를 보여 주고, 어디에도 없는 항목은 실패로 표시한다.
- 수정 표시 원고: `"tracked_baseline"`(투고 빌드의 manuscript_*.md)이 있으면 `build` 가 `manuscript_REVn_..._tracked.docx` 도 만든다(Word 수정 내용 추적; 모두 수락 = 수정본, 모두 거부 = 투고본). 아무 두 파일이나 `manuwright track-changes OLD.md NEW.md -o OUT.docx`. 표는 추적하지 않는다.
- P 값 표기가 목표 저널을 따른다: AMA 계열 프리셋(ama, jns-spine, gsj)은 `P = .02`, 나머지는 `P = 0.02`.
- 매뉴얼 v2.8.0, harness guide v1.4.0, README.

v1.9.4~v1.9.11 에 대한 두 독립 리뷰(Claude, Codex gpt-6.1-sol)를 상의해 합친 수정.

- setup 이 추천 리뷰어를 저장하기 전에 묻고, 원고가 어디로 가는지(각 에이전트 회사, OpenRouter 의 해당 모델) 알려 준다. 비워 둔 리뷰어 목록(검토 끔)은 y 를 입력해야만 켜진다.
- Windows 업데이트 창: 기다린 뒤에도 ManuWright 가 실행 중이면 설치하지 않는다(uv 가 환경을 지운 뒤 잠긴 파일에서 실패하던 위험). `--no-agents` 도 그 창에서 지켜진다.
- `journal list --build` 는 기존 목록을 `--replace` 없이 바꾸지 않는다. 목록과 용어 파일의 백업은 덮어쓰지 않는다(이전의 다른 백업은 날짜 이름으로 보존).
- 분야 감지용 참고문헌 PMID 는 저자가 동의할 때만 NCBI 로 보낸다(터미널·setup 질문, 또는 `--send-pmids`). 논문 폴더 안에서는 그 논문의 참고문헌만 읽는다. `journal fit`/`suggest` 는 제목에서 뽑은 검색어를 검색 전에 보여 준다.
- `journal fit` 은 `project.json` 이 지정한 섹션·표를 잰다(여러 논문, revision 구조). 원고가 없으면 검색·검토 전에 멈춘다.
- 라이브러리 동기화: 새 문구 규칙이 동기화 표 안에 들어간다(표 뒤 글 때문에 안 읽히거나 세션마다 중복되던 문제). 논문 폴더 밖 용어 파일에는 쓰지 않는다.
- PubMed 요청 30초 시간 제한. 순위 사이트의 줄바꿈이나 상대 주소가 달라도 정상으로 읽는다. PubMed 빈 응답에 `journal profile` 이 멈추지 않는다.
- "CONSORT에 맞는지" 같은 보고 지침·인용 양식·체크리스트 요청이 저널 적합성 검토를 시작하지 않는다.
- `journal profile "The Spine Journal"` 과 `journal fit "The Spine Journal"` 이 같은 profile 을 찾는다(별칭을 라이브러리에 저장).
- 매뉴얼 v2.7.2.

- `assets/logo.svg`, `assets/logo-dark.svg`: 로고 마크의 벡터 버전(밝은 배경용, 어두운 배경용).

### v1.9.11 (261102)

저널 목록을 내 컴퓨터에서 알아서 만든다.

- `manuwright journal list --build` 는 공개 SCIE 순위 사이트를 한 번 검색하고(최신 연도) 분야를 알아서 찾는다: 내 논문들의 `evidence.md` PMID 와 투고 대상 저널을 읽어 그 저널들의 주요 JCR 분야를 고르고, 넓은 분야(Surgery, Clinical Neurology)는 내 저널들 제목에 공통인 단어가 든 저널만 남긴다. 분야마다 상위 50% 를 남기고 저널마다 NLM 약어를 NLM Catalog 에서 찾는다(캐시).
- 직접 정할 수도 있다: `--preset ortho-neuro|ortho|neurosurgery`; `--category "SURGERY:neurosurg,spine"`(아무 분야, 제목 단어 선택); `--exclude`, `--group "Spine=spine,spinal"`, `--top 25`; `--categories neuro` 는 분야 이름을 보여 주고, `--add`/`--remove` 는 저널 하나를 고친다. 설정은 목록에 저장되어 다음 `--build` 도 같은 설정으로 만들고, 전 목록은 `list.md.bak` 으로 남는다. `--from-html` 은 저장해 둔 결과 페이지로 만든다.
- 목록은 라이브러리에 있어서 모든 논문이 쓰고, 나중에 `manuwright init` 으로 만든 논문도 마찬가지다. `init` 이 목록이 있는지 알려 준다. `manuwright setup` 이 한 번 만들기를 제안하고(Enter 는 분야 자동 감지, `-` 는 건너뜀), `manuwright check` 가 보여 준다.
- 순위 데이터는 사용자마다 자기 컴퓨터에서 받아 오고, ManuWright 에 담아 배포하지 않는다.
- 매뉴얼 v2.7.1, critical review protocol v1.2.1, README.

### v1.9.10 (261102)

저널 적합성 리뷰와 저널 추천. setup 이 리뷰어를 알아서 고른다.

- `manuwright journal fit [저널]` 은 원고를 저널 하나와 맞춰 본다(생략하면 `manuwright target` 으로 정한 저널): 그 저널이 최근 5년 동안 같은 주제로 실은 논문 수와 최근 제목, 저널 profile 의 제한(초록·본문 단어 수, 참고문헌, 표·그림)과 원고 비교(OVER 표시), 그리고 저장해 둔 리뷰어가 그 저널 편집자 입장에서 판단한다(scope 적합성, 논문 유형, 최근 게재 논문과의 중복, 요구 사항, 편집자가 요구할 것; FIT / BORDERLINE / NOT A FIT). `--no-review` 는 리뷰어 전에서 멈춘다.
- `manuwright journal suggest` 는 비슷한 논문이 가장 많이 실린 저널 순위(편수, 비율, 최근 연도)를 보여 주고 `profile/journals.md` 에 있는 저널을 표시한다. `--review` 는 리뷰어가 적합도 순으로 매긴다. Impact Factor 는 쓰지 않는다.
- `manuwright journal list --import <파일>` 은 내 저널 목록(그룹, 분야, 분야 내 백분위)을 `~/.manuwright/library/journals/list.md` 에 이 컴퓨터에만 둔다. `suggest --mine` 은 목록의 모든 저널에서 주제 논문 수를 세어 그 저널들만 순위를 매기고, `fit`/`suggest` 는 목록에서의 위치를 보여 준다.
- `manuwright journal profile <저널> --url <페이지>` 는 저널의 aims & scope, 논문 유형, 제한, 요구 사항을 `~/.manuwright/library/journals/` 에 두고 모든 논문에서 쓴다. 에이전트가 공식 페이지를 읽어 채우고, 저자가 확인해야 verified 가 된다.
- 논문 폴더에서 "Spine J 에 맞는지 봐줘", "어느 저널에 투고할까?", "is it a fit for Spine J?" 라고 하면 이 절차가 시작된다. 새 `/journal-review` 명령과 `journal` 리뷰어 역할. PubMed 에는 검색어만 가고, 원고는 저자가 고른 리뷰어에게만 간다.
- `manuwright setup` 이 더 이상 리뷰어를 고르라고 하지 않는다. 글은 Claude 가 쓰고, Codex 와 Antigravity 가 설치돼 있으면 구독으로 검토하며(Muse CLI 도), 최신 중간 가격대 DeepSeek, Qwen, Meta Muse 모델이 opencode Go 에 있으면 그것으로, 없으면 OpenRouter 로 검토한다(deepseek-v4-pro-0813, qwen3.7-plus, muse-spark-1.3: 셋 합쳐 검토 1회 약 $0.08). 다시 실행해도 저자가 바꿔 둔 리뷰어는 새 추천을 받아들일 때만 바뀐다. `manuwright setup --custom` 은 예전처럼 메뉴로 고른다.
- `manuwright check` 와 `setup` 이 Windows 에서 더 이상 "출력된 줄로 설치"하라고 하지 않는다. v1.9.7 부터 `manuwright update` 가 직접 설치한다.
- 매뉴얼 v2.7.0(9c 저널 적합성, setup), critical review protocol v1.2.0(6절), workflow reference v1.2.0, harness guide v1.3.4, README.

### v1.9.9 (261021)

`manuwright init` 이 쓸 수 없는 폴더를 설명하고, setup 이 이 컴퓨터에서 찾은 에이전트 검토자를 보여 준다.

- `init` 은 시스템 폴더(Windows, Program Files, /usr, /System 등) 안에 논문을 만들지 않는다. 관리자 PowerShell 은 `C:\Windows\System32` 에서 시작해서 그곳에서 `manuwright init my-paper` 를 실행하면 그 안에 만들어질 뻔했다. 먼저 `cd ~\Documents` 하거나 전체 경로를 주라고 안내한다.
- 만들 수 없는 폴더(접근 거부, 없는 드라이브)도 traceback 대신 같은 안내를 짧게 보여 준다.
- `manuwright setup` 이 이 컴퓨터에 설치된 에이전트 검토자를 찾아서 그것만 고르게 한다(없는 것은 not found 로 알려 준다). 고른 에이전트마다 쓸 모델을 그 CLI 가 알려 주는 목록에서 묻는다: Claude Code 별칭(opus, sonnet, haiku), `agy models` 목록, `~/.codex/config.toml` 의 Codex 기본 모델(Codex 는 목록 명령이 없다), CLI 자체 기본값, 또는 직접 입력. `review.<agent>-model` 로 저장되고 `manuwright models` 도 같은 목록을 보여 준다.
- 매뉴얼 v2.6.5: 2절에 내 폴더에서 `init` 을 실행하라는 안내와 문제 해결 표 한 줄, setup 의 에이전트 검토자 검색 설명.

### v1.9.8 (261021)

프로그램 이름을 ManuWright 로 표기한다.

- README, 매뉴얼, 가이드, skill 설명, 에이전트 규칙, 플러그인 표시 이름, CLI 메시지가 ManuWright 로 바뀌었다(`--version` 은 `ManuWright 1.9.8`).
- 명령과 직접 입력하는 것은 그대로 소문자다: `manuwright update`, `pip`/`uv` 패키지 `manuwright`, `~/.manuwright`, 플러그인과 skill id.
- 에이전트 규칙 문구(제목)가 바뀌어 논문의 규칙 파일이 한 번 갱신된다. 직접 쓰거나 고친 파일은 전과 같이 그대로 둔다.
- 매뉴얼 v2.6.4, harness guide v1.3.3, AGENTS.md 이름 표기 규칙.

### v1.9.7 (261010)

Windows: `manuwright update` 가 업데이트를 끝까지 한다. 붙여 넣을 줄이 없다.

- Windows(uv 설치)에서 `manuwright update` 가 PowerShell 창을 연다. 창은 실행 중인 manuwright 가 없어질 때까지 기다렸다가 새 버전을 설치하고, 이어서 `manuwright agents update` 와 `manuwright init --refresh-rules --all --auto` 를 실행한다. 5초가 지나도 manuwright 가 실행 중이면 Claude Code 나 Codex 세션을 닫으라고 알려 준다. 설치에 실패하면 실행할 한 줄을 보여 준다.
- 창을 열 수 없으면 `update` 가 전처럼 한 줄 명령을 출력한다. Windows 의 자동 업데이트(`--auto`)는 새 버전이 있다는 것만 알리고, 세션 중에 창을 열지 않는다.
- v1.9.6 이하에서 올릴 때는 이전 버전이 업데이트를 실행하므로 한 줄이 한 번 더 출력된다.
- 매뉴얼 v2.6.3, README.

### v1.9.6 (261010)

에이전트 규칙 자동 갱신을 안전하게 고쳤다(코드 리뷰 반영).

- 규칙 파일은 manuwright 가 배포한 버전 그대로이고 손대지 않은 사본일 때만 자동으로 바뀐다. 내용 해시로 확인한다(`docs/agent_bootstrap.sha256`, Windows 줄바꿈과 BOM 은 무시). 직접 쓴 파일, manuwright 사본에 줄을 덧붙인 파일, UTF-8 이 아닌 파일, 더 새 manuwright 가 쓴 파일은 그대로 둔다. 전에는 manuwright 머리글이 있는 파일을 모두 바꿔서, 덧붙인 내용이 다음 세션 시작 때 사라졌다.
- 자동 갱신은 지운 규칙 파일을 다시 만들지 않고, `project.json` 이 다른 엔진 버전을 고정한 논문은 건드리지 않는다.
- 읽을 수 없는 논문 폴더 하나 때문에 나머지 갱신이 멈추지 않는다. `manuwright check` 는 손대지 않은 옛 사본이 있는 논문만 세고, 고치는 명령은 `manuwright init --refresh-rules --all --auto` 다.
- `.bak` 은 원본 바이트 그대로 저장하고, 내용이 다른 이전 `.bak` 은 날짜가 붙은 이름으로 남긴다. 새 논문 폴더는 git 에서 `*.bak` 을 무시한다.
- `manuwright update --no-agents` 는 논문 규칙 갱신도 건너뛴다. `projects.json` 은 원자적으로 쓰고, 읽을 수 없을 때는 덮어쓰지 않는다. 세션 훅은 명령과 같은 코드를 쓴다.
- 매뉴얼 v2.6.2, harness guide v1.3.2, README.

### v1.9.5 (261010)

에이전트 규칙이 스스로 갱신된다. `manuwright update` 뒤에 따로 할 일이 없고, Windows 도 마찬가지다.

- `manuwright update` 가 등록된 모든 논문의 에이전트 규칙을 묻지 않고 갱신한다(`init --refresh-rules --all --auto`).
- Claude Code 나 Codex 로 논문 폴더를 열면 세션 시작 때 그 논문의 규칙을 갱신하고 논문을 등록한다. `update` 가 설치 명령만 출력하는 Windows 와, 등록된 적 없는 논문도 이걸로 빠지지 않는다.
- 자동 갱신은 manuwright 가 만든 규칙 파일만 바꾸고(이전 파일은 .bak), 저자가 직접 쓴 CLAUDE.md 는 그대로 두고 알려 준다. 그 폴더에서 `manuwright init --refresh-rules` 를 실행하면 요청대로 바꾼다.
- Windows 한 줄 명령: `uv tool install --force ...; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`.
- 설명서 v2.6.1, harness guide v1.3.1, README.

### v1.9.4 (261010)

개인 라이브러리를 기억처럼: 논문에서 가르친 것이 모든 논문에 이어진다. 추가만 한다.

- 채팅: "앞으로는 X 대신 Y로 써", "기억해줘 ...", "공동저자 김철수 추가해줘", "소속이 바뀌었어", "라이브러리 최신으로 받아줘" 에 에이전트가 저장 지시를 받는다(논문 폴더에서만). `manuwright library term --prefer X --avoid Y` 는 용어 규칙을 라이브러리와 이 논문에, `manuwright library note "..." --topic journal|reviewer|writing|method|other` 는 메모를 `library/notes.md` 에 남기고 논문 폴더의 세션 시작마다 보여 준다. 저자 정보는 바꿀 줄을 먼저 보여 준 뒤 그 사람 줄만 라이브러리 팀 정보와 논문의 `profile/authors.md` 에서 고친다.
- `manuwright library sync` 는 논문과 라이브러리의 차이를 보여 주고, `--pull` / `--push` 는 없는 용어 규칙·문체 자료·Style Spec·팀 정보를 추가한다. 덮어쓰거나 지우지 않고, 바뀌는 파일은 `.bak` 으로 보관하며, 충돌하는 규칙이나 서로 다른 파일은 저자가 정하도록 알려 준다.
- 자동: `style edits --apply` 로 승인한 규칙은 라이브러리에도 들어가고, 논문 폴더에서 세션을 열면 라이브러리의 새 항목이 그 논문에 들어온다(`manuwright config set library-sync auto|ask|off`). 엔진 템플릿 clone 은 동기화하지 않는다. `manuwright check` 에 Library sync 줄이 생겼다.
- 수정: `style edits --apply` 가 학습 규칙만 든 용어집을 만들고 project.json 에 등록하지 않아 검사가 그 파일을 읽지 않았다. 이제 논문에 등록된 용어집에 엔진 기본 어휘를 바탕으로 쓰고 등록한다.
- 에이전트 규칙(AGENTS/CLAUDE/GEMINI.md)이 바뀌었으니 업데이트 후 `manuwright init --refresh-rules --all` 을 실행한다. 설명서 v2.6.0(라이브러리 기억 절), harness guide v1.3.0.

### v1.9.3 (261007)

코드 리뷰와 가상 데이터 종단 테스트(새 논문 폴더, 합성 데이터, 실제 PubMed 검색, DOCX 빌드까지 전 단계)에서 나온 수정.

- `style preserve` 가 부호(-1.2 -> 1.2), 비교 기호(>=65 -> <65), 대문자 P 의 p 값(P < .001 -> P > .001) 변경을 잡는다. 기울임, P/p, 마이너스 글자 모양은 여전히 서식으로 본다.
- `claim-strength`: 줄바꿈된 문장을 한 문장으로 판정하고, 한 절의 hedge 가 다른 절의 주장을 약하게 만들지 않으며("could not be shown to cause harm, but it prevented fractures" 는 인과), 폴더를 주면 계획 파일은 건너뛴다.
- `search audit`: PubMed 에 없는 DOI 항목은 실패로 표시(지어낸 DOI 가 조용히 통과하지 않음), PMID·DOI 둘 다 없으면 unchecked 로 표시.
- `style edits` 를 다시 돌려도 `Style/pending_style_rules.md` 에서 이미 체크했거나 채팅으로 승인한 규칙이 남는다.
- `init --refresh-rules` 가 템플릿 저장소 폴더는 건드리지 않는다(AGENTS.md·GEMINI.md 가 바뀌던 문제).
- `academic_style.py check` 가 폴더를 받는다.
- 금지 용어가 하이픈 합성어 안에서는 걸리지 않는다: "MIS" 금지는 "the MIS group" 만 잡고 "MIS-TLIF" 는 잡지 않는다.
- 위첨자 인용 저널: 번호가 마침표·쉼표 뒤에, 앞 공백 없이 붙는다("analyses.^1,2^").
- 응답서를 가린 재검토: 이름이 다른 응답서("08_reply_to_reviewers.md")나 코멘트마다 "Response: ..." 로 답한 파일도 묶음에서 빠지고, 묶음을 만든 뒤 파일이 바뀌거나 지워지거나 추가되면 `blind-review check` 가 실패한다.
- p 값: *p* 와 함께 대문자 *P* 도 허용(Spine, JAMA 등). 목표 저널을 따르고 한 형식으로 통일(writing_guide v0.6.1).

### v1.9.2 (261007)

- 설명서(v2.5.1, 한국어·영어): v1.9.1 로 새 논문 폴더에서 다시 돌린 시험의 터미널 그림 6장을 넣었다. "서론 써줘"에 붙는 섹션 카드, 편집 뒤 문장 검사, strict 모드 차단, 과장 표현 검사, 블라인드 재검토(편지 때문에만 올린 판정은 실패, 이어서 PASS), 응답서 점검이다. 같은 내용의 텍스트 블록을 대신한다.
- 수정: "consider" 인 끝 절(", showcasing the realm ...") 안에 든 반드시 고칠 단어가 약한 지적에 가려 strict 모드가 막지 못했다. 이제 반드시 고칠 규칙을 먼저 적용하고, 겹치는 부분은 더 높은 등급으로 한 번만 보고한다.

### v1.9.1 (261007)

v1.9.0 에 맞춰 사용자 설명서와 README 를 다시 썼다.

- 설명서(`docs/manual.md`, `docs/manual.ko.md` v2.5.0): 6절 학술 문체 모드를 새로 넣었다(기준의 출처, 카드와 검사의 작동, 채팅 문구, 세 가지 모드, 코퍼스 학습과 수정에서 배우기, 사실 보존). 3절에 Claim Strength(값·보통의 근거·허용 표현 표)와 `search audit`, 8절에 `lint --academic` 과 `claim-strength`(실제 출력)를 더했다. 11절 Revision 을 새로 넣었다(코멘트 형식, `[CHANGE]` 블록, 응답 편지를 가린 재검토 단계, response-coverage 와 revision-claims). 문제 해결 표에 계획서 차단, strict 모드, 모드 환경 변수, 학습한 문체, PubMed 접속, 블라인드 packet 을 추가했다. 절 번호를 다시 매겼고 업데이트 절에서 글쓰기 명령을 뺐다.
- README(4개 언어): 학술 문체 모드 절을 짧은 요약과 채팅 문구 표 하나로 줄이고 설명서 6절로 연결했다.
- 문서에 적은 문구가 실제로 작동한다: "suggest titles", "make this paragraph academic", 일본어·중국어 작성 요청("Introduction を書いて", "重写 Discussion")에도 섹션 카드가 들어간다.
- `manuwright search audit` 은 PubMed 접속 실패를 evidence.md 가 없다고 잘못 알리지 않고 접속 실패로 알린다.

### v1.9.0 (261007)

학술 문체 모드: 초안을 쓸 때마다 알맞은 예문과 측정된 목표치를 쓰는 쪽에 주고, 써 온 문장을 검사한다.

- 섹션 스타일 카드(`docs/academic_style/`): 항상 켜지는 핵심 카드와 섹션별 카드(title, abstract, introduction, methods, results, discussion, conclusion). 수사 구조(moves), 규칙, 표현집(phrasebank), 피할 표현→바꿀 표현, high-impact 임상 저널 문체의 모범 문단을 담았다. `manuwright style card <section>` 으로 출력한다.
- SessionStart 훅이 핵심 카드를, UserPromptSubmit 훅이 섹션 작성·수정 요청("서론 써줘", "draft the Discussion", "06_discussion.md 다시 써줘")에 해당 섹션 카드를 넣는다.
- `manuwright style learn [논문들]` 이 좋은 논문 코퍼스(내 논문, landmark, 목표 저널; PDF·DOCX·MD·TXT; 기본값은 라이브러리의 PDF)를 섹션별로 측정한다: 문장 길이(평균·SD·90 백분위), 수동태, 100단어당 we/our·hedging, 문단 길이, 여러 논문에 공통인 표현, 문장 시작 패턴, 전환어, 모범 문단. 이후 모든 카드에 들어가며, 90 백분위가 긴 문장 기준이 된다. 프로필은 `~/.manuwright/library/writing/profile/` 에만 있고 논문 폴더로 복사되지 않는다. PDF 는 `pypdf`(새 의존성) 또는 `pdftotext` 로 읽는다.
- 문장 검사(`scripts/academic_style.py`): AI 말투 표현·단어(delve, pivotal, "it is worth noting", "plays a crucial role" 등), 끝에 붙는 ", highlighting/underscoring ..." 절, 축약형, 챗봇 잔재, 본문 굵은 글씨, Introduction/Discussion 의 목록, 너무 긴 문장, 숫자로 시작하는 문장, 수사 의문문, Furthermore/Moreover 연속, Results·Abstract 에서 추정치나 *p* 없는 "significant". 원고를 고칠 때마다 알려 주고, `manuwright lint --academic`·`python scripts/academic_style.py check` 로 직접 돌릴 수 있다.
- `manuwright mode academic|strict|off` (또는 `config set writing-mode`, `MANUWRIGHT_WRITING_MODE`): 기본은 academic, strict 는 고위험 문장이 든 원고 쓰기를 고칠 때까지 막고, off 는 모드를 끈다. `manuwright check` 가 모드와 학습된 프로필을 보여 준다.
- "학술적으로 바꿔줘" 자동 발동이 도구 자체에 대한 질문(프로그램, 모드, 기능, 훅, 업데이트)에는 반응하지 않는다.
- 논문 에이전트 규칙과 manuwright 스킬이 섹션을 쓰기 전에 카드를 읽도록 안내한다. 기존 논문: `manuwright init --refresh-rules --all` (`manuwright update` 가 물어봄).
- 측정된 목표치: `docs/academic_style/reference_profile.json` 에 2019~2022년(생성형 AI 이전) JAMA Surgery, JAMA Network Open, Lancet, BMJ, Nature 공개 라이선스 원저 33편의 문체를 담았다: 섹션별 문장 길이(평균, SD, 90·95 백분위)와 수동태, 동사·단어·전환어 빈도, 3개 이상 저널의 4편 이상에 공통인 3~4단어 표현, 출처 DOI 와 라이선스. 숫자뿐이며 논문 원문은 저장소에 없다. 모든 섹션 카드가 이 목표치를 보여 주고, 학습한 코퍼스가 없으면 95 백분위가 긴 문장 기준이 된다. NEJM·JAMA·Science 는 라이선스가 텍스트 마이닝을 허용하지 않아 제외했다.
- 핵심 카드를 측정값으로 다시 썼다: 평이한 동사("showed" 가 "demonstrated" 의 약 5배, "used" 345회 대 "utilized" 1회), 섹션별 태(Methods 수동태 63%, Results 24%), "we" 사용은 정상, 이 저널들에 한 번도 나오지 않는 단어, Bad/Good 예문, 사실·숫자·인용을 더하거나 빼지 않았는지 보내기 전 점검. `writing_guide.md`(v0.6.0)의 "Verb Upgrades"(used → utilized, showed → demonstrated)를 측정 기반 "Verb Choice" 표로 바꾸고 Results 태 항목을 고쳤다.
- 항상 맥락 안에(caveman·ponytail 의 아이디어): SubagentStart 훅이 서브에이전트에도 핵심 카드를 주고, 논문 폴더에서는 매 프롬프트에 한 줄 리마인더가 붙으며, "학술 모드 꺼줘", "academic mode strict", "학술 모드 켜줘" 로 대화 중에 모드를 바꾼다.
- `manuwright style preserve <원문> <수정본>`: 문체 수정이 `[EVID:id]`, 숫자, *p* 값, Table/Figure 참조를 하나라도 바꾸면 실패한다. `/style-pass` 가 섹션마다 실행한다(style_transform_protocol v0.3.0).
- 새 문장 검사: 중요성 부풀리기("marks a pivotal milestone"), 인용 없는 막연한 출처("many believe"), 동의어 돌려쓰기, Introduction/Discussion 의 단조로운 문장 리듬. 끝에 붙는 "-ing" 절은 중요성을 내세울 때만 고위험으로 본다. 일부 패턴은 unslop(MIT; `THIRD_PARTY_NOTICES.md`)에서 가져왔다.
- 근거 강도: evidence.md 항목에 `Claim Strength`(speculative, observed, supported, strong)와 `Allowed Wording`을 적을 수 있다. `manuwright claim-strength drafts`(편집 후 검사에도 포함)는 인용 문장의 가장 센 동사(hedged, associative, directional, causal)가 근거가 허용하는 세기를 넘으면 알려 준다(claude-scholar 의 claim schema 아이디어). 새로 가져오는 항목에 두 필드가 들어간다.
- 응답 편지를 가린 revision 재검토: `manuwright blind-review packet` 이 응답 편지 없이 리뷰어 코멘트, 원본·수정 섹션, diff 로 묶음을 만들고, `check` 가 코멘트별 기대치, 근거 위치가 있는 블라인드 판정, 최종 판정, 편지를 읽은 뒤 판정을 바꾼 근거, 새 문제 태그(수정이 만든 문제는 실패)를 확인한다. 이제 response_alignment 기록의 전제 조건이다(academic-research-skills 아이디어, 재구현).
- 저자 수정에서 학습: `manuwright style edits <AI초안> <수정본>`(또는 `--git REV`)이 단어 치환과 삭제를 세어 `Style/pending_style_rules.md` 에 제안하고(P0 = 2회 이상), 저자가 체크한 규칙만 `--apply` 로 `Style/terminology.md` 에 들어가 lint 가 강제한다.
- 근거 감사: `manuwright search audit` 이 PMID·DOI 가 있는 evidence.md 항목을 PubMed 에서 다시 가져와 일치도를 매기고(제목 0.4, 제1저자 0.3, 연도 0.2, 저널 0.1; claude-scholar 참고), PubMed 가 다른 논문으로 연결하는 DOI 는 실패로, 철회·우려 표명·정정은 표시한다.
- 리뷰 반영(코드 리뷰와 비개발자 사용 시험): 카드·리마인더·서브에이전트 카드는 논문 폴더에서만 나온다. 대화 중 모드 전환은 짧은 명령에만 반응한다("학술 모드 꺼지면?" 같은 질문으로 꺼지지 않음). 한 문단의 AI 말투는 모두 보고하고 *MUST FIX* 와 *consider* 로 구분한다. 학습한 문체는 3편 이상일 때만 검사에 반영한다. 학술 문장 검사와 strict 는 원고 섹션에만 적용한다(참고문헌·편지·메모 제외). 오탐을 줄였다(굵은 소제목, HR/OR/Table/P value, 근거 강도 판정의 명사·형용사). `style preserve` 는 기울임 표기를 무시한다. 계획서 검사는 체크한 선택지를 인정하고 빠진 항목을 이름으로 알려 준다. `style card` 가 한국어 섹션 이름을 받는다. 도움말에 글쓰기 도구를 채팅 예시와 함께 묶었다. 오류 메시지를 쉽게 바꿨다. README 학술 문체 모드 첫머리에 "매일 이렇게 쓰세요" 5단계를 넣었다.
- 2차 리뷰 반영: "정리", "후보", "추천", "보완" 요청에도 섹션 카드가 나온다("제목 후보 몇 개 줘"). 원고 작성이 막히면 정확한 이유를 알려 준다(몇 번째 줄의 어떤 빈칸, 승인 체크 안 됨, 비어 있는 항목, 승인 뒤 계획서 수정). 핵심 카드가 '쓰지 않는다'고 한 9개 단어(leverage, showcase, realm, underscore, intricate, paramount, seamless, holistic, meticulous)는 반드시 고칠 항목이 되어 strict 모드가 막는다. 통계 용어 "high leverage"는 예외. 독립 코드 리뷰: 쓸 수 있는 논문이 없는 학습 실행이 기존에 학습한 문체를 지우지 않는다. 수정 규칙 승인은 정확히 일치할 때만 체크한다("used" 승인이 "caused by"를 체크하지 않음). 새 논문 evidence.md 의 주석 예시를 실제 항목으로 읽지 않는다. 학습한 `Style/profile/` 폴더를 git 에서 제외하고 `init` 이 PDF·학습 프로필용 `.gitignore` 를 만든다. 근거 강도 판정이 부정문·무차이 결과("showed no difference"는 보고), 명사 "causes", "have shown"을 바르게 읽는다. 대화 중 모드 전환은 문장이 요청으로 시작할 때만 반응하고 MANUWRIGHT_WRITING_MODE 가 우선할 때 알려 준다. 문헌 검색 요청("학술 검색")과 그림·표 제목은 스타일 카드를 부르지 않는다. 없는 파일과 중복 Evidence ID 는 한 줄 오류로 알린다. "plays a key role"은 제안, "plays a crucial role"은 반드시 고칠 항목이다. "valuable insights", "promising avenue", "transformative", "foster"를 보고한다. "Fig.", "ref.", "mo."에서 문장을 자르지 않는다. 번호 붙은 소속은 숫자 시작 지적에서 뺀다. `style edits --git` 은 없는 리비전을 알려 준다.

### v1.8.30 (261006)

- 새 명령 `manuwright check`: 최신 버전인지, 에이전트별 manuwright 플러그인(Claude Code·Codex: 등록 폴더와 버전, opencode: 스킬), 메인 모델(`claude` 같은 에이전트 이름은 표시), OpenRouter 검토자를 쓸 때 키, 자동 업데이트, 에이전트 규칙이 오래된 등록 논문을 한 화면에 보여 주고 ✗ 마다 고치는 명령을 알려 준다.
- `manuwright init --refresh-rules --all` 이 등록된 모든 논문을 갱신한다. `manuwright update` 는 설치 후 이를 한 번 묻는다(대화형 터미널에서만).
- `manuwright setup` 첫 실행에서 자동 업데이트를 권장한다(Enter = on).
- 수정: Codex 가 등록된 원래 폴더가 아직 있으면 `agents update` 가 다시 연결하지 못했다("already added from a different source"). 이제 기존 등록을 지우고 다시 추가한다.
- 테스트가 실제 `~/.manuwright` 에 논문 목록·설정을 쓰지 않는다(공통 `MANUWRIGHT_HOME` fixture).

### v1.8.29 (261006)

- `manuwright update` 가 설치에 성공하면 에이전트 어댑터 갱신까지 이어서 한다: 새로 설치된 CLI 로 `manuwright agents update` 를 실행하고(`--no-agents` 로 생략), `manuwright init --refresh-rules` 가 필요한 등록된 논문 폴더 목록을 보여 준다.
- Windows(uv 설치): 출력되는 업데이트 명령이 한 번 붙여 넣기로 설치와 갱신을 함께 한다: `uv tool install --force ...; if ($?) { manuwright agents update }` (PowerShell 5·7 모두 동작).

### v1.8.28 (261006)

- `manuwright guide`·`rules` 가 인용된 가이드를 빠짐없이 찾는다: 가이드 이름 바로 뒤에 한국어가 붙으면(`writing_guide.md에`) `\b` 가 한글을 단어 문자로 봐서 놓쳤다. `./docs/x.md`, `engine/docs/x.md`, Windows 경로, 같은 가이드 폴더 안의 파일도 본문과 인자 모두에서 인식한다.
- `manuwright guide a b c` 에서 이름 하나가 틀려도 맞는 가이드는 출력하고, 틀린 이름은 후보와 함께 알린 뒤 0 이 아닌 코드로 끝난다.
- CLI 가 실행하는 스크립트·훅도 UTF-8 로 출력한다(`PYTHONIOENCODING`, 이미 설정돼 있으면 유지). 한국어 Windows 의 cp949 파이프에서 실패하지 않는다.
- docs/workflow_reference.md 에 `manuwright rules`·`manuwright guide` 추가. 테스트는 규칙 끝 가이드 목록을 WORKFLOW.md 가 인용하는 가이드와 첫 항목까지 한 줄씩 대조한다.

### v1.8.27 (261005)

- 새 명령 `manuwright guide [name ...]`: 규칙은 가이드를 `docs/<name>.md` 로 인용하지만, 논문 폴더에는 `docs/` 가 없다(가이드는 설치된 엔진에 있음). `manuwright guide` 는 목록을, `manuwright guide writing_guide qc_guide` 는 하나 이상을 전체 출력한다(`docs/…md` 경로도 되고, 오타는 후보를 제안). 출력된 가이드 끝에는 그 가이드가 인용하는 다른 가이드를 표시한다.
- `manuwright rules`(전체 또는 한 절) 출력 끝에 그 내용이 인용하는 가이드 목록과 바로 쓸 수 있는 `manuwright guide …` 명령을 붙여 빠뜨리지 않게 했다. `docs/` 없이 이름만 적힌 가이드도 포함한다.
- 논문의 에이전트 규칙(AGENTS.md, CLAUDE.md, GEMINI.md)과 manuwright 스킬에 가이드 위치와, 단계마다 해당 가이드를 `manuwright guide` 로 읽으라는 안내를 넣었다. 기존 논문: 각 논문 폴더에서 `manuwright init --refresh-rules`.
- CLI 가 UTF-8 로 출력해, 한국어 Windows(cp949)에서 에이전트가 파이프로 규칙·가이드(한국어, ✅ 🔒)를 읽을 때 실패하지 않는다.

### v1.8.26 (261003)

- 릴리스 태그 자동화: `main` 에서 tests 가 통과하면 새 `release` 워크플로가 `harness/__init__.py` 버전으로 `vX.Y.Z` 태그와 GitHub Release(이 변경 이력에서 노트 작성)를 만든다. 태그가 이미 있으면 건너뛴다. 버전을 올린 머지가 수동 태그 없이 `manuwright update` 에 반영된다.
- style-pass 훅이 붙여넣은 터미널 로그에 반응하지 않는다: "학술 스타일" 요청을 찾을 때 경로·URL·식별자(저장소 이름 `Academic_writing_...` 등)를 무시하므로, "Restart to apply changes" 로 끝나는 설치 로그를 변환 요청으로 오인하지 않는다.

### v1.8.25 (261003)

- `manuwright setup`: OpenRouter 키를 클립보드에서 가져올 수 있다. PowerShell 을 띄운 Windows Terminal 에서는 v1.8.24 이후에도 붙여넣은 글자가 숨김 키 입력에 전달되지 않았다. 키를 복사한 뒤 빈 입력에서 Enter 를 누르면, 클립보드에 있는 키를 가려서 보여 주고(OpenRouter 키 형태일 때만, Y/n) 확인 후 검증·저장한다. macOS 에서는 pbpaste 로 클립보드를 읽는다.

### v1.8.24 (261003)

- `manuwright setup`: Windows(및 화살표 메뉴가 없는 터미널)에서 메인 모델을 빈 입력 대신 번호 목록으로 고른다. 목록과 화살표 메뉴 모두 각 모델을 실행하는 에이전트 CLI 의 설치 여부("Claude Code installed", "Codex not installed")를 표시하고 실행할 수 있는 모델을 먼저 보여 준다. 모델 id 직접 입력도 된다. `claude` 같은 에이전트 이름은 모델 id 가 아니어서 같은 모델을 쓰는 검토자를 표시하지 못하므로, 안내와 함께 다시 묻는다. 에이전트 검토자 입력 전에 에이전트별 설치 여부를 보여 준다.
- `manuwright setup`: 기본 PowerShell 창에서 OpenRouter 키를 Ctrl+V 로 붙여넣으면 아무것도 표시되지 않았다. 콘솔이 Ctrl+V 를 붙여넣은 글자가 아니라 제어 문자로 프로그램에 보내기 때문이다. 이제 키 입력(숨김)에서 Ctrl+V 를 받으면 Windows 클립보드를 직접 읽고, 방향키·기능키가 키 값에 섞이지 않는다.

### v1.8.23 (261003)

- Windows: `manuwright agents update`(및 Obsidian 연결 단계, 에이전트 점검, `opencode models`)가 에이전트 CLI 를 PATH 상의 전체 경로로 실행한다. `muse` 처럼 npm 으로 설치된 CLI 는 `.cmd` 파일이라 `shutil.which` 는 찾지만 Windows CreateProcess 는 이름만으로 찾지 못해 `FileNotFoundError: [WinError 2]` 로 중단됐다. 그래도 실행할 수 없는 프로그램은 해당 에이전트 오류로 표시하고 나머지 에이전트는 계속 진행한다.

### v1.8.22 (261003)

- `manuwright agents update` 가 등록된 경로를 새로고침하지 않고 Claude·Codex marketplace 를 현재 엔진 폴더로 다시 등록한다. 재설치 때 다른 Python 이 선택되면(`python3.11` → `python3.12` site-packages) 지워진 폴더를 가리켜 실패했다(Claude `ENOENT`, Codex `marketplace root does not contain a supported manifest`). Codex 의 `marketplace upgrade` 는 Git marketplace 만 갱신해 로컬 marketplace 는 갱신되지 않았다.
- 매뉴얼: 업데이트 확인 방법(`manuwright --version`, `update --check`, `claude|codex plugin marketplace list`).

### v1.8.21 (261002)

- Windows(uv 설치): `manuwright update` 가 실행 중인 `manuwright.exe` 안에서 `uv tool install --force` 를 돌리지 않는다. Windows 는 실행 중인 exe 를 교체할 수 없어 재설치가 실패하면 설치가 반쯤 지워진 채 남았다(`ModuleNotFoundError: No module named 'manuwright'`). 이제 에이전트 세션을 닫고 새 터미널에서 실행할 명령을 출력하며, 같은 명령으로 깨진 설치도 복구된다.
- 새 릴리스가 없으면 `manuwright update` 는 현재 버전을 다시 설치하지 않고 "up to date" 를 표시한다(`--to` 로 요청하면 재설치).

### v1.8.20 (261002)

- Windows(비 UTF-8 코드 페이지, 예: 한국어 Windows의 cp949): `manuwright setup` 의 Obsidian 라이브러리 연결 확인 중 백그라운드 스레드에서 `UnicodeDecodeError` traceback 이 출력되던 문제 수정. 에이전트 CLI(`claude`/`codex`/`agy mcp`, `opencode models`), `git ls-remote`, `uv pip freeze`, `doctor` 훅 점검의 출력을 시스템 코드 페이지 대신 UTF-8 로 읽음(디코딩 불가 바이트는 대체).

### v1.8.19 (261001)

- `manuwright init --refresh-rules`(기존 논문 폴더 안에서): 에이전트 규칙 파일(AGENTS.md, CLAUDE.md, GEMINI.md)만 설치된 엔진 버전으로 갱신, 이전 파일은 `.bak` 으로 보관. `manuwright update` 가 안내. 템플릿 저장소 폴더는 `git pull` 로.

### v1.8.18 (261001)

- 보충 자료: `project.json` 에 `supplements` 목록 추가(예: `drafts/supp_table_1.md`). 표처럼 검사하고 `supplementary_<이름>` 파일로 따로 만든다. `tables` 에 `supp…` 파일을 넣거나 같은 표 번호가 두 번 나오면 거부(패키지에서 본문 Table N 을 덮어쓰기 때문).

### v1.8.17 (261001)

- `manuwright verify`(status, packet, build 포함)가 지금 있는 논문 폴더의 project.json 을 자동으로 사용. 다른 곳에서만 `--project` 필요.

### v1.8.16 (261001)

- 채팅 승인: 저자가 채팅에서 계획을 승인("승인")하면 에이전트가 `manuwright approve <plan> --kind analysis|draft --approved-by 이름 --quote "..."` 로 기록. 체크박스에 누가·언제·무슨 말로 승인했는지 적고 해시 영수증을 남겨 plan-first 훅이 진행을 허용. 에이전트 스스로의 승인은 여전히 금지.
- 논문별 분석 환경: `manuwright env` 가 `data/requirements.txt`(pandas, numpy, scipy, statsmodels, matplotlib, openpyxl)로 uv 관리 Python 3.12 를 논문 폴더 밖에 만들고 `data/environment.lock.txt` 기록. `manuwright run <script>` 로 분석 스크립트 실행. 시스템·Homebrew·pyenv Python 이 깨져도 분석 가능.
- `manuwright setup` 의 OpenRouter 키 입력 시 입력·붙여넣은 글자마다 `*` 표시(Backspace 가능), 입력 후 `sk-or-v1...abcd (N characters)` 형태로 받은 키를 보여 주고 확인.

### v1.8.15 (261001)

- 개인 라이브러리(`manuwright library`, `~/.manuwright/library/`): 목표 저널용·팀용·개인용으로 저장하는 Word 스타일과 Word 서식 파일(`manuwright target` 에서 그 저널용 서식을 추천)(`docx.reference` 로 빌드 원고의 바탕이 됨), 새 논문마다 복사되는 팀 정보, 새 논문 `Style/` 로 복사되는 글쓰기 스타일(본인·landmark·목표 저널 앵커, 용어집, style spec). 문체 추출과 팀 정보 채우기는 manuwright skill 의 에이전트 작업.
- Word 스타일과 참고문헌 형식은 논문별: 새 `manuwright target`(논문 폴더 안에서 실행)가 목표 저널과 그 논문의 Word 스타일을 메뉴로 골라 그 `project.json` 에 저장. `manuwright setup` 은 더 이상 Word 스타일을 묻지 않음. `manuwright init` 이 안내.
- `manuwright setup` 에서 OpenRouter 검토자를 고르면 OpenRouter API 키를 물음(입력 숨김, OpenRouter 로 확인, `~/.manuwright/secrets.json` 에 본인만 읽게 저장, config.json 에는 저장 안 함). `OPENROUTER_API_KEY` 가 없으면 `critical_review.py` 가 이 키를 사용.
- 검토 후 보강: `--replace` 는 새 서식 파일을 먼저 준비한 뒤 교체(기존 파일 유실 방지), 서식 파일이 실제 .docx 인지 확인, 서식 파일의 줄·쪽 번호 중복 방지, `docx.reference` 는 논문 폴더 안만 허용하고 `build.json` 에 상대 경로로 기록, `target` 에서 Enter 가 서식을 임의로 바꾸지 않음, OpenRouter 키는 본인 전용 파일로 원자적 저장, `doctor` 가 저장된 키 인식, `writing import` 는 엔진 안내·예시 파일 제외.

### v1.8.14 (261001)

- `manuwright setup` 에 검토자별 과금 방식 표시: 에이전트 검토자는 "Claude Code (subscription)", "Codex (subscription)", "Muse Code (subscription)", "Antigravity / Gemini (subscription)", OpenRouter 메뉴는 "pay per use", opencode 메뉴는 "opencode Go subscription". 검토자의 역할과 메인 모델이 작성 모델임을 한 줄로 안내.

### v1.8.13 (261001)

- `manuwright setup` 에서 모델을 입력하지 않고 메뉴로 선택: 메인 모델은 목록, 에이전트 검토자·OpenRouter·opencode 모델은 방향키 체크리스트(Space 선택, 숫자 키로 추천 세트, Esc 는 유지). POSIX 터미널이 없으면 번호 선택. "독립 아님" 판정이 `claude-opus-5-5` 와 `anthropic/claude-opus-5.5` 를 같은 모델로 인식.

### v1.8.12 (261001)

- 검토자 추천 모델: `manuwright setup` 이 OpenRouter(balanced, budget, strong)와 opencode(Go, Go budget) 추천 세트를 번호로 제시. GLM, Kimi, MiniMax, DeepSeek, Qwen, Xiaomi MiMo, Meituan LongCat 최신 모델이고, 실시간 목록으로 제공 여부와 검토 1회 예상 비용을 표시. 직접 입력한 ID 는 비슷한 이름을 제안. `manuwright models` 로 세트 확인. 기본 OpenRouter 모델은 balanced 세트로 변경. 무료·contributor 등급은 입력 보관 가능성 때문에 제외.

### v1.8.11 (261001)

- Obsidian 연결 시 터미널 멈춤 수정: 에이전트 상태 확인(`codex`/`claude`/`agy mcp …`)을 터미널과 분리해 실행. 에이전트 CLI가 터미널을 raw 모드로 남겨 Enter가 안 먹던 문제 해결. 질문 전에 터미널을 복구하고 Ctrl-C/Ctrl-D는 "아니오"로 처리.

### v1.8.10 (260930)

- 저널 참고문헌 형식: `project.json` 의 `"journal"`(또는 `format-references --journal`)로 14개 프리셋 지원 — ICMJE/Vancouver, AMA(JAMA), NEJM, Lancet, Spine, The Spine Journal, BJJ, JBJS, Neurospine, J Neurosurg Spine, Global Spine J, CORR, Asian Spine J, Eur Spine J. 저자 수 컷오프, 페이지·권호·월·DOI 형식, CORR 알파벳순, 인접 인용 묶음(`[1–3]`, Word 위첨자). `--fetch` 가 PubMed 전체 서지를 캐시해 전 저자 나열 저널도 처리.

### v1.8.9 (260930)

묶음 릴리스:

- `manuwright setup`: 메인 모델, 검토자와 그 모델, Word 스타일, 자동 업데이트, Obsidian 라이브러리를 한 번에 설정하는 대화형 명령.
- DOCX 스타일 설정: `manuwright config set docx.<키> <값>` 으로 기본 스타일 저장(글꼴, 크기, 제목·소제목 크기, 줄 간격, 여백, 줄 번호 continuous/page/off, 쪽 번호 center/right/off). `project.json` 의 `"docx"` 블록이 논문(목표 저널)별로 덮어씀. 적용된 스타일은 `build.json` 에 기록. 둘 다 없으면 출력은 이전과 같음.
- `manuwright obsidian install`: Obsidian 플러그인을 GitHub 최신 릴리스에서 선택한 vault 에 설치(먼저 물어봄, 플러그인 활성화, MCP 접근은 선택, 덮어쓰지 않음). 플러그인이 없으면 `agents install` 이 설치를 제안.
- Obsidian 연동을 선택(권장)으로 명시. 플러그인이 없으면 `agents install` 이 한 줄 권장 안내만 출력.
- v1.8.8 이후 CI 수정: 홈 폴더가 없는 환경에서도 검토자 설정을 읽도록 함. Windows 에서 POSIX 경로 문자열을 비교하던 테스트 수정.

### v1.8.8 (260930)

하나의 묶음 릴리스(저자 요청에 따라 수정마다 버전을 올리지 않고 모아서 올림):

- **어떤 검토자, 어떤 모델이든.** `critical_review.py --reviewers agent[:model]` 이 `openrouter:<id>`, `claude`, `codex`, `opencode`, `muse`, `agy` 를 받고, 각각 모델을 지정할 수 있음. 로컬 CLI 는 빈 임시 폴더에서 읽기 전용/plan 모드로 돌고, 글로만 답하도록 지시함(그렇지 않으면 Antigravity 가 셸 도구를 쓰려다 headless 에서 자동 거부되어 빈 출력을 냈음). 데모 원고로 시험: Codex, opencode(kimi-k3), Muse, Antigravity, OpenRouter 모델 4개가 모두 전체 검토를 돌려줌.
- **설정.** `manuwright config set main-model|review.reviewers|review.openrouter-models|review.<agent>-model ...` (및 `unset`). 검토는 기본으로 이 설정을 씀. main 모델과 같은 모델을 쓰는 검토자는 `not_independent` 로 표시.
- **Obsidian 연동.** `manuwright obsidian status|connect` 가 "Academic Paper Citation Manager" MCP 서버(`rag-obsidian`)를 Claude Code, Codex, opencode, Antigravity, Muse 에 등록함(먼저 물어보고, 이미 연결된 곳은 건너뛰고, 수정하는 JSON 은 백업). 플러그인이 있으면 `manuwright agents install` 이 연결을 제안함. `manuwright evidence import-obsidian <citekey>` 는 vault 노트(CSL 필드와 AI 요약)를 `abstract-only` 근거 항목으로 만듦. 이 Mac 에서 확인: Codex, Muse, opencode 가 MCP 로 라이브러리를 호출함. Claude Code 는 이미 연결돼 있었고, Antigravity 는 첫 MCP 호출을 대화형으로 허가해야 함.
- 매뉴얼: 제출 단계(바인딩, 체크리스트, 검토 라운드, stale, 빌드), Obsidian·검토자 절 추가.
- 414 tests 통과.

### v1.8.7 (260930)

- **PubMed 가져오기의 참고문헌 문자열**: `search_pubmed.py` 가 "et al.." 로 쓰고 제목과 저널명 사이 마침표를 빠뜨려("...: A meta-analysis J Back Musculoskelet Rehabil"), 빌드된 모든 참고문헌 목록에 그대로 나왔음. 수정하고 테스트 추가(기존 테스트가 마침표 두 개를 전제로 작성돼 있었음). 합성 데모 논문의 첫 DOCX 패키지를 육안 검토하다 발견.

### v1.8.6 (260930)

두 번째 end-to-end 시험: 에이전트 넷이 섹션을 나눠 씀(Codex Methods, Antigravity Results, Muse Introduction, opencode Discussion). Claude 가 Title/Abstract/Conclusion 을 쓰고, draft profile PASS 까지 도달. Codex 가 독립 semantic reviewer 를 맡음(1차 지적 13건, 2차에 12건 해결, 1건은 Rule 9 에 따라 사용자에게 넘김). 도중에 찾아 고친 엔진 문제:

- 편집할 때 도는 lint hook 이 논문 자체 용어집을 무시하고, 승인된 계획이 고른 용어("MIS")를 계속 금지어로 잡았음. 이제 가장 가까운 `project.json` 의 `terminology` 를 `verify` 와 똑같이 읽음.
- `init` 으로 만든 manifest 에는 `ai_usage.json`/`checklist.json` 이 들어 있는데, 이 제출용 기록이 생기기 전에는 `verify --profile draft` 와 `packet` 이 "No such file" 로 멈췄음. 이제 파일이 생길 때까지 건너뜀. submission profile 은 여전히 이 기록이 없으면 막음.
- `manuwright search "<검색어>"` 가 문서대로 동작함(`search` 하위 명령 생략 가능).
- 스크린샷이 들어간 사용자 매뉴얼 신설: `docs/manual.md`, `docs/manual.ko.md`.
- 406 tests 통과.

### v1.8.5 (260930)

합성 임상시험 데이터로 끝까지 돌려 본 시험(init, 분석 계획, 승인, 분석, 표, 검사)에서 발견:

- **템플릿 hook 이 `cd` 후 조용히 꺼지던 문제**: `.claude/settings.json` 이 `sh scripts/hooks/run.sh ...` 를 상대 경로로 불렀음. 에이전트가 셸에서 폴더를 옮기면 모든 hook 이 exit 127 로 실패했고, Claude Code 는 이를 차단이 아닌 오류로 처리해서 plan-first 쓰기가 허용됐음. hook 명령을 `$CLAUDE_PROJECT_DIR` 기준으로 고정. 관계없는 폴더에서 gate 를 돌리는 회귀 테스트 추가.
- `verify` 가 "one or more declared artifacts are missing" 대신 없는 파일 이름을 알려 줌.
- 같은 시험에서 확인: 계획 승인 전에는 분석 스크립트 차단, `record-approval` 후 허용. draft plan 미승인 상태에서 Results 섹션 차단. 표 수치 50개가 결과 CSV 와 일치. 틀린 평균(61.2)을 가장 가까운 실제 값(60.4)과 함께 잡아냄.
- 403 tests 통과.

### v1.8.4 (260930)

- **새 README**: 인기 에이전트 도구 저장소 형식으로 개편. 로고, 한 줄 소개, 배지, 쓰기 전/후, 동작 방식, 에이전트별 설치, 명령, 워크플로, FAQ (영·한·일·중). 예전 README 내용은 그대로 `docs/guide/overview*.md` 로, 변경 이력은 `CHANGELOG*.md` 로 옮김.
- **로고**: 체크 표시로 파낸 만년필 촉(장인 + 검증). Antigravity 로 제작. `assets/logo.png`(기본), `assets/logo-alt.png`(펜촉에서 체크가 뻗어 나가는 버전). 각각 투명 다크 모드 버전과 원본 포함.
- WORKFLOW Rule 12 가 버전·변경 이력 갱신 대상을 plugin manifest, README 설치 태그, `CHANGELOG*.md` 로 가리키도록 수정.

### v1.8.3 (260930)

- 테스트 격리: 설치형 테스트가 임시 프로젝트를 실제 `~/.manuwright/projects.json` 에 등록하고 있었음. 이제 임시 `MANUWRIGHT_HOME` 을 씀. 엔진 변경 없음.

### v1.8.2 (260930)

- **`paperflow` 를 `manuwright` 로 이름 변경** ("manuscript" + "-wright", playwright 처럼 "만드는 장인"). `paperflow` 는 PyPI 와 GitHub 에 이미 있는 이름이었음. 명령 `manuwright`, 패키지 `manuwright/`, plugin `manuwright@manuwright`, skill `manuwright`·`manuwright-verify`, 설정 폴더 `~/.manuwright`, 환경변수 `MANUWRIGHT_*`. 아래 이전 항목은 릴리스 당시 이름을 그대로 둠.
- v1.8.0/1.8.1 에서 올리는 방법: 먼저 기존 설치를 제거(각 에이전트의 `paperflow` plugin·skill, `uv tool uninstall paperflow`)한 뒤 `manuwright` 를 설치하고 `manuwright agents install` 실행. 프로젝트 목록과 설정을 유지하려면 `~/.paperflow` 를 `~/.manuwright` 로 옮김.

### v1.8.1 (260930)

- **Codex 강제 수정**: Codex 는 `apply_patch` 로 파일을 쓰고 patch 를 `tool_input.command` 에 넣음(`file_path` 없음). 그래서 plan-first 게이트가 Codex 에서 전혀 동작하지 않았음. gate·lint hook 이 patch 안의 모든 파일 경로를 읽도록 수정하고, hook matcher 에 `apply_patch` 를 명시함. v1.8.0 설치 후 실제 Codex 세션에서 발견.
- `doctor` 의 pytest 경고는 소스 checkout 에서만 표시. `paperflow agents` 출력이 하위 명령 출력과 섞이지 않게 함.
- 401 tests 통과(Codex patch 테스트 +3).

### v1.8.0 (260930)

마일스톤: **두 방식 배포**. 같은 엔진을 clone 해서 쓰는 템플릿(A, 기존과 동일)으로도, Claude Code·Codex·Antigravity·opencode·Muse 어댑터가 딸린 설치형 `paperflow` CLI(B)로도 쓸 수 있음. v1.7.6~v1.7.10 을 묶고 다음을 추가:

- README "설치: 두 가지 방식" 절, `docs/migration_guide.md`(복사한 폴더의 선택형·비파괴 이전, A 방식 업데이트 파일 목록).
- `docs/distribution_plan.md` 를 구현 완료로 표시.
- `paperflow update` 는 릴리스 태그 `vX.Y.Z` 를 업데이트 채널로 씀.

### v1.7.10 (260930)

- **4단계, 에이전트 어댑터**: 설치 하나에 Claude Code·Codex plugin(skill `paperflow`·`paperflow-verify`, 세션 규칙·plan-first 게이트·lint·style hook), Antigravity(`agy`)용 루트 `plugin.json`, Muse·opencode 용 skill 이 들어 있음. `paperflow agents install|update [--only ...] [--dry-run]` 이 각 에이전트의 기본 명령을 실행함. 설치된 엔진 폴더를 plugin 루트로 쓰므로 어댑터 버전이 항상 CLI 와 같음. plugin hook 은 `paperflow hook <이름>` 을 부르고, 자체 hook 이 있는 템플릿 checkout 에서는 조용히 넘어가며, plugin·CLI 버전이 다르면 경고하고, 자동 업데이트가 켜져 있으면 백그라운드로 어댑터를 갱신함.
- `paperflow init` 이 공용 `docs/agent_bootstrap.md` 규칙을 `CLAUDE.md`/`AGENTS.md`/`GEMINI.md` 에 씀.
- 398 tests 통과(어댑터 +8). `claude plugin validate`·`agy plugin validate`·`muse skills validate` 로 검증.

### v1.7.9 (260930)

- **3단계, 설정과 업데이트**: `paperflow init`(엔진 템플릿으로 논문 폴더 생성, 덮어쓰기·승인 체크 없음), `paperflow rules [키워드]`, `paperflow update [--check|--to]`(태그 릴리스 재설치, 기록 남김, 명령 한 줄로 롤백), 선택형 `paperflow config set auto-update on`. 자동 업데이트는 patch 릴리스만, 하루 최대 1회. 등록된 논문이 엔진을 고정했거나 유효한 semantic review·human signoff 가 있으면 적용하지 않고 기다림.
- manifest `engine` 고정(예: `">=1.8,<1.9"`). 맞지 않으면 `verify` 가 `engine_pin` BLOCKED.
- 390 tests 통과(lifecycle +10).

### v1.7.8 (260930)

- Windows CI 수정: v1.7.5 테스트 2개가 스냅샷 키를 `/` 로 비교했음. 스냅샷 키는 OS 구분자를 씀. 기대값을 `Path` 로 만들도록 수정. 엔진 변경 없음.

### v1.7.7 (260930)

- **설치형 CLI, 2단계(미리보기)**: `pyproject.toml` 로 엔진을 `paperflow` 로 패키징(`uv tool install git+...@태그`). `paperflow doctor|status|verify|packet|build|record-approval` 은 `python -m harness` 와 같음. `paperflow citations|numbers|gate|lint|verify-all|search|...` 는 각 스크립트를 같은 옵션으로 실행하고, 프로젝트 경로를 생략하면 현재 폴더 기준으로 채움. wheel 은 허용 목록만 포함(코드, 용어집, WORKFLOW, docs, gate 템플릿). PDF·profile·원고·데이터는 제외.
- `check_gate.py` / `verify_all.py`: 프로젝트 루트용 `--base-dir` 추가(기본값은 그대로).
- CI 가 wheel 을 빌드·설치한 뒤 패키지 밖에서 설치형 테스트를 실행. 380 tests 통과(설치 전용 +3).

### v1.7.6 (260930)

- **배포 계획** (`docs/distribution_plan.md`): 한 저장소에서 두 방식 제공. A 는 지금처럼 clone 해서 쓰는 템플릿. B(v1.8.0 예정)는 설치형 `paperflow` CLI 와 Claude Code·Codex·Antigravity(`agy`)·opencode·Muse 용 얇은 어댑터. 업데이트는 자동으로 확인하고 적용은 명시적으로 함. 선택형 자동 업데이트는 논문의 유효한 리뷰를 절대 stale 로 만들지 않음. Codex(gpt-6-astra)와 검토했고 Spec Kit·OpenSpec·caveman·ponytail 과 비교함.
- **1단계 호환성 계약** (`tests/test_compat_contract.py`, 22 tests): 모든 스크립트가 설치 없이, 관계없는 폴더(공백·한글 경로)에서, `PYTHONPATH` 없이 실행됨. 기존 citation·number 기본 경로는 엔진 기준 유지. gate hook 은 이벤트 cwd 로 편집 파일을 찾음. 한 프로세스의 manifest 두 개가 서로 섞이지 않음.
- 379 tests 통과.

### v1.7.5 (260929)

Claude + Codex(gpt-6-astra) 공동 리뷰에서 나온 개선.

- **제출 기록 필드 단위 검증**: 체크리스트 항목마다 고유 id 필요, PASS 는 원고 위치, NOT_APPLICABLE 은 사유 필요, 그 외 상태는 실패. 전에는 `{"status":"PASS"}` 만 있어도 통과했음. AI 사용 시 `tools` 항목마다 `tool`·`role` 필요.
- **abstract 일치**: manifest 의 `abstract` 는 출판 `artifacts` 안에 있어야 하고, 출판되는 abstract 파일은 반드시 선언해야 함. 다른 파일을 검사하거나 조용히 건너뛰지 못함.
- **프로젝트 용어집·Style Spec**: manifest 에 선택 키 `terminology`·`style_spec` 추가. lint 가 프로젝트 용어집을 쓰고, `style_metrics` 가 `check_style.py` 를 돌리며, 두 파일이 review snapshot 에 들어감.
- **실패 원인 표시**: harness `detail` 에 `False` 대신 첫 이슈들(파일, 줄, 값)을 보여 줌. packet 에 체크리스트·AI 기록을 넣고, 해시로만 알려진 `omitted_sources` 목록을 줌.
- **사전 점검**: `doctor` 가 `python_supported` 를 보고하고, Claude gate hook 을 실제로 실행해 보며(`hooks.ok`), `warnings` 를 출력함. hook 에러는 조용히 통과하지 않고 WARNING 을 출력. Python 이 없으면 `run.sh` 가 경고. `requirements-dev.txt` 신설(CI 사용).
- **컨텍스트 절감**: 폴더 트리·파일 역할 표·명령 목록·PubMed 옵션을 매 세션 로드되는 `WORKFLOW.md`(56 KB → 30 KB)에서 `docs/workflow_reference.md` 로 이동. 명령 예시는 `python scripts/...` 형식으로 통일. `/verify` 예시에 `--cross-check` 추가.
- 357 tests 통과. `docs/harness_guide.md` v1.0.5.

### v1.7.4 (260908)

- **`profile/` 템플릿 제공**: `profile/example_authors.md`(교신저자·공동저자·funding 보일러플레이트·IRB/임상시험 등록 placeholder 골격)와 `profile/example_journals.md`(저널 13종 완성 예시 — 본문 인용 방식, 저자 cutoff, page range, ORCID 정책, 제출 체크리스트). 복사해서 `profile/authors.md`·`profile/journals.md`로 쓰면 되고, 그 두 파일은 계속 gitignored.
- `.gitignore`: `profile/` → `profile/*` + 부정 패턴. git은 부모 디렉터리가 제외되면 하위 파일을 다시 포함할 수 없어 기존 패턴으로는 템플릿을 올릴 수 없었음. 실제 profile 파일은 여전히 무시됨(실증 확인).
- **테스트 이식성 수정**: `test_cli_verify_hash_resolves_relative_paths_from_project_root`가 이 템플릿 저장소에만 있는 `drafts/05_results.md`를 해싱해서, `drafts/`를 논문별로 나눠 쓰는 실제 프로젝트에서는 항상 실패했음. 하네스가 항상 배포하는 파일을 해싱하도록 변경.

### v1.7.3 (260908)

- 한글 Windows에서 v1.7.2 검증: 344 tests, CI 9/9, 실제 CLI로 합성 오류 주입 시나리오 37개 — v1.7.1의 draft/revision 25개에 더해 `numeric_scope`(numeric_artifacts/예외 없이 결과 외 섹션에 숫자, 빈 사유, 결과 파일 예외 시도, 이미 바인딩된 파일 예외 시도)·`revision_scope`(REVn이 있는데 원본 섹션 나열, CHANGE 대상이 artifacts에 없음, REV2 편지에 REV1 artifacts) 12개 신규. 전부 설계대로 차단/통과.
- `docs/project.example.json`: v1.7.2 신규 필드 `numeric_exemptions` 키를 템플릿 manifest에 추가.
- README ko/ja/zh: v1.7.2 changelog 항목 현지화(영어만 있었음). 헤더 → v1.7.3; `harness/__init__.py`(doctor) → 1.7.3; `docs/harness_guide.md` → v1.0.3.

### v1.7.2 (260907)

- revision claim과 각 섹션의 최신 버전을 실제 제출 파일에 바인딩 (`revision_scope`).
- 수치 검사에서 빠진 원고 파일을 거부; 결과 외 섹션의 제외는 `numeric_exemptions`에 명시적 사유 필요 (`numeric_scope`).
- 헤더에 숫자가 있어도 p값 표 컬럼을 구분자 행으로 인식; 헤더 숫자 검사는 유지.
- doctor 버전 동기화, submission scope 회귀 테스트 추가.

### v1.7.1 (260908)

**v1.7.0(PR #1) merge 후 검증 — 결함 4건 수정, 문서 동기화**

- **v1.7.0에서 CI가 한 번도 돌지 않았음.** `.github/workflows/tests.yml`의 OS 매트릭스 줄이 setup-python `with:` 아래로 잘못 들어가 모든 실행이 YAML 파싱 단계에서 죽었음(0초). 이제 3 OS × 3 Python 매트릭스가 실제로 실행됨(main에서 9/9 통과).
- **Windows cp949:** 신규 `test_harness.py` / `test_review_regressions.py`가 `encoding='utf-8'` 없이 파일을 읽어 한글 Windows에서 3개 실패 — 죽어 있던 CI에 가려져 있었음. 수정; 333개 테스트 통과.
- **빌드 파일명:** `harness build`가 UTC 날짜를 찍어(한국시간 00~09시엔 전날 `_YYMMDD`) revision 패키지에 `_REVn`도 붙이지 않았음(Rule 5). 이제 최초 제출은 `manuscript_YYMMDD.docx`, revision은 `manuscript_REV1_YYMMDD.docx` / `response_letter_REV1_…` / `table_N_REV1_…`. 합성 REV1 빌드 테스트 추가; `docs/harness_guide.md` v1.0.1.
- **`CLAUDE.md`가 `WORKFLOW.md`를 import** (`@WORKFLOW.md`) — "먼저 읽어라"는 지시문에 의존하지 않고 Claude Code가 공유 규칙을 자동 로드. `WORKFLOW.md`/README에 남아 있던 "CLAUDE.md = 핵심 규칙 파일" 참조를 `WORKFLOW.md`로 정정.
- 합성 프로젝트에서 실제 CLI로 종단 검증: draft 프로필 12개·revision 프로필 13개 오류 주입 시나리오(미등록 인용, `todo` evidence, CSV에 없는 수치, 승인 후 plan 수정, ghost revision, 미응답/placeholder 응답, REV2↔REV1 baseline)가 모두 설계대로 차단됨; DOCX 구조는 `docs/docx_guide.md`와 일치.

### v1.7.0 (260906)

- F01–F09 수정: 인용 status/중복 ID, p값 경계, placeholder, 게이트 identity, plan 완결성, revision baseline, reviewer fallback.
- 공유 WORKFLOW.md와 표준 AGENTS.md·GEMINI.md 부트스트랩 추가.
- manifest 기반 검증 프로필, context-bound 결과값, content-bound 승인, review packet/state, 게이트된 DOCX 패키징 추가.
- 설정·마이그레이션·남은 제한 사항은 [shared engine guide](docs/harness_guide.md) 참조.

### v1.6.4 (2026-08-30)

**하네스 전체 리뷰(Claude Fable) — 결함 16건 수정, 회귀 테스트 33개**

- **게이트 false-PASS / false-FAIL / 크래시 (HIGH):** `check_citations.py`가 malformed·비ASCII `[EVID:…]` 태그(`o'brien_2021`, `müller_2020`)를 토큰 0개로 PASS시키던 것을 FAIL로; `search_pubmed.py`는 생성 id를 slugify하고 성(last name) 전체 사용. `check_numbers.py`: results CSV 행에 필드가 남아도 크래시 없음; 원고 `p<0.001`이 CSV 셀 `<0.001`과 매칭(같거나 느슨한 bound); 대문자 `P<0.05`도 p-비교로 인식; `L4-5`·`C5-6`·`COVID-19`·`ICD-10` 같은 접미 숫자는 구조 표기로 제외; ROUND_HALF_UP도 허용(2.675 → 2.68).
- **강제 훅이 실제로 켜짐:** 훅을 신규 `scripts/hooks/run.sh`(`py` 있으면 py, 없으면 `python3`)로 실행 — 이전엔 macOS/Linux에서 모든 훅이 exit 127로 Rule 7·8 강제가 조용히 꺼져 있었음. `enforce_gates.py`는 승인 체크박스가 **아예 없는** plan도 미승인 처리(Rule 9 문구가 실제론 강제되지 않던 것).
- **`check_gate.py`:** artifact 경로를 슬래시 무관 비교(`drafts\05_results.md` == `drafts/05_results.md`, `--verify-hash`/`--cross-check` 포함); 다중 블록 gate 파일을 `artifact:` 단위로 분리해 `--artifact`로 선택 — 앞 블록 FAIL이 뒤 블록 PASS에 가려지지 않음; 블록 여러 개인데 `--artifact` 없으면 loud FAIL. `_TEMPLATE.GATE.md`에 문서화.
- **`check_response_coverage.py`:** 인용형 대괄호(`[12]`, `[3-5]`, `[EVID:id]`)를 placeholder로 안 잡음 — 문헌 인용 반박문 통과.
- **소소:** `check_abstract.py` half-up 반올림; `format_references.py` author-year 모드에서 `author_year_keyword` id 허용(`evidence_guide.md` v0.3.1로 문서 정렬); `compile_response_docx.py`가 "# Response to Reviewers"를 "Response: to Reviewers"로 망가뜨리지 않음; `check_citations`/`check_numbers`/`check_coverage` 코드펜스 뒤 줄번호 정확; `check_coverage.py` 마크다운 표 행별 집계; `check_abbreviations.py` allowlist가 `COVID-19`를 어간으로 매칭; `lint_manuscript.py` 이탤릭 `*p* = .02` 잡고 "group = 30"은 안 잡음.
- 테스트 262 → 295.

### v1.6.3 (2026-07-02)

**기계적 투고 오류 체커 3종 (advisory 우선)**

- **`scripts/check_crossrefs.py`** — 본문 "Table N"/"Figure N" 언급을 실제 `table_*.md`·figure legend 항목과 대조: broken reference(그동안 아무것도 못 잡던 desk-reject 사유)·미인용 table/figure·첫 언급 순서. "Tables 1 and 2"·"Figure 2-4"·"Fig. 1A" 처리; 코드펜스/HTML 주석 무시; inventory 없으면 전부 broken으로 오탐하는 대신 loud하게 건너뜀. advisory 기본, `--fail-on-broken`/`--fail-on-unreferenced`/`--fail-on-order`로 게이트화.
- **`scripts/check_abbreviations.py`** — 약어 첫 사용 정의 audit, abstract/본문 독립 scope(저널이 둘 다 요구). `ABBREV_UNDEFINED`/`ABBREV_DEFINED_AFTER_USE`/`ABBREV_REDEFINED`/항상-advisory `ABBREV_SINGLE_USE`. 의도적으로 advisory — 탐지는 대문자 전용(2-6자, `-숫자`, 복수형 s), 통계 약어 기본 허용(CI, SD, OR, HR...) + `--allow` 확장; `--strict`는 정의 이슈만 게이트화.
- **`scripts/check_response_coverage.py`** — ghost-revision 게이트의 반대면: 응답서가 **모든** 리뷰어 코멘트에 답했는가? `Reviewer #N:`/`Comment N)`/`Response:` 구조 파싱, 미응답·빈 응답·`[placeholder]` 차단, `--comments`로 원본 코멘트 파일 대조(`COMMENT_UNANSWERED` 실패; 원본 파싱 불가 시 경고, `--strict`면 실패). 기본 fail — 코멘트 누락은 이분법적 결함.
- 설계 원칙(저자 피드백 반영): 기계화는 이분법적 사실에만, 판단은 사람+LLM 몫. 문서 갱신(`CLAUDE.md`, `docs/qc_guide.md` §3.7/§4.2, `docs/revision_guide.md`). 테스트 40개(총 262).

### v1.6.2 (2026-07-02)

**Abstract Keywords 강제**

- `drafts/02_abstract.md` 하단의 `**Keywords:**` 자리가 lint·규칙 없이 놓쳐지기 쉬웠음. 3중 강제: (1) 템플릿에 요구사항·예시 명시, (2) `docs/writing_guide.md` § 02. Abstract에 Keywords 규칙 추가(3–6개 MeSH 선호, 세미콜론 구분), (3) `scripts/lint_manuscript.py`가 abstract 파일을 감지해 `KEYWORDS_MISSING`/`KEYWORDS_EMPTY`/`KEYWORDS_TOO_FEW`/`KEYWORDS_TOO_MANY` 발생 — PostToolUse `lint_on_edit` 훅이 이미 편집 시 lint를 표면화하므로, abstract 건드리는 즉시 빈 Keywords가 잡힘. `;`·`,` 둘 다 구분자로 인정. 테스트 7개(총 222).

### v1.6.1 (2026-06-30)

**`/editor-review`가 `/critical-review`와 동일한 리뷰어 피커 사용**

- editorial desk-screen이 이제 `/critical-review`와 같은 모델 선택 UX를 제공: 같은 풀(OpenRouter 4종 `scripts/critical_models.txt` + 로컬 Claude + Codex)에 대한 `AskUserQuestion` 리뷰어 피커, role만 다름(`--role editor`, 프롬프트 `editor.txt`). `Claude`만 선택하면 단일 Opus 서브에이전트(키 불필요). Codex는 `codex:codex-rescue`로 오케스트레이션(critical_review.py 모델 아님 — 스크립트는 OpenRouter + 로컬 Claude만). 커맨드 + protocol §5 갱신; v1.6.0에서 changelog엔 있으나 헤더가 v1.5.10로 남아 있던 ja/zh README도 정정.

### v1.6.0 (2026-06-29)

**Editorial desk-screen — high-impact 저널 편집장 평가 (`/editor-review`)**

- 기계적 QC·reviewer 비판을 넘어선 새 평가: **high-impact tier 편집장·임상 편집자 desk-screen**. 논문의 분야를 식별하고, 그 분야 high-impact 저널이 실제로 싣는 수준으로 벤치마크해 **임상 타당성**(practice 바꾸나? p 말고 MCID/effect?)·**scope/novelty fit**·**방법·분석 적절성**을 판정 → `SEND FOR PEER REVIEW`/`BORDERLINE`/`DESK REJECT` + 경쟁력 위한 **구체적 추가검증**, 또는 bar가 무리면 현실적 하위 저널.
- 정본 프롬프트 `scripts/critical_prompts/editor.txt`(single source). 단일 Opus 서브에이전트(키 불필요) **또는** `scripts/critical_review.py --role editor` 멀티모델 panel; medical-kag/PubMed로 실제 high-impact 문헌 벤치마크 선택. `/editor-review`로 노출, `docs/critical_review_protocol.md` §5 문서화. 판정형(advisory) — grounded 게이트 대체 아님. 테스트 추가.

### v1.5.10 (2026-06-28)

**테스트 커버리지 보강 2라운드 (MEDIUM gap)**

- 전체 리뷰의 남은 커버리지 gap에 테스트 추가: `search_pubmed.py` 순수 포매터(`format_citation` 저자 수 분기, `guess_study_design` ladder); `check_abstract.py`(abstract가 본문보다 정밀 → fail, 정수 매칭, 다중 파일 body 집계, issue에 comparator 보존); `check_numbers.py`(p값 `>` comparator pass/fail, heading/`Table N`/`Figure N`/연도에 대한 `is_structural_number`); `check_style.py`(`mean_sentence_length`/`paragraph_count` tolerance, `split_sentences` 약어/소수 보호); `check_citations.py`(`require_citations`, `fail_abstract_only` 토글); `format_references.py`(`smith_2020a` disambiguation, `--convert` write 경로); `check_coverage.py`(`--fail-on-unrealized`). 총 214 테스트(이전 170).

### v1.5.9 (2026-06-28)

**enforcement 경로 테스트 커버리지 보강**

- 전체 리뷰의 커버리지 분석에서 여러 *enforcement 계약*이 미검증 → 회귀 시 조용히 무력화될 위험 발견. 추가한 테스트: `verify_all.py` 최상위 `OVERALL: PASS` 판정 + `--cross-check`(및 `--evidence`/`--results`)의 `check_gate.py` 전달; `check_coverage.py`의 `--fail-on-over-citation`/`--fail-on-unknown`/`--fail-on-uncited-verified` exit code(기본 advisory vs blocking); `check_revision_claims.py`의 `--strict` escalation(original 누락이 기본은 warning, `--strict`에선 failure). 총 170 테스트(이전 163).

### v1.5.8 (2026-06-28)

**`[EVID:id]` regex 통일 (전체 리뷰 일관성 수정)**

- `extract_claims.py`는 자체 permissive `[EVID:([^\]]+)]` 패턴을 썼고, `check_citations.py`(및 이를 재사용하는 `check_coverage.py`·`format_references.py`)는 restrictive `[A-Za-z0-9_.-]+`를 씀. 유효한 slugified id는 둘 다 동일하게 매칭하나, drift 때문에 malformed 태그가 추출은 되지만 검증/변환은 안 되는 불일치가 있었음. 이제 `extract_claims.py`가 `check_citations.py`의 정본 `EVID_RE`를 import → 4개 스크립트가 single source 공유. 유효 id는 동작 변화 없음; 163 tests green.

### v1.5.7 (2026-06-28)

**전체 코드 감사에서 나온 버그 수정**

- **Gate cross-check가 live FAIL이면 무조건 게이트 FAIL** (`check_gate.py`) — 이전엔 cross-check 차원이 live 재실행에서 FAIL인데 원장도 FAIL을 기록하면 "일치"로 보고 실패를 추가하지 않아, 그 차원을 `--require-check`로 걸지 않은 경우 **깨진 산출물이 통과**할 수 있었음. 이제 live 결정적 실패는 원장과 무관하게 항상 게이트 FAIL.
- **plan-first 훅이 상대 cwd에서 더 이상 fail-open 안 함** (`hooks/enforce_gates.py`, `hooks/lint_on_edit.py`) — 상대/누락 `cwd`가 경로를 `drafts/05_results.md`(앞 슬래시 없음)로 정규화 → `"/drafts/"`/`"/data/.../py/"` 체크 미스 → Rule 7/8 게이트 스킵. 이제 체크 전에 앞 슬래시를 강제. (latent: production은 항상 absolute cwd 전송.)
- 회귀 테스트 +2 (총 163).

### v1.5.6 (2026-06-28)

**Abstract↔본문 수치 일관성 + medical-kag synthesis 워크플로**

- **`scripts/check_abstract.py`** — abstract의 모든 수치가 본문 섹션에도 등장하는지(반올림 허용) 확인 → reviewer 단골 지적인 abstract-only 수치를 잡음. `check_numbers.py`(수치↔`results/*.csv`)를 보완; p값 토큰은 기본 제외(`--include-p-values`로 포함). Rule 3 / QC Round 1의 Abstract↔Methods↔Results↔Tables 일관성을 자동화. 테스트 5개.
- **medical-kag synthesis → Discussion/Limitations 워크플로** (`docs/medical_kag_protocol.md`) — `compare_interventions` / `conflict synthesize` 출력은 풍부하나 noisy(bibliometric outcome, 빈 값, KG 정규화 이름) → 임상 outcome 필터·모든 수치/인용 grounding·게이트 통과 방법 + Discussion/Limitations 골격 문서화.

### v1.5.5 (2026-06-28)

**CI: 모든 push/PR에서 테스트 실행**

- **`.github/workflows/tests.yml`** — GitHub Actions가 `main` push와 PR마다 전체 pytest를 Python 3.10/3.11/3.12에서 실행 → 검증 스크립트를 깨뜨리는 변경을 머지 전에 차단. README 상단에 상태 배지 표시.

### v1.5.4 (2026-06-28)

**MCP 독립 reference formatter (Phase 7)**

- **`scripts/format_references.py`** — 작성 시점의 `[EVID:id]` 태그를 제출용 서지목록 + 본문 인용으로 변환. `knowledge/evidence.md`만 읽음(medical-kag 불필요). 두 스타일: **numbered**(Vancouver — `[EVID:id]` → `[N]` 등장순, 목록도 그 순서로 번호) + **author-year**(`(Author, Year)`, 알파벳 목록). `--convert`는 태그 치환본을 `*_formatted.md`로 출력(in-place 안 함); evidence.md에 없는 인용은 변환 안 하고 보고(+ exit non-zero). 연결 시 medical-kag `reference` 툴과 상호보완. 테스트 7개(총 156).

### v1.5.3 (2026-06-28)

**Coverage audit를 과잉인용 중심으로 재정향 (orphan=낭비 프레이밍 폐기)**

- **과잉인용 탐지** — `check_coverage.py`가 한 문장에 `--max-citations-per-sentence`(기본 4) 초과 `[EVID:id]` 인용을 플래그(인용 남발/padding). 이것과 **미등록인용**이 진짜 품질 신호 → `--fail-on-over-citation` / `--fail-on-unknown`이 의미 있는 차단 플래그.
- **orphan/uncited를 중립으로 재정의** — 등록됐지만 미인용된 ref는 정상 큐레이션(꼭 필요한 것만 인용)이지 **낭비가 아니다.** 기존 "verified work unused" 표현 제거; uncited ref·미실현 draft_plan 항목은 중립 정보로 보고. `--fail-on-uncited-verified` / `--fail-on-unrealized`는 strict full-use 정책 전용, 기본 off. coverage 테스트 8개(전체 149).

### v1.5.2 (2026-06-27)

**인용 coverage / orphan audit**

- **`scripts/check_coverage.py`** — `knowledge/evidence.md` 대비 Phase 6 QC 감사: **orphan reference**(등록됐는데 한 번도 인용 안 됨; verified-but-uncited는 "낭비된 작업"으로 표시), 섹션별 **인용밀도**, **unknown citation**(인용했는데 미등록), 그리고 `--draft-plan` 사용 시 **미실현 claim**(Claim→Citation 매핑에 계획됐으나 본문에 미인용)을 리포트. 기본 advisory, `--fail-on-orphan-verified` / `--fail-on-unrealized` / `--fail-on-unknown`로 차원별 게이트화. `check_citations.py` 파서를 재사용해 둘이 lockstep 유지. 테스트 7개(총 148).

### v1.5.1 (2026-06-26)

**번역 README 문서 표 파리티**

- 한국어/일본어/중국어 README의 File Roles 표에서 누락된 행을 `README.md`와 일치하도록 추가: `docs/debate_protocol.md` · `docs/critical_review_protocol.md` (3개 언어 모두), `scripts/critical_review.py` (ja/zh). 문서만 변경, 코드 변경 없음.

### v1.5.0 (2026-06-26)

**Gate cross-check (원장 ↔ live) + 문서/버전 자동 동기화 정책**

- **Gate cross-check** (`scripts/check_gate.py --cross-check LABEL=PATH`) — 결정적 차원(`citation` / `numbers` / `revision_claims`)에 대해 정본 checker를 즉석 재실행하고, 원장 기록이 양방향 중 어느 쪽으로든 실제와 불일치하면 게이트 FAIL — stale/가짜 `PASS` 차단, 소스 미도달 시 loud FAIL. `scripts/verify_all.py`가 포워딩하고 정본 게이트 명령(`review/gates/_TEMPLATE.GATE.md`, `docs/verification_protocol.md` v0.3.0, CLAUDE.md)에 연결. 회귀 테스트 +6 (총 141).
- **문서/버전 동기화 + 자동 commit-push 정책** (CLAUDE.md Rule 12) — harness 코드/버그 변경 시 버전 bump + 영향받는 문서 갱신 + 자동 커밋/푸시 (민감·파괴적 경우엔 STOP 조건 명시).

### v1.4.1 (2026-06-24)

**Template gate 강화 + `/verify` freshness 전달**

- **Template-aware plan gate** — `scripts/hooks/enforce_gates.py`가 미완성 `analysis_plan.md` / `draft_plan.md` 템플릿이나 미체크 승인 항목을 승인된 plan으로 인정하지 않으며, `Write|Edit|MultiEdit` 모두에 적용됩니다. 정상적인 citation-style `[N]` 문구는 오탐하지 않도록 보수적으로 처리합니다.
- **Fresh `/verify` gate check** — `scripts/verify_all.py`가 `--verify-hash`를 `check_gate.py`로 전달합니다. README/CLAUDE/slash-command 예시에 freshness 입력을 포함했습니다.
- **Windows/template 정리** — PubMed 명령 예시는 `python scripts/search_pubmed.py`로 정리했고, 루트의 생성 DOCX 산출물은 ignore 처리했으며, hook과 freshness 전달 동작은 회귀 테스트로 보호합니다.

### v1.4.0 (2026-06-24)

**Citation stance + 근거 비교표 (GraphRAG 기반)**

- **Citation stance** (`/cite-stance [claim|section]`) — 인용된 각 출처가 claim과 어떤 관계인지(지지 / 반박 / 단순 언급) 분류하여 Discussion의 균형을 유지합니다. 반박 근거(contrasting evidence)가 존재하는데도 인용되지 않은 경우 "one-sided"로 플래그를 표시합니다(누락에 의한 overclaim 가드). 신규 Citation-Stance verifier가 추가되었으며(`docs/verifier_prompt_templates.md`), medical-kag `conflict`가 누락된 반박 근거를 surface하고 evidence.md로 폴백합니다. Scite 스타일의 claim 특화 기능입니다.
- **근거 비교표** (`/evidence-table [topic|ids]`) — Discussion이나 PRISMA supplement를 위한 "포함된 연구 요약(summary of included studies)" 표(study / design / n / intervention / outcome / result / LoE)를 조립합니다. `scripts/evidence_table.py`가 결정적(deterministic) 포매터이며, medical-kag 구조화 데이터를 주(primary)로, evidence.md를 폴백으로 사용합니다. Elicit 스타일입니다. 테스트도 추가되었습니다.

### v1.3.0 (2026-06-24)

**Citation 보조 — 제안 + claim별 검증 (GraphRAG 기반)**

- **Citation 제안** (`/suggest-citation [claim]`) — 초안의 claim을 입력하면 medical-kag knowledge graph(GraphRAG)를 통해 가장 적합한 `[EVID:id]` 후보를 검색하며, MCP를 사용할 수 없을 때는 `knowledge/evidence.md` + `scripts/search_pubmed.py`로 폴백합니다. 선택은 저자가 하고, 신규 출처는 인용 가능해지기 전에 evidence.md에 등록(PMID/DOI 검증 완료)되므로 grounding이 유지됩니다.
- **Claim별 검증 리포트** (`/verify-claims [section]`) — `scripts/extract_claims.py`가 `[EVID:id]` 태그가 붙은 모든 문장을 추출하면, Semantic-Citation Verifier가 각 문장을 SUPPORTED / PARTIAL / UNSUPPORTED로 분류하여 `review/claim_verification.md`에 기록합니다(Phase 6 QC의 "claim map"으로, `check_citations.py`의 존재 여부 확인보다 깊이 들어갑니다). 신규 `docs/citation_assist_protocol.md`가 추가되었으며, 두 작업 모두 evidence.md로 무리 없이(gracefully) degrade합니다. 테스트도 추가되었습니다.

### v1.2.0 (2026-06-22)

**medical-kag MCP 통합 — evidence.md와 함께 작동하는 knowledge graph**

- **Grounding을 보존하는 KAG 통합** — `medical-kag-remote` MCP(척추 수술 knowledge-augmented graph)가 상류(upstream)의 discovery/analysis/format 엔진으로 연결되지만, `knowledge/evidence.md`는 여전히 단일 정본(canonical) citation ledger로 남습니다. graph가 surface한 모든 것은 인용되기 전에 `[EVID:id]`(PMID/DOI 검증 완료)로 등록되므로, `check_citations.py`가 변함없이 모든 것을 게이트합니다. 신규 `docs/medical_kag_protocol.md`가 도구를 phase에 매핑합니다 — discovery + 구조화 추출(Phase 1), claim과 Discussion을 위한 evidence-chain / intervention-comparison / GRADE 종합(Phase 3-4), conflict / overclaim 가드(Phase 6), 저널 형식 참고문헌 목록(Phase 7).
- **부가적(additive) + 폴백** — 이 MCP는 결코 의존성이 아닙니다: 사용할 수 없는 경우(예: 인증되지 않은 remote 세션) 워크플로는 `scripts/search_pubmed.py` + 수동 evidence.md로 degrade합니다. Codex 동등성을 위해 CLAUDE.md(Rule 1, STOP 신호, Phase 1, Quick Commands)와 AGENTS.md에 연결되어 있습니다.

### v1.1.2 (2026-06-21)

**수정 — hook이 UTF-8 stdin을 읽도록 (Windows에서 한국어 의도 인식)**

- `UserPromptSubmit` / `PreToolUse` / `PostToolUse` hook이 이제 stdin을 UTF-8로 재설정합니다. Windows(기본 cp949)에서는 Claude Code가 보내는 JSON payload가 잘못 디코딩되어, ASCII가 아닌 프롬프트 — 예: 한국어 자동 트리거 "학술적으로 바꿔줘" — 가 조용히 매칭에 실패했습니다. 종단 간(end-to-end) UTF-8 stdin 테스트를 추가했습니다.

### v1.1.1 (2026-06-21)

**스타일 강제 — 측정 가능한 게이트 + Codex 동등성**

- **결정적 스타일 지표** — `scripts/check_style.py`(`extract` / `check --spec`)가 단어 수, 평균 문장 길이, 문단 수, 인용 밀도, hedging을 측정하고 Style Spec 목표치에서 벗어나는 편차를 표시합니다 — 스타일판 "check_numbers". `lint_on_edit.py`에 연결되어(Style Spec이 존재할 때 각 초안 편집마다 `[STYLE-METRIC]` 편차를 표면화) Phase 5/6 게이트와 함께 작동합니다. 테스트 추가.
- **Codex 동등성 + 보정** — hook은 Claude Code 전용이므로, 이제 `AGENTS.md`가 Claude가 아닌 런타임에게 style-pass(`check_style.py` + Style-Conformance verifier)를 명시적으로 실행하도록 안내합니다. Style Spec 템플릿에는 before→after 보정 예시가 추가됩니다(few-shot이 추상적 규칙보다 변환을 더 잘 유도함).

### v1.1.0 (2026-06-21)

**스타일 변환 — 거친 초안 → bound 저널 스타일로, 안정적으로**

- **Style Spec + Style-Conformance Verifier** — 하나의 exemplar(`Style/own/` 또는 `Style/target_journal/`)를 항상 로드되는 간결한 `drafts/style_spec.md`(`docs/style_spec_template.md`)로 묶은 뒤, 섹션별로 변환하고 각 섹션을 독립적인 **Style-Conformance Verifier**로 spec과 대조해 검증합니다(자동 수정 루프, 최대 2회; `docs/verifier_prompt_templates.md` + `verification_protocol.md`). 이로써 lint가 닿지 못하는 총체적 스타일 층위(구조, 문장 길이, hedging, 주장 강도, 참고문헌 형식)에 도달합니다. 신규 `/style-pass` 명령 + `docs/style_transform_protocol.md`.
- **의도 기반 자동 트리거** — `UserPromptSubmit` hook(`scripts/hooks/style_intent.py`)이 "make it academic / 학술적으로 바꿔줘"를 감지해 style-pass 프로토콜을 주입하므로, 명령을 기억하지 않아도 변환이 작동합니다. SessionStart도 이제 활성 Style Spec을 함께 표시합니다. Advisory + fail-open. 테스트 추가.

### v1.0.3 (2026-06-20)

**런타임 간 critical review + 모델 선택**

- **Claude-CLI 리뷰어** — `scripts/critical_review.py --include-claude`는 로컬 `claude -p`(headless)를 shell로 호출하므로, Claude Code가 아닌 호출자(Codex나 일반 shell)도 Claude의 적대적 검토를 가져올 수 있습니다. `OPENROUTER_API_KEY`는 이제 OpenRouter 모델을 실제로 요청할 때만 필요합니다. `docs/critical_review_protocol.md` + `AGENTS.md`에 문서화.
- **더 큰 모델 풀 + ~2개 선택** — `scripts/critical_models.txt`에 MiniMax M3, GLM 5.2, Qwen3-Max, DeepSeek V4 Pro가 추가되었습니다. `/critical-review`는 이들을 개별 `AskUserQuestion` 옵션으로 제시하고 ~2개 선택을 권장하며(비용 + 사각지대 다양성), 이후 `--models <selected>`로 실행합니다.

### v1.0.2 (2026-06-20)

**프로세스 강제 + CLAUDE.md 간결화**

- **Plan-first 강제 (hooks)** — `.claude/settings.json`에 커밋된 hook을 추가: PreToolUse `Write|Edit|MultiEdit` 게이트(`scripts/hooks/enforce_gates.py`)는 완료/승인된 `drafts/.../draft_plan.md` 없이 섹션을 작성하거나(Rule 8) 완료/승인된 `data/.../analysis_plan.md` 없이 분석 스크립트를 생성하는 것(Rule 7)을 **차단**하고, SessionStart hook(`scripts/hooks/session_contract.py`)은 매 세션마다 워크플로 계약을 주입합니다. Revision은 예외 처리되고, 멀티 논문 서브폴더를 지원하며, 실패 시 통과(fails open)하고, UTF-8 안전합니다. (Windows는 `py`; macOS/Linux는 `python3` 사용.)
- **`/verify`** — `scripts/verify_all.py`가 게이트 PASS를 기록하기 전에 check_citations + check_numbers(+ 선택적 check_gate)를 한 번의 명령으로 실행하고, 문서화된 freshness 검사가 유지되도록 `--verify-hash`를 전달합니다. hook 동작과 freshness 전달은 회귀 테스트로 보호됩니다.
- **CLAUDE.md 808 → 696줄 (~14%) 간결화** — 멀티 논문/Revision 구조 트리와 Phase 2 Notes / 검정 선택 / 스타일 우선순위 / 게이트 배치 중복을 각 정본 문서에 대한 pointer로 축약; MUST-FOLLOW 규칙은 하나도 제거하지 않음.

### v1.0.1 (2026-06-20)

**릴리스 후 안정화 + 간결화 도구**

- **당일 안정화 (코드 리뷰 + 프로젝트 감사)** — `check_gate.py`의 freshness가 이제 file이 아닌 경로(디렉터리/없는 파일)에 대해 크래시 없이 깔끔하게 실패하고, 상대 경로를 repo `ROOT` 기준으로 해석하며, 비어 있거나 placeholder인 digest를 명확한 메시지와 함께 거부하고, PASS 출력에 `provenance_verified` / `provenance_unverified`를 보고. Phase 8 verifier set 정렬 (Logic은 Draft 전용; Revision은 Revision-claims + Response-alignment 추가)과 게이트 명령의 `--require-check constraint`; "3 verifiers"를 "4"로 정정; Critical Rules를 9/10/11로 재번호; `lint_manuscript.py`가 존재하지 않는 `.md` 인자를 건너뜀(첫 lint 테스트 추가); `check_numbers.py`가 0–1 사이의 임의 비율이 아니라 명시적 p-value를 요구; `search_pubmed.py` evidence 항목에 Evidence ID + Source Status 추가; checker FAIL 출력에 `failure_code` 추가; 테스트 77개로 확장.
- **Concision Pass** — `docs/writing_guide.md`에 저널 단어 수 제한 압축 패스(Phase 5) 추가: 시니어 영문 교정에서 도출한 10개의 Before→After 패턴과 과도 압축 방지 가드레일(primary-outcome 정의, 통계 명세, eligibility, 핵심 limitation은 본문에 유지하거나 Supplement로 이동 — 조용히 삭제 금지).

### v1.0.0 (2026-06-20)

**검증 하네스 강화 (superpowers 기반)**

- **Gate freshness / provenance** — `check_gate.py`에 `provenance:` block(산출물/evidence/results의 sha256), `--verify-hash LABEL=PATH`(검증된 파일이 PASS 이후 변경되면 게이트를 *stale*로 실패 처리), `--compute-hash PATH` 추가. 병렬 검증으로 생긴 stale-PASS 허점을 차단; 하위 호환(opt-in 플래그). `review/gates/_TEMPLATE.GATE.md`와 `docs/verification_protocol.md`(v0.2.0)에 문서화; pytest 커버리지 70개 테스트로 확장.
- **병렬 verifier + Constraint 우선** — 4개의 섹션 게이트 verifier가 동결된 산출물에 대해 동시에 실행; 수정은 Constraint(spec) 위반을 우선; 편집이 발생하면 모든 PASS를 폐기하고 재실행 (`docs/verification_protocol.md`).
- **STOP 신호** — verifier가 놓치는 사람 수준의 지름길을 막는 CLAUDE.md anti-rationalization 표(§10).
- **Socratic draft-plan 브레인스토밍** — `docs/draft_plan_template.md` Step 0(한 번에 한 질문; `/paper-debate`와 구분되며 토론의 R0 사전 준비로 연결), CLAUDE.md Phase 3 + Rule 8에 연결.
- **리뷰어 응답 triage** — `docs/revision_guide.md`의 코멘트별 accept/partial/rebut 입장, `[CHANGE]` + ghost-revision과 연계; Phase 8 verifier set에 Constraint 포함하도록 정렬.
- 각 `.claude/commands/*.md`에 **`use-when`** 줄 추가; TodoWrite를 비권위적(non-authoritative) QC/게이트 추적 수단으로 문서화 (CLAUDE.md Rule 4).

### v0.9.3 (2026-06-19)

**공동 저자 협업 및 멀티모델 비판적 검토**

- **`/paper-debate`** 추가 (`docs/debate_protocol.md`, `.claude/commands/paper-debate.md`) — 작성 전 Claude–Codex 공동 저자 토론(분석 계획·draft plan·논증 구조·리뷰어 응답). 합의 상한 3, 토론 로그 `review/debates/`, Codex 불가 시 Claude 단독 폴백.
- **`/critical-review`** 추가 (`docs/critical_review_protocol.md`, `.claude/commands/critical-review.md`) — 작성 후 Claude 서브에이전트·Codex·OpenRouter 모델(기본 `minimax/minimax-m3`, `z-ai/glm-5.2`)의 적대적 검토. 합의도 × 심각도로 통합·정렬, 리포트 `review/critical/`.
- `scripts/critical_review.py`(OpenRouter 호출; 모델 1개 실패는 skip, 비치명), `scripts/critical_models.txt`(모델 목록 외부화), `scripts/critical_prompts/`(스크립트·Claude 서브·Codex가 공유하는 단일 정본 프롬프트 `manuscript.txt`/`response.txt`) 추가.
- critical-review 프롬프트를 **senior reviewer / editor-in-chief 수준**으로 — 표면 결함이 아니라 설계 견고성·데이터의 결론 지지 여부·출판 가치를 묻도록 구성.
- `build_prompt`를 `str.format` 대신 `str.replace`로 변경 — 프롬프트/대상 텍스트의 중괄호(JSON·LaTeX 예시)가 치환을 깨뜨리지 않음. 회귀 테스트 추가.
- `docs/writing_guide.md`에 **AI-Draft De-bloat** 섹션 추가 — AI 흔적(피상적 `-ing` 분석·AI 어휘·신호어) 제거, 충돌 패턴(hedging/copula/passive)은 제외.
- OpenRouter 접근은 `.claude/settings.local.json`의 `OPENROUTER_API_KEY`(gitignored). 키가 없으면 OpenRouter만 skip하고 나머지 리뷰어로 진행.
- CLAUDE.md에 두 명령어 통합(Collaboration 명령어, Phase 2/3/4/8 토론, Round 6 2단 비판적 검토, File Roles, 구조 트리).

### v0.9.2 (2026-06-18)

**검증 하네스 강화** (버그 수정 + 문서 일관성)

- `check_numbers.py`: 백분율(예: 42.5%)에서 더 이상 crash하지 않음; 무관한 값(예: count 0)만으로 뒷받침되는 p-value는 거부; 천 단위 구분 기호(1,234)를 처리하고 ISO 날짜와 인라인 `code` 구간은 무시.
- `check_gate.py`: 인라인 `# ...` 주석을 제거하여 문서화된 gate 템플릿이 통과하고 round-overflow 에스컬레이션이 동작하도록 함.
- `requirements.txt`(python-docx)와 `tests/` pytest 스위트 추가 (`pytest`로 실행).
- 문서: verifier set을 Constraint / Citation / Data / Logic으로 정정 (Revision은 Revision-claims와 Response-alignment 추가); response compiler 설명 정정 (서식을 재현하며 reference .docx를 읽지 않음).

### v0.9.1 (2026-06-18)

**다국어 README 및 Author Response DOCX 완료**

- 영어, 한국어, 일본어, 중국어 README를 검증 하네스 스크립트와 DOCX response workflow 기준으로 동기화.
- Author response Markdown template과 `compile_response_docx.py` 사용법 추가.
- citation evidence, numeric grounding, phase gate, revision claim deterministic checker 문서화.
- hallucination control, redundancy control, logic check, revision alignment를 위한 LLM verifier prompt-template 문서화.

### v0.9.0 (2026-06-16)

**검증 하네스** — 각 산출 단계 뒤 인라인 produce→verify→fix→re-verify 게이트 (신규 `docs/verification_protocol.md`)

- 각 산출 단계(Phase 3/4/8) 뒤 인라인 검증 게이트 — 끝에 몰린 수동 QC를 produce→verify→fix→re-verify 루프로 전환
- Verifier 서브에이전트: Constraint(지시 준수), Citation(evidence.md 대조 인용 검증), Data(results CSV 대조 수치 검증), Logic(섹션 간 논리/중복); Revision 게이트는 Revision-claims와 Response-alignment 추가
- 자율 수정 루프(최대 2회) 후 사용자 에스컬레이션
- `[EVID:author_year]` 인용 태그 + results CSV 단일 진실 grounding
- 게이트 원장(`review/gates/`)이 `status: PASS` 기록 전 진행을 차단
- `evidence.md` 엔트리에 Source Status 필드 추가; Phase 6 QC는 최종 확인용으로 경량화

### v0.8.1 (2026-06-16)

**Response Letter 서식 규칙 정리** — `docs/revision_guide.md` 내부 버전 v0.3.0 → v0.4.0

- Response letter 서식을 최소 서식(minimal formatting) 기준으로 개편:
  - **"Comment x.x"** 와 **"Response"** 단어만 Bold, 그 외 서식 모두 제거 (heading, 색상, 들여쓰기, 표, bullet/번호 목록 사용 금지)
  - 응답서에 인용한 수정 본문은 *italic* 으로 표기
  - 응답은 번호 없이 줄글(prose)로 작성 — 감사 → 입장 → 근거 → 조치를 한 문단으로 서술
  - 수정 위치는 lead-in 방식 — 위치를 문장 앞쪽에 먼저 밝힌 뒤 수정문을 인용 (뒤에 "(See ...)" 붙이지 않음)
  - hyphen, em-dash 사용 금지
  - reviewer를 설득하는 어조
- 본문 수정 **최소 변경(minimal change) 원칙** 추가 — 각 코멘트 해소에 필요한 최소한의 문장 변경만, 장황하지 않게 concise 하게 처리
- 작성 중 체크리스트를 새 서식 규칙에 맞게 갱신

### v0.8.0 (2026-06-16)

**Style Workflow, Linting, Agent 지침 정리**

- writing-style 자료를 `knowledge/` reference evidence와 분리하여 최상위 `Style/` workflow로 정리.
- `Style/style_guide.md` 추가: style-anchor 추출 규칙, PDF-to-MD mirror 규칙, publisher generic filename 처리 규칙.
- `Style/terminology.md`를 spine surgery, trial, AI/radiomics, reporting context 전반의 preferred/forbidden terminology registry로 확장.
- `docs/drafting_protocol.md`, `docs/section_templates.md` 추가: outline → evidence-bound draft → style pass → QC 작성 순서 강제.
- `scripts/lint_manuscript.py` 추가 및 draft/table template 수정: Windows에서 `python scripts/lint_manuscript.py drafts --quiet` 통과.
- `AGENTS.md` 추가: agent bootstrap 지침이며 `CLAUDE.md`를 authoritative source of truth로 명시.
- `.gitignore` 업데이트: 저작권 PDF와 private style-anchor summary는 local-only로 유지하고, 공개 workflow 파일과 예시는 commit 가능하게 정리.

### v0.7.1 (2026-05-15)

**용어 사전 및 Draft Plan 템플릿**

- `Style/terminology.md` 추가 — BESS/척추 수술 분야 표준 용어 registry
  - 60개 이상 항목: 수술 기법명, 기구, 결과 지표, 연구 설계, 통계, 합병증 용어
  - 흔한 실수 목록 (creatine phosphokinase vs creatinine kinase; assessor-blind vs double-blind; VAS vs NRS 등)
- `docs/draft_plan_template.md` 추가 — 10개 항목 draft plan 완성형 템플릿
  - Claim→Citation Mapping 테이블 (Introduction/Methods/Discussion)
  - 승인 체크리스트 (Phase 4 진행 전 10개 항목 완결 확인)
- CLAUDE.md Phase 1: 목표 저널 인용 형식 확인 및 Style 앵커 검토 단계 추가
- CLAUDE.md: File Roles 테이블, Phase 3 워크플로우, Quick Commands 업데이트
- 수정: `profile/journals.md` 인용 예시 오류 수정 — TSJ는 6명 후 et al. (기존 3명); BJJ는 전저자 나열, et al. 사용 안 함

### v0.7.0 (2026-05-14)

**인용 품질 및 스타일 일관성**

- `Style/` 추가 — own, landmark, target-journal 스타일 앵커
  - 2018 Spine — 우울증과 만성 요통 단면 연구 (KNHANES)
  - 2020 Spine J — 양방향 내시경 vs 현미경 감압 수술 RCT
  - 2023 Spine J — 양방향 내시경 vs 현미경 디스크 수술 RCT
  - 2024 Neurospine — BESS 안전성 프로파일: 2개 RCT 통합 분석
  - 2025 Bone Joint J — ENDOBH 다기관 RCT (6개 기관)
  - 각 파일: 전체 인용, 핵심 용어 표, methods boilerplate, 데이터 포함 핵심 주장
- CLAUDE.md Rule 8: **Claim→Citation Mapping** 추가 — draft_plan.md 10번째 필수 항목
  - 작성 전 핵심 주장 ~20개와 근거 논문 매핑
  - Introduction background (5–8), Methods rationale (2–3), Discussion comparisons (5–8)
- CLAUDE.md: Phase Completion Criteria 3→4 업데이트 (필수 항목 9→10개)
- `profile/journals.md` 추가 (로컬 전용, gitignored) — 8개 목표 저널 인용 형식 (실제 논문 검증)
  - The Spine Journal: bracket [N], 6명 후 et al.
  - Spine (Phila Pa 1976): superscript, "(Phila Pa 1976)" 필수
  - Bone Joint J: 전저자 나열, Vol-B(issue) 형식
  - Neurospine: 3명 후 et al.
  - 추가: J Neurosurg Spine, Global Spine J, Clin Orthop Relat Res, Asian Spine J
- `profile/authors.md` 5명 ORCID 추가 (로컬 전용, gitignored)

### v0.6.0 (2026-04-18)

**Writing Guide 대규모 리팩터링** — `docs/writing_guide.md` 내부 버전 v0.3.0 → v0.4.0

- CLAUDE.md(orchestrator)와 writing_guide.md(rules)의 **역할 분리**
  - CLAUDE.md "Natural Academic Writing Style" 섹션을 pointer 전용으로 축소 (~115줄 제거)
  - 모든 작문 스타일 규칙, 표, 예시를 writing_guide.md로 통합
- **신규 섹션: Style Reference Tables** (writing_guide.md)
  - Voice & Tense by Section (Abstract/Intro/Methods/Results/Discussion/Conclusion 6개 섹션)
  - Transition Words (but → nonetheless)
  - Verb Upgrades (showed → demonstrated)
  - Common Corrections (elderly → older adult 등)
  - Statistical Notation (italic *p*, 범위에 en-dash, *p* = 0.000 금지)
  - Hedging Language (Discussion용 4단계 가이드: Strong/Moderate/Weak/Very weak)
- **신규 섹션: Writing Principles (4 Pillars)** (writing_guide.md)
  - Clarity, Conciseness, Objectivity, Consistency 및 확장 예시
- **General Principles 6개 규칙 확장**:
  - 원고 본문 bold 텍스트 금지
  - 약어 1회 정의 규칙
  - 통계 방법이 아닌 임상 소견을 문장 주어로
  - 동의어 혼용 금지 (dural tear ↔ durotomy 등) + draft_plan.md 용어 선택
  - 숫자 서식 일관성 (소수점, 단위)
  - 문두 숫자 금지 (풀어 쓰거나 재구성)
- **Results 섹션**: 비유의 p-value 생략 가이드 추가 (primary outcome 예외)
- **Discussion 섹션**: 3개 신규 하위 섹션
  - 구체적 숫자/p-value 금지 (문헌 비교 예외)
  - 비유의 결과에 대한 방향성 추세 프레이밍 금지
  - 과장 금지 목록과 함께 중립적 어조
- **Tables 섹션**: 2개 신규 Tip
  - Methods Statistics와 Table 각주의 역할 분리
  - 사전 지정 민감도 분석은 Supplementary Table로

**파일 간 일관성 수정**

- CLAUDE.md Phase 2: `docs/statistical_analysis_guide.md` 명시적 참조 + `analysis_plan.md` 필수 항목(endpoint 위계, 검정법, 다중비교, 결측 처리)
- CLAUDE.md Phase 6 QC: 라운드별 책임 주석 (Claude / Dr. Editor / Dr. Statistician) + CRITICAL vs RECOMMENDED 표기
- CLAUDE.md Phase 3→4 Completion Criteria: `draft_plan.md` 9개 필수 항목 전체 나열로 확장
- `docs/revision_guide.md`: 라운드별 재수행 체크리스트와 제출 전 체크리스트를 갖춘 "QC Re-run for Revision" 섹션 신규
- `docs/evidence_guide.md`: Search Log 쿼리 예시를 실제 PubMed 문법으로 업데이트 (field tag `[tiab]`/`[MeSH]`, boolean AND/OR/NOT, 따옴표 구문)

### v0.5.2 (2026-04-15)

- 전체 문서의 파일 간 불일치 수정
- Figure 형식 워크플로우 업데이트: 초안용 PNG (300 DPI), 최종 제출용 LZW 압축 TIFF (600+ DPI), PPT/vector는 옵션
- `save_figure()` 템플릿 업데이트: `draft=True`(PNG) / `final=True`(TIFF LZW) 파라미터 분리
- CLAUDE.md revision 구조와 File Roles 표에 `review/reviewer_comments_REV{N}.md` 추가
- `analysis_plan.md` placeholder를 `[FROM CLAUDE.md]`에서 사용자 친화적인 `[연구 설계 입력]`으로 변경
- `revision_guide.md` 파일 구조를 CLAUDE.md와 정렬 (R1→REV1 네이밍 규칙)
- `qc_guide.md` QC 로그와 Final Sign-off에 Round 4 템플릿 추가
- `statistical_analysis_guide.md` figure 출력 형식에 TIFF 포함하도록 업데이트
- `checklist_guide.md` figure 제출 요건 업데이트 (TIFF LZW 600+ DPI)

### v0.5.1 (2026-04-15)

- Analysis Plan Mandatory (Critical Rule #7) 추가 — 통계 분석 실행 전 `analysis_plan.md`를 작성·승인해야 함
  - 멀티 논문 시 논문별 analysis plan (`data/paper{N}_xxx/analysis_plan.md`)
  - 필수 내용: 연구 질문, 선정/제외 기준, 변수 정의, 검정법 선택 근거, 유의수준
- Draft Plan Mandatory (Critical Rule #8) 추가 — 섹션 작성 전 `drafts/draft_plan.md`를 작성·승인해야 함
  - 필수 내용: key message, 톤/voice, 필수 참고문헌, 근거 갭, table/figure 계획, introduction/discussion 개요, limitation point
  - 멀티 논문 시 논문별 draft plan
- Model Selection by Phase (Critical Rule #9) 추가 — 비용 효율적 모델 가이드
  - Opus 권장: Analysis Plan, Draft Plan, Revision (전략적 단계)
  - Sonnet 기본 + Opus 선택: 초안 작성, Style Polish, QC (계획 기반 실행)
  - Draft Plan 작성 시 Plan Mode(`/plan`) 권장
- 워크플로우 단계 재번호 (7 → 8단계): Analysis와 Drafting 사이에 Phase 3 (Draft Plan) 추가
- Phase Completion Criteria에 draft_plan.md 승인 게이트 업데이트

### v0.5.0 (2026-04-14)

- QC Round 2 (참고문헌 검증)에 4개 신규 서브체크 강화:
  - 2.5 Placeholder Reference Detection — 가짜/임시 인용 감지 ([ref1], [TBD], [X] 등)
  - 2.6 Order of Appearance Check — Vancouver 스타일 순서대로 인용 번호 부여 검증
  - 2.7 Reference Format Consistency — 전체 참고문헌의 서지 형식 통일성 점검
  - 2.8 Citation Distribution Check — 섹션별 인용 균형, 자기인용 비율, 최신성
- Reference List Integrity (2.4) 강화 — 번호 연속성 및 중복 번호 점검 추가
- QC 로그 템플릿에 Round 2 강화 섹션 업데이트
- 파일 버전 관리 규칙 (Critical Rule #5) 추가 — 날짜 기본(`_YYMMDD`), `_v1`, `_REV1`, `_FINAL`
- 멀티 논문 조직화 (Critical Rule #6) 추가 — data, results, drafts, output, review의 논문별 서브폴더
- 멀티 논문 프로젝트 구조 다이어그램 추가 (docs/knowledge/scripts 공유, 논문별 폴더 분리)
- Revision 폴더 구조 추가 — `drafts/revision/REV{N}/`, `output/revision/REV{N}/`
- Recommended Workflow에 Phase 7 (Revision)과 QC 재수행 요건 추가
- Phase Completion Criteria에 Submit → Revision 경로 업데이트
- File Roles 표에 revision 폴더 엔트리 업데이트

### v0.4.0 (2026-04-09)

- `docs/revision_guide.md` 추가 — 리뷰어 응답 및 개정 가이드
- `docs/figure_guide.md` 추가 — 출판 품질 figure 생성 가이드
- `drafts/00_cover_letter.md` 추가 — 간결한 cover letter 템플릿
- CLAUDE.md 업데이트: 프로젝트 구조, file roles, revision 및 figure용 Quick Commands
- 프로젝트 구조에서 Spine GraphRAG 프로젝트 고유 참조 제거

### v0.3.0 (2026-03-09)

- `docs/statistical_analysis_guide.md` 대규모 재작성 (v0.2.1 → v0.3.0)
  - Statistical Parsimony, Analysis Hierarchy, Clinical Significance, Subgroup Analysis, Sensitivity Analysis
  - Methods Statistical Section Checklist (ICMJE/SAMPL 기준 10개 필수 항목)
- 통계 일관성을 위해 `docs/writing_guide.md`, `docs/expert_roles.md`, `docs/qc_guide.md` 업데이트

### v0.2.5 (2026-03-09)

- `scripts/search_pubmed.py` 추가 — NCBI E-utilities API 사용 PubMed 검색 도구 (MCP 불필요, 외부 패키지 불필요)
- 슬래시 명령어 추가: `/search-evidence [query]`, `/import-doi [doi]`

### v0.2.4 (2026-03-04)

- LF 줄바꿈 정규화를 위한 `.gitattributes` 추가
- `.DS_Store`, 로컬 설정, IDE 설정에 대한 `.gitignore` 규칙 추가

### v0.2.3 (2026-02-15)

- DOCX 변환 규칙을 위한 `docs/docx_guide.md` 추가
- 날짜 접미사 output 파일, title page와 table DOCX 파일 분리

### v0.2.2 (2026-02-10)

- evidence registry에서 evidence guide 분리
- 상세 요약 지침을 갖춘 `docs/evidence_guide.md` 추가

### v0.2.1 (2026-02-07)

- 다양한 구조적 수정 및 템플릿 개선

### v0.2 (2026-02-03)

- Statistical Analysis Guide 추가
- Table/Figure/Results 중복 방지 규칙 추가

### v0.1 (초기)

- 기본 프로젝트 구조
- Writing guide, expert roles, checklists, QC guide
