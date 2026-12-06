"""v1.10.16: findings of the Codex Astra and AGY Carbon reviews of v1.10.15 (261206). Synthetic data only."""
import json
import os
import sys
from pathlib import Path

import pytest

from harness.project import checker, engine_problem, load_project, verify
from harness.results import digest
from tests.test_enforce_gates import ANALYSIS_CONTENT, DRAFT_CONTENT, load_module
from tests.test_harness import project, put  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[1]
GATES = load_module()
PLAN = checker('plan_validation')
NUM = checker('check_numbers')


# --- plans and approvals -------------------------------------------------------------------------

@pytest.mark.parametrize('text', ['<!-- do not tick --> - [x] 사용자 승인 완료\n',
                                  '`example:` - [x] 사용자 승인 완료\n',
                                  '- [x] 사용자 승인 완료\n- [] 사용자 승인 완료\n'])
def test_hidden_or_second_box_is_not_an_approval(text):
    assert not PLAN.has_checked_approval(text)


def test_citation_tag_with_var_is_not_a_placeholder():
    plan = DRAFT_CONTENT.replace('registered trial.', 'registered trial [EVID:vargas_2020].')
    assert PLAN.find_placeholder(plan) is None and PLAN.validate_plan_content(plan, 'draft') == []


def test_unfilled_template_fails_everywhere():
    template = (ROOT / 'docs/draft_plan_template.md').read_text(encoding='utf-8')
    filled = template.replace('[작성]', 'Carbon fiber implants reduce CT artifact.', 1)
    assert PLAN.find_placeholder(filled) is not None
    assert PLAN.validate_plan_content(filled, 'draft')  # empty claim table and outlines are not content


def test_approve_ticks_every_open_box(tmp_path):
    from harness.__main__ import approve_in_chat
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT + '\n- [ ] 사용자 승인 완료\n\n- [ ] 사용자 승인 완료\n')
    approve_in_chat(plan, 'draft', 'Synthetic author', '승인')
    assert PLAN.has_checked_approval(plan.read_text(encoding='utf-8'))


