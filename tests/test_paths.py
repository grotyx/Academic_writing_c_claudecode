"""v1.11.0: harness/paths.py, the one set of path rules (findings of the Codex Sol and AGY Neon path audits of
v1.10.19, 261206). Synthetic data only."""
import json
import os
import sys
from pathlib import Path

import pytest

from harness import paths
from harness.project import checker, load_project, revision_scope, snapshot, verify
from tests.test_enforce_gates import ANALYSIS_CONTENT
from tests.test_harness import project, put  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[1]
LINKS = pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
APPROVED = ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n'


def hook():
    sys.path.insert(0, str(ROOT / 'scripts' / 'hooks'))
    try:
        import enforce_gates
    finally:
        sys.path.pop(0)
    return enforce_gates


# --- the helpers ----------------------------------------------------------------------------------

def test_key_folds_separators_and_dots():
    assert paths.key('drafts\\05_results.md') == 'drafts/05_results.md'
    assert paths.key('./drafts/sub/../05_results.md') == 'drafts/05_results.md'


@LINKS
def test_relative_treats_an_alias_of_the_paper_as_the_paper(tmp_path):
    paper = (tmp_path / 'paper').resolve()
    put(paper / 'drafts/x.md', '')
    (tmp_path / 'alias').symlink_to(paper)
    assert paths.relative(paper, tmp_path / 'alias/drafts/x.md') == Path('drafts/x.md')
    assert paths.relative(paper, tmp_path / 'elsewhere.md') is None


@LINKS
def test_child_finds_any_case_and_refuses_a_link(tmp_path):
    put(tmp_path / 'Revision/rev2/04_methods_rev2.MD', '')
    folder = paths.revision_folder(tmp_path, 2)
    assert folder is not None and paths.section_file(folder, '04_methods', 2) is not None
    (tmp_path / 'other').mkdir()
    (tmp_path / 'Revision/REV3').symlink_to(tmp_path / 'other')
    with pytest.raises(ValueError, match='link'):
        paths.revision_folder(tmp_path, 3)


@LINKS
def test_files_take_any_case_of_the_suffix_and_skip_links(tmp_path):
    put(tmp_path / 'r/TABLE1.CSV', 'a\n1\n')
    put(tmp_path / 'outside/x.csv', 'a\n2\n')
    (tmp_path / 'r/link.csv').symlink_to(tmp_path / 'outside/x.csv')
    assert [p.name for p in paths.files(tmp_path / 'r', '.csv')] == ['TABLE1.CSV']


@LINKS
def test_keep_backup_never_writes_through_a_link(tmp_path):
    target = put(tmp_path / 'list.md', 'OLD')
    (tmp_path / 'list.md.bak').symlink_to(tmp_path / 'victim.txt')
    paths.keep_backup(target)
    assert not (tmp_path / 'victim.txt').exists()


# --- hooks and manuwright run ---------------------------------------------------------------------

@LINKS
def test_hook_judges_where_a_link_really_writes(tmp_path):
    gates = hook()
    paper = tmp_path.resolve() / 'paper'
    put(paper / 'project.json', {})
    put(paper / 'data/paper2/analyze.py', '')
    (paper / 'drafts/revision').mkdir(parents=True)
    (paper / 'drafts/revision/link_up').symlink_to(paper / 'drafts')
    (paper / 'link_to_drafts').symlink_to(paper / 'drafts')
    (paper / 'link_script.py').symlink_to(paper / 'data/paper2/analyze.py')
    for target in ('drafts/revision/link_up/05_results.md', 'link_to_drafts/05_results.md', 'link_script.py'):
        assert gates.decide_path(str(paper), target), target


def test_hook_reads_folders_below_the_paper_in_any_case(tmp_path):
    gates = hook()
    paper = tmp_path.resolve() / 'data/my_paper'
    put(paper / 'project.json', {})
    assert gates.decide_path(str(paper), 'helper.py') is None  # the paper sits under a folder called data
    assert gates.decide_path(str(paper), 'Drafts/05_results.md')  # Drafts/ is drafts/
    assert gates.is_prose_file(str(paper / 'Drafts' / '05_results.MD'))


def test_run_takes_the_hooks_plan_and_any_case(tmp_path):
    from manuwright import analysis_env
    root = tmp_path.resolve()
    put(root / 'project.json', {})
    put(root / 'data/analysis_plan.md', APPROVED)
    put(root / 'data/py/analysis_plan.md', '# Plan\n- [ ] 사용자 승인 완료\n')
    assert analysis_env.plan_problem(root, root / 'data/py/job.py')  # the plan next to it, as the hook uses
    assert analysis_env.plan_problem(root, root / 'DATA/paper2/run.py')  # DATA/ is data/


