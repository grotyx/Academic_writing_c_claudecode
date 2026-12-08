"""The one-line installer's engine side (v1.11.11): new library vault, retry-safe plugin install, MCP
registration with an absolute node, and the setup rows of `manuwright check`. Synthetic data."""
import io
import json
import os
import subprocess
from pathlib import Path

import pytest

from manuwright import lifecycle, obsidian

ENGINE = Path(__file__).resolve().parent.parent


@pytest.fixture
def obsidian_home(tmp_path, monkeypatch):
    config = tmp_path / 'support' / 'obsidian.json'
    monkeypatch.setattr(obsidian, 'obsidian_config', lambda: config)
    monkeypatch.setattr(obsidian, 'obsidian_app_installed', lambda: True)
    monkeypatch.setattr(obsidian, 'obsidian_running', lambda: False)
    def fake_download(target):
        target.mkdir(parents=True, exist_ok=True)
        for name in obsidian.ASSETS:
            (target / name).write_text('{"version": "0.11.9"}' if name == 'manifest.json' else 'x')
        return '0.11.9'
    monkeypatch.setattr(obsidian, 'download_release', fake_download)
    return config


def test_new_vault_is_created_registered_and_set_up_once(obsidian_home, tmp_path):
    vault = tmp_path / '홈 폴더' / 'RefWright-Library'
    args = ['--new-vault', str(vault), '--enable-mcp', '--email', 'a@example.org', '--yes']
    assert obsidian.install(args) == 0
    entries = list(json.loads(obsidian_home.read_text(encoding='utf-8'))['vaults'].values())
    assert len(entries) == 1 and entries[0]['path'] == str(vault.resolve()) and entries[0]['open'] is True
    settings = json.loads((obsidian.bridge(vault).parent / 'data.json').read_text())
    assert settings == {'mcpEnabled': True, 'openalexMailto': 'a@example.org'}
    assert obsidian.find_vaults() == [vault.resolve()]  # manifest only: the bridge appears once Obsidian runs it
    assert obsidian.install(['--new-vault', str(tmp_path / 'other'), '--yes']) == 0  # rerun: no second library
    assert len(json.loads(obsidian_home.read_text(encoding='utf-8'))['vaults']) == 1


