"""v1.11.2: findings of the Codex Sol and AGY Neon reviews of v1.11.1 (261206). Synthetic data only."""
import json
import os
import sys
from pathlib import Path

import pytest

from harness import paths
from harness.project import checker, load_project, revision_scope, snapshot
from tests.test_enforce_gates import ANALYSIS_CONTENT
from tests.test_paths import hook

LINKS = pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')
APPROVED = ANALYSIS_CONTENT + '\n- [x] 사용자 승인 완료\n'
CLAIM = '[CHANGE]\ncomment_id: 1.1\nsection: {}\nexpected_terms: New\n[/CHANGE]\n'


def put(root, name, data):
    f = Path(root) / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data if isinstance(data, bytes) else data.encode())
    return f


# --- paths.py -------------------------------------------------------------------------------------

@LINKS
@pytest.mark.parametrize('target', ['missing', 'x.md', 'sub'])
def test_dot_dot_after_any_link_is_a_link(tmp_path, target):
    p = tmp_path.resolve()
    put(p, 'a/x.md', 'x')
    (p / 'a/sub').mkdir()
    (p / 'a/link').symlink_to(p / 'a' / target)
    name = p / 'a/link/../x.md'
    assert paths.linked(p, name)
    with pytest.raises(ValueError):
        paths.confined(p, name)
    from harness.results import inside
    with pytest.raises(ValueError):
        inside(p, 'a/link/../x.md')


@LINKS
def test_a_link_loop_is_an_error_on_every_python(tmp_path):
    (tmp_path / 'loop').symlink_to('loop')
    with pytest.raises(ValueError):
        paths.real(tmp_path / 'loop', strict=True)
    assert paths.real(tmp_path / 'missing', strict=True) == (tmp_path / 'missing').resolve()  # not yet written: fine


@LINKS
def test_dot_dot_after_a_link_in_cwd_is_kept(tmp_path):
    p = tmp_path.resolve()
    put(p, 'a/x.txt', 'in a')
    put(p, 'b/x.txt', 'in b')
    (p / 'b/sub').mkdir()
    (p / 'a/link').symlink_to(p / 'b/sub')
    assert p / 'b/x.txt' in paths.places('x.txt', cwd=p / 'a/link/..')


@pytest.mark.skipif(sys.platform != 'darwin', reason='a case-insensitive file system')
def test_a_differently_cased_paper_folder_is_the_paper(tmp_path):
    paper = tmp_path.resolve() / 'MyPaper'
    put(paper, 'drafts/05_results.md', 'x')
    lower = tmp_path.resolve() / 'mypaper/drafts/05_results.md'
    assert paths.relative(paper, lower) is not None
    assert not paths.linked(paper, lower)
    paths.confined(paper, lower)


# --- revision checks ------------------------------------------------------------------------------

def test_a_letter_without_number_takes_the_newest_revision(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'drafts/04_methods.md', 'Old.')
    put(tmp_path, 'drafts/revision/REV1/04_methods_REV1.md', 'New.')
    letter = put(tmp_path, 'review/response.md', CLAIM.format('04_methods'))
    assert rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed


def test_a_file_name_is_found_in_the_revision_folder_before_a_copy_by_the_letter(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'drafts/04_methods.md', 'Old.')
    put(tmp_path, 'drafts/revision/REV1/04_methods_REV1.md', 'New.')
    for section in ('04_methods_REV1.md', '04_methods'):
        put(tmp_path, 'review/04_methods_REV1.md', 'Old.')
        letter = put(tmp_path, 'review/response_REV1.md', CLAIM.format(section))
        assert rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed, section


def test_a_sub_paper_letter_in_its_revision_folder_uses_the_sub_paper(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'drafts/paper2/04_methods.md', 'Old.')
    put(tmp_path, 'drafts/paper2/revision/REV1/04_methods_REV1.md', 'New.')
    letter = put(tmp_path, 'drafts/paper2/revision/response_REV1.md', CLAIM.format('04_methods'))
    root = rc.infer_draft_root(letter, default=tmp_path / 'drafts')
    assert root == tmp_path / 'drafts/paper2'
    assert rc.check_revision_claims(letter, draft_root=root, strict=True).passed


@LINKS
def test_a_relative_section_never_looks_above_the_paper(tmp_path):
    rc = checker('check_revision_claims')
    (tmp_path / 'unrelated').mkdir()
    (tmp_path / 'drafts').symlink_to(tmp_path / 'unrelated')  # beside the paper, not in it
    paper = tmp_path / 'paper'
    put(paper, 'project.json', '{}')
    put(paper, 'drafts/04_methods.md', 'Old.')
    put(paper, 'drafts/revision/REV1/04_methods_REV1.md', 'New.')
    letter = put(paper, 'review/response_REV1.md', CLAIM.format('../drafts/revision/REV1/04_methods_REV1.md'))
    assert rc.check_revision_claims(letter, draft_root=paper / 'drafts', strict=True).passed


