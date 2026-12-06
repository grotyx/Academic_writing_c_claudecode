"""v1.11.1: findings of the Codex Sol and AGY Neon reviews of v1.11.0 (harness/paths.py and its callers, 261206).
Synthetic data only."""
import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest

from harness import paths
from harness.project import checker, load_project, revision_scope, snapshot
from tests.test_enforce_gates import ANALYSIS_CONTENT
from tests.test_harness import project, put  # noqa: F401  (fixture)
from tests.test_paths import hook

LINKS = pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
APPROVED = ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n'


# --- paths.py -------------------------------------------------------------------------------------

@LINKS
def test_dot_dot_after_a_link_is_where_the_system_goes(tmp_path):
    p = tmp_path.resolve()
    (p / 'a').mkdir()
    (p / 'b/sub').mkdir(parents=True)
    (p / 'a/link').symlink_to(p / 'b/sub')
    name = p / 'a/link/../x.md'
    assert paths.places(name)[-1] == p / 'b/x.md'
    assert paths.linked(p, name)
    with pytest.raises(ValueError):
        paths.confined(p, name)


@LINKS
def test_an_alias_of_the_paper_is_the_paper_and_a_link_below_it_is_a_link(tmp_path):
    paper = (tmp_path / 'paper').resolve()
    (paper / 'sub').mkdir(parents=True)
    (tmp_path / 'alias').symlink_to(paper)
    (paper / 'sub/loop').symlink_to(paper)
    assert paths.relative(paper, tmp_path / 'alias') == Path('.')
    assert not paths.linked(paper, tmp_path / 'alias')
    assert paths.linked(paper, tmp_path / 'alias/sub/loop/05_results.md')


@LINKS
def test_a_link_loop_is_an_error(tmp_path):
    (tmp_path / 'loop.md').symlink_to('loop.md')
    with pytest.raises(ValueError):
        paths.confined(tmp_path, tmp_path / 'loop.md', links=True)
    from harness.results import inside
    with pytest.raises(ValueError):
        inside(tmp_path, 'loop.md')


def test_key_keeps_drives_and_shares():
    assert paths.key('C:\\..\\drafts\\m.md') == 'C:/drafts/m.md'
    assert paths.key('\\\\server\\share\\..\\drafts\\m.md') == '//server/share/drafts/m.md'
    assert paths.key('C:\\') == 'C:/'


def test_lexical_is_absolute_with_a_relative_working_folder():
    assert paths.lexical('drafts/x.md', cwd='.').is_absolute()


def test_names_that_differ_only_in_case_are_an_error(tmp_path):
    entries = [tmp_path / 'REV1', tmp_path / 'rev1']
    with patch.object(Path, 'iterdir', lambda self: iter(entries)):
        with pytest.raises(ValueError, match='different cases'):
            paths.child(tmp_path, 'REV1')


@LINKS
def test_a_linked_drafts_folder_is_an_error_for_revisions(tmp_path):
    put(tmp_path / 'real/revision/REV1/04_methods_REV1.md', '')
    (tmp_path / 'drafts').symlink_to(tmp_path / 'real')
    with pytest.raises(ValueError, match='link'):
        paths.revision_folder(tmp_path / 'drafts', 1)


def test_an_identical_backup_is_kept_when_writing_fails(tmp_path):
    f = put(tmp_path / 'list.md', 'Old')
    bak = put(tmp_path / 'list.md.bak', 'Old')
    with patch('builtins.open', side_effect=PermissionError('synthetic failure')):
        assert paths.keep_backup(f) == bak
    assert bak.read_text(encoding='utf-8') == 'Old'


# --- the plan-first hook and manuwright run -------------------------------------------------------

@LINKS
def test_hook_judges_dot_dot_after_a_link(tmp_path):
    gates = hook()
    paper = tmp_path.resolve() / 'paper'
    put(paper / 'project.json', {})
    (paper / 'drafts/sub').mkdir(parents=True)
    (paper / 'safe').mkdir()
    (paper / 'safe/link').symlink_to(paper / 'drafts/sub')
    assert gates.decide_path(str(paper), 'safe/link/../05_results.md')


@LINKS
def test_hook_refuses_a_plan_reached_through_a_link(tmp_path):
    gates = hook()
    other = tmp_path.resolve() / 'other'
    put(other / 'drafts/draft_plan.md', '# Plan\n')
    paper = tmp_path.resolve() / 'victim'
    put(paper / 'project.json', {})
    (paper / 'drafts').symlink_to(other / 'drafts')
    assert 'link' in gates.decide_path(str(paper), 'drafts/05_results.md')