def test_new_vault_waits_for_obsidian_to_close(obsidian_home, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(obsidian, 'obsidian_running', lambda: True)
    assert obsidian.install(['--new-vault', str(tmp_path / 'lib'), '--yes']) == 1
    assert 'Quit Obsidian' in capsys.readouterr().out and not obsidian_home.exists()


def test_rerun_finishes_settings_and_refuses_a_broken_data_json(obsidian_home, tmp_path):
    vault = tmp_path / 'lib'
    assert obsidian.install(['--new-vault', str(vault), '--yes']) == 0
    settings = obsidian.bridge(vault).parent / 'data.json'
    assert not settings.exists()
    assert obsidian.install(['--vault', str(vault), '--enable-mcp', '--yes']) == 0  # already installed: still turns MCP on
    assert json.loads(settings.read_text()) == {'mcpEnabled': True}
    settings.write_text('{broken')
    assert obsidian.install(['--vault', str(vault), '--email', 'a@example.org', '--yes']) == 1
    assert settings.read_text() == '{broken'


def test_download_takes_one_release_and_writes_nothing_until_every_asset_arrived(tmp_path, monkeypatch):
    served = []
    class Response(io.BytesIO):
        def __init__(self, url, body=b'{"version": "0.11.9"}'):
            super().__init__(body)
            self.url = url
        def geturl(self):
            return self.url
    def urlopen(url, timeout):
        served.append(url)
        assert 'api.github.com' not in url  # 60 calls an hour per network
        if url == obsidian.RELEASE_PAGE:
            return Response('https://github.com/grotyx/rag-obsidian/releases/tag/0.11.9')
        if url.endswith('styles.css') and fail['now']:
            raise OSError('connection dropped')
        return Response(url)
    fail = {'now': True}
    import urllib.request
    monkeypatch.setattr(urllib.request, 'urlopen', urlopen)
    with pytest.raises(OSError):
        obsidian.download_release(tmp_path / 'plugin')
    assert not (tmp_path / 'plugin').exists()
    fail['now'] = False
    assert obsidian.download_release(tmp_path / 'plugin') == '0.11.9'
    assert all('/download/0.11.9/' in url for url in served if url != obsidian.RELEASE_PAGE)


def test_installer_rerun_uses_the_library_that_has_the_plugin(obsidian_home, tmp_path):
    first = tmp_path / 'Old Library'
    assert obsidian.install(['--new-vault', str(first), '--yes']) == 0
    data = json.loads(obsidian_home.read_text(encoding='utf-8'))
    next(iter(data['vaults'].values())).pop('open')  # the user opened another vault since
    obsidian_home.write_text(json.dumps(data), encoding='utf-8')
    wanted = tmp_path / 'RefWright-Library'
    assert obsidian.install(['--new-vault', str(wanted), '--yes']) == 0
    entries = list(json.loads(obsidian_home.read_text(encoding='utf-8'))['vaults'].values())
    assert [e['path'] for e in entries] == [str(first.resolve())] and entries[0]['open'] is True
    assert obsidian.pick_vault(['--new-vault', str(wanted)]) == first.resolve()  # connect picks the same one


def test_windows_cmd_shim_runs_as_one_quoted_line(monkeypatch):
    monkeypatch.setattr(obsidian.os, 'name', 'nt')
    monkeypatch.setattr(obsidian.shutil, 'which', lambda exe: r'C:\Users\First Last\AppData\Roaming\npm\codex.CMD')
    line = obsidian.native(['codex', 'mcp', 'add', 'rag-obsidian', '--', 'node', r'C:\Users\First Last\lib'])
    assert line == ('cmd.exe /d /s /c ""C:\\Users\\First Last\\AppData\\Roaming\\npm\\codex.CMD" mcp add rag-obsidian -- node '
                    '"C:\\Users\\First Last\\lib""')


def test_registration_uses_absolute_node_and_repairs_a_stale_entry(tmp_path, monkeypatch):
    vault = tmp_path / 'lib'
    monkeypatch.setattr(obsidian.shutil, 'which', lambda exe: f'/opt/bin/{exe}')
    assert obsidian.steps('claude', vault)[0][-4] == '/opt/bin/node'
    listing = {'out': f'rag-obsidian:\n  Command: node\n  Args: {obsidian.bridge(vault)} --vault {vault}\n'}
    monkeypatch.setattr(obsidian.subprocess, 'run', lambda argv, **kw: subprocess.CompletedProcess(argv, 0, listing['out'], ''))
    assert obsidian.connected('claude') is True
    assert obsidian.connected('claude', vault) is False  # bare "node" from an earlier version: re-register
    listing['out'] = listing['out'].replace('Command: node', 'Command: /opt/bin/node')
    assert obsidian.connected('claude', vault) is True


def test_check_setup_lists_only_what_the_installer_sets_up(monkeypatch, capsys):
    monkeypatch.setattr(lifecycle, 'latest_release', lambda: None)
    monkeypatch.setattr(lifecycle, 'adapter_checks', lambda engine, current, only=None: [])
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: None)
    monkeypatch.setattr(lifecycle, 'vscode_installed', lambda: False)
    monkeypatch.setattr(obsidian, 'node_path', lambda: 'node')
    monkeypatch.setattr(obsidian, 'find_vaults', lambda: [])
    assert lifecycle.check(ENGINE, ['--setup']) == 1
    out = capsys.readouterr().out
    assert '✗ AI agent' in out and '✗ Node.js' in out and '✗ VS Code' in out and '✗ Obsidian library' in out
    assert 'Main model' not in out and 'Auto-update' not in out


def test_hooks_find_manuwright_without_a_login_shell():
    hooks = json.loads((ENGINE / 'hooks/hooks.json').read_text(encoding='utf-8'))['hooks']
    for group in (g for event in hooks.values() for g in event):
        for hook in group['hooks']:
            assert hook['command'].startswith('PATH="$HOME/.local/bin:$PATH";')
            assert hook['commandWindows'].startswith('$env:Path = "$env:USERPROFILE\\.local\\bin;$env:Path";')


def test_installers_install_this_release():
    from harness import __version__
    for name in ('install.sh', 'install.ps1'):
        text = (ENGINE / 'install' / name).read_text(encoding='utf-8')
        assert f"'{__version__}'" in text or f':-{__version__}}}' in text, name
        assert f'/v{__version__}/install/{name}' in text, name


def test_cmd_line_keeps_an_ampersand_path_whole(monkeypatch):
    monkeypatch.setattr(obsidian.os, 'name', 'nt')
    monkeypatch.setattr(obsidian.shutil, 'which', lambda exe: r'C:\npm\codex.cmd')
    assert obsidian.native(['codex', '--vault', r'C:\R&D']) == r'cmd.exe /d /s /c "C:\npm\codex.cmd --vault "C:\R&D""'


def test_a_newer_release_does_not_fail_the_installers_check(monkeypatch, capsys):
    from harness import __version__
    monkeypatch.setattr(lifecycle, 'latest_release', lambda: 'v99.0.0')
    monkeypatch.setattr(lifecycle, 'adapter_checks', lambda engine, current, only=None: [])
    monkeypatch.setattr(lifecycle, 'environment_checks', lambda setup=False, only=None: [])
    assert lifecycle.check(ENGINE, ['--setup']) == 0
    assert f'· Version            {__version__}, newer release v99.0.0' in capsys.readouterr().out


