"""Independent review without setup (v1.11.13): default reviewer models, reviewers chosen from the CLIs
on the computer, the gate verifiers run by another model, and the installer's agent scoping. Synthetic data."""
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest

from manuwright import lifecycle, obsidian

ENGINE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('critical_review_ir', ENGINE / 'scripts' / 'critical_review.py')
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)


def on_path(monkeypatch, *agents):
    monkeypatch.setattr(cr.shutil, 'which', lambda name: f'/bin/{name}' if name in agents else None)


@pytest.mark.parametrize('installed, writer, expected', [
    (('claude', 'codex', 'agy'), 'anthropic', ['codex', 'agy']),                 # Claude writes: Sol and Neon
    (('claude', 'codex', 'agy'), None, ['codex', 'agy']),                        # writer unknown: never Claude
    (('claude', 'codex'), 'anthropic', ['codex', 'codex:gpt-6.2-astra']),        # one subscription, two opinions
    (('codex',), 'openai', ['codex', 'codex:gpt-6.2-astra']),                   # ChatGPT only: flagged below
    (('claude', 'agy'), 'anthropic', ['agy', 'agy:gemini-4-carbon-high']),
    (('codex', 'agy'), 'openai', ['agy', 'agy:gemini-4-carbon-high']),           # Codex writes: Gemini reviews
    (('claude',), 'anthropic', []),                                               # nothing independent
])
def test_reviewers_come_from_the_subscriptions_on_this_computer(installed, writer, expected, monkeypatch):
    on_path(monkeypatch, *installed)
    assert cr.auto_reviewers(writer) == expected
    assert [m for _, m in cr.expand_reviewers(expected, {})][:1] in ([], ['gpt-6.2-sol'], ['gemini-4-neon-high'])


def test_the_saved_model_override_wins_and_the_second_model_stays_different(monkeypatch):
    on_path(monkeypatch, 'claude', 'codex')
    config = {'review': {'codex_model': 'gpt-6.2-astra'}}
    specs = cr.auto_reviewers('anthropic', config)
    assert cr.expand_reviewers(specs, config) == [('codex', 'gpt-6.2-astra'), ('codex', 'gpt-6.2-sol')]


@pytest.mark.parametrize('name, firm', [('anthropic/claude-opus-5.5', 'anthropic'), ('claude-opus-5-5', 'anthropic'),
                                        ('claude', 'anthropic'), ('codex', 'openai'), ('gpt-6.2-sol', 'openai'),
                                        ('gemini-4-neon-high', 'google'), ('agy', 'google'), (None, None)])
def test_the_writers_company_comes_from_any_model_name(name, firm):
    assert cr.company(name) == firm


def test_a_bare_agent_gets_the_default_model_unless_the_user_set_one():
    assert cr.expand_reviewers(['codex', 'agy'], {}) == [('codex', 'gpt-6.2-sol'), ('agy', 'gemini-4-neon-high')]
    assert cr.expand_reviewers(['codex'], {'review': {'codex_model': 'gpt-6.1-terra'}}) == [('codex', 'gpt-6.1-terra')]
    assert cr.expand_reviewers(['codex:gpt-6-luna'], {}) == [('codex', 'gpt-6-luna')]


def test_reviewers_from_one_company_are_flagged():
    notes = cr.provider_notes([('codex', 'gpt-6.2-sol'), ('codex', 'gpt-6.2-astra')], 'anthropic')
    assert any('less independent' in n for n in notes)
    assert any('writing model' in n for n in cr.provider_notes([('codex', 'gpt-6.2-sol')], 'openai'))
    assert any('unknown' in n for n in cr.provider_notes([('codex', 'gpt-6.2-sol')], None))
    # agy also runs Claude models: the model decides the company, not the CLI
    assert any('writing model' in n for n in cr.provider_notes([('agy', 'claude-opus-5-5-high')], 'anthropic'))
    assert cr.provider_notes([('codex', 'gpt-6.2-sol'), ('agy', 'gemini-4-neon-high')], 'anthropic') == []