def test_nested_data_folder_uses_its_papers_plan(tmp_path):
    from manuwright import analysis_env
    gates = hook()
    p = tmp_path.resolve()
    put(p / 'project.json', {})
    put(p / 'data/paper2/analysis_plan.md', APPROVED)
    assert gates.decide_path(str(p), 'data/paper2/data/job.py') is None
    assert analysis_env.plan_problem(p, p / 'data/paper2/data/job.py') is None


def test_without_a_marker_the_working_folder_bounds_the_paper(tmp_path):
    gates = hook()
    q = tmp_path.resolve() / 'data/standalone'
    q.mkdir(parents=True)
    assert gates.decide_path(str(q), 'helper.py') is None


def test_run_takes_the_manifests_renamed_plan_over_the_default_template(tmp_path):
    from manuwright import analysis_env
    p = tmp_path.resolve()
    put(p / 'project.json', {'analysis_plan': 'plans/custom.md'})
    put(p / 'plans/custom.md', APPROVED)
    put(p / 'data/analysis_plan.md', '# Unticked\n- [ ] 사용자 승인 완료\n')
    assert analysis_env.plan_problem(p, p / 'data/py/job.py') is None
    assert hook().decide_path(str(p), 'data/py/job.py') is None


@LINKS
def test_run_refuses_a_linked_plan(tmp_path):
    from manuwright import analysis_env
    p = tmp_path.resolve()
    put(p / 'project.json', {})
    put(p / 'data/analysis_plan.md', APPROVED)
    (p / 'data/paper2').mkdir()
    (p / 'data/paper2/analysis_plan.md').symlink_to('../analysis_plan.md')
    assert 'link' in analysis_env.plan_problem(p, p / 'data/paper2/job.py')
    put(p / 'project.json', {'analysis_plan': 'data/link_plan.md'})
    (p / 'data/link_plan.md').symlink_to(p / 'data/analysis_plan.md')
    assert 'link' in analysis_env.plan_problem(p, p / 'data/run.py')


def test_run_reads_a_plan_name_written_with_backslashes(tmp_path):
    from manuwright import analysis_env
    p = tmp_path.resolve()
    put(p / 'project.json', {'analysis_plan': 'data\\analysis_plan.md'})
    put(p / 'data/analysis_plan.md', APPROVED)
    assert analysis_env.plan_problem(p, p / 'data/run.py') is None


@LINKS
def test_strict_mode_and_lint_see_a_link_into_drafts(tmp_path, monkeypatch):
    gates = hook()
    monkeypatch.setenv('MANUWRIGHT_WRITING_MODE', 'strict')
    paper = tmp_path.resolve() / 'paper'
    put(paper / 'project.json', {})
    put(paper / 'drafts/draft_plan.md', '')
    (paper / 'link_to_drafts').symlink_to(paper / 'drafts')
    event = {'tool_name': 'Write', 'cwd': str(paper), 'tool_input': {
        'file_path': 'link_to_drafts/05_results.md', 'content': 'It is worth noting that we delve into a pivotal tapestry.'}}
    with patch.object(gates, 'decide_path', return_value=None):  # the plan gate aside: strict mode alone
        assert gates.decide(event)


def test_a_paper_under_a_folder_named_drafts_is_not_its_drafts(tmp_path, monkeypatch):
    gates = hook()
    monkeypatch.setenv('MANUWRIGHT_WRITING_MODE', 'strict')
    paper = tmp_path.resolve() / 'drafts/my_paper'
    put(paper / 'project.json', {})
    assert not gates.is_prose_file(str(paper / 'notes/05_results.md'))
    assert gates.is_prose_file(str(paper / 'drafts/05_results.md'))


# --- revision checks --------------------------------------------------------------------------------

def test_a_letter_in_drafts_revision_finds_the_drafts_folder(tmp_path):
    rc = checker('check_revision_claims')
    p = tmp_path.resolve()
    put(p / 'project.json', {})
    put(p / 'drafts/04_methods.md', '# M\nOld.\n')
    put(p / 'drafts/revision/REV1/04_methods_REV1.md', '# M\nNew wording.\n')
    letter = put(p / 'drafts/revision/response_letter_REV1.md',
                 '[CHANGE]\ncomment_id: 1.1\nsection: 04_methods\nexpected_terms: New wording\n[/CHANGE]\n')
    assert rc.infer_draft_root(letter, default=p / 'drafts') == p / 'drafts'  # not drafts/revision
    assert rc.check_revision_claims(letter, draft_root=p / 'drafts', strict=True).passed