@LINKS
@pytest.mark.parametrize('section', ['sub/link/04_methods', 'link/../04_methods_REV1.md'])
def test_a_section_through_a_link_is_refused(tmp_path, section):
    rc = checker('check_revision_claims')
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'drafts/04_methods.md', 'Old.')
    put(tmp_path, 'secret/04_methods.md', 'New.')
    put(tmp_path, 'secret/04_methods_REV1.md', 'New.')
    (tmp_path / 'drafts/sub').mkdir()
    (tmp_path / 'drafts/sub/link').symlink_to(tmp_path / 'secret')
    (tmp_path / 'drafts/revision/REV1').mkdir(parents=True)
    (tmp_path / 'drafts/revision/REV1/link').symlink_to(tmp_path / 'secret')
    letter = put(tmp_path, 'drafts/revision/REV1/response_REV1.md', CLAIM.format(section))
    try:
        assert not rc.check_revision_claims(letter, draft_root=tmp_path / 'drafts', strict=True).passed
    except ValueError:
        pass


@LINKS
def test_a_linked_drafts_folder_is_refused_by_the_revision_check(tmp_path):
    rc = checker('check_revision_claims')
    other = tmp_path / 'other/drafts'
    put(other, '04_methods.md', 'Old.')
    put(other, 'revision/REV1/04_methods_REV1.md', 'New.')
    paper = tmp_path / 'paper'
    put(paper, 'project.json', '{}')
    (paper / 'drafts').symlink_to(other)
    letter = put(paper, 'review/response_REV1.md', CLAIM.format('04_methods'))
    result = rc.check_revision_claims(letter, draft_root=paper / 'drafts', strict=True)  # v1.11.4: a FAIL, not a crash
    assert not result.passed and any('cannot be read' in f.reason for f in result.failures)


def test_snapshot_watches_the_current_and_sub_paper_revision_folders(tmp_path):
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'drafts/04_methods.md', 'Old.')
    put(tmp_path, 'drafts/revision/REV1/05_results_REV1.md', 'New.')
    put(tmp_path, 'drafts/revision/REV1/response_REV1.md', CLAIM.format('05_results'))
    cfg = {'response': 'drafts/revision/REV1/response_REV1.md',
           'artifacts': ['drafts/04_methods.md', 'drafts/revision/REV1/05_results_REV1.md']}
    before = snapshot(tmp_path / 'project.json', cfg)
    put(tmp_path, 'drafts/revision/REV1/04_methods_REV1.md', 'New.')
    assert snapshot(tmp_path / 'project.json', cfg) != before

    sub = tmp_path / 'sub'
    put(sub, 'project.json', '{}')
    put(sub, 'drafts/paper2/04_methods.md', 'Old.')
    m, r = 'drafts/paper2/revision/REV1/04_methods_REV1.md', 'drafts/paper2/05_results.md'
    put(sub, m, 'New.')
    put(sub, r, 'Initial.')
    put(sub, 'review/response.md', CLAIM.format(m))
    cfg = {'response': 'review/response.md', 'artifacts': [m, r]}
    before = snapshot(sub / 'project.json', cfg)
    assert revision_scope(sub, cfg, [sub / m, sub / r]) is True
    put(sub, 'drafts/paper2/revision/REV2/05_results_REV2.md', 'Updated.')
    assert 'stale' in revision_scope(sub, cfg, [sub / m, sub / r])
    assert snapshot(sub / 'project.json', cfg) != before


def test_a_backslash_figure_keeps_its_provenance_from_the_state_file(tmp_path):
    for f in ('drafts/methods.md', 'drafts/draft_plan.md', 'knowledge/evidence.md', 'review/figure_1.png'):
        put(tmp_path, f, 'synthetic')
    cfg = dict(schema_version=1, paper_id='demo', study_type='narrative_review', artifacts=['drafts/methods.md'],
               draft_plan='drafts/draft_plan.md', evidence='knowledge/evidence.md', analysis_not_applicable='No data',
               figures=['review\\figure_1.png'], state='review/figure_1.png.provenance.json')
    with pytest.raises(ValueError):
        load_project(put(tmp_path, 'project.json', json.dumps(cfg)))


# --- blind review ---------------------------------------------------------------------------------

