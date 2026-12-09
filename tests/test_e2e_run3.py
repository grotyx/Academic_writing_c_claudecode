"""Regressions for what the third end-to-end run (v1.11.17, 2026-12-09) found."""
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from harness.__main__ import main
from harness.project import verify
from harness.results import digest
from tests.test_e2e_findings import ENGINE, load
from tests.test_harness import put, project, sign, isolated_home  # noqa: F401  (fixtures)


def rows(project, profile='draft'):
    return {c['check']: c for c in verify(project, profile)['checks']}


def test_the_build_command_makes_a_preview_with_sections_missing(project, capsys):
    config = json.loads(project.read_text(encoding='utf-8'))
    config['artifacts'].append('drafts/06_discussion.md')   # not written yet
    put(project, config)
    with patch('sys.argv', ['harness', 'build', '--project', str(project), '--draft']):
        assert main() == 0
    assert json.loads(capsys.readouterr().out)['status'] == 'preview'


def test_pubmed_initials_stay_whole_in_citations():
    sys.path.insert(0, str(ENGINE))
    from manuwright.obsidian import csl_citation, initials
    assert [initials(x) for x in ('BZ', 'Bao Zhen', 'J.E.', 'EJJ', 'Ricardo J')] == ['BZ', 'BZ', 'JE', 'EJJ', 'RJ']
    citation, _ = csl_citation({'author': [{'family': 'Chin', 'given': 'BZ'}], 'title': 'T', 'issued': {'date-parts': [[2020]]}})
    assert citation.startswith('Chin BZ.')


def test_an_imported_entry_says_when_its_status_changes(tmp_path):
    sys.path.insert(0, str(ENGINE))
    from manuwright.obsidian import evidence_entry
    note = put(tmp_path / 'n.md', '---\ncitekey: a2020\nsummary_source: pmc-fulltext\ntitle: T\n---\n\n## Summary\nx\n')
    text = evidence_entry('a2020', note)
    assert 'Source Status:** abstract-only' in text and 'until a person reads the full text' in text


def gate_entry(artifact, sha, rnd, extra=''):
    return (f'```yaml\nartifact: {artifact}\nstatus: PASS\nchecks:\n  citation: PASS\nprovenance:\n  artifact: {sha}\n'
            f'round: {rnd}\n{extra}```\n')


def test_verify_applies_the_gate_round_limit(project):
    root = project.parent
    sha = digest(root / 'drafts/05_results.md')
    ledger = root / 'review/gates/phase_04_draft.GATE.md'
    put(ledger, gate_entry('drafts/05_results.md', sha, 0))                 # 0 is the first verdict
    assert rows(project)['gates']['status'] == 'PASS'
    put(ledger, gate_entry('drafts/05_results.md', sha, 3))
    assert 'exceeds max 2' in rows(project)['gates']['detail']
    gate = load('check_gate')
    assert any('exceeds max 2' in f.reason for f in gate.check_gate(ledger, artifact='drafts/05_results.md').failures)
    put(ledger, gate_entry('drafts/05_results.md', sha, 3, 'author_decision: "keep going" (Park, 2026-12-09)\n'))
    assert rows(project)['gates']['status'] == 'PASS'


def test_the_numbers_cross_check_uses_the_projects_exemptions(tmp_path):
    gate = load('check_gate')
    put(tmp_path / 'results/r.csv', 'a\n5\n')
    intro = put(tmp_path / 'drafts/03_introduction.md', 'An earlier series had 58 patients.\n')
    results = put(tmp_path / 'drafts/05_results.md', 'At 6 weeks the value was 5; the window was 7 days.\n')
    assert not gate.run_live_check('numbers', intro, base_dir=tmp_path)
    put(tmp_path / 'project.json', {'numeric_exemptions': {'drafts/03_introduction.md': 'literature numbers'},
                                     'numeric_allow': [{'text': '7 days', 'reason': 'protocol window'}]})
    assert gate.run_live_check('numbers', intro, base_dir=tmp_path)
    assert gate.run_live_check('numbers', results, base_dir=tmp_path)


def test_author_only_checklist_items_block_rather_than_fail(project):
    sign(project)
    path = project.parent / 'review/checklist.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    data['items'].append({'id': '22', 'status': 'BLOCKED', 'item': 'Funding'})
    put(path, data)
    row = rows(project, 'submission')['reporting_checklist']
    assert row['status'] == 'BLOCKED' and '22 BLOCKED (Funding)' in row['detail']
    data['items'].append({'id': '6b', 'status': 'FAIL', 'reason': 'matching not described'})
    put(path, data)
    assert rows(project, 'submission')['reporting_checklist']['status'] == 'FAIL'


def test_verifier_runs_write_a_ledger_entry_and_see_the_analysis(tmp_path):
    cr = load('critical_review')
    put(tmp_path / 'project.json', {})
    methods = put(tmp_path / 'drafts/04_methods.md', 'We used Python.\n')
    script = put(tmp_path / 'data/py/01_a.py', 'print(1)\n')
    lock = put(tmp_path / 'data/environment.lock.txt', 'pandas==2\n')
    assert set(cr.method_sources(methods)) == {script, lock}
    assert cr.method_sources(put(tmp_path / 'drafts/03_introduction.md', 'x')) == []
    reply = lambda s: '\n---\n'.join(f'status: {s}\ngate_check_key: {k}' for k in ('constraint', 'citation', 'numbers', 'logic'))
    entry = cr.ledger_entry(methods, {'codex:a': reply('PASS'), 'agy:b': reply('PASS')}, cr.GATE_KEYS, 2)
    assert 'status: PASS' in entry and 'round: 2' in entry and load('check_gate').sha256_file(methods) in entry
    entry = cr.ledger_entry(methods, {'codex:a': reply('PASS'), 'agy:b': reply('FAIL')}, cr.GATE_KEYS, 0)
    assert 'status: FAIL' in entry and '  logic: FAIL' in entry


