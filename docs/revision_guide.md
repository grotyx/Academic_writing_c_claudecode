# Revision & Reviewer Response Guide (v0.6.8)

> v1.7.0 update: REVn now compares each section with its latest earlier revision, falling back to the initial draft only if unchanged in all previous revisions. Keep previous submissions immutable. The shared manifest explicitly lists the effective revised manuscript in publication order; see `docs/harness_guide.md`.

> 대응 전략을 정하기 전에 `/paper-debate <코멘트 주제> revision`으로 공동 저자(Codex)와 함께 reviewer 대응을 설계할 수 있다 (선택). 절차: `docs/debate_protocol.md`.

> 리뷰어 코멘트 대응 및 수정 원고 작성을 위한 가이드

---

## 개요

논문 투고 후 리뷰어 코멘트를 받으면:

1. **코멘트 전체를 먼저 읽는다** — 바로 답하지 않고 하루 이상 숙고
2. **공저자와 논의** — 대응 전략 수립
3. **Comment별 분류** — Major/Minor/Editorial 구분
4. **Point-by-point 응답서 작성**
5. **원고 수정** — 변경 사항 추적 (Track Changes)
6. **최종 검토** — 응답서 ↔ 수정 원고 일치 확인

---

## Response Letter 구조

### 기본 형식

> **서식 원칙:** `Author_response_220803_Final.docx` 양식을 따른다. 작업용 Markdown은 `docs/response_letter_template.md` 형식을 사용하고, `scripts/compile_response_docx.py`로 DOCX를 생성한다. Reviewer heading, Response 문단, 수정 위치, 수정 본문 인용은 Bold로 출력하고, reviewer comment는 일반체로 둔다. `[CHANGE]` 마커는 작업용 Markdown에만 남기며 DOCX 생성 시 기본적으로 제거한다.

```markdown
Dear Editor,

Thank you for the opportunity to revise our manuscript entitled "[TITLE]"
(Manuscript No. [NUMBER]). We appreciate the constructive comments from
the reviewers, which have helped us improve the manuscript. We provide a
point-by-point response to each comment below.

Reviewer #1:

Comment 1) [리뷰어 코멘트 원문 그대로 복사]

[CHANGE]
comment_id: R1-C1
claim: [원고 변경 사항 요약]
section: [수정된 섹션 파일명]
expected_terms: [diff에서 확인할 핵심 용어]
[/CHANGE]

Response: [응답을 줄글로 작성. 감사, 입장, 근거, 조치를 자연스럽게 한 문단으로 이어서 서술한다.]

Location: Page X, Line Y

Revised text:
"[수정된 원고 문장을 그대로 인용한다.]"

Comment 2) ...
...

Reviewer #2:
...
```

### 형식 규칙

| 항목 | 규칙 |
|------|------|
| Bold 사용 | DOCX 생성 시 제목, reviewer heading, Response 문단, 수정 위치, 수정 본문 인용, reviewer closing에 적용 |
| 인용 본문 | `Revised text:` 다음에 수정 원고 문장을 그대로 적는다. DOCX에서는 bold로 출력된다 |
| 그 외 서식 | 서식 없음 — heading, 색상, 들여쓰기, 표, bullet/번호 목록 모두 사용 금지 |
| 응답 형식 | 번호를 붙여 항목화하지 않고 **줄글(prose)** 로 작성. 감사 → 입장 → 근거 → 조치를 한 문단으로 이어서 서술 |
| 문장 부호 | hyphen, em-dash 사용 금지. 쉼표·마침표로 문장을 끊어서 처리 |
| 문체 | reviewer를 **설득하는** 어조 — 근거를 들어 차분하게 납득시키되 방어적이지 않게 |
| 리뷰어 코멘트 | 원문 그대로 복사 (수정 금지) |
| 수정 위치 | **문장 앞쪽에 먼저** 명시한 뒤 수정문을 인용 (lead-in 방식). 위치는 수정 원고 기준으로 구체적으로 ("In the Methods (paragraph 2), the revised text now reads...", "Table 2", "Page 8, line 15"). 뒤에 괄호로 "(See ...)"를 붙이는 방식은 사용하지 않음 |
| 수정 텍스트 | 위치를 밝힌 직후 변경된 문장을 직접 인용한다. DOCX에서는 bold로 출력된다 |
| 호칭 | 3인칭 사용 ("We agree with the reviewer..." ✅, "We agree with you..." ❌) |

