"""Regressions found by rehearsing the 12-step workshop paper end to end (v1.11.10). Synthetic data."""
import json

from harness.project import checker, verify
from manuwright import cli
from tests.test_harness import project, put, sign, isolated_home  # noqa: F401  (fixtures)
from tests.test_lifecycle import fake_release  # noqa: F401  (fixture)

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


def test_update_refreshes_the_package_index(monkeypatch):
    """Right after a release uv's cached index lacks the new version; update must not fail on it."""
    from manuwright import lifecycle
    monkeypatch.setattr(lifecycle, 'on_pypi', lambda tag: True)
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/usr/bin/uv')
    monkeypatch.setattr(lifecycle.sys, 'prefix', '/home/u/.local/share/uv/tools/manuwright')
    command = lifecycle.install_command('9.9.9')
    assert command[:3] == ['uv', 'tool', 'install'] and '--refresh' in command
    assert command[-1] == 'manuwright==9.9.9'


def test_update_falls_back_to_the_git_tag_when_pypi_lags(fake_release, monkeypatch, capsys):
    """PyPI's JSON API lists a release minutes before its package index does: the install falls back to the tag."""
    from manuwright import lifecycle
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'install_command', lambda tag: ['uv', 'tool', 'install', f'manuwright=={tag}'])
    monkeypatch.setattr(lifecycle.subprocess, 'call', lambda cmd: calls.append(cmd) or (1 if len(calls) == 1 else 0))
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: False)
    target = lifecycle.latest_release()
    assert lifecycle.update(engine, ['--no-agents']) == 0
    assert calls[0][-1] == f'manuwright=={target}' and calls[1][-1].endswith(f'@v{target}')
    assert 'git tag' in capsys.readouterr().out


def test_blind_review_accepts_an_answer_that_points_to_unchanged_text(tmp_path):
    """'Already reported in the Results; no change' can pass, quoting the unchanged section; a revised one cannot."""
    blind = checker('blind_review')
    comments = put(tmp_path / 'review/comments.md', 'Reviewer #1:\nComment 1) Report follow-up.\nComment 2) Define pain.\n')
    put(tmp_path / 'drafts/04_methods.md', '# Methods\nPain was rated.\n')
    put(tmp_path / 'drafts/05_results.md', '# Results\nFollow-up was 95.8%.\n')
    put(tmp_path / 'drafts/revision/REV1/04_methods_REV1.md', '# Methods\nPain was rated on a 0-10 VAS.\n')
    out = tmp_path / 'review/blind'
    manifest = blind.packet(comments, tmp_path / 'drafts', tmp_path / 'drafts/revision/REV1', out)
    assert manifest['unchanged_sections'] == ['05_results.md'] and (out / 'original/05_results.md').is_file()
    record = ('## R1-C1\nexpectation: rate given\nblind_verdict: CANNOT_VERIFY\nanchor: \nfinal_verdict: FULLY\n'
              'final_anchor: original/05_results.md: "Follow-up was 95.8%."\nbasis: author_pointer\nnew_issue: none\n\n'
              '## R1-C2\nexpectation: scale named\nblind_verdict: FULLY\nanchor: 04_methods_REV1.md: "0-10 VAS"\n'
              'final_verdict: FULLY\nfinal_anchor: \nbasis: \nnew_issue: none\n')
    (out / 'verdicts.md').write_text(record, encoding='utf-8')
    assert blind.check(out / 'verdicts.md') == []
    (out / 'verdicts.md').write_text(record.replace('04_methods_REV1.md: "0-10 VAS"', 'original/04_methods.md: "Pain was rated"'),
                                     encoding='utf-8')
    assert any('not an unchanged section' in p for p in blind.check(out / 'verdicts.md'))
