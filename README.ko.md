<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
    <img src="assets/logo.png" width="220" alt="ManuWright, the careful senior author">
  </picture>
</p>

<h1 align="center">ManuWright</h1>

<p align="center">
  <em>확인하지 않은 논문은 인용하게 두지 않는 사람.</em>
</p>

<p align="center">
  <a href="https://github.com/grotyx/Academic_writing_c_claudecode/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/grotyx/Academic_writing_c_claudecode/tests.yml?style=flat-square&color=111111&label=tests" alt="Tests"></a>
  <img src="https://img.shields.io/github/v/tag/grotyx/Academic_writing_c_claudecode?style=flat-square&color=111111&label=release" alt="Release">
  <img src="https://img.shields.io/badge/python-3.10%2B-111111?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/works%20with-5%20agents-111111?style=flat-square" alt="Works with 5 agents">
  <img src="https://img.shields.io/badge/license-CC%20BY%204.0-111111?style=flat-square" alt="CC BY 4.0">
</p>

<p align="center">
  <strong>계획 먼저 &middot; 모든 인용은 등록된 근거로 &middot; 모든 수치는 데이터에서 &middot; 제출 전 게이트</strong><br>
  <sub>AI 에이전트용 의학 논문 작성 워크플로. Claude Code, Codex, Antigravity, opencode, Muse 가 검증 엔진 하나를 함께 씀.</sub>
</p>

<p align="center">
  <sub><a href="README.md">English</a> &middot; <a href="README.ja.md">日本語</a> &middot; <a href="README.zh.md">中文</a></sub>
</p>

---

어느 연구실에나 한 명씩 있는 그 선배 저자를 떠올려 보자. 초고를 펜을 쥔 채로 읽는다. 한 문장에 동그라미를 치고 조용히 묻는다. *"이건 어느 논문에 나와?"* 숫자에 동그라미를 친다. *"어느 표야?"* 그가 서명하기 전에는 아무것도 연구실 밖으로 나가지 않는다.

ManuWright 는 그 사람을 AI 에이전트 안에 넣는다.

## 쓰기 전 / 쓴 후

계획이 정해지기도 전에 에이전트에게 Results 를 써 달라고 한다.

ManuWright 가 없으면 에이전트는 매끄러운 문장을 쓰고, 그럴듯하지만 존재하지 않는 논문을 인용하고, 읽어 본 적 없는 평균값을 반올림해 넣는다.

ManuWright 가 있으면:

```text
BLOCKED by workflow gate (Rule 8): drafts/draft_plan.md has not been approved.
Create the draft plan first, get author approval, then draft sections.
```

계획이 승인된 뒤에도 모든 주장은 검사기를 통과해야 한다.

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

## 동작 방식

```text
 evidence.md   ┐
 results/*.csv ┼──▶ approved plan ──▶ draft ──▶ gates ──▶ QC ×3 ──▶ signed build
 style spec    ┘                                  ├ citations
                          ▲                       ├ numbers
                    hooks block                   └ semantic review (independent)
                    writes without it
```

| 보장하는 것 | 강제하는 곳 |
|---|---|
| 승인된 draft plan 전에는 섹션을, 승인된 analysis plan 전에는 분석 코드를 쓸 수 없음 | 에이전트 hook (Claude Code, Codex) 과 `manuwright verify` |
| 모든 `[EVID:id]` 가 `knowledge/evidence.md` 에 검증된 출처로 등록돼 있음 | `manuwright citations` |
| 보고하는 모든 수치가 `results/*.csv` 에 있음 | `manuwright numbers` 와 result binding |
| 출처·계획·엔진이 바뀌면 리뷰가 stale 이 됨 | 모든 기록에 sha256 스냅샷 |
| 제출에는 사람의 서명, AI 사용 공개, 완료된 체크리스트가 필요함 | `manuwright verify --profile submission` |
| 문장이 챗봇이 아니라 high-impact 임상 저널처럼 읽힘 | 학술 문체 모드: 초안마다 스타일 카드, 편집마다 문장 검사 (`strict` 는 차단) |

엔진은 승인이나 리뷰를 만들어 내지 않는다. 사람이 내린 결정을 기록할 뿐이다.

## 학술 문체 모드

