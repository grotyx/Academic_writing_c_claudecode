"""Regressions found by rehearsing the 12-step workshop paper end to end (v1.11.8). Synthetic data."""
import json

from harness.project import checker, verify
from manuwright import cli
from tests.test_harness import project, put, sign, isolated_home  # noqa: F401  (fixtures)

AI = checker('ai_disclosure')
ABBR = checker('check_abbreviations')
ACADEMIC = checker('academic_style')


def test_bindings_declared_by_init_but_not_written_yet(project):  # noqa: F811
    """`manuwright init` declares review/result_bindings.json; until bind --write, the draft profile still runs."""
    config = json.loads(project.read_text(encoding='utf-8'))
    (project.parent / config['result_bindings']).unlink()
    draft = verify(project, 'draft')
    check = next(c for c in draft['checks'] if c['check'] == 'result_bindings')
    assert draft['status'] == 'PASS' and check['status'] == 'NOT_APPLICABLE' and 'bind --write' in check['detail']
    sign(project)
    submission = next(c for c in verify(project, 'submission')['checks'] if c['check'] == 'result_bindings')
    assert submission['status'] == 'BLOCKED' and 'bind --write' in submission['detail']


def test_abstract_defaults_to_the_paper_abstract(tmp_path):
    put(tmp_path / 'drafts/02_abstract.md', '# Abstract\n')
    assert cli.project_defaults([], {'--abstract': 'drafts/02_abstract.md'}, tmp_path) == [
        '--abstract', str(tmp_path / 'drafts/02_abstract.md')]
    put(tmp_path / 'project.json', {'abstract': 'drafts/abstract.md'})
    assert cli.project_defaults([], {'--abstract': 'drafts/02_abstract.md'}, tmp_path) == [
        '--abstract', str(tmp_path / 'drafts/abstract.md')]
    assert cli.TOOLS['abstract'][1] == {'--abstract': 'drafts/02_abstract.md'}


def test_citation_tags_are_not_abbreviations():
    assert 'EVID' not in ABBR.blank_non_prose('MIS-TLIF was associated with less blood loss [EVID:miller_2020].')


def test_disclose_proposes_before_the_disclosure_exists(project, capsys):  # noqa: F811
    put(project.parent / 'review/ai.json', {'used': True, 'reviewed_by': 'R', 'tools': [
        {'tool': 'Synthetic model', 'role': 'drafting', 'use': 'writing', 'purpose': 'draft the Methods'}]})
    assert AI.main(['--project', str(project)]) == 0
    out = capsys.readouterr().out
    assert 'no "disclosure" yet' in out and 'in order to draft the Methods' in out
    assert AI.main(['--project', str(project), '--check']) == 1  # the record itself is still incomplete


def test_prompt_reminder_is_not_read_as_json_by_codex():
    assert ACADEMIC.reminder().lstrip()[0] not in '[{'