### 변경 추적 마커 ([CHANGE]) — 검증 게이트용

> ghost-revision(응답서는 "고쳤다"는데 원고는 안 바뀐 경우)을 검증 게이트가 잡아내기 위한 머신리더블 마커.
> 응답서의 **최종본**에서는 이 마커를 제거하고, 작업·검증 중에만 유지한다 (또는 주석으로 보관).

응답에서 원고 변경을 주장할 때마다 아래 마커를 첨부한다:

```
[CHANGE]
comment_id: R1-C3
claim: eligibility criteria를 명확히 하는 문장 추가
section: 04_methods
expected_terms: eligibility criteria; excluded; prior surgery
[/CHANGE]
```

검증 게이트는 `scripts/check_revision_claims.py`로 실행한다. 이 스크립트는 (a) 해당 revised 섹션 파일 존재, (b) `expected_terms`가 revised 섹션에 포함되는지, (c) 응답서의 `Revised text:` 문구가 revised 섹션에 실제로 있는지, (d) 원본 섹션 파일이 있으면 revised 섹션이 원본과 동일하지 않은지 확인한다. (e) v1.10.16부터 주장한 변경이 실제로 바뀐 자리에 있어야 한다: `Revised text:` 문장이 추가되거나 바뀐 문장 중에 있거나, `Revised text:`가 없으면 `expected_terms` **모두**가 바뀐 문장 안에 있어야 한다. 문장을 지우기만 한 개정은 `[CHANGE]`에 `type: deletion`을 적고 지운 자리 바로 앞뒤 문장을 가리키면 된다(v1.10.18: `type: deletion`이 없으면 앞뒤 문장은 변경으로 보지 않는다. claim의 단어로는 판단하지 않는다). 응답서가 `revision/REVn/` 밖에 있으면 개정 파일의 REVn으로 직전 제출본을 찾는다. v1.11.0부터 `Revision/rev2/`, `04_methods_rev2.MD`처럼 대소문자가 달라도 찾고, 링크된 revision 폴더나 섹션 파일은 오류(BLOCKED)로 보고한다. `drafts/paper2/`처럼 하위 논문 폴더의 파일은 그 논문 폴더와 비교한다. v1.11.1부터 `section:`에 `drafts\revision\REV1\04_methods_REV1.md`처럼 `\`를 써도 되고, 확장자를 적은 경로도 대소문자와 관계없이 찾으며 링크면 오류다. 회차가 붙은 파일(`REV1/04_methods_REV1.md`)을 답변서 옆의 같은 이름 사본보다 먼저 쓴다. v1.11.2부터 회차 없는 답변서(`review/response.md`)는 디스크의 최신 회차 파일을 보고, `section:`에 적은 파일명도 회차 폴더에서 먼저 찾는다. `drafts/paper2/revision/` 바로 아래 둔 답변서는 `drafts/paper2/`를 기준으로 본다. 상대 경로는 논문 폴더 밖을 찾지 않는다. HTML 주석 안의 변경은 개정으로 보지 않는다. 불일치 시 `GATE FAIL`을 출력하므로 원고를 고치거나 응답 문구를 수정한다 (최대 2회).

```powershell
python scripts/check_revision_claims.py drafts/revision/REV1/response_letter_REV1.md --strict
```

**응답 전수 커버리지 (`scripts/check_response_coverage.py`):** ghost-revision 게이트가 "주장한 변경이 진짜인가"를 본다면, 이 검사는 반대면 — **모든 리뷰어 코멘트에 응답이 존재하는가**를 본다. 누락 응답은 자동 reject 사유이므로 기본 fail(exit 1).

```powershell
python scripts/check_response_coverage.py drafts/revision/REV1/response_letter_REV1.md --comments review/reviewer_comments_REV1.md
```

- `RESPONSE_MISSING`(Response 블록 없음) / `RESPONSE_EMPTY` / `RESPONSE_PLACEHOLDER`(템플릿 `[...]` 잔존) — 실패
- `--comments`로 원본 코멘트 파일 대조 시 `COMMENT_UNANSWERED`(원본에 있는데 응답서에 없음) 실패, `COMMENT_EXTRA`·`COMMENT_GAP`은 경고
- 원본 파일이 `Reviewer #N` + `Comment N)` 구조로 파싱 안 되면 경고 후 대조 생략 (`--strict`면 실패) — 코멘트 수신 시 이 구조로 정리해 두면 대조가 작동한다