def test_another_papers_plan_does_not_cover_a_second_paper(tmp_path):
    put(tmp_path / 'data/analysis_plan.md', ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n')
    event = {'tool_name': 'Write', 'cwd': str(tmp_path),
             'tool_input': {'file_path': 'data/paper2_followup/py/main.py', 'content': 'x'}}
    assert 'Rule 7' in (GATES.decide(event) or '')
    event['tool_input']['file_path'] = 'data/py/main.py'
    assert GATES.decide(event) is None


@pytest.mark.parametrize('name', ['1_introduction.md', '10_appendix.md', 'main_results.md', 'manuscript.md'])
def test_more_section_names_need_the_plan(tmp_path, name):
    event = {'tool_name': 'Write', 'cwd': str(tmp_path), 'tool_input': {'file_path': f'drafts/{name}', 'content': 'x'}}
    assert 'Rule 8' in (GATES.decide(event) or '')


# --- project manifest ----------------------------------------------------------------------------

def test_default_state_cannot_be_an_input(project):  # noqa: F811
    config = json.loads(project.read_text(encoding='utf-8'))
    put(project.parent / 'review/state.json', {})
    put(project, dict(config, dependencies=['review/state.json']))
    with pytest.raises(ValueError, match='state must be'):
        load_project(project)


def test_engine_pin_is_padded_and_strict():
    assert engine_problem('==1.10', '1.10.0') is None
    assert engine_problem('>1.10', '1.10.0')
    assert engine_problem('>=latest', '1.10.15')


@pytest.mark.parametrize('value', [True, '   '])
def test_not_applicable_needs_a_written_reason(project, value):  # noqa: F811
    config = json.loads(project.read_text(encoding='utf-8'))
    put(project, dict(config, numbers_not_applicable=value))
    with pytest.raises(ValueError, match='written reason'):
        load_project(project)


def test_comments_without_a_response_letter_are_refused(project):  # noqa: F811
    config = json.loads(project.read_text(encoding='utf-8'))
    put(project.parent / 'review/comments.md', '## Reviewer 1\n### Comment 1.1\nFix.\n')
    put(project, dict(config, comments='review/comments.md'))
    with pytest.raises(ValueError, match='response'):
        load_project(project)


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_snapshot_skips_a_results_link_out_of_the_paper(project, tmp_path_factory):  # noqa: F811
    outside = tmp_path_factory.mktemp('outside') / 'secret.csv'
    outside.write_text('x\n1\n', encoding='utf-8')
    (project.parent / 'results/link.csv').symlink_to(outside)
    snap = checker('check_numbers')  # noqa: F841  (the checker skips it too)
    from harness.project import snapshot
    assert 'results/link.csv' not in snapshot(*load_project(project))


# --- numbers -------------------------------------------------------------------------------------

def numbers(tmp_path, text, csv):
    put(tmp_path / 'results/r.csv', csv)
    put(tmp_path / 'a.md', text + '\n')
    return NUM.check_numbers([tmp_path / 'a.md'], results_dir=tmp_path / 'results')


@pytest.mark.parametrize('text,csv', [
    ('The concentration was 0.1.', 'concentration\n<0.1\n'),                 # a bound is not a value
    ('The rate was 0.0000000000009.', 'rate\n0.0000000000001\n'),           # nine times off
    ('We observed 0 deaths.', 'metric,p_value\nrow,0.023\n'),               # rounding to zero
    ('There was 1 reoperation.', 'metric,or\nrow,0.72\n'),                  # a count from a ratio
])
def test_wrong_numbers_fail(tmp_path, text, csv):
    assert not numbers(tmp_path, text, csv).passed


def test_huge_and_tiny_values_do_not_crash(tmp_path):
    assert numbers(tmp_path, 'The count was 2.', 'a,b\n1e30,2\n').passed
    assert numbers(tmp_path, 'Association was found (*p* = 1.2e-29).', 'p\n1.2e-29\n').passed


def test_p_for_trend_and_short_table_rule(tmp_path):
    assert numbers(tmp_path, 'Dose response (*P* for trend < 0.001).', 'p_trend\n0.0003\n').passed
    table = '| Outcome | P value |\n|-|-|\n| Pain | <0.001 |'
    assert numbers(tmp_path, table, 'outcome,p\npain,0.0003\n').passed


def test_censored_value_supports_the_same_bound(tmp_path):
    assert numbers(tmp_path, 'Events were rare (<5 per group).', 'events\n<5\n').passed


# --- revision, blind review, gate ----------------------------------------------------------------

def revision_paper(tmp_path, original, revised, claim):
    put(tmp_path / 'drafts/04_methods.md', original)
    put(tmp_path / 'drafts/revision/REV1/04_methods_REV1.md', revised)
    return put(tmp_path / 'drafts/revision/REV1/response_letter_REV1.md',
               '## Reviewer 1\n### Comment 1.1\nQ.\n**Response:** Done.\n[CHANGE]\ncomment_id: 1.1\nsection: 04_methods\n'
               f'{claim}\n[/CHANGE]\n')


def test_a_change_hidden_in_a_comment_is_not_a_revision(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nWe analyzed 100 patients.\n',
                            '# Methods\nWe analyzed 100 patients.\n<!-- propensity score; sensitivity -->\n',
                            'expected_terms: propensity score; sensitivity')
    assert not rc.check_revision_claims(letter, strict=True).passed


def test_a_sentence_that_was_already_there_is_not_the_change(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nMissing observations were excluded.\n',
                            '# Methods\nMissing observations were excluded. Enrollment ended in March.\n',
                            'expected_terms: Missing observations\nRevised text: Missing observations were excluded.')
    assert not rc.check_revision_claims(letter, strict=True).passed


def test_blind_verdict_needs_a_quoted_anchor_and_a_rebuilt_packet_starts_fresh(tmp_path):
    blind = checker('blind_review')
    put(tmp_path / 'orig/04_methods.md', '# Methods\nUnchanged.\n')
    put(tmp_path / 'rev/04_methods_REV1.md', '# Methods\nUnchanged. Power was calculated.\n')
    comments = put(tmp_path / 'comments.md', 'Reviewer #1:\nComment 1) Add power calculation.\n')
    out = tmp_path / 'pkt'
    blind.packet(comments, tmp_path / 'orig', tmp_path / 'rev', out)
    (out / 'verdicts.md').write_text('## R1-C1\nexpectation: power stated\nblind_verdict: FULLY\nanchor: see methods\n'
                                     'final_verdict: FULLY\nbasis:\nnew_issue: none\n', encoding='utf-8')
    assert any('anchor' in p for p in blind.check(out / 'verdicts.md'))
    put(tmp_path / 'rev/04_methods_REV1.md', '# Methods\nPower was calculated for 80%.\n')
    blind.packet(comments, tmp_path / 'orig', tmp_path / 'rev', out)
    assert 'see methods' not in (out / 'verdicts.md').read_text(encoding='utf-8')
    assert list(tmp_path.glob('pkt.verdicts.superseded-*.md'))


def test_gate_rejects_duplicate_checks_and_outside_paths(tmp_path):
    gate = checker('check_gate')
    art = put(tmp_path / 'a.md', '# A\n')
    ledger = put(tmp_path / 'g.GATE.md', f'artifact: a.md\nstatus: PASS\nchecks:\n  logic: FAIL\n  logic: PASS\n')
    result = gate.check_gate(ledger, max_round=2, base_dir=tmp_path)
    assert not result.passed and any('twice' in f.reason for f in result.failures)
    put(tmp_path.parent / 'secret.txt', 'x')
    ledger.write_text('artifact: ../secret.txt\nstatus: PASS\nprovenance:\n  artifact: ' + '0' * 64 + '\n',
                      encoding='utf-8')
    result = gate.check_gate(ledger, max_round=2, base_dir=tmp_path)
    assert any('outside the paper' in f.reason for f in result.failures)
    assert not any('stale' in f.reason for f in result.failures)  # its hash is never computed or shown
    assert art.exists()


def test_revision_gate_binds_revision_claims_to_the_letter(tmp_path):
    gate = checker('check_gate')
    sec, resp = put(tmp_path / 'sec.md', '# R\n'), put(tmp_path / 'resp.md', '# L\n')
    ledger = put(tmp_path / 'g.GATE.md', f'artifact: sec.md\nstatus: PASS\nprovenance:\n  artifact: {digest(sec)}\n'
                 f'  response: {digest(resp)}\nchecks:\n  revision_claims: PASS\n')
    result = gate.check_gate(ledger, max_round=2, base_dir=tmp_path,
                             verify_hashes=[('artifact', sec), ('response', resp)],
                             cross_checks=[('revision_claims', resp)])
    assert not any('mismatch' in f.reason for f in result.failures)


# --- build, references, style, library ------------------------------------------------------------

def test_submission_check_sees_tracked_tables_and_inline_code(project):  # noqa: F811
    from harness.build import build_problems
    config = json.loads(project.read_text(encoding='utf-8'))
    put(project.parent / 'drafts/manuscript_old.md', '# Results\n\nOld prose.\n')
    put(project.parent / 'drafts/05_results.md', '# Results\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\nMean `925`.\n')
    problems = build_problems(project.parent, dict(config, tracked_baseline='drafts/manuscript_old.md'))
    assert any('tables' in p for p in problems) and any('inline code' in p for p in problems)


def test_response_letter_drops_lowercase_change_blocks_and_comments(tmp_path):
    pytest.importorskip('docx')
    from docx import Document
    letter = put(tmp_path / 'resp.md', '## Reviewer 1\n### Comment 1.1\nQ.\n**Response:** Done. <!-- internal note -->\n'
                 '[change]\nsection: 05_results\n[/change]\n')
    out = checker('compile_response_docx').compile_docx(letter, tmp_path / 'r.docx')
    text = ' '.join(p.text for p in Document(out).paragraphs)
    assert 'internal' not in text and 'section:' not in text


def test_reference_pages_and_doi():
    styles = checker('journal_styles')
    assert styles.pages('1-10', 'abbrev-hyphen') == '1-10'
    assert styles.pages('1-105', 'abbrev-hyphen') == '1-105'
    assert styles.pages('1741-1749', 'abbrev-hyphen') == '1741-9'


def test_crossref_range_order_and_long_supplement_label(tmp_path):
    cr = checker('check_crossrefs')
    path = put(tmp_path / 'a.md', 'Tables 1, 2-4 show it. See Supplementary Digital Content, Table 7.\n')
    mentions = cr.find_mentions(path)
    assert cr.first_mention_order(mentions, 'table') == [1, 2, 3, 4]


def test_preserve_catches_exponent_inequality_and_plural_labels():
    style = checker('academic_style')
    assert style.preserve_problems('Estimate 1e-5.', 'Estimate 1e5.')
    assert style.preserve_problems('p <.5', 'p >.5')
    assert style.preserve_problems('See Tables 1 and 2.', 'See Figures 1 and 2.')


def test_learned_rules_never_carry_punctuation():
    style = checker('academic_style')
    subs, dels = style.edit_changes('Patients had pain, fever, and chills.', 'Patients had fever and chills.')
    assert not any(',' in key for key in list(subs) + list(dels))


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_library_sync_never_writes_through_a_link(tmp_path, monkeypatch):
    sync = checker('library_sync')
    home, paper, outside = tmp_path / 'home', tmp_path / 'paper', tmp_path / 'outside'
    put(home / 'library/profile/authors.md', 'PRIVATE\n')
    paper.mkdir()
    outside.mkdir()
    (paper / 'profile').symlink_to(outside)
    monkeypatch.setenv('MANUWRIGHT_HOME', str(home))
    sync.sync(paper, 'pull')
    assert not (outside / 'authors.md').exists()


def test_new_paper_gitignore_keeps_private_files_local():
    from manuwright.lifecycle import PAPER_GITIGNORE
    for entry in ('profile/', 'Style/own/', 'data/**/*.csv', '.env'):
        assert entry in PAPER_GITIGNORE


def test_project_flag_with_equals_sign(tmp_path, monkeypatch, capsys):
    from manuwright import cli
    monkeypatch.chdir(tmp_path)
    calls = []
    monkeypatch.setattr(cli.subprocess, 'call', lambda cmd, **k: calls.append(cmd) or 0)
    assert cli.main(['status', f'--project={tmp_path / "project.json"}']) == 0
    assert '--project' in calls[0] and str(tmp_path / 'project.json') in calls[0]


def test_independence_check_knows_the_claude_cli_default():
    pytest.importorskip('requests')
    review = checker('critical_review')
    flagged = review.not_independent([('claude', None), ('claude', 'opus'), ('openrouter', 'z-ai/glm-5.3')],
                                     'anthropic/claude-opus-5.5')
    assert len(flagged) == 2


def test_analysis_plan_template_has_missing_data():
    import re
    text = (ROOT / 'data/analysis_plan.md').read_text(encoding='utf-8')
    assert re.search(r'^##.*Missing Data', text, re.M)  # the section the validator requires is in the template


# --- second round: Codex Sol and AGY Neon reviews of the v1.10.16 change ---------------------------

@pytest.mark.parametrize('text,csv,ok', [
    ('The estimate was 9007199254740993.', 'a\n9007199254740993\n', True),   # exact beyond 2**53
    ('The estimate was 9007199254740992.', 'a\n9007199254740993\n', False),
    ('There were <5 events.', 'e\n<=5\n', False),                            # <= is not <
    ('There were <    5 events.', 'e\n<5\n', True),
    ('Balance (SMD 0.00, mean difference 0.00, rate 0.0%).', 'm,s,d,p\na,0.003,-0.002,0.04\n', True),
    ('Complications occurred in 1% of patients.', 'p\n0.8\n', True),
    ('The upper bound was 12.', 'r\n<5 to 12\n', True),                     # only 5 is censored
])
def test_second_round_numbers(tmp_path, text, csv, ok):
    assert numbers(tmp_path, text, csv).passed is ok


def test_template_prompts_in_backticks_and_reference_links():
    assert PLAN.find_placeholder('**Design:** `[연구 설계 입력: RCT]`')
    assert PLAN.find_placeholder('| `[var]` | Continuous | `[설명]` |')
    assert PLAN.find_placeholder('- Primary: [정의]')
    assert PLAN.find_placeholder('registered trial [비교 자료][trial].\n\n[trial]: https://example.invalid') is None
    for template in ('docs/draft_plan_template.md', 'data/analysis_plan.md'):
        import re
        text = PLAN.BLOCK_HIDDEN_RE.sub('', (ROOT / template).read_text(encoding='utf-8'))
        for m in re.finditer(r'\[[^\]\n]*\](?![(\[:])', text):
            prompt = m.group(0)
            if re.fullmatch(r'\[[ \txX]*\]|\[IQR\]', prompt) or prompt.startswith('[EVID'):
                continue
            assert PLAN.find_placeholder(prompt), f'{template}: {prompt}'


def test_approve_keeps_a_comment_opened_on_the_approval_line(tmp_path):
    from harness.__main__ import approve_in_chat
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT + '\n- [ ] 사용자 승인 완료 <!--\n[작성]\n-->\n')
    approve_in_chat(plan, 'draft', 'Synthetic author', 'Approved')
    text = plan.read_text(encoding='utf-8')
    assert '<!--' in text and PLAN.find_placeholder(text) is None and PLAN.has_checked_approval(text)


