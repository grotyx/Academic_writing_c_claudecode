"""Plan completeness and content-bound approval receipts (stdlib only).

Receipts record a human decision; they are provenance, not authentication.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

DRAFT_SECTIONS = (
    r'key message|핵심 메시지', r'tone.*voice|논조', r'essential references|필수.*문헌',
    r'evidence gap|근거.*갭', r'claim.*citation|주장.*인용', r'table.*figure|표.*그림',
    r'introduction outline|서론.*개요', r'discussion outline|고찰.*개요',
    r'limitation|한계',
)
ANALYSIS_SECTIONS = (
    r'research question|연구 질문', r'study population|대상.*기준',
    r'variable definitions|변수 정의|endpoints', r'statistical methods|통계.*방법|통계.*검정',
    r'significance.*multiple|유의수준|multiplicity', r'missing data|결측',
)
SECTION_NAMES = {
    r'key message|핵심 메시지': 'Key message (핵심 메시지)', r'tone.*voice|논조': 'Tone & voice (논조)',
    r'essential references|필수.*문헌': 'Essential references (필수 참고문헌)',
    r'evidence gap|근거.*갭': 'Evidence gap (근거 갭; write "None" if there is none)',
    r'claim.*citation|주장.*인용': 'Claim -> citation mapping (주장-인용 매핑)',
    r'table.*figure|표.*그림': 'Table/Figure plan (표·그림 계획)', r'introduction outline|서론.*개요': 'Introduction outline (서론 개요)',
    r'discussion outline|고찰.*개요': 'Discussion outline (고찰 개요)', r'limitation|한계': 'Limitations (한계점)',
    r'research question|연구 질문': 'Research question (연구 질문)', r'study population|대상.*기준': 'Study population (대상 기준)',
    r'variable definitions|변수 정의|endpoints': 'Variable definitions / endpoints (변수 정의)',
    r'statistical methods|통계.*방법|통계.*검정': 'Statistical methods (통계 방법)',
    r'significance.*multiple|유의수준|multiplicity': 'Significance and multiplicity (유의수준·다중비교)',
    r'missing data|결측': 'Missing data (결측 처리)',
}
NONE_ALLOWED = (r'evidence gap|근거.*갭',)
NONE_ANSWER = re.compile(r'^\s*(?:none|n/?a|없음|해당\s*없음)\.?\s*$', re.I)


def describe_missing(patterns: list[str]) -> str:
    """Readable names for the sections validate_plan_content reported as missing or empty."""
    return '; '.join(SECTION_NAMES.get(p, p) for p in patterns)


PLACEHOLDER = re.compile(r'\[(?:TODO|TBD|작성|입력|정의|specify|None /)[^\]]*\]', re.I)
# Template placeholders of docs/draft_plan_template.md and data/analysis_plan.md, one rule for the hook,
# `manuwright approve` and harness verify. A citation tag ([EVID:vargas_2020]), a tick box and a markdown
# link are content, never a placeholder ("var" in "vargas" used to block a finished plan).
TEMPLATE_PLACEHOLDER = re.compile(
    r"(?<![A-Za-z0-9_\])])\[(?!\s*EVID\s*:)(?!\^)(?![ \txX]*\])(?=[^\]\n]*(?:작성|기술|입력|기준|변수|검정법|선택 근거|목적|내용|키워드|필요|설명|"
    # the template's own Korean prompts word for word: "[정의: 30일 사망]" or "[주요 비교: A vs B]" is finished content
    r"측정 방법 및 시점|추가 연구 필요 사항|실제 진료에 미치는 영향|기존 방법의 문제점|기존 연구의 한계|연구의 목적; 가설|"
    r"해석 → 비교|어떤 비교에 적용할지|비교 내용|Limitation과 연결|결과 요약 → 선행연구와 비교|질환 소개; 유병률|"
    r"어떤 톤으로|(?<=\[)정의(?:\]| 및 측정 방법| 및 선정 근거)|귀무가설|대립가설|filename|n rows|n columns|\bvar\b|fig_|Bar/Box|Additional Analysis|"
    r"Author Year|TODO|TBD|specify|None /|bracket / superscript))[^\]\n]*\](?![(\[:])", re.I)
# "Expected Sample Size: [N]" and "et al. after [N]명"; "bracket [N]" names a citation style and is content
SAMPLE_SIZE_PLACEHOLDER = re.compile(r"(?im)^\s*(?:\*\*Expected Sample Size:\*\*\s*)?\[N\]\s*$|\[N\]\s*명")
PERCENT_PLACEHOLDER = re.compile(r"\[%\]")


def visible(text: str) -> str:
    """The plan as a reader sees it: comments, code fences and inline code masked character for character,
    so line numbers and line starts stay where they were ("<!-- x --> - [x] ..." is not a line-start tick)."""
    return HIDDEN_RE.sub(lambda m: re.sub(r'[^\n]', '~', m.group(0)), text)


def find_placeholder(text: str):
    """The first unfilled template placeholder in the plan (a re.Match on the masked text), or None. Comments
    and fences are masked; inline code is read, since the analysis template writes its prompts as `[var]`."""
    # one scan: inline code is read (its "<!--" is literal), comments and fences are masked
    # in inline code, indexing right after a name (`결과[변수]`, `df['var']`) is code, a lone `[var]` a prompt
    text = SCAN_RE.sub(lambda m: re.sub(r'(?<=\w)\[[^\]\n]*\]', lambda x: '~' * len(x.group(0)), m.group(0))
                       if m.group(0).startswith('`') and not m.group(0).startswith(('```',))
                       else re.sub(r'[^\n]', '~', m.group(0)), text)
    text = re.sub(r'(?m)^[ \t]*[-*][ \t]*\[[ \t]*\][^\n]*', lambda m: '~' * len(m.group(0)), text)
    return next((m for r in (TEMPLATE_PLACEHOLDER, SAMPLE_SIZE_PLACEHOLDER, PERCENT_PLACEHOLDER)
                 for m in [r.search(text)] if m), None)


def _content_lines(chunk: str) -> list[str]:
    """Lines that carry a section's content: not quotes, headings, unticked options, table header rows or
    separator rows (a template table with only its header and numbered empty rows has no content)."""
    lines, previous_table = [], False
    for line in chunk.splitlines():
        stripped = line.strip()
        is_table = stripped.startswith('|')
        if not stripped or stripped.startswith(('>', '#')) or re.match(r'\s*[-*]\s*\[[ \t]*\]', line):
            previous_table = is_table
            continue
        if is_table and (not previous_table or re.fullmatch(r'[|:\-\s]+', stripped)):
            previous_table = True  # header row or |---| separator
            continue
        if is_table:
            stripped = re.sub(r'^\|?\s*\d+\s*(?=\|)', '', stripped)  # the row number of "| 1 | | |"
        previous_table = is_table
        lines.append(stripped)
    return lines


def validate_plan_content(text: str, kind: str) -> list[str]:
    text = visible(text)
    headings = list(re.finditer(r'^#{2,3}\s+(.+)$', text, re.M))
    sections = []
    for i, match in enumerate(headings):
        # Include subheadings' content up to the next heading of same/higher level.
        level = len(match.group(0)) - len(match.group(0).lstrip('#'))
        end = len(text)
        for later in headings[i+1:]:
            later_level = len(later.group(0)) - len(later.group(0).lstrip('#'))
            if later_level <= level:
                end = later.start(); break
        body = '\n'.join(_content_lines(text[match.end():end].replace('~', '')))
        sections.append((match.group(1), body))
    required = ANALYSIS_SECTIONS if kind == 'analysis' else DRAFT_SECTIONS
    missing = []
    for pattern in required:
        matches = [body for heading, body in sections if re.search(pattern, heading, re.I)]
        if not any((len(re.sub(r'[\W_]+', '', body)) >= 8 or (pattern in NONE_ALLOWED and NONE_ANSWER.match(body)))
                   and not PLACEHOLDER.search(body) and not TEMPLATE_PLACEHOLDER.search(body) for body in matches):
            missing.append(pattern)
    return missing


# An approval line starts its own line: "- [x] 사용자 승인 완료" ("[ x ]" too), the same rule everywhere.
APPROVED_LINE_RE = re.compile(r'^[ \t]*-[ \t]*\[[ \t]*[xX][ \t]*\][ \t]*(?:\*\*)?사용자 승인 완료', re.M)
UNTICKED_LINE_RE = re.compile(r'^[ \t]*-[ \t]*\[[ \t]*\][ \t]*(?:\*\*)?사용자 승인 완료', re.M)
# Text that is not the plan itself: HTML comments (also one never closed), ``` and ~~~ fences, inline code.
# inline code with one or two backticks (`` `<!--` `` shows a literal backtick)
INLINE_CODE = r'(?<!`)(?P<tick>`{1,2})(?!`)[^\n]*?(?<!`)(?P=tick)(?!`)'
HIDDEN_RE = re.compile(r'```.*?(?:```|\Z)|' + INLINE_CODE + r'|<!--.*?(?:-->|\Z)|~~~.*?(?:~~~|\Z)', re.S)
SCAN_RE = HIDDEN_RE  # comments and fences masked, inline code read
BLOCK_HIDDEN_RE = re.compile(r'<!--.*?(?:-->|\Z)|```.*?(?:```|\Z)|~~~.*?(?:~~~|\Z)', re.S)


def hidden_spans(text: str) -> list[tuple[int, int]]:
    return [m.span() for m in HIDDEN_RE.finditer(text)]


def has_checked_approval(text: str) -> bool:
    """A ticked approval line in the visible plan, and no unticked one beside it; a line inside an HTML comment,
    a code fence or inline code does not count."""
    shown = visible(text)
    return bool(APPROVED_LINE_RE.search(shown)) and not UNTICKED_LINE_RE.search(shown)


def nonblank(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def plan_hash(plan: Path) -> str:
    return hashlib.sha256(plan.read_bytes()).hexdigest()


def approval_problem(plan: Path, *, required: bool = False) -> str | None:
    receipt = plan.with_suffix('.approval.json')
    if plan.is_symlink() or receipt.is_symlink():  # another paper's plan or receipt, or one outside the paper
        return 'the plan or its approval receipt is a link; keep both as files of this paper'
    if not receipt.exists():
        return 'missing approval receipt' if required else None
    try:
        data = json.loads(receipt.read_text(encoding='utf-8'))
        if data.get('status') != 'approved' or not nonblank(data.get('approved_by')) \
                or not nonblank(data.get('decision_reference')):
            return 'incomplete approval receipt'
        if data.get('sha256') != plan_hash(plan):
            return 'stale approval: plan changed after approval'
    except (OSError, ValueError, AttributeError):
        return 'invalid approval receipt'
    return None