def test_verifiers_check_literature_numbers_against_the_evidence():
    text = (ENGINE / 'docs/verifier_prompt_templates.md').read_text(encoding='utf-8')
    assert 'attributes to a cited study' in text and "cited study's own" in text


def test_time_points_and_score_ranges_are_not_results(tmp_path):
    put(tmp_path / 'results/r.csv', 'a\n12.7\n')
    text = put(tmp_path / 's.md', 'At 12 months, leg pain (VAS, 0 to 10) and ODI (0-100) were assessed. '
               'Items are scored 0 to 4. Follow-up was 24 months. Pain fell from 0 to 10 cases.\n| Outcome | 12 months |\n')
    cn = load('check_numbers')
    failed = sorted(i.number for i in cn.check_numbers([text], results_dir=tmp_path / 'results').failures)
    assert failed == ['0', '10', '24']


def test_target_takes_the_journal_name(tmp_path, monkeypatch):
    sys.path.insert(0, str(ENGINE))
    from manuwright import lifecycle
    manifest = put(tmp_path / 'project.json', {'schema_version': 1, 'paper_id': 'p'})
    monkeypatch.setattr(lifecycle.sys.stdin, 'isatty', lambda: False)
    assert lifecycle.target(ENGINE, ['--project', str(manifest), '--journal', 'The Spine Journal']) == 0
    assert json.loads(manifest.read_text(encoding='utf-8'))['journal'] == 'spine-j'


def test_the_abstract_check_reads_the_tables_of_a_drafts_folder(tmp_path):
    put(tmp_path / 'drafts/02_abstract.md', 'The difference was 1.2 (95% CI 0.4 to 2.0).\n')
    put(tmp_path / 'drafts/05_results.md', 'The difference was 1.2.\n')
    put(tmp_path / 'drafts/table_2.md', '| Diff | 1.2 (0.4 to 2.0) |\n')
    run = subprocess.run([sys.executable, str(ENGINE / 'scripts/check_abstract.py'), '--abstract',
                          str(tmp_path / 'drafts/02_abstract.md'), str(tmp_path / 'drafts')], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout


def test_refreshing_rules_never_creates_a_paper(tmp_path):
    sys.path.insert(0, str(ENGINE))
    from manuwright import lifecycle
    put(tmp_path / 'CLAUDE.md', '# Academic Paper Writing Project (v1.6.3)\n')
    assert lifecycle.init(ENGINE, [str(tmp_path), '--refresh-rules']) == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == ['CLAUDE.md']


def several_papers(tmp_path):
    """One folder, two papers: project.<paper>.json beside drafts/<paper>/, data/<paper>/, results/<paper>/."""
    for p in ('p2', 'p4'):
        put(tmp_path / f'project.{p}.json', {'schema_version': 1, 'paper_id': p, 'results': f'results/{p}',
                                            'artifacts': [f'drafts/{p}/03_introduction.md'],
                                            'numeric_exemptions': {f'drafts/{p}/03_introduction.md': 'literature'}})
        put(tmp_path / f'results/{p}/r.csv', 'a\n5\n')
        put(tmp_path / f'drafts/{p}/03_introduction.md', 'An earlier series had 58 patients.\n')
    return tmp_path


def test_a_folder_of_several_papers_finds_each_papers_manifest(tmp_path, monkeypatch):
    sys.path.insert(0, str(ENGINE))
    from manuwright import lifecycle
    root = several_papers(tmp_path)
    monkeypatch.chdir(root / 'drafts/p4')
    assert lifecycle.find_manifest([]) == root / 'project.p4.json'
    monkeypatch.chdir(root)
    assert lifecycle.find_manifest([]) is None              # two papers and no paper named: ask for --project
    (root / 'project.p2.json').unlink()
    assert lifecycle.find_manifest([]) == root / 'project.p4.json'


def test_the_numbers_cross_check_reads_the_papers_own_manifest(tmp_path):
    root = several_papers(tmp_path)
    assert load('check_gate').run_live_check('numbers', root / 'drafts/p4/03_introduction.md', base_dir=root)


def test_verifiers_get_the_analysis_of_their_own_paper(tmp_path):
    root = several_papers(tmp_path)
    script = put(root / 'data/p4/py/fig1.py', 'print(1)\n')
    lock = put(root / 'data/p4/environment.lock.txt', 'pandas==3\n')
    put(root / 'data/p2/py/other.py', 'print(2)\n')
    methods = put(root / 'drafts/p4/04_methods.md', 'We used Python.\n')
    assert set(load('critical_review').method_sources(methods)) == {script, lock}


def test_a_vault_path_in_either_unicode_form_is_the_same_vault(tmp_path, monkeypatch):
    import unicodedata
    sys.path.insert(0, str(ENGINE))
    from manuwright import obsidian
    vault = tmp_path / '개인' / 'vault'
    config = tmp_path / 'opencode.json'
    monkeypatch.setattr(obsidian, 'opencode_config', lambda: config)
    monkeypatch.setattr(obsidian.shutil, 'which', lambda exe: '/bin/' + exe)
    put(config, {'mcp': {obsidian.SERVER: obsidian.steps('opencode', vault)[0][3]}})   # written in NFC
    nfd = Path(unicodedata.normalize('NFD', str(vault)))                                  # Obsidian's list: NFD
    assert str(nfd) != str(vault) and obsidian.connected('opencode', nfd)
