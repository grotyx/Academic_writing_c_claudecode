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


@pytest.mark.parametrize('installed, main, expected', [
    (('claude', 'codex', 'agy'), None, ['codex:gpt-6.2-sol', 'agy:gemini-4-neon-high']),   # Claude writes
    (('claude', 'codex'), None, ['codex:gpt-6.2-sol', 'codex:gpt-6.2-astra']),            # one subscription, two opinions
    (('codex',), None, ['codex:gpt-6.2-sol', 'codex:gpt-6.2-astra']),                     # ChatGPT only
    (('claude', 'agy'), 'anthropic/claude-opus-5.5', ['agy:gemini-4-neon-high', 'agy:gemini-4-carbon-high']),
    (('codex', 'agy'), 'openai/gpt-6.1-sol', ['agy:gemini-4-neon-high', 'agy:gemini-4-carbon-high']),
    (('claude',), None, []),                                                               # nothing independent
])
def test_reviewers_come_from_the_subscriptions_on_this_computer(installed, main, expected, monkeypatch):
    on_path(monkeypatch, *installed)
    assert cr.auto_reviewers(main) == expected


def test_a_bare_agent_gets_the_default_model_unless_the_user_set_one():
    assert cr.expand_reviewers(['codex', 'agy'], {}) == [('codex', 'gpt-6.2-sol'), ('agy', 'gemini-4-neon-high')]
    assert cr.expand_reviewers(['codex'], {'review': {'codex_model': 'gpt-6.1-terra'}}) == [('codex', 'gpt-6.1-terra')]
    assert cr.expand_reviewers(['codex:gpt-6-luna'], {}) == [('codex', 'gpt-6-luna')]


def test_reviewers_from_one_company_are_flagged():
    notes = cr.provider_notes([('codex', 'gpt-6.2-sol'), ('codex', 'gpt-6.2-astra')], None)
    assert any('less independent' in n for n in notes)
    assert any('writing model' in n for n in cr.provider_notes([('codex', 'gpt-6.2-sol')], 'openai/gpt-6.1-sol'))
    assert cr.provider_notes([('codex', 'gpt-6.2-sol'), ('agy', 'gemini-4-neon-high')], 'anthropic/claude-opus-5.5') == []


def test_verifier_role_runs_the_four_gate_verifiers_from_their_one_source():
    prompt = cr.build_prompt('verifier', 'ARTIFACT: drafts/05_results.md\nBODY')
    for name in ('Constraint-Compliance', 'Semantic-Citation', 'Data-Interpretation', 'Logic-Redundancy'):
        assert f'You are the {name} verifier' in prompt
    assert 'gate_check_key' in prompt and 'Use only the supplied artifact bundle' in prompt
    assert prompt.endswith('BODY')


def test_no_reviewers_chosen_uses_the_installed_clis(tmp_path, monkeypatch, capsys):
    target = tmp_path / 'draft.md'
    target.write_text('Leg pain was lower after endoscopic decompression.', encoding='utf-8')
    on_path(monkeypatch, 'claude', 'codex')
    monkeypatch.setattr(cr, 'settings', lambda: {})
    seen = []
    monkeypatch.setattr(cr, 'call_codex_cli', lambda prompt, model=None, timeout=900: seen.append(model) or 'review')
    monkeypatch.setattr(cr.sys, 'argv', ['critical_review.py', '--target', str(target), '--role', 'verifier'])
    assert cr.main() == 0
    assert seen == ['gpt-6.2-sol', 'gpt-6.2-astra']
    assert 'less independent' in capsys.readouterr().err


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
    monkeypatch.setattr(lifecycle, 'adapter_checks', lambda engine, current: [
        (False, 'Claude Code', 'plugin 1.9.0 != CLI 1.11.13'), (True, 'Codex', 'plugin 1.11.13')])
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
    for answer in ('20', '제미나이', 'y'):
        assert run(answer).returncode != 0, answer