에이전트가 초고부터 챗봇 말투가 아닌 의학 학술지 말투로 쓰게 한다. 기준은 2019~2022년(생성형 AI 이전) JAMA Surgery, JAMA Network Open, Lancet, BMJ, Nature 의 공개 라이선스 원저 33편에서 측정한 값이다. 배포되는 것은 숫자뿐이며(`docs/academic_style/reference_profile.json`) 논문 원문은 GitHub 에 올리지 않는다. 예를 들어 "used" 는 345회, "utilized" 는 1회였고, delve, underscore, "plays a crucial role" 은 한 번도 나오지 않았다.

채팅으로 쓰면 된다.

| 이렇게 말하면 | 일어나는 일 |
|---|---|
| "서론 써줘", "고찰 다시 써줘" | 그 섹션 카드(문단 구조, 표현집, 모범 문단, 측정 목표치)를 읽고 씀 |
| "고쳐줘" | 편집할 때마다 문장 검사 결과가 나오고, 에이전트가 고침. *MUST FIX* 는 AI 말투, *consider* 는 제안이라 그대로 둬도 됨 |
| "이 폴더로 내 문체 배워줘" | 좋은 논문 3편 이상(내 논문이나 목표 저널 논문)을 측정해 모든 카드에 그 문체를 더함 |
| "내가 고친 거 배워줘" | 내가 초안을 고친 방식에서 규칙을 제안. 내가 승인한 규칙만 적용 |
| "과장 표현 검사해줘", "참고문헌 다시 확인해줘" | 근거보다 센 표현, 철회 논문과 틀린 DOI |
| "학술 모드 엄격하게 해줘" / "꺼줘" / "켜줘" | `strict` 는 AI 말투 문장을 막고, 기본 `academic` 은 알려 주고, `off` 는 둘 다 끔 |

