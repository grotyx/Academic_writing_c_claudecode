"""Regressions for the code review of v1.11.14-v1.11.16 (2026-12-09)."""
import hashlib
import json
import subprocess
import sys

import pytest

from harness.__main__ import approve_in_chat
from harness.build import build
from harness.project import verify
from harness.results import digest
from tests.test_e2e_findings import ENGINE, load
from tests.test_enforce_gates import DRAFT_CONTENT
from tests.test_harness import put, project, isolated_home  # noqa: F401  (fixtures)


def rows(project):
    return {c['check']: c for c in verify(project)['checks']}


@pytest.mark.parametrize('box', ['\n- [ ] 사용자 승인 완료 → **Phase 4 시작**\n', ''])
def test_a_chat_approval_does_not_make_the_plan_gate_stale(tmp_path, box):
    gate = load('check_gate')
    plan = put(tmp_path / 'drafts/draft_plan.md', DRAFT_CONTENT + box)
    before = gate.sha256_file(plan)
    approve_in_chat(plan, 'draft', 'Park', '승인')        # ticks the box and adds who/when to the line
    assert '채팅 승인' in plan.read_text(encoding='utf-8')
    assert gate.hash_is_current(plan, before)
    plan.write_text(plan.read_text(encoding='utf-8') + '\nA new claim.\n', encoding='utf-8')
    assert not gate.hash_is_current(plan, before)


def test_an_unapproved_plan_keeps_matching_its_older_plain_digest(tmp_path):
    gate = load('check_gate')
    plan = put(tmp_path / 'draft_plan.md', DRAFT_CONTENT + '\n- [ ] 사용자 승인 완료\n')
    assert gate.hash_is_current(plan, hashlib.sha256(plan.read_bytes()).hexdigest())


def test_a_revision_preview_keeps_its_draft_mark(project):
    root = project.parent
    put(root / 'drafts/revision/REV1/response_letter_REV1.md', '# Response\n\nWe thank the reviewers.\n')
    put(root / 'review/reviewer_comments_REV1.md', '# Comments\n\nR1-C1: Clarify.\n')
    config = json.loads(project.read_text(encoding='utf-8'))
    config.update(response='drafts/revision/REV1/response_letter_REV1.md', comments='review/reviewer_comments_REV1.md')
    put(project, config)
    names = [p.name for p in build(project, draft=True).glob('*.docx')]
    assert names and all('_DRAFT_REV1_' in n for n in names)


def test_a_preview_holds_the_sections_written_so_far(project):
    config = json.loads(project.read_text(encoding='utf-8'))
    config['artifacts'].append('drafts/06_discussion.md')   # not written yet
    put(project, config)
    out = build(project, draft=True)
    assert any(p.name.startswith('manuscript_DRAFT_') for p in out.iterdir())
    with pytest.raises(ValueError):
        build(project)


def test_author_placeholders_are_unresolved_placeholders():
    lint = load('lint_manuscript')
    assert any(p.search('Funding: [AUTHOR TO SUPPLY]') for p in lint.PLACEHOLDER_PATTERNS)
    assert not any(p.search('As reported [EVID:author_2020].') for p in lint.PLACEHOLDER_PATTERNS)


def test_tables_before_the_results_are_written_block_crossrefs_not_fail(project):
    root = project.parent
    put(root / 'drafts/table_1.md', '| Age |\n|---|\n| 54 |\n')
    config = json.loads(project.read_text(encoding='utf-8'))
    config['tables'] = ['drafts/table_1.md']
    config['numeric_artifacts'].append('drafts/table_1.md')
    config['artifacts'].append('drafts/06_discussion.md')   # not written yet
    put(project, config)
    report = verify(project)
    checks = {c['check']: c for c in report['checks']}
    assert checks['crossrefs']['status'] == 'BLOCKED', checks
    assert report['status'] != 'FAIL', [c for c in report['checks'] if c['status'] == 'FAIL']


def test_the_constraint_verifier_gets_the_papers_own_registry(tmp_path):
    cr = load('critical_review')
    target = put(tmp_path / 'paper/drafts/05_results.md', 'x')
    assert cr.terminology_for(target) == cr.TERMINOLOGY                  # no paper: the engine's
    put(tmp_path / 'paper/project.json', {'terminology': 'Style/mine.md'})
    mine = put(tmp_path / 'paper/Style/mine.md', '| a | b |\n')
    assert cr.terminology_for(target) == mine


def test_a_drafts_folder_of_paper_subfolders_is_an_error_not_a_clean_pass(tmp_path):
    put(tmp_path / 'drafts/paper1_x/03_introduction.md', 'The PLIF group did better.\n')
    run = subprocess.run([sys.executable, str(ENGINE / 'scripts/check_abbreviations.py'), str(tmp_path / 'drafts')],
                         capture_output=True, text=True)
    assert run.returncode == 2 and 'no numbered section files' in run.stderr
    from harness.paths import section_files
    assert section_files([tmp_path / 'drafts/paper1_x']) == [tmp_path / 'drafts/paper1_x/03_introduction.md']


def test_section_folders_skip_linked_files(tmp_path):
    from harness.paths import section_files
    real = put(tmp_path / 'other/05_results.md', 'x')
    put(tmp_path / 'drafts/03_introduction.md', 'y')
    try:
        (tmp_path / 'drafts/05_results.md').symlink_to(real)
    except OSError:
        pytest.skip('no symlinks here')
    assert section_files([tmp_path / 'drafts']) == [tmp_path / 'drafts/03_introduction.md']
    with pytest.raises(ValueError, match='link'):
        section_files([tmp_path / 'drafts/05_results.md'])


def gate_entry(artifact, status, sha):
    return (f'```yaml\nphase: Phase 4\nartifact: {artifact}\nstatus: {status}\nchecks:\n  citation: {status}\n'
            f'provenance:\n  artifact: {sha}\nround: 1\nverifier_model: codex:x\n```\n')


def test_the_gates_check_judges_this_papers_files_by_one_path_key(project):
    root = project.parent
    sha = digest(root / 'drafts/05_results.md')
    put(root / 'review/gates/phase_04_draft.GATE.md',
        gate_entry('./drafts/05_results.md', 'FAIL', sha) + gate_entry('drafts/05_results.md', 'PASS', sha))
    put(root / 'review/gates/old.GATE.md', gate_entry('drafts/99_retired.md', 'FAIL', sha))
    assert rows(project)['gates']['status'] == 'PASS'
    put(root / 'review/paper1/gates/phase_04_draft.GATE.md', gate_entry('drafts/03_introduction.md', 'FAIL', sha))
    assert '03_introduction.md is FAIL' in rows(project)['gates']['detail']


def test_a_number_alone_in_one_cell_binds_before_a_composite_cell(project):
    root = project.parent
    put(root / 'drafts/05_results.md', '# Results\n\nIn total, 12 patients were included.\n')
    put(root / 'results/table.csv', 'outcome,n,share\nincluded,12,\nmale,,12 (40.0)\n')
    put(root / 'review/bindings_overrides.json', {'tables': {'results/table.csv': {
        'timepoint': 'baseline', 'population': 'all', 'comparison': 'none', 'unit': 'patients'}}})
    proposal = load('bind_results').propose(root, json.loads(project.read_text(encoding='utf-8')))
    assert [r['source'].get('column') for r in proposal['results']] == ['n']