**응답 편지를 가린 재검토 (letter-blind re-review, v1.9.0):** 응답 편지를 diff 와 함께 읽으면 판정이 저자의 설명 쪽으로 끌려간다. 그래서 Response-alignment 를 세 단계로 기록한다(아이디어: academic-research-skills 의 re-review protocol, 재구현).

```powershell
manuwright blind-review packet --comments review/reviewer_comments_REV1.md --original drafts --revised drafts/revision/REV1 --out review/blind_REV1
# 1단계: review/blind_REV1/verdicts.md 의 expectation 을 revised/ 를 열기 전에 채운다 (완전 반영이면 원고가 어떻게 바뀌어야 하는가)
# 2A단계: original/, revised/, diffs/ 만 보고 blind_verdict (FULLY | PARTIALLY | NOT_ADDRESSED | MADE_WORSE | CANNOT_VERIFY) + anchor
# 2B단계: 그다음 응답 편지를 읽고 final_verdict. 판정이 바뀌면 basis (author_pointer | valid_rebuttal | scope_correction) 필수,
#        판정이 올라가면(PARTIALLY→FULLY 포함) final_anchor (수정 원고의 위치와 인용) 필수: 편지에만 있는 변경은 ghost revision
#        (v1.10.11) `파일.md: "인용"` 형식의 anchor 는 packet 의 revised/ 에 그 파일과 그 문장이 있어야 통과.
#        packet 은 표(table_*.md)·보충자료(supp*.md)도 담고, REV2 는 REV1 위에 겹친 원본과 비교한다
#        이번 수정에서 바뀌지 않은 섹션도 original/ 에 들어간다. "이미 Results 에 보고함, 수정 없음" 같은 답은
#        final_anchor 를 `original/05_results.md: "인용"` 으로 적는다(수정본이 있는 섹션은 revised/ 에서만 인용)
# 새 문제는 new_issue: regression: ... (수정이 만든 문제) 또는 previously_missed: ... (결정을 바꾸지 못함)
manuwright blind-review check review/blind_REV1/verdicts.md
```

packet 에는 응답 편지가 들어가지 않으며(이름이 response·rebuttal·letter 로 시작하는 파일은 제외; 리뷰어 코멘트는 "Reviewer #1:" / "Comment 1)" 형식이어야 packet 이 만들어짐), 검증 서브에이전트에게는 1·2A 단계에서 이 폴더만 준다. check 가 PASS 해야 `response_alignment: PASS` 를 기록할 수 있다.

After deterministic revision-claim checking and the letter-blind re-review, run the Revision-Alignment verifier in `docs/verifier_prompt_templates.md` to confirm that the response directly answers the reviewer and that the manuscript is not written in response-letter style. Record `revision_claims: PASS` and `response_alignment: PASS` in `review/gates/phase_08_revision.GATE.md`, then confirm the ledger:

```powershell
python scripts/check_gate.py review/gates/phase_08_revision.GATE.md --require-check constraint --require-check revision_claims --require-check response_alignment --require-check citation --require-check numbers --verify-hash artifact=drafts/revision/REV1/05_results_REV1.md --verify-hash evidence=knowledge/evidence.md --verify-hash results=results/table2_outcomes.csv
```

### 본문 수정 원칙

> **최소 변경(minimal change) 원칙:** 리뷰어 지적에 대응할 때 본문을 장황하게 다시 쓰지 않는다. 지적을 해소하는 데 필요한 **최소한의 문장 변경**만 가하여 concise 하게 처리한다. 기존 문장 구조를 최대한 유지하고, 필요한 부분만 정확히 수정한다.

---

## Comment 분류 및 대응 전략

### 분류 체계

| Category | 설명 | 대응 원칙 |
|----------|------|----------|
| **Major — Methodology** | 연구 설계, 통계, 대상군 관련 | 가장 먼저 대응, 추가 분석 필요 시 수행 |
| **Major — Interpretation** | 결과 해석, 결론 과장, 논리 관련 | 근거 기반으로 수정 또는 반론 |
| **Minor — Data/Presentation** | 테이블, 그림, 숫자 관련 | 즉시 수정 |
| **Minor — Writing** | 문법, 표현, 약어, 참고문헌 | 즉시 수정 |
| **Editorial** | 형식, 워드 수, 파일 형식 | 저널 규정대로 수정 |

