---
description: claim에 맞는 [EVID:id] 출처 제안 (evidence.md + Obsidian 라이브러리)
args: claim
---

**언제 사용:** Phase 3(claim→citation mapping) / Phase 4(drafting)에서, 어떤 주장에 맞는 근거를 찾을 때.

`docs/citation_assist_protocol.md` Operation 1을 따른다.

대상 claim: **$ARGUMENTS**

1. **검색:** `knowledge/evidence.md` 에서 claim 에 맞는 항목 + Obsidian 라이브러리가 연결돼 있으면 `rag-obsidian` `search_library`/`search_findings`. 없으면 `python scripts/search_pubmed.py search "<claim 키워드>"`.
2. **등록 후 인용:** evidence.md에 없는 후보는 `[EVID:author_year]`로 등록(라이브러리 논문은 `manuwright evidence import-obsidian <citekey>`, 그 밖에는 PMID/DOI 확인 후 `docs/evidence_guide.md`).
3. **출력:** 후보 `[EVID:id]` 랭킹 + 각 1줄 근거(방향·대상·중재·결과). **사용자가 고름 — 자동 삽입 금지.**