def test_record_approval_refuses_a_placeholder(tmp_path):
    import subprocess
    plan = put(tmp_path / 'analysis_plan.md', ANALYSIS_CONTENT + '\n**Expected Sample Size:** [N]\n\n- [x] 사용자 승인 완료\n')
    done = subprocess.run([sys.executable, '-m', 'harness', 'record-approval', str(plan), '--kind', 'analysis',
                           '--approved-by', 'Author', '--decision-reference', 'ok'], cwd=ROOT, capture_output=True)
    assert done.returncode != 0 and not plan.with_suffix('.approval.json').exists()


def test_quoted_two_sentence_revision_and_pure_deletion_pass(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nWe enrolled 100 patients.\n',
                            '# Methods\nWe enrolled 100 patients. We added a sensitivity analysis. Results were unchanged.\n',
                            'expected_terms: sensitivity analysis\n[/CHANGE]\nRevised text: "We added a sensitivity '
                            'analysis. Results were unchanged."\n[CHANGE]\ncomment_id: 1.2\nsection: 04_methods\n'
                            'expected_terms: unchanged')
    assert rc.check_revision_claims(letter, strict=True).passed
    letter = revision_paper(tmp_path, '# Discussion\nWe found an association. This proves causality. Trials are needed.\n',
                            '# Discussion\nWe found an association. Trials are needed.\n',
                            'type: deletion\nexpected_terms: association')
    assert rc.check_revision_claims(letter, strict=True).passed


def test_every_expected_term_must_be_in_the_change(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nPropensity score was used. Patients were enrolled.\n',
                            '# Methods\nPropensity score was used. Patients were enrolled in March.\n',
                            'expected_terms: propensity score; patients')
    assert not rc.check_revision_claims(letter, strict=True).passed


def test_letter_outside_revision_compares_rev2_with_rev1(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'drafts/04_methods.md', '# Methods\nOld text.\n')
    put(tmp_path / 'drafts/revision/REV1/04_methods_REV1.md', '# Methods\nNew text in REV1.\n')
    put(tmp_path / 'drafts/revision/REV2/04_methods_REV2.md', '# Methods\nNew text in REV1.\n')
    letter = put(tmp_path / 'review/response.md', '[CHANGE]\ncomment_id: 1.1\nsection: drafts/revision/REV2/04_methods_REV2.md\n'
                 'expected_terms: REV1\n[/CHANGE]\n')
    assert not rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed


def test_table_only_revision_needs_response(project):  # noqa: F811
    config = json.loads(project.read_text(encoding='utf-8'))
    put(project.parent / 'drafts/revision/rev1/table_1_rev1.md', '| A |\n|---|\n| 1 |\n')  # lowercase on any OS
    put(project, dict(config, tables=['drafts/revision/rev1/table_1_rev1.md']))
    with pytest.raises(ValueError, match='response'):
        load_project(project)


def test_run_uses_the_scripts_own_plan(tmp_path):
    from manuwright import analysis_env
    put(tmp_path / 'project.json', {'analysis_plan': 'review/renamed-analysis.md'})
    put(tmp_path / 'review/renamed-analysis.md', ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n')
    put(tmp_path / 'data/paper2/analysis_plan.md', '# Plan\n- [ ] 사용자 승인 완료\n')
    assert analysis_env.plan_problem(tmp_path, tmp_path / 'data/py/a.py') is None
    assert 'paper2' in analysis_env.plan_problem(tmp_path, tmp_path / 'data/paper2/py/a.py')


def test_run_refuses_python_flags_first(capsys):
    from manuwright import analysis_env
    assert analysis_env.run_script(['-u', 'data/paper2/py/main.py']) == 2


def test_blind_packet_never_deletes_an_input_and_finds_named_manuscripts(tmp_path):
    blind = checker('blind_review')
    comments = put(tmp_path / 'comments.md', 'Reviewer #1:\nComment 1) Add power.\n')
    out = tmp_path / 'pkt'
    put(out / 'original/04_methods.md', '# Methods\nKeep me.\n')
    put(tmp_path / 'rev/manuscript_REV1.md', '# Manuscript\nPower was 80%.\n')
    with pytest.raises(ValueError, match='overlaps'):
        blind.packet(comments, out / 'original', tmp_path / 'rev', out)
    assert (out / 'original/04_methods.md').exists()
    assert blind.packet(comments, tmp_path / 'rev', tmp_path / 'rev', tmp_path / 'pkt2')['revised_sections'] == [
        'manuscript_REV1.md']


def test_gate_checks_the_recorded_response_hash(tmp_path):
    gate = checker('check_gate')
    sec, resp = put(tmp_path / 'sec.md', '# R\n'), put(tmp_path / 'resp.md', '# L\n')
    ledger = put(tmp_path / 'g.GATE.md', f'artifact: sec.md\nresponse: resp.md\nstatus: PASS\nprovenance:\n'
                 f'  artifact: {digest(sec)}\n  response: {digest(resp)}\n')
    assert gate.check_gate(ledger, max_round=2, base_dir=tmp_path).passed
    resp.write_text('# L edited\n', encoding='utf-8')
    assert not gate.check_gate(ledger, max_round=2, base_dir=tmp_path).passed
    other = put(tmp_path / 'other.md', '# L edited\n')
    result = gate.check_gate(ledger, max_round=2, base_dir=tmp_path, verify_hashes=[('response', other)])
    assert any('mismatch' in f.reason for f in result.failures)


def test_tracked_build_check_sees_a_disclosure_table(project):  # noqa: F811
    from harness.build import build_problems
    config = json.loads(project.read_text(encoding='utf-8'))
    put(project.parent / 'drafts/manuscript_old.md', '# Results\n\nOld prose.\n')
    put(project.parent / 'review/ai.json', {'used': True, 'reviewed_by': 'x',
                                            'disclosure': '| Task | Tool |\n|---|---|\n| Editing | Example |'})
    problems = build_problems(project.parent, dict(config, tracked_baseline='drafts/manuscript_old.md'))
    assert any('ai_usage disclosure' in p and 'tables' in p for p in problems)


def test_obsidian_string_authors_reach_the_citation():
    from manuwright import obsidian
    fm = obsidian.simple_yaml('author:\n  - "Smith, John"\ntitle: Spinal Outcomes')
    assert obsidian.csl_citation(dict(fm, issued={'date-parts': [[2020]]}))[0].startswith('Smith J.')


def test_bookshelf_chapter_keeps_year_book_and_authors_only():
    import xml.etree.ElementTree as ET
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import search_pubmed as sp
    finally:
        sys.path.pop(0)
    x = ET.fromstring('<PubmedBookArticle><BookDocument><PMID>1</PMID><Book><BookTitle>StatPearls</BookTitle>'
                      '<PubDate><Year>2024</Year></PubDate><AuthorList Type="editors"><Author><LastName>Ed</LastName>'
                      '</Author></AuthorList></Book><ArticleTitle>Stenosis</ArticleTitle><AuthorList Type="authors">'
                      '<Author><LastName>Raja</LastName><Initials>A</Initials></Author></AuthorList></BookDocument>'
                      '</PubmedBookArticle>')
    a = sp._parse_article(x)
    assert (a['authors'], a['journal'], a['year']) == (['Raja A'], 'StatPearls', '2024')


def test_rejected_learned_rule_is_marked_once(tmp_path):
    style = checker('academic_style')
    pending = put(tmp_path / 'p.md', '- [x] P1 replace "pain, fever" with "symptoms" (2x)\n')
    for _ in range(2):
        style.apply_pending(pending, tmp_path / 't.md')
    assert pending.read_text(encoding='utf-8').count('not applied') == 1


# --- third round: re-review of the follow-up (Codex Sol, AGY Neon) ---------------------------------

@pytest.mark.parametrize('text,csv,ok', [
    ('Count was 9007199254740992.', 'a\n9007199254740993.0\n', False),
    ('Mortality was 0% in the cohort.', 'p_value\n0.023\n', False),
    ('Value was <5.', 'v\n<1e-99999999999999999999\n', False),        # no crash
    ('The upper bound was 5.', 'r\n<5 to 5\n', True),                   # by position
    ('Significant (*P* < 0.05).', 'p\n0.0499999999999999999\n', True),
    ('Significant (*P* <= 0.05).', 'p\n0.050000000000000001\n', False),
])
def test_third_round_numbers(tmp_path, text, csv, ok):
    assert numbers(tmp_path, text, csv).passed is ok


def test_run_keeps_the_manifest_plan_for_single_paper_scripts(tmp_path):
    from manuwright import analysis_env
    put(tmp_path / 'project.json', {'analysis_plan': 'review/analysis_plan.md'})
    put(tmp_path / 'review/analysis_plan.md', '# Plan\n- [ ] 사용자 승인 완료\n')
    put(tmp_path / 'data/py/analysis_plan.md', ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n')
    assert analysis_env.plan_problem(tmp_path, tmp_path / 'data/py/model.py')


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_run_judges_a_linked_script_by_where_it_sits(tmp_path):
    from manuwright import analysis_env
    put(tmp_path / 'project.json', {})
    put(tmp_path / 'data/analysis_plan.md', ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n')
    put(tmp_path / 'data/paper2/analysis_plan.md', '# Plan\n- [ ] 사용자 승인 완료\n')
    put(tmp_path / 'helper.py', 'print(1)\n')
    (tmp_path / 'data/paper2/py').mkdir(parents=True)
    (tmp_path / 'data/paper2/py/run.py').symlink_to(tmp_path / 'helper.py')
    assert 'paper2' in analysis_env.plan_problem(tmp_path, tmp_path / 'data/paper2/py/run.py')


def test_placeholder_scan_reads_code_and_skips_indexing_and_footnotes():
    assert PLAN.find_placeholder('Example literal `<!--`.\nPrimary: [정의]')
    assert PLAN.find_placeholder("We extract `df['var']`.") is None
    assert PLAN.find_placeholder('See footnote[^한계].\n\n[^한계]: details') is None
    assert PLAN.find_placeholder('- **인용 형식:** bracket, et al. after [N]명')
    assert PLAN.find_placeholder('Citation style: bracket [N], 6 authors then et al.') is None


def test_reapproval_replaces_the_old_note_and_takes_any_quote(tmp_path):
    from harness.__main__ import approve_in_chat
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT + '\n- [ ] 사용자 승인 완료\n')
    approve_in_chat(plan, 'draft', 'Author', 'Approved v1')
    approve_in_chat(plan, 'draft', 'Author', '[검토 사항] 승인합니다.')
    text = plan.read_text(encoding='utf-8')
    assert 'Approved v1' not in text and text.count('사용자 승인 완료') == 1


def test_a_kept_sentence_beside_a_deletion_is_not_an_addition(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nWe used multiple imputation. Baseline is shown in Table 1.\n',
                            '# Methods\nWe used multiple imputation.\n',
                            'claim: We added the imputation method.\nexpected_terms: multiple imputation')
    assert not rc.check_revision_claims(letter, strict=True).passed


def test_abbreviations_do_not_split_the_changed_sentence(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nSmith et al. reported 10% mortality.\n',
                            '# Methods\nSmith et al. reported 12% mortality.\n',
                            'expected_terms: Smith et al.; 12%')
    assert rc.check_revision_claims(letter, strict=True).passed


def test_letter_outside_revision_uses_the_papers_own_folders(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'drafts/paper2/revision/REV1/04_methods_REV1.md', '# Methods\nThe model was specified in advance.\n')
    put(tmp_path / 'drafts/paper2/revision/REV2/04_methods_REV2.md',
        '# Methods\nThe model was specified in advance. We added a sensitivity analysis.\n')
    letter = put(tmp_path / 'review/response.md', '[CHANGE]\ncomment_id: 1.1\n'
                 'section: drafts/paper2/revision/REV2/04_methods_REV2.md\nexpected_terms: sensitivity analysis\n[/CHANGE]\n')
    assert rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed
    put(tmp_path / 'drafts/04_methods.md', '# Methods\nOld.\n')
    put(tmp_path / 'drafts/revision/rev1/04_methods_REV1.md', '# Methods\nChanged in REV1.\n')
    put(tmp_path / 'drafts/04_methods_REV2.md', '# Methods\nChanged in REV1.\n')
    letter.write_text('[CHANGE]\ncomment_id: 1.1\nsection: drafts/04_methods_REV2.md\nexpected_terms: REV1\n[/CHANGE]\n',
                      encoding='utf-8')
    assert not rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed


def test_snapshot_covers_the_table_a_letter_compares_with(project):  # noqa: F811
    from harness.project import snapshot
    root = project.parent
    put(root / 'drafts/revision/REV1/table_1_REV1.md', '| A |\n|---|\n| 1 |\n')
    put(root / 'drafts/revision/REV2/table_1_REV2.md', '| A |\n|---|\n| 2 |\n')
    put(root / 'review/comments.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(root / 'review/response.md', '[CHANGE]\ncomment_id: 1.1\nsection: drafts/revision/REV2/table_1_REV2.md\n'
        'expected_terms: 2\n[/CHANGE]\n')
    config = dict(json.loads(project.read_text(encoding='utf-8')), tables=['drafts/revision/REV2/table_1_REV2.md'],
                  response='review/response.md', comments='review/comments.md')
    assert 'drafts/revision/REV1/table_1_REV1.md' in snapshot(project, config)  # '/' on every OS


def test_gate_refuses_a_response_hash_without_its_letter(tmp_path):
    gate = checker('check_gate')
    sec = put(tmp_path / 'sec.md', '# R\n')
    ledger = put(tmp_path / 'g.GATE.md', f'artifact: sec.md\nstatus: PASS\nprovenance:\n  artifact: {digest(sec)}\n'
                 f'  response: {"0" * 64}\n')
    assert not gate.check_gate(ledger, max_round=2, base_dir=tmp_path).passed


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_links_are_not_followed_for_backups_notes_and_packet_files(tmp_path, monkeypatch):
    sync = checker('library_sync')
    term = put(tmp_path / 'paper/Style/terminology.md', '| Preferred Term | Forbidden Terms | Context |\n|---|---|---|\n')
    (tmp_path / 'paper/Style/terminology.md.bak').symlink_to(tmp_path / 'outside.txt')
    sync.keep_backup(term)
    assert not (tmp_path / 'outside.txt').exists()
    home = tmp_path / 'home'
    (home / 'library').mkdir(parents=True)
    (home / 'library/notes.md').symlink_to(tmp_path / 'outside_notes.md')
    monkeypatch.setenv('MANUWRIGHT_HOME', str(home))
    sync.add_note('keep this', 'general')
    assert not (tmp_path / 'outside_notes.md').exists()
    blind = checker('blind_review')
    comments = put(tmp_path / 'c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'rev/Manuscript_REV1.md', '# M\nText.\n')
    (tmp_path / 'pkt').mkdir()
    (tmp_path / 'pkt/verdicts.md').symlink_to(tmp_path / 'victim.md')
    with pytest.raises(ValueError, match='link'):
        blind.packet(comments, tmp_path / 'rev', tmp_path / 'rev', tmp_path / 'pkt')
    assert not (tmp_path / 'victim.md').exists()
    assert [p.name for p in blind.manuscript_files(tmp_path / 'rev')] == ['Manuscript_REV1.md']


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_new_paper_copy_skips_a_linked_profile_folder(tmp_path, monkeypatch):
    from manuwright import library
    home = tmp_path / 'home'
    put(tmp_path / 'secret/authors.md', 'PRIVATE\n')
    (home / 'library').mkdir(parents=True)
    (home / 'library/profile').symlink_to(tmp_path / 'secret')
    monkeypatch.setenv('MANUWRIGHT_HOME', str(home))
    paper = tmp_path / 'paper'
    paper.mkdir()
    library.copy_into_paper(paper)
    assert not (paper / 'profile/authors.md').exists()


def test_obsidian_inline_and_scalar_authors_and_empty_literal():
    from manuwright import obsidian
    assert obsidian.simple_yaml('author: ["Smith, John"]\ntitle: T')['author'] == ['Smith, John']
    assert obsidian.author_list({'author': 'Smith, John'}) == [{'family': 'Smith', 'given': 'John'}]


def test_bookshelf_chapter_without_authors_has_no_editor_authors():
    import xml.etree.ElementTree as ET
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import search_pubmed as sp
    finally:
        sys.path.pop(0)
    x = ET.fromstring('<PubmedBookArticle><BookDocument><PMID>1</PMID><Book><BookTitle>B</BookTitle>'
                      '<AuthorList Type="editors"><Author><LastName>Editor</LastName><Initials>E</Initials></Author>'
                      '</AuthorList></Book><ArticleTitle>Chapter</ArticleTitle></BookDocument></PubmedBookArticle>')
    assert sp._parse_article(x)['authors'] == []


# --- fourth round: re-review of v1.10.17 (Codex Sol, AGY Neon) -------------------------------------

def test_approval_keeps_the_quote_in_the_receipt_and_passes_its_own_checks(tmp_path):
    from harness.__main__ import approve_in_chat
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT + '\n## Approval\n- [ ] 사용자 승인 완료 → **Phase 4 시작**\n')
    data = approve_in_chat(plan, 'draft', 'Author', '[검토 사항] 승인합니다.')
    text = plan.read_text(encoding='utf-8')
    assert '[검토 사항]' not in text and data['quote'] == '[검토 사항] 승인합니다.'
    assert '→ **Phase 4 시작**' in text and PLAN.find_placeholder(text) is None and PLAN.has_checked_approval(text)
    approve_in_chat(plan, 'draft', 'Author', 'again')  # re-approval works and leaves one note
    assert plan.read_text(encoding='utf-8').count('채팅 승인') == 1


def test_v11016_style_note_is_replaced_on_reapproval(tmp_path):
    from harness.__main__ import approve_in_chat
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT +
               '\n- [x] 사용자 승인 완료 — Kim, 2026-12-06 06:45 UTC, 채팅 승인: "[검토 사항] ok"\n')
    approve_in_chat(plan, 'draft', 'Kim', 'ok')
    assert '[검토 사항]' not in plan.read_text(encoding='utf-8')


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_run_checks_both_ends_of_a_link_and_runs_the_checked_file(tmp_path):
    from manuwright import analysis_env
    root = tmp_path.resolve() / 'paper'
    put(root / 'project.json', {})
    put(root / 'data/analysis_plan.md', ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n')
    put(root / 'data/paper2/analysis_plan.md', '# Plan\n- [ ] 사용자 승인 완료\n')
    target = put(root / 'data/paper2/py/model.py', 'print(1)\n')
    (root / 'data/py').mkdir(parents=True)
    (root / 'data/py/run_p2.py').symlink_to(target)
    (tmp_path / 'alias').symlink_to(root)
    assert 'paper2' in analysis_env.plan_problem(root, root / 'data/py/run_p2.py')
    assert 'paper2' in analysis_env.plan_problem(root, tmp_path / 'alias/data/paper2/py/model.py')


def test_placeholders_after_korean_text_and_double_backtick_code():
    assert PLAN.find_placeholder('주 평가변수는[정의]에 따릅니다.')
    assert PLAN.find_placeholder('Example: `` `<!--` ``.\nPrimary: [정의]')
    assert PLAN.has_checked_approval('Example: `` `<!--` ``.\n- [x] 사용자 승인 완료')


def test_censored_p_for_trend_and_long_values(tmp_path):
    assert numbers(tmp_path, 'Dose response (*P* for trend < 0.05).', 'p_trend\np for trend <0.05\n').passed
    assert not numbers(tmp_path, 'Dose response (*P* for trend = 0.05).', 'p_trend\np for trend <0.05\n').passed
    assert not numbers(tmp_path, 'The total was 10000000000000000000000000000.',
                       'v\n10000000000000000000000000000.6\n').passed


def test_sentence_boundaries_after_abbreviations(tmp_path):
    rc = checker('check_revision_claims')
    assert len(rc.sentences('The result agrees with Smith et al. Multiple imputation was used.')) == 2
    assert len(rc.sentences('Smith et al. reported 10% mortality.')) == 1
    letter = revision_paper(tmp_path, '# Methods\nDr. Smith reviewed all scans. One case was excluded.\n',
                            '# Methods\nDr. Smith reviewed all scans. Dr. Lee verified exclusions.\n',
                            'expected_terms: Dr. Smith\n[/CHANGE]\nRevised text: "Dr. Smith reviewed all scans."\n[CHANGE]'
                            '\ncomment_id: 1.2\nsection: 04_methods\nexpected_terms: Lee')
    assert not rc.check_revision_claims(letter, strict=True).passed


def test_deletion_needs_an_explicit_type(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# Methods\nMultiple imputation was used. We checked all assumptions.\n',
                            '# Methods\nMultiple imputation was used.\n',
                            'claim: We added details about omitted records.\nexpected_terms: multiple imputation')
    assert not rc.check_revision_claims(letter, strict=True).passed


def test_letter_named_rev2_outside_revision_uses_the_papers_folder(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'drafts/04_methods.md', '# Methods\nSensitivity analysis was added.\n')
    put(tmp_path / 'drafts/paper2/revision/REV1/04_methods_REV1.md', '# Methods\nThe model was specified in advance.\n')
    put(tmp_path / 'drafts/paper2/revision/REV2/04_methods_REV2.md',
        '# Methods\nThe model was specified in advance. Sensitivity analysis was added.\n')
    letter = put(tmp_path / 'review/response_letter_REV2.md', '[CHANGE]\ncomment_id: 1.1\n'
                 'section: drafts/paper2/revision/REV2/04_methods_REV2.md\nexpected_terms: sensitivity analysis\n[/CHANGE]\n')
    assert rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed


def test_snapshot_keys_are_resolved(project):  # noqa: F811
    from harness.project import snapshot
    root = project.parent
    put(root / 'drafts/revision/REV1/04_methods_REV1.md', '# M\nOld.\n')
    put(root / 'drafts/revision/REV2/04_methods_REV2.md', '# M\nNew.\n')
    put(root / 'review/response.md', '[CHANGE]\ncomment_id: 1.1\nsection: ../drafts/revision/REV2/04_methods_REV2.md\n'
        'expected_terms: New\n[/CHANGE]\n')
    config = dict(json.loads(project.read_text(encoding='utf-8')), response='review/response.md')
    assert not [k for k in snapshot(project, config) if '..' in k]


def test_revision_scope_checks_each_papers_own_folder(tmp_path):
    from harness.project import revision_scope
    root = tmp_path.resolve()
    p1 = put(root / 'drafts/paper2/revision/REV1/04_methods_REV1.md', '# M\nRev1.\n')
    put(root / 'drafts/paper2/revision/REV2/04_methods_REV2.md', '# M\nRev2.\n')
    other = put(root / 'drafts/paper2/revision/REV2/05_results_REV2.md', '# R\nRev2.\n')
    put(root / 'review/response.md', '[CHANGE]\ncomment_id: 1.1\nsection: drafts/paper2/revision/REV1/04_methods_REV1.md\n'
        'expected_terms: Rev1\n[/CHANGE]\n')
    assert 'stale' in str(revision_scope(root, {'response': 'review/response.md'}, [p1, other]))


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_blind_packet_refuses_linked_out_and_skips_linked_earlier_revision(tmp_path):
    blind = checker('blind_review')
    comments = put(tmp_path / 'paper/review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'paper/drafts/revision/REV2/05_results_REV2.md', '# R\nUpdated.\n')
    put(tmp_path / 'secret/05_results_REV1.md', 'OUTSIDE SECRET\n')
    (tmp_path / 'paper/drafts/revision/REV1').symlink_to(tmp_path / 'secret')
    out = tmp_path / 'paper/review/blind'
    with pytest.raises(ValueError, match='link'):  # a linked earlier revision is an error, never read
        blind.packet(comments, tmp_path / 'paper/drafts', tmp_path / 'paper/drafts/revision/REV2', out)
    assert not any('OUTSIDE' in p.read_text(encoding='utf-8') for p in out.rglob('*.md'))
    (tmp_path / 'outside').mkdir()
    (tmp_path / 'paper/review/link_out').symlink_to(tmp_path / 'outside')
    with pytest.raises(ValueError, match='link'):
        blind.packet(comments, tmp_path / 'paper/drafts', tmp_path / 'paper/drafts/revision/REV2',
                     tmp_path / 'paper/review/link_out')
    assert not list((tmp_path / 'outside').iterdir())


def test_blind_anchor_accepts_an_upper_case_extension():
    blind = checker('blind_review')
    assert blind.ANCHOR_RE.fullmatch('Methods_REV2.MD: "Text."')
    assert blind.section_key(Path('Methods_REV2.MD')) == blind.section_key(Path('methods.md'))


@pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
def test_library_note_listing_never_reads_a_link(tmp_path, monkeypatch, capsys):
    sync = checker('library_sync')
    put(tmp_path / 'secret.txt', 'TOP SECRET\n')
    (tmp_path / 'home/library').mkdir(parents=True)
    (tmp_path / 'home/library/notes.md').symlink_to(tmp_path / 'secret.txt')
    monkeypatch.setenv('MANUWRIGHT_HOME', str(tmp_path / 'home'))
    sync.main(['note'])
    assert 'TOP SECRET' not in capsys.readouterr().out


def test_obsidian_unquoted_inline_authors():
    from manuwright import obsidian
    assert obsidian.simple_yaml('author: [John Smith, Jane Doe]')['author'] == ['John Smith', 'Jane Doe']
    assert obsidian.simple_yaml('author: [John Smith, "Doe, Jane"]')['author'] == ['John Smith', 'Doe, Jane']


def test_bookshelf_book_authors_without_a_type():
    import xml.etree.ElementTree as ET
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import search_pubmed as sp
    finally:
        sys.path.pop(0)
    x = ET.fromstring('<PubmedBookArticle><BookDocument><PMID>1</PMID><Book><BookTitle>Book</BookTitle><AuthorList>'
                      '<Author><LastName>Smith</LastName><Initials>J</Initials></Author></AuthorList></Book>'
                      '</BookDocument></PubmedBookArticle>')
    assert sp._parse_article(x)['authors'] == ['Smith J']


# --- fifth round: re-review of v1.10.18 (Codex Sol, AGY Neon) ----------------------------------------

LINKS = pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')


@LINKS
def test_run_checks_the_plan_of_a_linked_directory_path(tmp_path):
    from manuwright import analysis_env
    root = tmp_path.resolve() / 'paper'
    put(root / 'project.json', {})
    put(root / 'data/analysis_plan.md', ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n')
    put(root / 'data/paper2/analysis_plan.md', '# Plan\n- [ ] 사용자 승인 완료\n')
    put(root / 'data/py/model.py', 'print(1)\n')
    (root / 'data/paper2/py').symlink_to(root / 'data/py')
    assert 'paper2' in analysis_env.plan_problem(root, root / 'data/paper2/py/model.py')


def test_approval_replaces_only_its_own_notes(tmp_path):
    from harness.__main__ import approve_in_chat
    plan = put(tmp_path / 'drafts/draft_plan (v2).md',
               DRAFT_CONTENT + '\n- [ ] 사용자 승인 완료 — 기관 서식의 채팅 승인 설명\n')
    approve_in_chat(plan, 'draft', 'Kim', 'ok')
    approve_in_chat(plan, 'draft', 'Kim', 'ok2')
    line = next(x for x in plan.read_text(encoding='utf-8').splitlines() if '사용자 승인 완료' in x)
    assert line.count('채팅 승인') == 2 and line.endswith('설명') and '.approval.json' not in line


def test_old_multiline_quoted_note_is_replaced_by_its_receipt(tmp_path):
    from harness.__main__ import approve_in_chat
    quote = 'Approved.\n[검토 사항] included.'
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT +
               f'\n- [x] 사용자 승인 완료 — Kim, 2026-12-06 06:45 UTC, 채팅 승인: "{quote}" → **Phase 4 시작**\n')
    put(tmp_path / 'drafts/draft_plan.approval.json', {'decision_reference': f'chat approval: "{quote}"'})
    approve_in_chat(plan, 'draft', 'Kim', 'ok')
    text = plan.read_text(encoding='utf-8')
    assert '[검토 사항]' not in text and '→ **Phase 4 시작**' in text


def test_korean_indexing_in_inline_code_is_not_a_placeholder():
    assert PLAN.find_placeholder('매핑은 `결과[변수]`를 사용한다.') is None
    assert PLAN.find_placeholder('`[var]`')


@pytest.mark.parametrize('cell', ['**P** for trend <0.05', '*P value* for trend <0.05', '**p** < 0.05'])
def test_emphasized_p_labels_in_cells_are_censored(tmp_path, cell):
    assert not numbers(tmp_path, 'Dose response (*P* for trend = 0.05).', f'p_trend\n"{cell}"\n').passed


def test_quoted_revision_with_emphasis(tmp_path):
    rc = checker('check_revision_claims')
    letter = revision_paper(tmp_path, '# M\nAll scans were reviewed. One case was excluded. The model used A.\n',
                            '# M\nAll scans were reviewed. Two cases were excluded. The model used B.\n',
                            'expected_terms: Two cases\n[/CHANGE]\nRevised text: "**All scans were reviewed.** Two cases '
                            'were excluded."\n[CHANGE]\ncomment_id: 1.2\nsection: 04_methods\nexpected_terms: model used B')
    assert rc.check_revision_claims(letter, strict=True).passed


def test_revised_stem_found_in_a_differently_cased_folder(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'drafts/methods.md', '# M\nOld.\n')
    put(tmp_path / 'drafts/Revision/rev2/methods_REV2.md', '# M\nNew.\n')
    letter = put(tmp_path / 'review/response_REV2.md', '[CHANGE]\ncomment_id: 1.1\nsection: methods\n'
                 'expected_terms: New\n[/CHANGE]\n')
    found = rc.resolve_revised_section_path(rc.parse_change_blocks(letter.read_text(encoding='utf-8'))[0],
                                            letter, tmp_path / 'drafts')
    assert found is not None and found.parent.name == 'rev2'


def test_revision_folder_above_the_paper_does_not_count(tmp_path):
    rc = checker('check_revision_claims')
    paper = tmp_path / 'revision/REV1/my_paper'
    assert not rc.in_revision_folder(put(paper / 'review/response_letter_REV2.md', ''))
    assert rc.in_revision_folder(put(paper / 'drafts/revision/REV2/response_letter_REV2.md', ''))


@LINKS
def test_linked_revision_folder_is_never_used(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'other/REV1/04_methods_REV1.md', '# M\nx\n')
    (tmp_path / 'drafts').mkdir()
    (tmp_path / 'drafts/revision').symlink_to(tmp_path / 'other')
    with pytest.raises(ValueError, match='link'):  # an error, never silently skipped
        rc.revision_folder(tmp_path / 'drafts', 1)


def test_first_draft_of_a_sub_paper_is_stale_beside_its_revision(tmp_path):
    from harness.project import revision_scope
    root = tmp_path.resolve()
    first = put(root / 'drafts/paper2/04_methods.md', '# M\nOld.\n')
    put(root / 'drafts/paper2/revision/REV2/04_methods_REV2.md', '# M\nNew.\n')
    put(root / 'review/response_REV2.md', '')
    assert 'stale' in str(revision_scope(root, {'response': 'review/response_REV2.md'}, [first]))
    # an unrevised sub-paper section is not judged by the main paper's revision
    put(root / 'drafts/revision/REV2/05_results_REV2.md', '# R\nNew.\n')
    keep = put(root / 'drafts/paper2/05_results.md', '# R\nSame.\n')
    assert revision_scope(root, {'response': 'review/response_REV2.md'}, [keep]) is True


@LINKS
def test_linked_baseline_is_refused_and_declared_links_are_in_the_snapshot(project):  # noqa: F811
    from harness.project import snapshot
    rc = checker('check_revision_claims')
    root = project.parent
    a = put(root / 'drafts/baseline_a.md', '# A\n')
    put(root / 'drafts/baseline_b.md', '# B\n')
    put(root / 'drafts/revision/REV1/methods_REV1.md', '# M\nNew.\n')
    (root / 'drafts/methods.md').symlink_to(a)
    letter = put(root / 'drafts/revision/REV1/response_REV1.md', '[CHANGE]\ncomment_id: 1.1\nsection: methods\n'
                 'expected_terms: New\n[/CHANGE]\n')
    with pytest.raises(ValueError, match='link'):  # the compared baseline must be the file itself
        rc.check_revision_claims(letter, strict=True)
    # a declared artifact that is a link: its declared name and its target are both in the snapshot
    config = dict(json.loads(project.read_text(encoding='utf-8')), dependencies=['drafts/methods.md'])
    before = snapshot(project, config)
    (root / 'drafts/methods.md').unlink()
    (root / 'drafts/methods.md').symlink_to(root / 'drafts/baseline_b.md')
    assert 'drafts/methods.md' in before and snapshot(project, config) != before


@LINKS
def test_blind_packet_refuses_links_on_the_way(tmp_path):
    blind = checker('blind_review')
    comments = put(tmp_path / 'paper/review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'paper/drafts/revision/REV1/05_results_REV1.md', '# R\nNew.\n')
    (tmp_path / 'outside').mkdir()
    (tmp_path / 'paper/review/alias').symlink_to(tmp_path / 'outside')
    with pytest.raises(ValueError, match='link'):
        blind.packet(comments, tmp_path / 'paper/drafts', tmp_path / 'paper/drafts/revision/REV1',
                     tmp_path / 'paper/review/alias/blind')
    (tmp_path / 'paper/rev_link').symlink_to(tmp_path / 'paper/drafts/revision/REV1')
    with pytest.raises(ValueError, match='link'):
        blind.packet(comments, tmp_path / 'paper/drafts', tmp_path / 'paper/rev_link', tmp_path / 'paper/review/b')
    assert not list((tmp_path / 'outside').iterdir())


def test_obsidian_list_with_comment_and_empty_item():
    from manuwright import obsidian
    assert obsidian.simple_yaml('author: ["Smith, John", "Doe, Jane"] # Zotero')['author'] == ['Smith, John', 'Doe, Jane']
    assert obsidian.simple_yaml('author: ["", "Jane Doe"]')['author'] == ['Jane Doe']


@LINKS
def test_linked_library_folder_notes_are_not_printed(tmp_path, monkeypatch, capsys):
    sync = checker('library_sync')
    put(tmp_path / 'outside/notes.md', 'TOP SECRET\n')
    (tmp_path / 'home').mkdir()
    (tmp_path / 'home/library').symlink_to(tmp_path / 'outside')
    monkeypatch.setenv('MANUWRIGHT_HOME', str(tmp_path / 'home'))
    sync.main(['note'])
    assert 'TOP SECRET' not in capsys.readouterr().out