def _shell_helper(name):
    text = (ENGINE / 'install' / 'install.sh').read_text(encoding='utf-8')
    return next(line for line in text.splitlines() if line.startswith(name + '()'))


@pytest.mark.skipif(os.name == 'nt', reason='install.sh is the macOS installer')
def test_installer_keeps_a_newer_manuwright_and_replaces_an_old_node(tmp_path):
    def run(script, path=None):
        env = dict(os.environ, PATH=f'{path}:/usr/bin:/bin' if path else '/usr/bin:/bin')
        return subprocess.run(['bash', '-c', script], env=env).returncode == 0
    ver_ge = _shell_helper('ver_ge')
    assert run(f'{ver_ge}\nver_ge 1.11.12 1.11.11') and run(f'{ver_ge}\nver_ge 1.11.11 1.11.11')
    assert run(f'{ver_ge}\nver_ge 2.0.0 1.11.11') and not run(f'{ver_ge}\nver_ge 1.9.0 1.11.11')
    assert not run(f'{ver_ge}\nver_ge "" 1.11.11')  # not installed: install
    node_ok = _shell_helper('node_ok')
    for version, good in (('v16.20.2', False), ('v18.0.0', True), ('v22.11.0', True)):
        fake = tmp_path / version
        fake.mkdir()
        (fake / 'node').write_text(f'#!/bin/sh\necho {version}\n')
        (fake / 'node').chmod(0o755)
        assert run(f'{node_ok}\nnode_ok', fake) is good, version
    assert not run(f'{node_ok}\nnode_ok', tmp_path / 'none')


def test_registration_prefers_the_installers_own_node(tmp_path, monkeypatch):
    monkeypatch.setattr(obsidian.Path, 'home', lambda: tmp_path)
    monkeypatch.setenv('LOCALAPPDATA', str(tmp_path))
    monkeypatch.setattr(obsidian.shutil, 'which', lambda exe: '/usr/local/bin/node')  # an old one on PATH
    assert obsidian.node_path() == '/usr/local/bin/node'
    own = tmp_path / 'manuwright' / 'node' / 'node.exe' if os.name == 'nt' else tmp_path / '.manuwright' / 'node' / 'bin' / 'node'
    own.parent.mkdir(parents=True)
    own.write_text('')
    assert obsidian.node_path() == str(own)


@pytest.mark.skipif(os.name == 'nt', reason='install.sh is the macOS installer')
def test_installer_asks_which_ai_the_user_subscribes_to():
    pick = _shell_helper('pick')
    answer = lambda text: subprocess.run(['bash', '-c', f'{pick}\npick "$1"', '_', text], capture_output=True, text=True).stdout
    assert answer('') == '1'  # Enter: Claude Code (a stray answer is asked again: test_independent_review)
    assert answer('2 3') == '2 3' and answer('1,2') == '1 2'
    for name, checks in (('install.sh', ('*,claude,*', '*,codex,*', '*,agy,*', 'antigravity.google/cli/install.sh')),
                         ('install.ps1', ("-match '1'", "-match '2'", "-match '3'", 'antigravity.google/cli/install.ps1'))):
        text = (ENGINE / 'install' / name).read_text(encoding='utf-8')
        assert all(c in text for c in checks), name


@pytest.mark.parametrize('agents, extensions, ok, needs', [
    ({'codex'}, ['openai.chatgpt-1.0'], True, None),                 # ChatGPT only: no Claude Code extension asked for
    ({'agy'}, [], True, None),                                        # Antigravity runs in the VS Code terminal
    ({'claude', 'codex'}, ['openai.chatgpt-1.0'], False, 'anthropic.claude-code'),
])
def test_check_setup_wants_the_extension_of_each_installed_agent(agents, extensions, ok, needs, tmp_path, monkeypatch):
    monkeypatch.setattr(lifecycle.Path, 'home', lambda: tmp_path)
    for name in extensions:
        (tmp_path / '.vscode' / 'extensions' / name).mkdir(parents=True)
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'/bin/{name}' if name in agents else None)
    monkeypatch.setattr(lifecycle, 'vscode_installed', lambda: True)
    monkeypatch.setattr(obsidian, 'node_path', lambda: '/bin/node')
    monkeypatch.setattr(obsidian, 'find_vaults', lambda: [])
    row = next(r for r in lifecycle.environment_checks(setup=True) if r[1] == 'VS Code')
    assert row[0] is ok and (needs is None or needs in row[3]), row