def test_verifier_role_runs_the_four_gate_verifiers_from_their_one_source():
    prompt = cr.build_prompt('verifier', 'ARTIFACT: drafts/05_results.md\nBODY')
    for name in ('Constraint-Compliance', 'Semantic-Citation', 'Data-Interpretation', 'Logic-Redundancy'):
        assert f'You are the {name} verifier' in prompt
    assert 'gate_check_key' in prompt and 'Use only the supplied artifact bundle' in prompt
    assert prompt.endswith('BODY')


VERDICTS = '\n---\n'.join(f'verifier: V\nartifact: drafts/05_results.md\nstatus: {st}\nfindings: []\ngate_check_key: {k}'
                          for k, st in (('constraint', 'PASS'), ('citation', 'FAIL'), ('numbers', 'PASS'), ('logic', 'PASS')))


def run_main(monkeypatch, argv, reply):
    monkeypatch.setattr(cr, 'settings', lambda: {})
    seen = []
    monkeypatch.setattr(cr, 'call_codex_cli', lambda prompt, model=None, timeout=900: seen.append(model) or reply(model))
    monkeypatch.setattr(cr.sys, 'argv', ['critical_review.py'] + argv)
    return cr.main(), seen


def paper_sources(tmp_path):
    files = {'05_results.md': 'Leg pain was lower after endoscopic decompression.', 'draft_plan.md': 'plan',
             'evidence.md': 'evidence', 'analysis_plan.md': 'analysis', 'table2.csv': 'a,b\n1,2\n'}
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding='utf-8')
    return ['--target', str(tmp_path / '05_results.md')] + [x for n in files if n != '05_results.md'
                                                            for x in ('--context', str(tmp_path / n))]


def test_reviewers_nobody_chose_need_the_authors_yes(tmp_path, monkeypatch, capsys):
    on_path(monkeypatch, 'claude', 'codex')
    args = paper_sources(tmp_path) + ['--writer', 'claude']
    code, seen = run_main(monkeypatch, args, lambda m: 'review')
    assert code == 3 and seen == [] and 'codex:gpt-6.2-sol, codex:gpt-6.2-astra' in capsys.readouterr().err
    code, seen = run_main(monkeypatch, args + ['--yes'], lambda m: 'review')
    assert code == 0 and seen == ['gpt-6.2-sol', 'gpt-6.2-astra']


def test_verifier_needs_its_sources_and_four_verdicts(tmp_path, monkeypatch, capsys):
    on_path(monkeypatch, 'codex')
    args = paper_sources(tmp_path) + ['--role', 'verifier', '--reviewers', 'codex', '--writer', 'claude']
    i = args.index(str(tmp_path / 'table2.csv'))
    code, seen = run_main(monkeypatch, args[:i - 1] + args[i + 1:], lambda m: VERDICTS)   # no results CSV
    assert code == 2 and seen == [] and 'results/*.csv' in capsys.readouterr().err
    code, _ = run_main(monkeypatch, args, lambda m: 'Looks fine to me.')
    assert code == 1 and 'unusable verifier output' in capsys.readouterr().err
    code, _ = run_main(monkeypatch, args, lambda m: VERDICTS)   # a FAIL verdict is still a complete review
    assert code == 0


def test_agy_library_check_wants_this_vault_and_an_enabled_entry(tmp_path, monkeypatch):
    vault, other = tmp_path / 'lib', tmp_path / 'old'
    monkeypatch.setattr(obsidian.shutil, 'which', lambda exe: f'/opt/bin/{exe}')
    table = {'out': ''}
    monkeypatch.setattr(obsidian.subprocess, 'run', lambda argv, **kw: subprocess.CompletedProcess(argv, 0, table['out'], ''))
    row = lambda v, status: (f'NAME          TYPE   STATUS   COMMAND/URL\n'
                             f'rag-obsidian  stdio  {status}  /opt/bin/node {obsidian.bridge(v)} --vault {v}\n')
    table['out'] = row(other, 'enabled')
    assert obsidian.connected('agy') is True and obsidian.connected('agy', vault) is False   # another library
    table['out'] = row(vault, 'disabled')
    assert obsidian.connected('agy', vault) is False                                          # turned off
    table['out'] = row(vault, 'enabled').replace(f'--vault {vault}', f'--vault {other}')
    assert obsidian.connected('agy', vault) is False                                          # bridge right, vault wrong
    table['out'] = row(vault, 'enabled')
    assert obsidian.connected('agy', vault) is True