# --- manifests, revisions and snapshots -----------------------------------------------------------

def test_revision_artifact_written_with_dot_segments_needs_a_response(project):  # noqa: F811
    root = project.parent
    put(root / 'drafts/Revision/rev2/03_introduction.md', '# Introduction\n\nRevised.\n')
    config = json.loads(project.read_text(encoding='utf-8'))
    config['artifacts'][0] = 'drafts/Revision/./rev2/03_introduction.md'
    put(project, config)
    with pytest.raises(ValueError, match='response'):
        load_project(project)


@LINKS
def test_revision_artifact_declared_through_a_link_needs_a_response(project):  # noqa: F811
    root = project.parent
    put(root / 'drafts/revision/REV1/03_introduction_REV1.md', '# Introduction\n\nRevised.\n')
    (root / 'drafts/alias').symlink_to(root / 'drafts/revision/REV1')
    config = json.loads(project.read_text(encoding='utf-8'))
    config['artifacts'][0] = 'drafts/alias/03_introduction_REV1.md'
    put(project, config)
    with pytest.raises(ValueError, match='response'):
        load_project(project)


def test_unchanged_sub_paper_revision_outside_revision_folders_fails(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'project.json', {})
    put(tmp_path / 'drafts/04_methods.md', '# M\nPaper 1 initial text.\n')
    put(tmp_path / 'drafts/paper2/04_methods.md', '# M\nPaper 2 unchanged text.\n')
    put(tmp_path / 'drafts/paper2/04_methods_REV1.md', '# M\nPaper 2 unchanged text.\n')
    letter = put(tmp_path / 'review/response_letter_REV1.md', '[CHANGE]\ncomment_id: 1.1\n'
                 'section: drafts/paper2/04_methods_REV1.md\nexpected_terms: unchanged\n[/CHANGE]\n')
    assert not rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed


def test_a_folder_named_drafts_above_the_paper_is_not_the_papers(tmp_path):
    rc = checker('check_revision_claims')
    paper = tmp_path / 'drafts/my_paper'
    put(paper / 'project.json', {})
    put(tmp_path / 'other_secret.md', 'secret\n')
    letter = put(paper / 'revision/REV1/response_letter_REV1.md',
                 '[CHANGE]\ncomment_id: 1.1\nsection: other_secret.md\nexpected_terms: secret\n[/CHANGE]\n')
    claim = rc.parse_change_blocks(letter.read_text(encoding='utf-8'))[0]
    found = rc.resolve_revised_section_path(claim, letter, rc.infer_draft_root(letter))
    assert found is None or found.resolve().is_relative_to(paper.resolve())


def test_a_letter_without_a_revision_number_still_sees_newer_revisions(tmp_path):
    root = tmp_path.resolve()
    first = put(root / 'drafts/04_methods.md', '# M\nOld.\n')
    put(root / 'drafts/revision/REV2/04_methods_REV2.md', '# M\nNew.\n')
    put(root / 'review/response.md', '')
    assert 'stale' in str(revision_scope(root, {'response': 'review/response.md'}, [first]))


def test_snapshot_keys_use_slashes_and_upper_case_suffixes(project):  # noqa: F811
    put(project.parent / 'results/TABLE2.CSV', 'x\n1\n')
    keys = snapshot(*load_project(project))
    assert 'results/TABLE2.CSV' in keys and all('\\' not in k for k in keys)


def test_state_file_cannot_be_an_implicit_input(project):  # noqa: F811
    config = json.loads(project.read_text(encoding='utf-8'))
    config['state'] = 'review/reference_metadata.json'
    config['evidence'] = 'review/evidence.md'
    put(project.parent / 'review/evidence.md', '# Evidence\n')
    put(project.parent / 'review/reference_metadata.json', {})
    put(project, config)
    with pytest.raises(ValueError, match='state'):
        verify(project)


# --- gates, numbers and sidecars ------------------------------------------------------------------

def test_gate_blocks_one_artifact_spelled_two_ways(tmp_path):
    gate = checker('check_gate')
    put(tmp_path / 'drafts/05_results.md', '# R\n')
    ledger = put(tmp_path / 'g.GATE.md', 'artifact: drafts/05_results.md\nstatus: FAIL\n---\n'
                 'artifact: drafts/sub/../05_results.md\nstatus: PASS\n')
    assert not gate.check_gate(ledger, artifact='drafts/sub/../05_results.md', base_dir=tmp_path).passed