def test_a_failed_rebuild_leaves_the_earlier_packet(tmp_path):
    blind = checker('blind_review')
    c = put(tmp_path, 'review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path, 'drafts/05_results.md', 'Old.\n')
    f = put(tmp_path, 'drafts/revision/REV1/05_results_REV1.md', 'New.\n')
    out = tmp_path / 'review/blind'
    blind.packet(c, tmp_path / 'drafts', f.parent, out)
    f.write_bytes(b'\xff')
    with pytest.raises(UnicodeDecodeError):
        blind.packet(c, tmp_path / 'drafts', f.parent, out)
    assert (out / 'diffs/05_results.diff').exists()
    assert (out / 'revised/05_results_REV1.md').read_text() == 'New.\n'


@LINKS
def test_a_linked_packet_folder_is_refused(tmp_path):
    blind = checker('blind_review')
    c = put(tmp_path, 'review/c.md', 'Reviewer #1:\nComment 1) Fix.\n')
    put(tmp_path, 'drafts/05_results.md', 'Old.\n')
    f = put(tmp_path, 'drafts/revision/REV1/05_results_REV1.md', 'New.\n')
    out = tmp_path / 'review/blind'
    blind.packet(c, tmp_path / 'drafts', f.parent, out)
    (tmp_path / 'review/blind_link').symlink_to(out)
    assert any('link' in problem for problem in blind.check(tmp_path / 'review/blind_link/verdicts.md'))


# --- plans, hooks, gates --------------------------------------------------------------------------

@LINKS
def test_approve_refuses_a_linked_plan(tmp_path, monkeypatch):
    other = put(tmp_path, 'other/data/analysis_plan.md', APPROVED)
    paper = tmp_path / 'paper'
    put(paper, 'project.json', '{}')
    (paper / 'data').mkdir()
    (paper / 'data/analysis_plan.md').symlink_to(other)
    import harness.__main__ as hm
    with pytest.raises(ValueError):
        hm.own_plan(paper / 'data/analysis_plan.md')
    assert not other.with_suffix('.approval.json').exists()


def test_hook_and_run_agree_on_a_nested_data_folder(tmp_path):
    from manuwright.analysis_env import plan_problem
    put(tmp_path, 'project.json', '{"analysis_plan":"plans/custom.md"}')
    put(tmp_path, 'plans/custom.md', APPROVED)
    put(tmp_path, 'examples/data/py/analysis_plan.md', '# Unapproved')
    rel = 'examples/data/py/job.py'
    assert plan_problem(tmp_path, tmp_path / rel) is None
    assert hook().decide_path(str(tmp_path), rel) is None


@LINKS
def test_a_declared_plan_with_dot_dot_after_a_link_is_refused(tmp_path):
    from manuwright.analysis_env import plan_problem
    put(tmp_path, 'plans/approved.md', APPROVED)
    (tmp_path / 'outside/sub').mkdir(parents=True)
    (tmp_path / 'plans/link').symlink_to(tmp_path / 'outside/sub')
    put(tmp_path, 'project.json', '{"analysis_plan":"plans/link/../approved.md"}')
    assert hook().decide_path(str(tmp_path), 'data/py/job.py')
    assert plan_problem(tmp_path, tmp_path / 'data/py/job.py')


@LINKS
def test_gate_refuses_dot_dot_after_a_link_and_survives_a_loop(tmp_path):
    cg = checker('check_gate')
    import hashlib
    put(tmp_path, 'drafts/05_results.md', 'orig')
    put(tmp_path, 'outside/05_results.md', 'changed')
    (tmp_path / 'outside/sub').mkdir()
    (tmp_path / 'drafts/link').symlink_to(tmp_path / 'outside/sub')
    digest = hashlib.sha256(b'orig').hexdigest()
    gate = put(tmp_path, 'review/gates/g.md', f'artifact: drafts/link/../05_results.md\nstatus: PASS\n'
                                               f'provenance:\n  artifact: {digest}\n')
    assert not cg.check_gate(gate, base_dir=tmp_path).passed
    (tmp_path / 'loop.md').symlink_to('loop.md')
    gate.write_text('artifact: loop.md\nstatus: PASS\nprovenance:\n  artifact: ' + digest + '\n')
    assert not cg.check_gate(gate, base_dir=tmp_path).passed


@LINKS
def test_run_reports_a_looping_script(tmp_path, monkeypatch, capsys):
    from manuwright import analysis_env
    put(tmp_path, 'project.json', json.dumps({'paper_id': 'demo'}))
    put(tmp_path, 'data/analysis_plan.md', APPROVED)
    (tmp_path / 'data/py').mkdir()
    (tmp_path / 'data/py/loop.py').symlink_to('loop.py')
    monkeypatch.chdir(tmp_path)
    assert analysis_env.run_script(['data/py/loop.py']) != 0


@LINKS
def test_lint_reads_a_linked_section_as_the_section_it_is_written_as(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'lint_on_edit', Path(__file__).resolve().parents[1] / 'scripts/hooks/lint_on_edit.py')
    lint = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lint)
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'notes/scratch.txt', 'It is worth noting that we delve into a pivotal tapestry.\n')
    (tmp_path / 'drafts').mkdir()
    (tmp_path / 'drafts/05_results.md').symlink_to(tmp_path / 'notes/scratch.txt')
    code, message = lint.evaluate({'tool_name': 'Write', 'cwd': str(tmp_path),
                                   'tool_input': {'file_path': 'drafts/05_results.md'}})
    assert 'ACADEMIC' in message


def test_journal_fit_reads_backslash_artifacts(tmp_path):
    jf = checker('journal_fit')
    put(tmp_path, 'drafts/02_abstract.md', 'One two three.')
    put(tmp_path, 'project.json', json.dumps({'artifacts': ['drafts\\02_abstract.md']}))
    assert '02_abstract' in jf.declared(tmp_path)
