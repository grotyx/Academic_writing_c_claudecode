"""Regressions for what the install-to-paper end-to-end run (v1.11.13, 2026-12-09) found."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

from harness.build import build
from harness.project import verify
from harness.results import digest, validate_bindings
from tests.test_harness import put, project, isolated_home  # noqa: F401  (fixtures)

ENGINE = Path(__file__).resolve().parents[1]


def load(name, folder='scripts'):
    spec = importlib.util.spec_from_file_location(name, ENGINE / folder / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def ledger(root, artifact, status, sha):
    put(root / 'review/gates/phase_04_draft.GATE.md',
        f'```yaml\nphase: Phase 4\nartifact: {artifact}\nstatus: {status}\nchecks:\n  citation: {status}\n'
        f'provenance:\n  artifact: {sha}\nround: 1\nverifier_model: codex:gpt-6.2-sol\n```\n')


def test_verify_reads_the_gate_ledgers(project):
    root = project.parent
    results = root / 'drafts/05_results.md'
    ledger(root, 'drafts/05_results.md', 'FAIL', digest(results))
    rows = {c['check']: c for c in verify(project)['checks']}
    assert rows['gates']['status'] == 'FAIL' and '05_results.md is FAIL' in rows['gates']['detail']
    ledger(root, 'drafts/05_results.md', 'PASS', digest(results))
    assert verify(project)['status'] == 'PASS'
    results.write_text(results.read_text(encoding='utf-8') + '\nEdited after the gate.\n', encoding='utf-8')  # a PASS for an older text
    rows = {c['check']: c for c in verify(project)['checks']}
    assert 'changed since its PASS' in rows['gates']['detail']


def test_ticking_the_approval_box_does_not_make_the_plan_gate_stale(tmp_path):
    gate = load('check_gate')
    plan = put(tmp_path / 'draft_plan.md', '# Plan\n\nClaim -> [EVID:a]\n\n- [ ] 사용자 승인 완료\n')
    before = gate.sha256_file(plan)
    plan.write_text(plan.read_text(encoding='utf-8').replace('- [ ]', '- [x]'), encoding='utf-8')   # what `manuwright approve` does
    assert gate.sha256_file(plan) == before
    plan.write_text(plan.read_text(encoding='utf-8') + 'A new claim.\n', encoding='utf-8')
    assert gate.sha256_file(plan) != before


def test_the_plan_gate_runs_the_citation_verifier_alone(tmp_path, monkeypatch, capsys):
    cr = load('critical_review')
    prompt = cr.verifier_template(plan=True)
    assert '## Semantic-Citation verifier' in prompt and '## Constraint-Compliance' not in prompt and 'approval box' in prompt
    assert 'Scope Of A Gate Run' not in prompt and 'not written yet is not a finding' in cr.verifier_template()
    plan = put(tmp_path / 'drafts/draft_plan.md', '# Plan\n\n1. Stenosis is common -> [EVID:a]\n')
    evidence = put(tmp_path / 'knowledge/evidence.md', '## [EVID:a]\nStenosis is common.\n')
    monkeypatch.setattr(cr, 'settings', lambda: {})
    sent = []
    reply = 'verifier: Semantic-Citation\nartifact: drafts/draft_plan.md\nstatus: PASS\nfindings: []\ngate_check_key: citation'
    monkeypatch.setattr(cr, 'call_codex_cli', lambda prompt, model=None, timeout=900: sent.append(prompt) or reply)
    argv = ['x', '--target', str(plan), '--role', 'verifier', '--reviewers', 'codex', '--writer', 'claude']
    monkeypatch.setattr(cr.sys, 'argv', argv)
    assert cr.main() == 2 and 'evidence.md' in capsys.readouterr().err        # the evidence is required
    monkeypatch.setattr(cr.sys, 'argv', argv + ['--context', str(evidence), '--out', str(tmp_path / 'out')])
    assert cr.main() == 0                                                      # one verdict is complete here
    assert 'SOURCE: WORKFLOW.md' not in sent[0]                                # no prose rules for a plan


def test_an_unusable_reply_is_kept_for_reading(tmp_path, monkeypatch):
    cr = load('critical_review')
    files = {'05_results.md': 'Pain was lower.', 'draft_plan.md': 'p', 'evidence.md': 'e', 'analysis_plan.md': 'a',
             't.csv': 'a\n1\n'}
    for name, text in files.items():
        put(tmp_path / name, text)
    monkeypatch.setattr(cr, 'settings', lambda: {})
    monkeypatch.setattr(cr, 'call_codex_cli', lambda prompt, model=None, timeout=900: 'I cannot comply.')
    monkeypatch.setattr(cr.sys, 'argv', ['x', '--target', str(tmp_path / '05_results.md'), '--role', 'verifier',
                                         '--reviewers', 'codex', '--writer', 'claude', '--out', str(tmp_path / 'out')]
                        + [a for n in files if n != '05_results.md' for a in ('--context', str(tmp_path / n))])
    assert cr.main() == 1
    kept = list((tmp_path / 'out').glob('*/*.unusable.md'))
    assert kept and kept[0].read_text(encoding='utf-8') == 'I cannot comply.'


def test_a_draft_build_is_a_preview_whatever_the_checks_say(project):
    out = build(project, draft=True)          # no reviews, no sign-off
    names = sorted(p.name for p in out.iterdir())
    assert out.name.startswith('draft_') and any(n.startswith('manuscript_DRAFT_') and n.endswith('.docx') for n in names)
    assert json.loads((out / 'build.json').read_text(encoding='utf-8'))['preview'] is True
    with pytest.raises(ValueError, match='submission verification'):
        build(project)


def test_an_unmet_checklist_item_is_reported_not_rejected(project):
    path = project.parent / 'review/checklist.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    data['items'].append({'id': '6b', 'status': 'FAIL', 'reason': 'matching not described'})
    put(path, data)
    from harness.project import completion_problem
    assert completion_problem('checklist', data) == 'checklist: not met yet: 6b FAIL (matching not described)'


def test_a_number_inside_a_mean_sd_cell_can_be_bound(project):
    root = project.parent
    put(root / 'drafts/05_results.md', '# Results\n\nLeg pain was 2.5 (1.9).\n')
    put(root / 'results/table.csv', 'outcome,value\nleg pain,2.5 (1.9)\n')
    put(root / 'review/bindings_overrides.json', {'tables': {'results/table.csv': {
        'timepoint': '12 months', 'population': 'all', 'comparison': 'none', 'unit': 'points'}}})
    bind = load('bind_results')
    config = json.loads(project.read_text(encoding='utf-8'))
    proposal = bind.propose(root, config)
    assert len(proposal['bindings']) == 2 and not proposal['report']['unbound']
    assert sorted(r['source'].get('part') for r in proposal['results']) == [1, 2]
    put(root / 'review/bindings.json', {'results': proposal['results'], 'bindings': proposal['bindings']})
    cn = load('check_numbers')
    assert validate_bindings(root, root / 'review/bindings.json', 'p1', ['drafts/05_results.md'], cn,
                             results_dir=root / 'results') == 2


def test_folders_and_abstract_labels_in_the_section_checks(tmp_path):
    abbreviations = load('check_abbreviations')
    put(tmp_path / 'drafts/02_abstract.md', '**STUDY DESIGN/SETTING:** Cohort.\n\nBACKGROUND CONTEXT: Pain.\n')
    put(tmp_path / 'drafts/draft_plan.md', 'not a section')
    assert abbreviations.section_files([tmp_path / 'drafts']) == [tmp_path / 'drafts/02_abstract.md']
    assert abbreviations.find_occurrences(tmp_path / 'drafts/02_abstract.md', set()) == []


def test_design_terms_are_not_forbidden_everywhere():
    lint = load('lint_manuscript')
    forbidden = lint.load_forbidden_terms(ENGINE / 'Style' / 'terminology.md')
    assert not {'equivalence trial', 'non-inferiority trial', 'equivalence margin', 'equivalent'} & set(forbidden)


def test_target_sets_the_journal_without_questions(tmp_path, monkeypatch, capsys):
    sys.path.insert(0, str(ENGINE))
    from manuwright import lifecycle
    manifest = put(tmp_path / 'project.json', {'schema_version': 1, 'paper_id': 'p'})
    monkeypatch.setattr(lifecycle.sys.stdin, 'isatty', lambda: False)
    assert lifecycle.target(ENGINE, ['--project', str(manifest), '--journal', 'spine-j']) == 0
    assert json.loads(manifest.read_text(encoding='utf-8'))['journal'] == 'spine-j'
    assert lifecycle.target(ENGINE, ['--project', str(manifest), '--journal', 'nope']) == 2


def test_a_new_paper_has_its_registry_and_ledger_template(tmp_path, monkeypatch):
    sys.path.insert(0, str(ENGINE))
    monkeypatch.setenv('MANUWRIGHT_HOME', str(tmp_path / 'home'))
    from manuwright import lifecycle
    assert lifecycle.init(ENGINE, [str(tmp_path / 'paper')]) == 0
    paper = tmp_path / 'paper'
    assert (paper / 'review/gates/_TEMPLATE.GATE.md').is_file() and (paper / 'Style/terminology.md').is_file()
    assert json.loads((paper / 'project.json').read_text(encoding='utf-8'))['terminology'] == 'Style/terminology.md'
    assert 'manuwright target --journal' in (paper / 'CLAUDE.md').read_text(encoding='utf-8')


def test_a_background_notification_is_not_the_authors_request():
    hook = load('style_intent', 'scripts/hooks')
    note = ('[SYSTEM NOTIFICATION - NOT USER INPUT] <task-notification> 4.9 Discussion 스타일 카드 + 작성; '
            '저자 정보 기억해; academic mode strict </task-notification>')
    assert hook.evaluate({'prompt': note, 'cwd': '/tmp'}) == ''


def test_imported_evidence_says_what_the_obsidian_summary_was_made_from(tmp_path):
    from manuwright import obsidian
    vault = tmp_path / 'vault'
    (vault / 'References').mkdir(parents=True)
    (vault / 'References' / 'a.md').write_text(
        '---\ncitekey: kim2024x\ntitle: X\nauthor:\n  - family: Kim\n    given: A\nissued:\n  date-parts:\n    - - 2024\n'
        'PMID: "1"\nsummary_source: pmc-fulltext\n---\n\n## Summary\n\n**Results**\nShorter stay.\n', encoding='utf-8')
    (vault / '.obsidian').mkdir()
    evidence = tmp_path / 'evidence.md'
    assert obsidian.import_evidence(['kim2024x', '--vault', str(vault), '--evidence', str(evidence)]) == 0
    text = evidence.read_text(encoding='utf-8')
    assert 'AI summary of the PMC full text' in text and '**Claim Strength:** [TODO' in text


def test_library_row_names_only_the_agents_that_are_not_connected(tmp_path, monkeypatch):
    from manuwright import lifecycle, obsidian
    vault = tmp_path / 'lib'
    obsidian.bridge(vault).parent.mkdir(parents=True)
    (obsidian.bridge(vault).parent / 'data.json').write_text('{"mcpEnabled": true}', encoding='utf-8')
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'/bin/{name}' if name in ('claude', 'codex', 'agy') else None)
    monkeypatch.setattr(lifecycle, 'vscode_installed', lambda: False)
    monkeypatch.setattr(obsidian, 'node_path', lambda: '/bin/node')
    monkeypatch.setattr(obsidian, 'find_vaults', lambda: [vault])
    monkeypatch.setattr(obsidian, 'connected', lambda agent, v=None: agent != 'agy')
    row = next(r for r in lifecycle.environment_checks(setup=True) if r[1] == 'Obsidian library')
    assert row[0] is not True and row[2].endswith('not connected to agy'), row


def test_qualified_p_value_columns_are_p_columns():
    numbers = load('check_numbers')
    for name in ('p_raw', 'p_value_holm', 'p_holm_secondary', 'P (Holm)', 'pvalue_adj', 'adjusted_p_value'):
        assert numbers.is_p_column(name), name
    for name in ('n', 'p50', 'group', 'or'):
        assert not numbers.is_p_column(name), name


def test_verifiers_are_told_author_placeholders_are_not_findings():
    cr = load('critical_review')
    assert '[AUTHOR TO SUPPLY]` are not a finding' in cr.verifier_template()


def test_citations_and_coverage_take_a_drafts_folder(tmp_path):
    import subprocess
    drafts = tmp_path / 'drafts'; drafts.mkdir()
    (drafts / '03_introduction.md').write_text('# Introduction\n\nShown before [EVID:a2020].\n', encoding='utf-8')
    (drafts / 'draft_plan.md').write_text('# plan\n', encoding='utf-8')
    evidence = tmp_path / 'evidence.md'
    evidence.write_text('### A et al., 2020\n- **Evidence ID:** a2020\n- **PMID:** 1\n- **Source Status:** verified\n', encoding='utf-8')
    for script in ('check_citations.py', 'check_coverage.py'):
        done = subprocess.run([sys.executable, str(ENGINE / 'scripts' / script), str(drafts), '--evidence', str(evidence)],
                              capture_output=True, text=True)
        assert 'IsADirectoryError' not in done.stderr and 'Traceback' not in done.stderr, (script, done.stderr[-400:])


def test_verifiers_accept_a_labelled_unplanned_analysis():
    assert 'labels as not in the plan' in load('critical_review').verifier_template()


def test_installers_tell_the_user_library_search_needs_a_key():
    for name in ('install.sh', 'install.ps1'):
        text = (ENGINE / 'install' / name).read_text(encoding='utf-8')
        assert 'RefWright > API key' in text and 'OpenRouter' in text, name