### 코멘트별 Triage Posture (응답 작성 전 필수)

> 응답을 쓰기 **전에** 각 코멘트마다 세 가지 입장 중 하나를 먼저 정한다. 이 입장이 응답 문구와 `[CHANGE]` 마커, ghost-revision 게이트의 적용 여부를 결정한다.

| Posture | 언제 사용 | 응답서 문구 | `[CHANGE]` + ghost-revision 게이트 |
| --- | --- | --- | --- |
| **수용 (Accept)** | 지적에 전적으로 동의 → 원고를 고친다 | 감사 → 동의 → 수정 위치(lead-in) → `Revised text:` 인용. 템플릿 1·5 사용 | `[CHANGE]` **필수**. 주장한 변경이 revised 섹션에 실제로 존재해야 게이트 PASS (`expected_terms`·`Revised text:` 대조) |
| **부분수용 (Partial)** | 일부만 동의하거나 대안을 제시 → 고친 부분과 고치지 않은 부분이 공존 | 감사 → 동의 지점 명시 → 이견 지점과 근거 → 절충 조치(수정 위치 + 인용). 템플릿 2 사용 | `[CHANGE]` **필수** (실제로 변경한 부분에 한해). 변경 주장은 게이트로 검증되며, 고치지 않은 부분은 응답 문구에서 근거와 함께 명시 |
| **반박 (Rebut)** | 정중히 동의하지 않음 → 원고 변경 없음 | 감사 → "After careful consideration, we respectfully maintain..." → 근거 기반 반론(가능하면 문헌 인용) → 리뷰어 우려를 외교적으로 인정. 템플릿 3 사용 | `[CHANGE]` **사용 금지** (변경이 없으므로). 게이트에 ghost-revision 위반으로 잡히지 않음. 단, Limitations 등에 한 문장을 *추가*했다면 그 부분만 `[CHANGE]` 첨부 |

> **원칙:** 반박(Rebut)은 최대 1-2개로 제한한다(외교적 표현 가이드 참조). `[CHANGE]`가 붙은 모든 응답은 수정 원고에 변경이 실제로 반영돼야 하며, 그렇지 않으면 ghost-revision 게이트가 `GATE FAIL`을 출력한다. Revision Log의 Action 열(Revised / Rebutted)은 여기서 정한 posture와 일치시킨다.

### 대응 유형별 템플릿

> 모든 템플릿에서 수정 위치는 문장 앞쪽에 먼저 밝힌 뒤 수정문을 인용한다 (lead-in 방식).

#### 1. 동의하고 수정 (Agree & Revise) — 가장 흔함

```
We thank the reviewer for this insightful comment. In the [location],
we have revised the text accordingly, and the relevant sentence now
reads, "[revised sentence]."
```

#### 2. 부분 동의 (Partial Agreement)

```
We appreciate the reviewer's suggestion. While we agree that [agreed part],
we believe [different part] because [evidence/reasoning]. To address the
reviewer's concern, in the [location] we have [compromise action], which
now reads, "[revised sentence]."
```

#### 3. 정중한 반론 (Respectful Disagreement)

```
We appreciate the reviewer raising this important point. After careful
consideration, we respectfully maintain our original approach because
[evidence-based reasoning]. [Optional: cite supporting literature].
To acknowledge this perspective, in the Limitations section we have
added the following sentence, "[added sentence]."
```

#### 4. 할 수 없는 요청 (Cannot Implement)

```
We thank the reviewer for this suggestion. Unfortunately, [reason:
data not available / retrospective design limitation / beyond scope /
IRB constraints]. We acknowledge this as a limitation, and in the
Discussion section we have added the following statement, "[added sentence]."
```

#### 5. 오해 해소 (Clarify Misunderstanding)

```
We appreciate the reviewer's comment. We realize that our original
description may not have been sufficiently clear. To clarify, [explanation].
In the [location], we have revised the relevant text, which now reads,
"[revised sentence]."
```

---

## 외교적 표현 가이드

### 기본 원칙

1. **감사 → 입장 → 근거 → 조치** 순서로 작성
2. **리뷰어를 컨설턴트로 간주**, 적으로 보지 않음
3. **주요 거부는 최대 1-2개**로 제한 — 너무 많은 반론은 위험
4. **감정적 반응 금지** — 가혹한 리뷰를 받아도 하루 이상 숙고 후 작성