def test_without_a_marker_a_review_folder_is_not_a_drafts_folder(tmp_path):
    rc = checker('check_revision_claims')
    paper = tmp_path.resolve() / 'drafts/my_paper'
    letter = put(paper / 'review/response_letter_REV1.md', '')
    assert rc.infer_draft_root(letter, default=paper / 'drafts') == paper / 'drafts'


def test_the_numbered_copy_wins_over_an_old_copy_next_to_the_letter(tmp_path):
    rc = checker('check_revision_claims')
    p = tmp_path.resolve()
    put(p / 'drafts/04_methods.md', 'Old.\n')
    put(p / 'drafts/revision/REV1/04_methods_REV1.md', 'New.\n')
    put(p / 'review/04_methods.md', 'Old.\n')
    letter = put(p / 'review/response_REV1.md',
                 '[CHANGE]\ncomment_id: 1.1\nsection: 04_methods\nexpected_terms: New\n[/CHANGE]\n')
    assert rc.check_revision_claims(letter, draft_root=p / 'drafts', strict=True).passed


def test_a_section_path_with_backslashes_is_found(tmp_path):
    rc = checker('check_revision_claims')
    p = tmp_path.resolve()
    put(p / 'project.json', {})
    put(p / 'drafts/04_methods.md', '# M\nOld.\n')
    put(p / 'drafts/revision/REV1/04_methods_REV1.md', '# M\nNew wording.\n')
    letter = put(p / 'drafts/revision/REV1/response.md', '[CHANGE]\ncomment_id: 1.1\n'
                 'section: drafts\\revision\\REV1\\04_methods_REV1.md\nexpected_terms: New wording\n[/CHANGE]\n')
    assert rc.check_revision_claims(letter, draft_root=p / 'drafts', strict=True).passed


@LINKS
def test_a_section_file_named_with_its_suffix_may_not_be_a_link(tmp_path):
    rc = checker('check_revision_claims')
    p = tmp_path.resolve()
    put(p / 'project.json', {})
    put(p / 'drafts/04_methods.md', '# M\nOld.\n')
    put(p / 'other.md', '# M\nNew wording.\n')
    (p / 'drafts/revision/REV1').mkdir(parents=True)
    (p / 'drafts/revision/REV1/04_methods_REV1.md').symlink_to(p / 'other.md')
    letter = put(p / 'drafts/revision/REV1/response.md', '[CHANGE]\ncomment_id: 1.1\n'
                 'section: 04_methods_REV1.md\nexpected_terms: New wording\n[/CHANGE]\n')
    claim = rc.parse_change_blocks(letter.read_text(encoding='utf-8'))[0]
    with pytest.raises(ValueError, match='link'):
        rc.resolve_revised_section_path(claim, letter, p / 'drafts')


def test_a_paper_inside_a_revision_folder_is_not_a_revision(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path / 'revision/REV1/project.json', {})
    assert not rc.in_revision_folder(put(tmp_path / 'revision/REV1/response_letter.md', ''))


def test_a_revised_figure_needs_a_response(project):  # noqa: F811
    root = project.parent
    put(root / 'drafts/revision/REV1/figure_1.png', 'Synthetic placeholder')
    config = json.loads(project.read_text(encoding='utf-8'))
    config['figures'] = ['drafts/revision/REV1/figure_1.png']
    put(project, config)
    with pytest.raises(ValueError, match='response'):
        load_project(project)


def test_snapshot_watches_newer_revisions_for_a_letter_without_a_number(tmp_path):
    root = tmp_path.resolve()
    put(root / 'project.json', {})
    put(root / 'drafts/04_methods.md', '# M\nOld.\n')
    put(root / 'review/response.md', '')
    put(root / 'drafts/revision/REV1/04_methods_REV1.md', '# M\nNew.\n')
    config = {'response': 'review/response.md', 'artifacts': ['drafts/04_methods.md']}
    before = snapshot(root / 'project.json', config)
    put(root / 'drafts/revision/REV2/04_methods_REV2.md', '# M\nNewer.\n')
    assert snapshot(root / 'project.json', config) != before
    assert 'stale' in str(revision_scope(root, config, [root / 'drafts/04_methods.md']))