논문 폴더 안에서만 작동한다. 문체를 고쳐도 사실은 바뀌지 않는다: 인용, 숫자, *p* 값, Table/Figure 참조가 바뀌면 `manuwright style preserve` 가 실패한다. 따라 하기: [설명서 6절](docs/manual.ko.md#6-학술-문체-모드).

**가르친 것은 쌓인다.** "앞으로는 utilized 대신 used로 써", "기억해줘: Spine은 P 대문자", "공동저자 김철수 추가해줘"라고 하면 에이전트가 개인 라이브러리(`~/.manuwright/library`: 용어 규칙, 메모, 팀 정보)에 저장한다. 추가만 하고 덮어쓰지 않는다. 새 논문은 처음부터 이걸 갖고 시작하고, 이미 만든 논문도 세션을 열 때 새 항목만 받아 온다. 내가 고친 방식에서 승인한 규칙도 여기에 쌓인다. "라이브러리 최신으로 받아줘"는 `manuwright library sync --pull`, "이 논문 것을 라이브러리에 올려줘"는 `--push`.

## 설치

방법은 두 가지, 엔진은 하나. 하나를 고르면 된다.

**A. 템플릿 (설치 없음).** 저장소를 clone 해서 그 안에서 쓴다. Claude Code 는 `.claude/` 를, Codex 와 Antigravity 는 `AGENTS.md` 를 읽는다.

```sh
git clone https://github.com/grotyx/Academic_writing_c_claudecode my-paper
```

**가장 쉬운 방법: 한 줄로 모두 설치.** 처음 쓰는 사람용. 어떤 AI 를 구독하는지(Claude, ChatGPT, Google Gemini) 묻고 그 도구(Claude Code, Codex, Antigravity)만 설치한다. uv, Node.js, ManuWright, VS Code 와 해당 확장, Obsidian 과 RefWright(새 라이브러리 vault, MCP 켬)를 설치해 서로 연결하고, 첫 논문 폴더를 만들어 VS Code 로 연다. macOS 는 관리자 암호가 필요 없고, 다시 실행해도 안전하다(있는 것은 건너뜀). Windows 는 일반(관리자 아님) PowerShell 에서 실행하며, 실제 PC 에서 시험했다.

```sh
# macOS: Terminal
curl -fsSL https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.27/install/install.sh | bash
```

```powershell
# Windows: PowerShell (not as administrator)
[Net.ServicePointManager]::SecurityProtocol='Tls12'; iex ([Text.Encoding]::UTF8.GetString((iwr https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.27/install/install.ps1 -UseBasicParsing).RawContentStream.ToArray()))
```

**B. 설치형 엔진.** 모든 논문에 CLI 하나, 그리고 에이전트별 어댑터.

```sh
uv tool install manuwright
# 또는: pip install manuwright  |  특정 태그: uv tool install git+https://github.com/grotyx/Academic_writing_c_claudecode@v1.11.27
manuwright agents install --dry-run     # preview, then run without --dry-run
manuwright setup                        # picks the main model and reviewers for you; updates, Obsidian
manuwright init my-paper
manuwright target                      # inside the paper: target journal + Word style
```

| 에이전트 | `manuwright agents install` 이 추가하는 것 | plan-first 강제 |
|---|---|---|
| Claude Code | plugin `manuwright@manuwright`: skill + hook | hook 이 쓰기를 막음 |
| Codex | plugin `manuwright@manuwright`: skill + hook (처음 한 번 신뢰) | hook 이 `apply_patch` 를 막음 |
| Antigravity (`agy`) | skill 이 든 plugin | `manuwright verify` |
| opencode | `~/.config/opencode/skills` 의 skill | `manuwright verify` |
| Muse | 사용자 skill | `manuwright verify` |

**업데이트.** `manuwright update` 가 최신 릴리스를 설치한 뒤 에이전트 어댑터도 이어서 갱신한다(`manuwright agents update`; 건너뛰려면 `--no-agents`). 이어서 등록된 모든 논문의 에이전트 규칙을 묻지 않고 갱신한다(`manuwright init --refresh-rules --all --auto`; ManuWright 가 만든 뒤 손대지 않은 AGENTS.md/CLAUDE.md 만 바뀌고 .bak 보관, 직접 쓰거나 고친 파일과 다른 엔진 버전을 고정한 논문은 그대로). Claude Code 나 Codex 로 논문 폴더를 열면 세션 시작 때 그 논문의 규칙도 스스로 갱신하므로, Windows 나 아직 등록되지 않은 논문도 빠지지 않는다. `manuwright check` 는 버전, 에이전트별 플러그인, 메인 모델, OpenRouter 키, 자동 업데이트, 논문 규칙이 최신인지 한 화면에 보여 주고 ✗ 마다 고치는 명령을 알려 준다. `manuwright config set auto-update on` 으로 patch 자동 업데이트를 켤 수 있다. 하루 한 번 확인하고, 논문의 현재 리뷰를 무효로 만들 업데이트는 적용하지 않는다. Windows(uv 설치)에서는 실행 중인 `manuwright.exe` 를 교체할 수 없어, `manuwright update` 가 새 PowerShell 창을 열고 그 창이 ManuWright 가 닫히기를 기다렸다가 새 버전 설치, 에이전트 어댑터와 논문 규칙 갱신까지 이어서 한다. 창을 열 수 없으면 같은 단계를 한 줄(`uv tool install --force ...; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }`)로 출력하니 새 PowerShell 창에 붙여 넣는다. 템플릿 사용자는 `git pull`, 또는 [이전 가이드](docs/migration_guide.md) 참고.

**삭제.** `claude plugin uninstall manuwright@manuwright`, `codex plugin remove manuwright@manuwright`, `agy plugin uninstall manuwright`, `muse skills uninstall manuwright`, 그다음 `uv tool uninstall manuwright`.

## 명령

| 명령 | 하는 일 |
|---|---|
| `manuwright init [folder]` | 논문 폴더 시작: manifest, 계획 템플릿(미승인), 근거 목록, 에이전트 규칙 |
| `manuwright rules [keyword]` | 워크플로 규칙 전체 또는 한 절 출력 |
| `manuwright check` | 버전·에이전트 플러그인·메인 모델·키·자동 업데이트·갱신할 논문을 한 번에 점검하고 고치는 명령 제시 |
| `manuwright mode academic\|strict\|off` | 학술 문체 모드: 스타일 카드 + 편집마다 문장 검사; `strict` 는 AI 말투가 든 쓰기를 차단 |
| `manuwright style learn <논문들>` / `style card <section>` | 좋은 논문 코퍼스(내 문체, landmark, 목표 저널) 측정 / 섹션 스타일 카드 출력 |
| `manuwright bind [--write]` | 수치 연결 제안: 본문 숫자마다 결과 CSV 칸을 연결. 표의 맥락과 여러 칸에 있는 숫자는 `review/bindings_overrides.json` 으로 정하고, 추측해 채우지 않음 |
| `manuwright track-changes OLD.md NEW.md -o OUT.docx` | 수정본을 Word 수정 내용 추적(tracked changes) 파일로 (`"tracked_baseline"` 이 있으면 `build` 가 만듦) |
| `manuwright figure SPEC.json [--check]` | 결과 CSV 에서 forest·막대·선그래프를 그리고 출처 기록을 남김. CSV·spec·스타일·이미지가 바뀌면 `verify` 가 실패로 잡음 |
| `manuwright disclose [--check]` | `ai_usage` 기록으로 AI 사용 고지 문구 제안(참고문헌 앞 고지문, Methods 문장, 캡션) 및 기록 검사 |
| `manuwright claim-strength drafts` | 인용 문장의 표현이 근거의 `Claim Strength`(speculative, observed, supported, strong)보다 센지 검사 |
| `manuwright search audit` | evidence.md 항목을 PubMed 와 다시 대조: 제목·저자·연도·저널 가중 일치도, DOI 불일치, 철회, 우려 표명, 정정 |
| `manuwright blind-review packet` / `check` | 응답 편지를 가린 채 먼저 판정을 기록하는 revision 재검토 (편지의 설득에 끌려가지 않음) |
| `manuwright journal fit [저널]` / `suggest` | 투고 전: 이 저널에 맞는지(그 저널의 같은 주제 게재 기록, 단어·참고문헌 제한, 그 저널 편집자 관점 리뷰), 또는 비슷한 연구가 많이 실린 저널 추천; `journal list --build` 는 내 분야(참고문헌에서 자동 감지, 또는 `--preset`/`--category`) 상위 50% 저널 목록을 내 컴퓨터에 만든다 |
| `manuwright style edits <ai> <edited>` / `--apply` | AI 초안을 내가 고친 방식에서 규칙을 배움; 내가 체크한 규칙만 `Style/terminology.md` 에 반영 |
| `manuwright style flow <file>` | 원고의 문단 순서(배경·공백·목적, 주요 결과·비교·한계 ...)를 내 논문에서 배운 순서(없으면 일반적 순서)와 비교 |
| `manuwright library term` / `note` / `sync [--pull\|--push]` | 용어 규칙이나 메모를 모든 논문에 남김; 논문과 개인 라이브러리를 맞춤(추가만, 덮어쓰지 않음) |
| `manuwright guide [name ...]` | 규칙이 인용하는 엔진 가이드(`docs/<name>.md`) 목록 또는 내용 출력 |
| `manuwright verify --project project.json --profile draft\|revision\|submission` | 그 단계의 모든 검사 실행 |
| `manuwright citations \| numbers \| abstract \| crossrefs \| lint ...` | 파일 하나에 검사기 하나 실행 |
| `manuwright gate` / `verify-all` | 단계 게이트 기록을 실제 검사 결과와 대조 |
| `manuwright search "<query>"` | PubMed 검색 후 근거 항목 출력 |
| `manuwright packet` / `build` | 로컬 리뷰 packet / 게이트를 통과해야 되는 DOCX 빌드 |
| `manuwright update`, `agents install\|update`, `config` | 릴리스, 에이전트 어댑터, 자동 업데이트, main 모델과 검토자 모델 |
| `manuwright obsidian status\|connect`, `evidence import-obsidian <citekey>` | 선택(권장): Obsidian "[RefWright](https://github.com/grotyx/rag-obsidian)" 라이브러리를 모든 에이전트에 연결; vault 참고문헌을 `evidence.md` 로 가져오기 |

템플릿에는 Claude Code 용 slash command 도 들어 있다: `/verify`, `/search-evidence`, `/import-doi`, `/style-pass`, `/verify-claims`, `/suggest-citation`, `/cite-stance`, `/evidence-table`, `/paper-debate`, `/critical-review`, `/editor-review`.

## 내 Obsidian 라이브러리 (선택, 권장)

참고문헌을 Obsidian에서 관리한다면 같은 저자가 만든 플러그인 **[RefWright](https://github.com/grotyx/rag-obsidian)**(옛 이름 "Academic Paper Citation Manager", [Obsidian 커뮤니티 플러그인](https://community.obsidian.md/plugins/academic-paper-citation-manager))를 함께 쓰세요. PubMed 가져오기, AI 요약, MeSH 태그, `[@citekey]` 인용을 제공하고, 노트 자체가 데이터베이스입니다. 이 플러그인의 MCP 서버로 모든 에이전트가 원고를 쓰면서 라이브러리를 검색합니다.

```sh
manuwright obsidian install          # plugin into a vault, offers MCP access (skip if installed)
manuwright obsidian connect          # register its MCP server (rag-obsidian) with each agent
manuwright evidence import-obsidian <citekey>
```

볼트는 문헌을 찾는 곳이고, 인용할 수 있는 것은 `knowledge/evidence.md`에 등록된 항목뿐입니다. 가져온 노트는 CSL 필드가 인용 정보가, 플러그인의 AI 요약이 요약 칸이 되며, `[EVID:<citekey>]`로 인용하고, 전문을 읽기 전까지 `abstract-only`로 남습니다. 에이전트가 라이브러리를 쓰는 동안 Obsidian을 열어 두고 MCP 접근을 켜 두세요. 따라 하기: [설명서 3b절](docs/manual.ko.md#3b-내-obsidian-라이브러리-선택-권장).

<p align="center"><img src="docs/images/manual/43_obsidian_import_evidence.png" width="720" alt="Obsidian 라이브러리의 참고문헌을 evidence.md로 가져오기"></p>

## 워크플로

| 단계 | 사람과 에이전트가 하는 일 | 게이트 |
|---|---|---|
| 1 준비 | 주제, 저널, 연구 설계; 참고문헌 등록 | `evidence.md` 에 출처 검증 |
| 2 분석 | 분석 계획, 스크립트, 결과 CSV, 표 | 스크립트 전에 계획 승인 |
| 3 원고 계획 | 핵심 메시지, 주장-인용 매핑, 개요 | 섹션 전에 계획 승인 |
| 4 초고 | Methods, Results, Introduction, Discussion, Conclusion, Abstract | 섹션마다 인용·수치·논리·제약 검사 |
| 5 문체 | 내 논문 exemplar 기반 저널 문체 | 측정 가능한 문체 지표 |
| 6 QC | 최소 3회; 체크리스트 (CONSORT, STROBE, PRISMA, CARE) | `review/qc_log.md` 에 기록 |
| 7 마무리 | DOCX 원고, title page, 표 | submission profile PASS + 사람의 서명 |
| 8 수정 | 응답서, 수정 섹션 | 모든 변경 주장과 모든 리뷰어 코멘트 검사 |

전체 규칙: [WORKFLOW.md](WORKFLOW.md). 예전 README 에 있던 내용(기능, 프로젝트 구조, 문서 목록): [docs/guide/overview.ko.md](docs/guide/overview.ko.md).

## FAQ

**논문을 대신 써 주나?** 에이전트가 정해진 규칙 안에서 초고를 쓰도록 돕는다. 메시지를 정하고, 계획을 승인하고, 서명하는 것은 저자다. 사람과 공동저자의 검토는 계속 필수다.

**내 컴퓨터 밖으로 나가는 게 있나?** 검사는 모두 로컬에서 돈다. 다른 모델에 글을 보내는 일(외부 리뷰, PubMed 검색)은 그 명령을 직접 실행할 때만 일어난다.

**실제 원고는 어디에 두나?** 비공개 폴더나 저장소에 둔다. 이 템플릿의 공개 clone 에는 두지 않는다. `manuwright init` 이 그런 폴더를 만들어 준다.

**왜 "ManuWright" 인가?** manuscript + *wright*. wright 는 "만드는 사람"이라는 옛말이다 (playwright 극작가, shipwright 조선공). 원고를 꼼꼼하게 짓는 사람.

## 문서

[사용자 매뉴얼](docs/manual.ko.md) &middot; [Harness 가이드](docs/harness_guide.md) &middot; [Workflow reference](docs/workflow_reference.md) &middot; [검증 프로토콜](docs/verification_protocol.md) &middot; [작성 가이드](docs/writing_guide.md) &middot; [QC 가이드](docs/qc_guide.md) &middot; [배포 설계](docs/distribution_plan.md) &middot; [변경 이력](CHANGELOG.ko.md)

## 저자

**박상민 교수, M.D., Ph.D.**, 정형외과학교실, 분당서울대학교병원, 서울대학교 의과대학. <https://sangmin.me/>

## 라이선스

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Copyright (c) 2026 박상민, 서울대학교 분당서울대학교병원. 출처를 밝히면 어떤 목적으로든 공유·수정할 수 있다. 전문: [LICENSE](LICENSE). 인용할 때는 [CITATION.cff](CITATION.cff)(GitHub 의 "Cite this repository")를 쓴다.