### 피해야 할 표현 vs 권장 표현

| 피해야 할 표현 ❌ | 권장 표현 ✅ |
|-----------------|------------|
| The reviewer is wrong/incorrect | We believe the reviewer may have a different perspective |
| We disagree | After careful consideration, we respectfully maintain... |
| This is already stated in the manuscript | We realize our original description may not have been sufficiently clear. We have revised... |
| We cannot do this | This is an excellent suggestion; however, due to [specific limitation]... |
| Obviously... / Clearly... | The data suggest that... |
| As we stated before... | To further clarify this point... |

### 추가 유용 표현

**동의 시:**
- "This is an excellent point that has helped strengthen our manuscript."
- "We agree with the reviewer and have made the following changes."

**추가 분석 수행 시:**
- "As suggested by the reviewer, we performed [additional analysis]. The results [support/do not change] our original findings."

**문헌 추가 시:**
- "We appreciate the reviewer's suggestion. We have added [N] additional references [refs] that address this point."

---

## Response Letter 체크리스트

### 작성 전
- [ ] 코멘트를 받은 후 최소 하루 이상 숙고했는가?
- [ ] 공저자와 대응 전략을 논의했는가?
- [ ] Comment를 분류했는가? (Major/Minor/Editorial)

### 작성 중
- [ ] 모든 코멘트에 빠짐없이 응답했는가?
- [ ] 리뷰어 코멘트 원문을 그대로 복사했는가?
- [ ] 위 서식 표의 항목(제목, reviewer heading, Response, 수정 위치, 인용한 수정 본문, reviewer closing) 외에는 서식을 쓰지 않았는가? (Bold 는 DOCX 생성 때 적용)
- [ ] 인용한 수정 본문을 `Revised text:` 다음에 원고 문장 그대로 적었는가?
- [ ] 응답을 번호 없이 줄글(prose)로 작성했는가?
- [ ] hyphen·em-dash 를 사용하지 않았는가?
- [ ] 본문 수정이 최소한·concise 한가? (장황하지 않은가)
- [ ] 수정 위치가 구체적으로 명시되었는가?
- [ ] 3인칭으로 작성되었는가? ("the reviewer")
- [ ] 감정적/방어적 표현이 없고 설득하는 어조인가?
- [ ] 거부한 항목에 대해 충분한 근거를 제시했는가?

### 작성 후
- [ ] 응답서의 모든 수정 사항이 원고에 반영되었는가?
- [ ] Track Changes가 활성화되어 있는가?
- [ ] 수정 원고의 줄번호/페이지가 응답서와 일치하는가?
- [ ] 공저자 전원이 최종 응답서를 검토했는가?

---

## 수정 추적 관리

### 파일 구조

```
review/
├── qc_log.md                              # 기존 QC 로그
├── reviewer_comments_REV1.md              # Round 1 리뷰어 코멘트 원문
└── reviewer_comments_REV2.md              # Round 2 (필요 시)

drafts/revision/
├── REV1/
│   ├── response_letter_REV1.md            # Round 1 응답서
│   ├── 04_methods_REV1.md                 # 수정된 섹션만
│   └── ...
└── REV2/                                  # (필요 시)
    ├── response_letter_REV2.md
    └── ...

output/revision/
├── REV1/
│   ├── manuscript_REV1_YYMMDD.docx
│   ├── table_N_REV1_YYMMDD.docx
│   └── response_letter_REV1_YYMMDD.docx
└── REV2/
    └── ...
```

### 수정 이력 추적

```markdown
## Revision Log

| Round | Date | Reviewer | Comment # | Category | Action | Status |
|-------|------|----------|-----------|----------|--------|--------|
| REV1 | YYYY-MM-DD | Rev 1 | 1.1 | Major-Method | Revised | Done |
| REV1 | YYYY-MM-DD | Rev 1 | 1.2 | Minor-Writing | Revised | Done |
| REV1 | YYYY-MM-DD | Rev 2 | 2.1 | Major-Interp | Rebutted | Done |
```

---

## QC Re-run for Revision

> Revision 제출 전에 QC를 재수행해야 함. 전체 Phase 6 QC (6 rounds)를 다시 할 필요는 없고, 변경 범위에 맞춰 선택적으로 실행.

### QC Re-run 체크리스트