def test_vscode_extensions_follow_vscodes_own_list(tmp_path, monkeypatch):
    monkeypatch.setattr(lifecycle.Path, 'home', lambda: tmp_path)
    folder = tmp_path / '.vscode' / 'extensions'
    for name in ('openai.chatgpt-1.2.0-darwin-arm64', 'anthropic.claude-code-2.1.3'):
        (folder / name).mkdir(parents=True)
    (folder / '.obsolete').write_text(json.dumps({'openai.chatgpt-1.2.0-darwin-arm64': True}))  # uninstalled
    assert lifecycle.vscode_extensions() == {'anthropic.claude-code'}
    (folder / 'extensions.json').write_text(json.dumps([{'identifier': {'id': 'openai.chatgpt'}}]))
    assert lifecycle.vscode_extensions() == {'openai.chatgpt'}


def test_installer_check_covers_only_the_chosen_agents(monkeypatch, capsys):
    monkeypatch.setattr(lifecycle, 'latest_release', lambda: None)
    rows = {'claude': (False, 'Claude Code', 'plugin 1.9.0 != CLI 1.11.13'), 'codex': (True, 'Codex', 'plugin 1.11.13')}
    monkeypatch.setattr(lifecycle, 'adapter_checks', lambda engine, current, only=None:  # check passes the choice on
                        [row for agent, row in rows.items() if only is None or agent in only])
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'/bin/{name}' if name in ('claude', 'codex') else None)
    monkeypatch.setattr(lifecycle, 'vscode_installed', lambda: True)
    monkeypatch.setattr(lifecycle, 'vscode_extensions', lambda: {'openai.chatgpt'})
    monkeypatch.setattr(obsidian, 'node_path', lambda: '/bin/node')
    monkeypatch.setattr(obsidian, 'find_vaults', lambda: [])
    monkeypatch.setattr(obsidian, 'obsidian_app_installed', lambda: True)
    lifecycle.check(ENGINE, ['--setup', '--only', 'codex'])
    out = capsys.readouterr().out
    assert 'Claude Code' not in out.replace('VS Code', '') and '✓ VS Code' in out   # the old Claude left alone


@pytest.mark.skipif(os.name == 'nt', reason='install.sh is the macOS installer')
def test_installer_rejects_an_answer_it_cannot_read():
    text = (ENGINE / 'install' / 'install.sh').read_text(encoding='utf-8')
    pick = next(line for line in text.splitlines() if line.startswith('pick()'))
    run = lambda answer: subprocess.run(['bash', '-c', f'{pick}\npick "$1"', '_', answer], capture_output=True, text=True)
    assert run('').stdout == '1' and run('1,3').stdout == '1 3' and run('３').stdout == '3'
    for answer in ('20', '제미나이', 'y', ',', ' , '):
        assert run(answer).returncode != 0, answer


def test_setup_check_does_not_probe_an_agent_the_user_did_not_choose(monkeypatch):
    asked = []
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'/bin/{name}')
    monkeypatch.setattr(lifecycle, '_run_text', lambda argv, *a, **k: asked.append(argv[0]) or '')
    lifecycle.adapter_checks(ENGINE, '1.11.13', only=['codex'])
    assert asked and set(asked) == {'codex'}


def test_a_library_used_only_by_opencode_still_counts(tmp_path, monkeypatch):
    vault = tmp_path / 'lib'
    (obsidian.bridge(vault).parent).mkdir(parents=True)
    (obsidian.bridge(vault).parent / 'data.json').write_text('{"mcpEnabled": true}')
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/opencode' if name == 'opencode' else None)
    monkeypatch.setattr(lifecycle, 'vscode_installed', lambda: False)
    monkeypatch.setattr(obsidian, 'node_path', lambda: '/bin/node')
    monkeypatch.setattr(obsidian, 'find_vaults', lambda: [vault])
    monkeypatch.setattr(obsidian, 'connected', lambda agent, v=None: agent == 'opencode')
    row = next(r for r in lifecycle.environment_checks(setup=True) if r[1] == 'Obsidian library')
    assert row[0] is True, row