# --- manifests, snapshots and packets ---------------------------------------------------------------

def test_state_may_not_be_where_reference_metadata_will_be_written(project):  # noqa: F811
    config = json.loads(project.read_text(encoding='utf-8'))
    config['state'] = 'review/reference_metadata.json'
    config['evidence'] = 'review/evidence.md'
    put(project.parent / 'review/evidence.md', '# Evidence\n')
    put(project, config)
    with pytest.raises(ValueError, match='state'):
        load_project(project)


@LINKS
def test_snapshot_records_both_names_of_a_file_behind_a_linked_folder(project):  # noqa: F811
    root = project.parent
    put(root / 'other/extra.md', 'x')
    (root / 'alias').symlink_to(root / 'other')
    config = json.loads(project.read_text(encoding='utf-8'))
    config['dependencies'] = ['alias/extra.md']
    put(project, config)
    keys = snapshot(*load_project(project))
    assert 'alias/extra.md' in keys and 'other/extra.md' in keys


@LINKS
def test_a_declared_link_is_not_an_omitted_source(project, capsys):  # noqa: F811
    from harness.__main__ import main
    root = project.parent
    real = root / 'drafts/real.md'
    (root / 'drafts/03_introduction.md').rename(real)
    (root / 'drafts/03_introduction.md').symlink_to(real)
    with patch('sys.argv', ['harness', 'packet', '--project', str(project)]):
        assert main() == 0
    assert 'drafts/03_introduction.md' not in json.loads(capsys.readouterr().out)['omitted_sources']


@LINKS
def test_bindings_refuse_dot_dot_after_a_link(tmp_path):
    from harness.results import validate_bindings
    p = tmp_path.resolve()
    put(p / 'results/sub/x.csv', 'age\n54\n')
    put(p / 'results/table1.csv', 'age\n54\n')
    (p / 'other').mkdir()
    (p / 'other/link').symlink_to(p / 'results/sub')
    manifest = put(p / 'review/result_bindings.json', {'results': [{
        'result_id': 'r1', 'paper_id': 'demo', 'raw': '54', 'outcome': 'age', 'timepoint': 'baseline',
        'population': 'all', 'comparison': 'none', 'statistic': 'mean', 'unit': 'years',
        'source': {'file': 'other/link/../table1.csv', 'row': 2, 'column': 'age',
                   'sha256': __import__('hashlib').sha256(b'age\n54\n').hexdigest()}}], 'bindings': []})
    with pytest.raises(ValueError):
        validate_bindings(p, manifest, 'demo', [], None, results_dir=p / 'results')


# --- blind review -----------------------------------------------------------------------------------

def _packet(tmp_path):
    blind = checker('blind_review')
    c = put(tmp_path / 'review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path / 'drafts/05_results.md', 'Old.\n')
    f = put(tmp_path / 'drafts/revision/REV2/05_results_REV2.md', 'New.\n')
    out = tmp_path / 'review/blind'
    blind.packet(c, tmp_path / 'drafts', f.parent, out)
    return blind, c, f, out


def test_rebuilding_a_packet_never_deletes_files_it_did_not_build(tmp_path):
    blind, c, f, out = _packet(tmp_path)
    note = put(out / 'original/notes.txt', 'Keep this.')
    with pytest.raises(ValueError, match='no packet built'):
        blind.packet(c, tmp_path / 'drafts', f.parent, out)
    assert note.exists() and (out / 'revised' / f.name).exists()


@LINKS
def test_a_failed_rebuild_leaves_the_earlier_packet(tmp_path):
    blind, c, f, out = _packet(tmp_path)
    (f.parent.parent / 'REV1').symlink_to(tmp_path / 'drafts', target_is_directory=True)
    with pytest.raises(ValueError):
        blind.packet(c, tmp_path / 'drafts', f.parent, out)
    assert (out / 'revised' / f.name).exists()


@LINKS
def test_blind_check_reports_a_link_as_a_failure(tmp_path, capsys):
    blind, c, f, out = _packet(tmp_path)
    (out / 'leaked').symlink_to(tmp_path / 'drafts')
    assert blind.main(['check', str(out / 'verdicts.md')]) == 1
    assert 'link' in capsys.readouterr().out
