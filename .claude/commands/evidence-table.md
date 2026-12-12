---
description: 논문들을 항목별 비교표(included studies)로 — Discussion/PRISMA supplement (evidence.md + Obsidian 라이브러리)
args: topic_or_ids
---

**언제 사용:** Discussion 비교 작성 또는 systematic review의 "included studies" 표 산출.

`docs/citation_assist_protocol.md` Operation 4를 따른다.

대상: **$ARGUMENTS** (주제 또는 `[EVID:id]` 목록)

1. **구조화 데이터 수집:** evidence.md 항목 + 라이브러리가 연결돼 있으면 `get_reference_source` 원문에서 design·n·intervention·outcome·effect·p·근거수준.
2. **JSON 레코드 → 표:** `python scripts/evidence_table.py <records.json> --columns study,design,n,intervention,outcome,result,loe`.
3. **저장:** `drafts/table_evidence.md`(또는 supplement). 모든 수치는 원문과 대조한 뒤 원고에 넣는다.