def test_numeric_allow_written_with_backslashes(tmp_path):
    numbers = checker('check_numbers')
    art = put(tmp_path / 'drafts/05_results.md', 'Follow-up was 42 months.\n')
    exempted, unmatched = numbers.allow_report(tmp_path, [{'text': '42 months', 'reason': 'x',
                                                           'artifact': 'drafts\\05_results.md'}], [art.resolve()])
    assert exempted == 1 and not unmatched


def test_upper_case_csv_is_a_result_source(tmp_path):
    numbers = checker('check_numbers')
    put(tmp_path / 'results/TABLE1.CSV', 'age\n71\n')
    assert numbers.load_result_numbers(tmp_path / 'results')


@LINKS
def test_linked_plan_or_receipt_is_not_an_approval(tmp_path):
    plans = checker('plan_validation')
    plan = put(tmp_path / 'drafts/draft_plan.md', '# Plan\n')
    put(tmp_path / 'outside.json', {'status': 'approved'})
    (tmp_path / 'drafts/draft_plan.approval.json').symlink_to(tmp_path / 'outside.json')
    assert 'link' in plans.approval_problem(plan, required=True)


@LINKS
def test_linked_reference_metadata_is_refused(tmp_path):
    refs = checker('format_references')
    put(tmp_path / 'outside.json', {})
    put(tmp_path / 'knowledge/evidence.md', '# Evidence\n')
    (tmp_path / 'knowledge/reference_metadata.json').symlink_to(tmp_path / 'outside.json')
    with pytest.raises(ValueError, match='link'):
        refs.metadata_path(tmp_path / 'knowledge/evidence.md')


# --- blind review ---------------------------------------------------------------------------------

def test_an_earlier_response_letter_is_never_a_baseline(tmp_path):
    blind = checker('blind_review')
    comments = put(tmp_path / 'review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'drafts/revision/REV1/main_results_REV1.md',
        'Reviewer #1\nResponse: Dummy.\nReply: Dummy again.\n')
    put(tmp_path / 'drafts/revision/REV2/main_results_REV2.md', '# Results\nCurrent wording.\n')
    out = tmp_path / 'review/blind'
    blind.packet(comments, tmp_path / 'drafts', tmp_path / 'drafts/revision/REV2', out)
    assert not (out / 'original').exists() or not list((out / 'original').iterdir())


def test_packet_never_clears_folders_it_did_not_build(tmp_path):
    blind = checker('blind_review')
    comments = put(tmp_path / 'review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'drafts/revision/REV1/05_results_REV1.md', '# R\nNew.\n')
    keep = put(tmp_path / 'review/out/original/mine.txt', 'KEEP')
    with pytest.raises(ValueError, match='no packet built'):
        blind.packet(comments, tmp_path / 'drafts', tmp_path / 'drafts/revision/REV1', tmp_path / 'review/out')
    assert keep.read_text(encoding='utf-8') == 'KEEP'


@LINKS
def test_a_link_added_to_the_packet_fails_the_check(tmp_path):
    blind = checker('blind_review')
    comments = put(tmp_path / 'review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'drafts/revision/REV1/05_results_REV1.md', '# R\nNew.\n')
    out = tmp_path / 'review/blind'
    blind.packet(comments, tmp_path / 'drafts', tmp_path / 'drafts/revision/REV1', out)
    (out / 'leaked_dir').symlink_to(tmp_path / 'drafts/revision/REV1')
    with pytest.raises(ValueError, match='link'):
        blind.check(out / 'verdicts.md')


# --- writes outside the paper or library ----------------------------------------------------------

@LINKS
def test_backups_never_follow_a_linked_bak(tmp_path):
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        import bind_results
    finally:
        sys.path.pop(0)
    target = put(tmp_path / 'review/result_bindings.json', 'OLD')
    (tmp_path / 'review/result_bindings.json.bak').symlink_to(tmp_path / 'victim.txt')
    bind_results.write_atomic(target, 'NEW')
    assert not (tmp_path / 'victim.txt').exists() and target.read_text(encoding='utf-8') == 'NEW'


@LINKS
def test_journal_fit_never_reads_a_linked_section(tmp_path):
    fit = checker('journal_fit')
    put(tmp_path / 'project.json', {'schema_version': 1, 'paper_id': 'p', 'artifacts': []})
    put(tmp_path / 'top_secret.md', 'TOP_SECRET_OUTSIDE_CONTENT\n')
    (tmp_path / 'drafts').mkdir()
    (tmp_path / 'drafts/03_introduction.md').symlink_to(tmp_path / 'top_secret.md')
    assert 'TOP_SECRET' not in fit.manuscript(tmp_path)