| Round | 대상 범위 | 필수/선택 | 실행 조건 |
|-------|-----------|-----------|-----------|
| Round 1: Number consistency | 변경된 섹션 + Abstract/Tables (교차 검증) | **필수** | 항상 — 숫자 변경 시 연쇄 영향 확인 |
| Round 2: Reference verification | 새로 추가된 reference만 | **조건부** | 새 reference 추가 시 |
| Round 3: Logic & flow | 변경 섹션과 인접 섹션 (특히 Discussion ↔ Results) | **필수** | 항상 — 논리 흐름 파손 여부 확인 |
| Round 4: Terminology/abbreviation | 변경 섹션 + 새 용어 도입 여부 | **조건부** | 새 용어·약어 추가 시 |
| Round 5: Statistical quality | 재분석 결과만 | **조건부** | 리뷰어 요청으로 재분석 수행 시 |
| Round 6: Critical review | 전체 원고 | **선택** | Major revision에 한해 권장 |

### Revision QC 실행 원칙

1. **Round 1·3은 항상 재수행** — 최소 변경도 연쇄 영향 가능
2. **review/qc_log.md에 REV{N} 라운드 기록** — "QC Round 1 re-run for REV1, 2026-MM-DD, no discrepancies"
3. **변경된 숫자는 Abstract·Methods·Results·Discussion·Tables 5곳에서 교차 검증**
4. **스타일 re-grounding (수정 전 필수):** 각 섹션을 고치기 전에 `docs/writing_guide.md`의 해당 섹션 규칙 + `docs/section_templates.md` + 선택한 스타일 exemplar(`Style/own/` 또는 `Style/target_journal/`) + `Style/terminology.md`를 **다시 읽고** 적용한다 — 흐릿한 기억이 아니라 실제 규칙으로. 수정 후 PostToolUse lint 훅(`scripts/hooks/lint_on_edit.py`)이 용어·표기 위반을 자동 표면화한다.
5. **응답서 제출 전 최종 Round 1 검증** — 응답서에 기록한 수정 숫자와 원고 숫자 일치
6. **Ghost-revision 게이트 (필수):** 각 응답의 `[CHANGE]` 마커마다 원고 diff를 대조하여 주장한 변경이 실제로 반영됐는지 확인한다. Constraint/Citation/Data Verifier도 변경된 섹션에 재투입한다. 결과를 `review/gates/phase_08_revision.GATE.md`에 기록한다. 상세: `docs/verification_protocol.md`.

### Revision 후 체크리스트 (제출 전)

- [ ] Round 1 재수행 완료 (숫자 교차 검증)
- [ ] Round 3 재수행 완료 (논리 흐름)
- [ ] 새 reference 있으면 Round 2 재수행
- [ ] Response letter의 인용 line 번호가 수정본과 일치
- [ ] Tracked changes 파일 별도 준비 (저널 요구 시)
- [ ] QC log 업데이트 (review/qc_log.md)
- [ ] Ghost-revision 게이트 통과 — 모든 [CHANGE] 주장이 원고 diff로 확인됨 (`review/gates/phase_08_revision.GATE.md`)

---

## Quick Commands

| Command | Action |
|---------|--------|
| `Analyze reviewer comments` | 코멘트 분류 (Major/Minor) 및 대응 전략 제안 |
| `Draft response to reviewer [N]` | 특정 리뷰어 응답서 초안 작성 |
| `Draft response letter` | 전체 응답서 초안 작성 |
| `Review response letter` | editorial lens(`docs/expert_roles.md`)로 응답서 검토 |
| `Check response completeness` | `python scripts/check_revision_claims.py drafts/revision/REV1/response_letter_REV1.md --strict` 실행 |
| `Check response coverage` | `python scripts/check_response_coverage.py drafts/revision/REV1/response_letter_REV1.md --comments review/reviewer_comments_REV1.md` 실행 (모든 코멘트에 실제 응답 존재 확인) |
| `Check revision gate` | `python scripts/check_gate.py review/gates/phase_08_revision.GATE.md --require-check constraint --require-check revision_claims --require-check response_alignment --require-check citation --require-check numbers --verify-hash artifact=drafts/revision/REV1/05_results_REV1.md --verify-hash evidence=knowledge/evidence.md --verify-hash results=results/table2_outcomes.csv` 실행 |
| `Compile response letter` | `python scripts/compile_response_docx.py drafts/revision/REV1/response_letter_REV1.md` 실행 |
