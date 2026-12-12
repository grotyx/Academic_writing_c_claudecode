"""manuwright init / update / auto-update safety rules (distribution phase 3)."""
import json
import re
import os
from pathlib import Path

import pytest

from harness import __version__
from harness import project as api
from harness.project import engine_problem, verify
from manuwright import lifecycle
from tests.test_harness import project, put, sign  # noqa: F401  (fixture reuse)

ENGINE = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def isolated_home(tmp_path_factory, monkeypatch):
    monkeypatch.setenv('MANUWRIGHT_HOME', str(tmp_path_factory.mktemp('pfhome')))
    monkeypatch.delenv('MANUWRIGHT_NO_UPDATE_CHECK', raising=False)


def test_init_creates_unapproved_starter_and_never_overwrites(tmp_path):
    root = tmp_path / 'My Paper'
    put(root / 'AGENTS.md', 'local author instructions\n')
    assert lifecycle.init(ENGINE, [str(root)]) == 0
    manifest = json.loads((root / 'project.json').read_text(encoding='utf-8'))
    assert manifest['paper_id'] == 'my_paper'
    assert (root / 'AGENTS.md').read_text(encoding='utf-8') == 'local author instructions\n'
    for plan in ('drafts/draft_plan.md', 'data/analysis_plan.md'):
        assert '- [x]' not in (root / plan).read_text(encoding='utf-8')
    assert not list(root.rglob('*.approval.json'))
    assert lifecycle.known_projects() == [root / 'project.json']
    assert lifecycle.init(ENGINE, [str(root)]) == 1


@pytest.mark.parametrize('spec,version,ok', [('>=1.8,<1.9', '1.8.3', True), ('>=1.8,<1.9', '1.9.0', False),
                                             ('==1.7.9', '1.7.9', True), ('~1.8', '1.8.0', False)])
def test_engine_pin(spec, version, ok):
    assert (engine_problem(spec, version) is None) is ok


def test_verify_blocks_mismatched_engine_pin(project):
    data = json.loads(project.read_text(encoding='utf-8'))
    data['engine'] = '<1.0'
    put(project, data)
    report = verify(project)
    assert report['status'] == 'BLOCKED'
    assert any(c['check'] == 'engine_pin' and c['status'] == 'BLOCKED' for c in report['checks'])


def test_auto_update_blockers(project):
    major, minor, patch = api.version_tuple(__version__)
    next_patch, next_minor = f'{major}.{minor}.{patch + 1}', f'{major}.{minor + 1}.0'
    assert lifecycle.auto_blockers(api, __version__, next_patch, [project]) == []
    assert 'patches only' in lifecycle.auto_blockers(api, __version__, next_minor, [])[0]
    data = json.loads(project.read_text(encoding='utf-8'))
    data['engine'] = f'=={__version__}'
    put(project, data)
    assert 'pins engine' in lifecycle.auto_blockers(api, __version__, next_patch, [project])[0]
    del data['engine']
    put(project, data)
    sign(project)
    assert 'fresh review' in lifecycle.auto_blockers(api, __version__, next_patch, [project])[0]


@pytest.fixture
def fake_release(monkeypatch, tmp_path):
    """Installed-looking engine (no .git) with a pretend newer patch release."""
    major, minor, patch = api.version_tuple(__version__)
    monkeypatch.setattr(lifecycle, 'latest_release', lambda: f'{major}.{minor}.{patch + 1}')
    calls = []
    monkeypatch.setattr(lifecycle.subprocess, 'call', lambda cmd: calls.append(cmd) or 0)
    return tmp_path / 'site-packages' / 'manuwright', calls


def test_auto_update_is_opt_in_and_daily(fake_release, capsys):
    engine, calls = fake_release
    assert lifecycle.update(engine, ['--auto']) == 0
    assert 'available' in capsys.readouterr().out and not calls
    lifecycle.config(['set', 'auto-update', 'on'])
    assert lifecycle.update(engine, ['--auto']) == 0
    assert not calls  # already checked today
    lifecycle.save('state.json', {})
    assert lifecycle.update(engine, ['--auto']) == 0
    assert calls[0][-1].endswith('@v' + lifecycle.latest_release()) and calls[1][-2:] == ['agents', 'update']
    assert '->' in (lifecycle.home() / 'update.log').read_text(encoding='utf-8')


def test_auto_update_waits_for_fresh_reviews(fake_release, project, capsys):
    engine, calls = fake_release
    lifecycle.config(['set', 'auto-update', 'on'])
    lifecycle.register(project)
    sign(project)
    assert lifecycle.update(engine, ['--auto']) == 0
    assert not calls and 'not auto-applied' in capsys.readouterr().out


def test_update_refreshes_agents_with_the_new_cli_and_names_papers(fake_release, project, monkeypatch, capsys):
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: False)
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'/new/bin/{name}')
    lifecycle.register(project)
    assert lifecycle.update(engine, []) == 0
    assert len(calls) == 3 and calls[1] == ['/new/bin/manuwright', 'agents', 'update']  # installed CLI, not this one
    assert calls[2] == ['/new/bin/manuwright', 'init', '--refresh-rules', '--all', '--auto']  # papers, no question
    assert 'init --refresh-rules --all --auto' in capsys.readouterr().out
    calls.clear()
    assert lifecycle.update(engine, ['--to', lifecycle.latest_release(), '--no-agents']) == 0
    assert len(calls) == 1 and 'not refreshed (--no-agents)' in capsys.readouterr().out  # install only


def test_windows_update_line_chains_the_agent_refresh(fake_release, monkeypatch, capsys):
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'install_command', lambda tag: ['uv', 'tool', 'install', '--force', f'x@v{tag}'])
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: True)
    monkeypatch.setattr(lifecycle, 'launch_windows_update', lambda *a: False)  # no window: the paste line
    assert lifecycle.update(engine, []) == 0
    out = capsys.readouterr().out
    assert not calls and 'new PowerShell window' in out
    assert '; if ($?) { manuwright agents update; manuwright init --refresh-rules --all --auto }' in out


def test_manual_update_skips_reinstall_when_up_to_date(fake_release, monkeypatch, capsys):
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'latest_release', lambda: __version__)
    assert lifecycle.update(engine, []) == 0
    assert not calls and 'up to date' in capsys.readouterr().out


def test_windows_update_opens_a_window_that_waits_then_installs(fake_release, monkeypatch, capsys):
    import base64
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'install_command', lambda tag: ['uv', 'tool', 'install', '--force', f'x@v{tag}'])
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: True)
    opened = []
    monkeypatch.setattr(lifecycle.subprocess, 'Popen', lambda argv, **kw: opened.append((argv, kw)))
    assert lifecycle.update(engine, []) == 0
    out = capsys.readouterr().out
    assert not calls and 'a PowerShell window opened' in out and 'uv tool install --force' in out  # fallback line too
    argv, kw = opened[0]
    assert argv[:2] == ['powershell.exe', '-NoProfile'] and kw['creationflags'] == 0x10  # its own console
    script = base64.b64decode(argv[argv.index('-EncodedCommand') + 1]).decode('utf-16-le')
    wait, install, refresh = (script.index('while ((Busy).Count'), script.index("& 'uv' 'tool' 'install'"),
                              script.index('& manuwright init --refresh-rules --all --auto'))
    assert wait < install < refresh and 'if ($LASTEXITCODE -eq 0)' in script and "Read-Host" in script
    # a session hook never opens a window, and a window that cannot start falls back to the line
    lifecycle.config(['set', 'auto-update', 'on'])
    lifecycle.save('state.json', {})
    assert lifecycle.update(engine, ['--auto']) == 0
    assert len(opened) == 1 and 'run `manuwright update`' in capsys.readouterr().out
    monkeypatch.setattr(lifecycle.subprocess, 'Popen', lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError()))
    assert lifecycle.update(engine, []) == 0
    assert 'paste this line into a new PowerShell window' in capsys.readouterr().out


@pytest.mark.skipif(os.name != 'nt', reason='Windows PowerShell parser')
def test_windows_update_script_parses_in_powershell(tmp_path):
    import subprocess
    script = lifecycle.windows_update_script('1.0.0', '1.0.1', ['uv', 'tool', 'install', '--force', "x@v1.0.1"])
    (tmp_path / 'u.ps1').write_text(script, encoding='utf-8-sig')
    check = (f"$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile('{tmp_path / 'u.ps1'}', "
             "[ref]$null, [ref]$e); $e.Count")
    result = subprocess.run(['powershell.exe', '-NoProfile', '-Command', check], capture_output=True, text=True)
    assert result.stdout.strip() == '0', result.stdout + result.stderr


def test_update_refuses_source_checkout():
    assert lifecycle.update(ENGINE, ['--check']) == 1


# --- phase 4: agent adapters -------------------------------------------------

MANIFESTS = ['.claude-plugin/plugin.json', '.codex-plugin/plugin.json', 'plugin.json', 'gemini-extension.json']


@pytest.mark.parametrize('manifest', MANIFESTS)
def test_adapter_versions_match_engine(manifest):
    assert json.loads((ENGINE / manifest).read_text(encoding='utf-8'))['version'] == __version__


def test_adapter_references_exist():
    hooks = json.loads((ENGINE / 'hooks/hooks.json').read_text(encoding='utf-8'))['hooks']
    names = {h['command'].split('manuwright hook ')[1].split()[0].rstrip(';') for event in hooks.values()
             for group in event for h in group['hooks']}
    from manuwright.cli import HOOKS
    assert names == set(HOOKS)
    assert all((ENGINE / 'scripts/hooks' / script).is_file() for script in HOOKS.values())
    codex = json.loads((ENGINE / '.codex-plugin/plugin.json').read_text(encoding='utf-8'))
    icon = ENGINE / codex['interface']['composerIcon']
    assert codex['repository'] and codex['license'] and icon.is_file() and icon.stat().st_size <= 51200
    assert (ENGINE / json.loads((ENGINE / 'gemini-extension.json').read_text(encoding='utf-8'))['contextFileName']).is_file()
    for skill in (ENGINE / 'skills').iterdir():
        head = (skill / 'SKILL.md').read_text(encoding='utf-8').split('---')[1]
        assert f'name: {skill.name}' in head and 'description:' in head


def test_agents_dry_run_lists_native_commands(monkeypatch, capsys):
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/' + name)
    monkeypatch.setattr(lifecycle.subprocess, 'call', lambda cmd: pytest.fail('dry run executed ' + str(cmd)))
    assert lifecycle.agents(ENGINE, ['install', '--dry-run']) == 0
    out = capsys.readouterr().out
    for line in ('claude plugin marketplace add', 'codex plugin add manuwright@manuwright',
                 'agy plugin install', 'muse skills install', '[opencode] copy'):
        assert line in out
    assert lifecycle.agents(ENGINE, ['install', '--only', 'cursor']) == 2


def test_agents_run_resolved_paths_and_survive_a_missing_program(monkeypatch, capsys):
    # Windows: npm agent CLIs are .cmd shims; CreateProcess only finds them by full path, and a
    # missing program must not abort the remaining agents with a traceback.
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'C:/npm/{name}.cmd')
    calls = []
    program = lambda cmd: re.search(r'[^\s"]+\.cmd', cmd).group() if isinstance(cmd, str) else cmd[0]  # Windows: one cmd.exe line
    def fake_call(cmd):
        calls.append(program(cmd))
        if calls[-1].endswith('muse.cmd'):
            raise FileNotFoundError(2, 'The system cannot find the file specified')
        return 0
    monkeypatch.setattr(lifecycle.subprocess, 'call', fake_call)
    assert lifecycle.agents(ENGINE, ['update', '--only', 'claude,muse,agy']) == 1
    assert calls and all(name.endswith('.cmd') for name in calls)
    assert any(name.endswith('agy.cmd') for name in calls)  # agents after the failure still run
    assert '[muse] exit FileNotFoundError' in capsys.readouterr().out


def test_codex_marketplace_from_another_existing_folder_is_removed_then_re_added(monkeypatch, capsys):
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/' + name)
    calls, refused = [], [True]
    def fake_call(cmd):
        calls.append(cmd[1:])
        if cmd[1:5] == ['plugin', 'marketplace', 'add', str(ENGINE)] and refused:
            refused.pop()  # "already added from a different source" the first time
            return 1
        return 0
    monkeypatch.setattr(lifecycle.subprocess, 'call', fake_call)
    assert lifecycle.agents(ENGINE, ['update', '--only', 'codex']) == 0
    assert calls == [['plugin', 'marketplace', 'add', str(ENGINE)], ['plugin', 'marketplace', 'remove', 'manuwright'],
                     ['plugin', 'marketplace', 'add', str(ENGINE)], ['plugin', 'add', 'manuwright@manuwright']]


def test_agents_update_repoints_marketplaces_to_the_current_engine(monkeypatch, capsys):
    # A reinstall can move the engine (python3.11 -> python3.12 site-packages); `marketplace update`
    # / `upgrade` then fail on the old, deleted path, so update re-adds from the current folder.
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/' + name)
    assert lifecycle.agents(ENGINE, ['update', '--only', 'claude,codex', '--dry-run']) == 0
    out = capsys.readouterr().out
    for agent in ('claude', 'codex'):
        assert f'[{agent}] {agent} plugin marketplace add {ENGINE}' in out
    assert 'marketplace update' not in out and 'marketplace upgrade' not in out


def hook_run(args, cwd, stdin='{}'):
    import subprocess, sys
    return subprocess.run([sys.executable, str(ENGINE / 'manuwright/cli.py'), 'hook', *args], cwd=cwd, input=stdin,
                          capture_output=True, text=True, encoding='utf-8', timeout=60,
                          env={k: v for k, v in __import__('os').environ.items() if k != 'CLAUDE_PROJECT_DIR'})


def test_plugin_hook_gates_paper_folder_and_skips_template_checkout(tmp_path):
    event = json.dumps({'tool_name': 'Write', 'cwd': str(tmp_path), 'tool_input': {'file_path': 'drafts/04_methods.md'}})
    blocked = hook_run(['gate'], tmp_path, event)
    assert blocked.returncode == 2 and 'BLOCKED' in blocked.stderr
    put(tmp_path / '.claude/settings.json', '{"hooks": {"x": "sh scripts/hooks/run.sh scripts/hooks/enforce_gates.py"}}')
    assert hook_run(['gate'], tmp_path, event).returncode == 0  # local template hooks already enforce


def test_plugin_session_hook_prints_contract(tmp_path):
    out = hook_run(['session'], tmp_path).stdout
    assert 'WORKFLOW CONTRACT' in out and 'manuwright verify' in out


# --- reviewer settings -------------------------------------------------------

def test_config_sets_models_and_reviewers(capsys):
    assert lifecycle.config(['set', 'main-model', 'claude-opus-5-5']) == 0
    assert lifecycle.config(['set', 'review.reviewers', 'codex, opencode,openrouter']) == 0
    assert lifecycle.config(['set', 'review.opencode-model', 'openai/gpt-x']) == 0
    assert lifecycle.config(['set', 'review.openrouter-models', 'deepseek/a,qwen/b']) == 0
    data = lifecycle.load('config.json', {})
    assert data['main_model'] == 'claude-opus-5-5'
    assert data['review'] == {'reviewers': ['codex', 'opencode', 'openrouter'], 'opencode_model': 'openai/gpt-x',
                              'openrouter_models': ['deepseek/a', 'qwen/b']}
    assert lifecycle.config(['unset', 'review.opencode-model']) == 0
    assert 'opencode_model' not in lifecycle.load('config.json', {})['review']
    assert lifecycle.config(['set', 'colour', 'blue']) == 2


def test_reviewers_come_from_settings_with_models(monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location('cr', ENGINE / 'scripts' / 'critical_review.py')
    cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
    lifecycle.config(['set', 'main-model', 'deepseek/a'])
    lifecycle.config(['set', 'review.opencode-model', 'openai/gpt-x'])
    lifecycle.config(['set', 'review.openrouter-models', 'deepseek/a,qwen/b'])
    cfg = cr.settings()
    got = cr.expand_reviewers(['codex', 'opencode', 'muse:m1', 'openrouter', 'openrouter:z/c', 'claude-cli'], cfg)
    assert got == [('codex', 'gpt-6.2-sol'), ('opencode', 'openai/gpt-x'), ('muse', 'm1'), ('openrouter', 'deepseek/a'),
                   ('openrouter', 'qwen/b'), ('openrouter', 'z/c'), ('claude', None)]
    assert cr.not_independent(got, cfg['main_model']) == ['deepseek/a']
    workdir, prompt = Path('/tmp/w'), Path('/tmp/p.md')
    argv = cr.local_argv('opencode', 'openai/gpt-x', prompt, workdir)[0]
    assert Path(argv[0]).stem == 'opencode' and argv[1:6] == ['run', '--agent', 'plan', '--dir', str(workdir)]  # full path
    assert '--disable-web-tools' in cr.local_argv('muse', None, prompt, workdir)[0]


def test_local_reviewer_runs_outside_the_paper(monkeypatch, tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location('cr', ENGINE / 'scripts' / 'critical_review.py')
    cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
    seen = {}
    def fake_run(argv, cwd=None, **kw):
        seen['argv'], seen['cwd'] = argv, cwd
        return type('P', (), {'returncode': 0, 'stdout': 'review text', 'stderr': ''})()
    monkeypatch.setattr(cr.subprocess, 'run', fake_run)
    monkeypatch.setattr(cr.Path, 'read_text', lambda self, **kw: 'PROMPT')
    out = cr.run_critical_review('manuscript', ['agy:gemini-x', 'opencode:openai/gpt-x'], 'manuscript', None)
    assert out == {'agy:gemini-x': 'review text', 'opencode:openai/gpt-x': 'review text'}
    assert 'review-' in str(seen['cwd'])


def test_config_saves_default_docx_style(capsys):
    assert lifecycle.config(['set', 'docx.font', 'Arial']) == 0
    assert lifecycle.config(['set', 'docx.line-spacing', '1.5']) == 0
    assert lifecycle.config(['set', 'docx.line-numbers', 'page']) == 0
    assert lifecycle.config(['set', 'docx.size', 'big']) == 2
    assert lifecycle.config(['set', 'docx.page-numbers', 'left']) == 2
    assert lifecycle.load('config.json', {})['docx'] == {'font': 'Arial', 'line_spacing': 1.5, 'line_numbers': 'page'}


def test_setup_walks_every_setting_then_offers_obsidian(monkeypatch, capsys):
    from manuwright import obsidian, models
    offered = []
    monkeypatch.setattr(obsidian, 'offer_connect', lambda: offered.append(1))
    monkeypatch.setattr(models, 'openrouter_prices', lambda: {'z-ai/glm-5.3': (3e-7, 6e-6), 'deepseek/a': (1e-7, 1e-7)})
    monkeypatch.setattr(models, 'opencode_models', lambda: {'opencode-go/kimi-k3', 'opencode-go/glm-5.3'})
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.setattr(models, 'key_works', lambda key: key == 'sk-or-good')
    monkeypatch.setattr(models, 'installed_agents', lambda: ['codex'])
    monkeypatch.setattr(models, 'agent_models', lambda agent: ([], 'none'))
    answers = iter(['claude-opus-5-5', 'codex', '',  # codex reviewer keeps its own default model
                    'deepseek/b', 'n', 'deepseek/a',  # OpenRouter: unknown id refused, then a known one
                    'sk-or-good',                     # OpenRouter key, hidden input
                    '9', 'opencode-go/kimi-k3,opencode-go/glm-5.3',  # opencode: out-of-range number, then own ids
                    'maybe', 'on', '-'])     # auto-update, with 1 retry; no journal list
    assert lifecycle.setup(['--custom'], ask=lambda _: next(answers)) == 0
    data = lifecycle.load('config.json', {})
    assert data['main_model'] == 'claude-opus-5-5'
    assert data['review']['reviewers'] == ['codex', 'openrouter', 'opencode:opencode-go/kimi-k3', 'opencode:opencode-go/glm-5.3']
    assert data['review']['openrouter_models'] == ['deepseek/a']
    assert 'docx' not in data  # Word style is per paper (manuwright project)
    assert data['auto_update'] is True and offered == [1]
    secrets = lifecycle.home() / 'secrets.json'
    assert json.loads(secrets.read_text())['openrouter_api_key'] == 'sk-or-good'
    assert 'sk-or-good' not in (lifecycle.home() / 'config.json').read_text()
    if os.name == 'posix':
        assert secrets.stat().st_mode & 0o777 == 0o600
    out = capsys.readouterr().out
    assert 'not valid' in out and 'did you mean "deepseek/a"' in out and '~$0.032/review' in out


def test_setup_main_model_is_a_numbered_choice_with_installed_agents(monkeypatch, capsys):
    from manuwright import obsidian, models
    monkeypatch.setattr(obsidian, 'offer_connect', lambda: None)
    monkeypatch.setattr(models, 'openrouter_prices', lambda: {})
    monkeypatch.setattr(models, 'opencode_models', set)
    monkeypatch.setattr(models.shutil, 'which', lambda name: '/bin/codex' if name == 'codex' else None)
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/codex' if name == 'codex' else None)
    monkeypatch.setattr(models, 'installed_agents', lambda: ['codex'])
    answers = iter(['claude', '99', '1', '', '0', '0', '', '-'])  # agent name and bad number refused, then 1
    assert lifecycle.setup(['--custom'], ask=lambda _: next(answers)) == 0
    out = capsys.readouterr().out
    first = next(line for line in out.splitlines() if line.startswith('   1. '))
    assert 'openai/' in first and 'Codex installed' in first  # installed agent's models listed first
    assert 'Claude Code not installed' in out and 'is an agent, not a model' in out
    assert 'claude' in out and 'not installed' in out  # reviewer list shows install status
    assert lifecycle.load('config.json', {})['main_model'] == models.writer_options()[0][0]


def test_setup_picks_a_recommended_set(monkeypatch):
    from manuwright import obsidian, models
    monkeypatch.setattr(obsidian, 'offer_connect', lambda: None)
    monkeypatch.setattr(models, 'openrouter_prices', lambda: {})
    monkeypatch.setattr(models, 'opencode_models', set)
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.setattr(models, 'key_works', lambda key: False)
    monkeypatch.setattr(models, 'installed_agents', lambda: ['codex'])
    answers = iter(['', '-', '1', 'sk-bad', '0', '', '-'])  # a rejected key is not saved
    assert lifecycle.setup(['--custom'], ask=lambda _: next(answers)) == 0
    review = lifecycle.load('config.json', {})['review']
    assert review['reviewers'] == ['openrouter']
    assert review['openrouter_models'] == models.OPENROUTER_SETS['balanced'][1]
    assert not (lifecycle.home() / 'secrets.json').exists()


def test_setup_interrupt_saves_nothing(capsys):
    def stop(_):
        raise KeyboardInterrupt
    assert lifecycle.setup([], ask=stop) == 1
    assert lifecycle.load('config.json', {}) == {} and 'settings not saved' in capsys.readouterr().out


def test_checklist_menu_keys(capsys):
    from manuwright import models
    options = [('a/x', 'a/x'), ('b/y', 'b/y'), ('c/z', 'c/z')]
    keys = iter([models.DOWN, models.SPACE, models.DOWN, models.SPACE, models.ENTER])
    assert models.pick('t', options, {'a/x'}, keys=keys) == ['a/x', 'b/y', 'c/z']
    assert models.pick('t', options, set(), {'1': ('set', ['c/z'])}, keys=iter(['1', models.ENTER])) == ['c/z']
    assert models.pick('t', options, {'a/x'}, keys=iter(['n', models.ENTER])) == []
    assert models.pick('t', options, {'a/x'}, keys=iter([models.ESC])) is None
    assert models.pick('t', options, {'a/x'}, single=True, keys=iter([models.UP, models.ENTER])) == ['c/z']
    assert '[x] a/x' in capsys.readouterr().out


def test_writer_and_reviewer_names_match_across_spellings():
    import importlib.util
    spec = importlib.util.spec_from_file_location('cr', ENGINE / 'scripts' / 'critical_review.py')
    cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
    flagged = cr.not_independent([('openrouter', 'anthropic/claude-opus-5.5'), ('openrouter', 'z-ai/glm-5.3')], 'claude-opus-5-5')
    assert flagged == ['anthropic/claude-opus-5.5']


def test_target_sets_journal_and_word_style_for_one_paper(tmp_path, monkeypatch, capsys):
    folder = tmp_path / 'paper1'
    assert lifecycle.init(ENGINE, [str(folder)]) == 0
    monkeypatch.chdir(folder / 'drafts')  # found from a subfolder too
    # numbered fallback: journal 3 (nejm), custom style: font 2 (Arial), size 3 (12), spacing 2 (1.5),
    # margins Enter (keep default), line numbers 2 (page), page numbers 3 (off)
    answers = iter(['3', '3', '2', '3', '2', '', '2', '3', ''])  # last: don't save to the library
    assert lifecycle.target(ENGINE, [], ask=lambda _: next(answers)) == 0
    config = json.loads((folder / 'project.json').read_text())
    assert config['journal'] == 'nejm'
    assert config['docx'] == {'font': 'Arial', 'size': 12, 'line_spacing': 1.5, 'line_numbers': 'page',
                              'page_numbers': 'off'}
    assert 'stale' in capsys.readouterr().out
    assert lifecycle.load('config.json', {}).get('docx') is None  # global settings untouched
    answers = iter(['15', '2'])  # journal: None (last of 14 presets + 1); Word style: back to default
    assert lifecycle.target(ENGINE, [], ask=lambda _: next(answers)) == 0
    config = json.loads((folder / 'project.json').read_text())
    assert 'journal' not in config and 'docx' not in config


def test_target_needs_a_paper_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert lifecycle.target(ENGINE, [], ask=lambda _: '') == 2
    assert 'no project.json' in capsys.readouterr().err


def test_project_is_an_alias_of_target():
    assert lifecycle.project is lifecycle.target


def test_masked_key_input_shows_stars_and_handles_backspace():
    import io
    from manuwright import models
    out = io.StringIO()
    typed = iter(list('sk-or-v1-abc') + ['\x7f'] + list('d') + ['\r'])
    assert models.masked_input('key: ', typed, out) == 'sk-or-v1-abd'
    shown = out.getvalue()
    assert 'sk-or' not in shown and shown.count('*') == 13 and '\b \b' in shown
    assert models.mask('sk-or-v1-0123456789abcdef') == 'sk-or-v1...cdef (25 characters)'


def test_masked_key_input_pastes_the_clipboard_on_ctrl_v():
    # Classic PowerShell console: Ctrl+V reaches getwch as \x16, not as the key text; Windows special
    # keys arrive as \xe0 + code and must not end up in the key.
    import io
    from manuwright import models
    out = io.StringIO()
    typed = iter(['\x16', '\xe0', 'K', '\r'])
    key = models.masked_input('key: ', typed, out, paste=lambda: '  sk-or-v1-abc\r\n')
    assert key == 'sk-or-v1-abc' and out.getvalue().count('*') == 12
    assert models.masked_input('key: ', iter(['\x16', '\r']), io.StringIO()) == ''  # no clipboard reader


def test_openrouter_key_from_clipboard_when_paste_does_not_arrive(monkeypatch, capsys):
    # Windows Terminal + PowerShell: pasted text never reaches the hidden prompt, so an empty Enter
    # offers the key found on the clipboard (only something shaped like an OpenRouter key).
    from manuwright import models
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.setattr(models, 'key_works', lambda key: True)
    monkeypatch.setattr(models, 'clipboard_text', lambda: '  sk-or-v1-0123456789abcdef0123\r\n')
    lifecycle.openrouter_key_step(lambda _: '', ask=lambda _: 'n')  # declined: nothing saved
    assert not (lifecycle.home() / 'secrets.json').exists()
    lifecycle.openrouter_key_step(lambda _: '', ask=lambda _: '')
    saved = json.loads((lifecycle.home() / 'secrets.json').read_text())['openrouter_api_key']
    assert saved == 'sk-or-v1-0123456789abcdef0123'
    assert 'sk-or-v1-0123456789abcdef0123' not in capsys.readouterr().out  # only the masked form is shown
    monkeypatch.setattr(models, 'clipboard_text', lambda: 'some copied paragraph')
    assert models.clipboard_key() == ''


def footer_names(out):
    lines = out.split('--- Guides cited above')[1].split('\n')[1:]
    return [line.strip() for line in lines if line.startswith('  ') and line.strip()]


def test_guide_lists_prints_and_points_from_rules(capsys):
    assert lifecycle.guide(ENGINE, []) == 0
    listing = capsys.readouterr().out
    assert 'writing_guide' in listing and 'verification_protocol' in listing and 'guide/overview' in listing
    for form in ('docs/writing_guide.md', './docs/writing_guide.md', str(ENGINE / 'docs' / 'writing_guide.md'),
                 'Writing_Guide', r'docs\writing_guide.md'):
        assert lifecycle.guide(ENGINE, [form]) == 0, form
        assert '===== docs/writing_guide.md =====' in capsys.readouterr().out
    # one typo does not hide the valid guides asked for in the same call
    assert lifecycle.guide(ENGINE, ['writing_guide', 'qc_gude', 'expert_roles']) == 1
    captured = capsys.readouterr()
    assert '===== docs/writing_guide.md =====' in captured.out and '===== docs/expert_roles.md =====' in captured.out
    assert "No guide 'qc_gude'" in captured.err and 'qc_guide' in captured.err
    # the rules footer lists exactly the guides WORKFLOW.md cites, first one included
    assert lifecycle.rules(ENGINE, []) == 0
    workflow = (ENGINE / 'WORKFLOW.md').read_text(encoding='utf-8')
    expected = lifecycle.guide_refs(lifecycle.guide_files(ENGINE), workflow)
    assert footer_names(capsys.readouterr().out) == expected and len(expected) >= 17
    assert lifecycle.rules(ENGINE, ['Draft Plan Mandatory']) == 0
    assert 'manuwright guide draft_plan_template' in capsys.readouterr().out


def test_guide_mentions_are_found_in_korean_text_and_any_path_form():
    files = lifecycle.guide_files(ENGINE)
    refs = lifecycle.guide_refs
    assert refs(files, '규칙은 writing_guide.md에 있고 qc_guide.md 를 따른다') == ['writing_guide', 'qc_guide']
    assert refs(files, 'see engine/docs/docx_guide.md. Also C:\\e\\docs\\expert_roles.md에서') == [
        'docx_guide', 'expert_roles']
    assert refs(files, 'evidence.md, draft_plan.md and WORKFLOW.md are not guides') == []
    assert refs(files, 'overview.ko.md', base='guide') == ['guide/overview.ko']  # sibling in a subfolder


def test_paper_rules_say_where_the_guides_are(tmp_path):
    lifecycle.init(ENGINE, [str(tmp_path / 'paper')])
    for name in ('AGENTS.md', 'CLAUDE.md'):
        assert 'manuwright guide <name>' in (tmp_path / 'paper' / name).read_text(encoding='utf-8')
    assert not (tmp_path / 'paper' / 'GEMINI.md').exists()  # Antigravity reads AGENTS.md


def ship(monkeypatch, *older):
    """Pretend manuwright once shipped these rule texts (as if listed in docs/agent_bootstrap.sha256)."""
    current = lifecycle.known_bootstraps(ENGINE)
    monkeypatch.setattr(lifecycle, 'known_bootstraps',
                        lambda engine: [lifecycle._rule_hash(t.encode('utf-8')) for t in older] + current)


def test_shipped_hash_list_matches_the_current_bootstrap():
    listed = [l for l in (ENGINE / 'docs' / 'agent_bootstrap.sha256').read_text(encoding='utf-8').splitlines()
              if l and not l.startswith('#')]
    assert listed[-1] == lifecycle._rule_hash((ENGINE / 'docs' / 'agent_bootstrap.md').read_bytes())
    assert lifecycle._rule_hash('\ufeffa\r\nb\n'.encode('utf-8')) == lifecycle._rule_hash(b'a\nb\n')  # BOM, CRLF
    assert lifecycle._rule_hash(b'\xff\xfe') is None


def test_refresh_all_updates_every_registered_paper(tmp_path, monkeypatch, capsys):
    ship(monkeypatch, 'old rules')
    papers = [tmp_path / 'a', tmp_path / 'b']
    for paper in papers:
        lifecycle.init(ENGINE, [str(paper)])
        lifecycle.register(paper / 'project.json')
    (papers[0] / 'CLAUDE.md').write_text('old rules', encoding='utf-8')
    assert lifecycle.stale_papers(ENGINE) == [papers[0]]
    assert lifecycle.init(ENGINE, ['--refresh-rules', '--all', '--auto']) == 0
    assert lifecycle.stale_papers(ENGINE) == []
    assert (papers[0] / 'CLAUDE.md.bak').read_text(encoding='utf-8') == 'old rules'
    assert not (papers[1] / 'CLAUDE.md.bak').exists()  # already current: untouched
    # a file the author wrote is not "out of date" for check, and --all --auto leaves it
    (papers[1] / 'CLAUDE.md').write_text('my notes', encoding='utf-8')
    assert lifecycle.stale_papers(ENGINE) == []
    lifecycle.init(ENGINE, ['--refresh-rules', '--all', '--auto'])
    assert (papers[1] / 'CLAUDE.md').read_text(encoding='utf-8') == 'my notes'
    # one unreadable folder does not stop the others
    monkeypatch.setattr(lifecycle, 'refresh_rules', lambda *a, **k: (_ for _ in ()).throw(PermissionError('locked')))
    assert lifecycle.refresh_all(ENGINE, auto=True) == 0
    assert capsys.readouterr().out.count('skipped (locked)') == 2


def test_update_refreshes_registered_papers_without_asking(fake_release, project, monkeypatch, capsys):
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: False)
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: f'/new/bin/{name}')
    monkeypatch.setattr('builtins.input', lambda prompt: pytest.fail('update must not ask'))
    lifecycle.register(project)
    assert lifecycle.update(engine, []) == 0
    assert calls[-1] == ['/new/bin/manuwright', 'init', '--refresh-rules', '--all', '--auto']


def test_check_reports_each_item_with_a_fix(project, monkeypatch, capsys):
    monkeypatch.setattr(lifecycle, 'latest_release', lambda: __version__)
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/claude' if name == 'claude' else None)
    monkeypatch.setattr(lifecycle, 'environment_checks', lambda setup=False, only=None: [])
    good = {('claude', 'plugin', 'marketplace', 'list', '--json'): json.dumps([{'name': 'manuwright', 'path': str(ENGINE)}]),
            ('claude', 'plugin', 'list', '--json'): json.dumps([{'id': 'manuwright@manuwright', 'version': __version__}])}
    monkeypatch.setattr(lifecycle, '_run_text', lambda argv: good[tuple(argv)])
    lifecycle.config(['set', 'main-model', 'claude'])
    assert lifecycle.check(ENGINE, []) == 1
    out = capsys.readouterr().out
    assert '✓ Version' in out and '✓ Claude Code' in out
    assert "is an agent, not a model id" in out and 'fix: manuwright config set auto-update on' in out
    lifecycle.config(['set', 'main-model', 'anthropic/claude-opus-5.5'])
    lifecycle.config(['set', 'auto-update', 'on'])
    good[('claude', 'plugin', 'marketplace', 'list', '--json')] = json.dumps([{'name': 'manuwright', 'path': '/gone/python3.11'}])
    assert lifecycle.check(ENGINE, []) == 1
    out = capsys.readouterr().out
    assert '✗ Claude Code' in out and 'not this engine' in out and 'fix: manuwright agents update' in out
    good[('claude', 'plugin', 'marketplace', 'list', '--json')] = json.dumps([{'name': 'manuwright', 'path': str(ENGINE)}])
    assert lifecycle.check(ENGINE, []) == 0 and 'All good.' in capsys.readouterr().out


def test_check_reads_codex_version_from_a_path_with_spaces(monkeypatch):
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/codex' if name == 'codex' else None)
    monkeypatch.setattr(lifecycle, '_same_path', lambda a, b: True)
    out = {('codex', 'plugin', 'marketplace', 'list'): 'MARKETPLACE  ROOT\nmanuwright   C:\\Users\\John Doe\\eng\n',
           ('codex', 'plugin', 'list'): ('PLUGIN                 STATUS              VERSION  SOURCE\n'
                                         f'manuwright@manuwright  installed, enabled  {__version__}   C:\\Users\\John Doe\\eng\n')}
    monkeypatch.setattr(lifecycle, '_run_text', lambda argv: out[tuple(argv)])
    assert lifecycle.adapter_checks(ENGINE, __version__) == [(True, 'Codex', f'plugin {__version__}')]


def test_refresh_rules_updates_only_agent_files(tmp_path, capsys):
    paper = tmp_path / 'paper'
    lifecycle.init(ENGINE, [str(paper)])
    (paper / 'CLAUDE.md').write_text('old rules', encoding='utf-8')
    (paper / 'drafts' / 'draft_plan.md').write_text('my plan', encoding='utf-8')
    assert lifecycle.init(ENGINE, [str(paper)]) == 1 and '--refresh-rules' in capsys.readouterr().err
    assert lifecycle.init(ENGINE, [str(paper), '--refresh-rules']) == 0
    assert (paper / 'CLAUDE.md').read_text(encoding='utf-8') == (ENGINE / 'docs' / 'agent_bootstrap.md').read_text(encoding='utf-8')
    assert (paper / 'CLAUDE.md.bak').read_text(encoding='utf-8') == 'old rules'
    assert (paper / 'drafts' / 'draft_plan.md').read_text(encoding='utf-8') == 'my plan'
    assert 'manuwright approve' in (paper / 'AGENTS.md').read_text(encoding='utf-8')


def test_the_kept_message_agrees_with_the_number_of_files(tmp_path, capsys):
    paper = tmp_path / 'paper'
    lifecycle.init(ENGINE, [str(paper)])
    for name in ('AGENTS.md', 'CLAUDE.md'):
        (paper / name).write_text('# My own notes\n', encoding='utf-8')
    capsys.readouterr()
    assert lifecycle.refresh_rules(ENGINE, paper, auto=True) == 0
    out = capsys.readouterr().out
    assert 'Kept AGENTS.md, CLAUDE.md: you wrote or edited them, so they were not replaced' in out
    assert 'replaces them (with a .bak copy)' in out
    (paper / 'AGENTS.md').write_text((ENGINE / 'docs' / 'agent_bootstrap.md').read_text(encoding='utf-8'), encoding='utf-8')
    assert lifecycle.refresh_rules(ENGINE, paper, auto=True) == 0
    assert 'Kept CLAUDE.md: you wrote or edited it, so it was not replaced' in capsys.readouterr().out


def test_refresh_leaves_a_template_checkout_alone(tmp_path, capsys):
    # The template imports WORKFLOW.md from CLAUDE.md only; AGENTS.md must not be replaced either.
    for name in ('AGENTS.md', 'CLAUDE.md'):
        (tmp_path / name).write_text((ENGINE / name).read_text(encoding='utf-8'), encoding='utf-8')
    assert lifecycle.refresh_rules(ENGINE, tmp_path) == 0
    for name in ('AGENTS.md', 'CLAUDE.md'):
        assert (tmp_path / name).read_text(encoding='utf-8') == (ENGINE / name).read_text(encoding='utf-8')
        assert not (tmp_path / (name + '.bak')).exists()
    assert 'template checkout' in capsys.readouterr().out


def test_rules_refresh_automatically_but_never_replaces_the_authors_own_file(tmp_path, monkeypatch, capsys):
    import importlib.util
    old = '# manuwright agent instructions\n\nold rules\n'
    ship(monkeypatch, old)
    bootstrap = (ENGINE / 'docs' / 'agent_bootstrap.md').read_text(encoding='utf-8')
    root = tmp_path / 'paper'
    (root / 'drafts').mkdir(parents=True)
    (root / 'knowledge').mkdir()
    (root / 'knowledge' / 'evidence.md').write_text('# Evidence\n', encoding='utf-8')
    (root / 'project.json').write_text('{"artifacts": []}', encoding='utf-8')
    (root / 'AGENTS.md').write_bytes(old.replace('\n', '\r\n').encode('utf-8'))  # Windows line endings
    (root / 'CLAUDE.md').write_text('# My own notes\nOLIF study.\n', encoding='utf-8')
    (root / 'GEMINI.md').write_text(old + 'Always cite the 2019 cohort.\n', encoding='utf-8')  # edited copy
    assert lifecycle.rule_status(ENGINE, root) == {'AGENTS.md': 'outdated', 'CLAUDE.md': 'yours'}  # edited GEMINI.md: theirs
    # update path: --auto replaces only unedited copies manuwright wrote
    assert lifecycle.refresh_rules(ENGINE, root, auto=True) == 0
    assert (root / 'AGENTS.md').read_text(encoding='utf-8') == bootstrap
    assert (root / 'AGENTS.md.bak').read_bytes() == old.replace('\n', '\r\n').encode('utf-8')  # bytes kept as they were
    assert (root / 'CLAUDE.md').read_text(encoding='utf-8').startswith('# My own notes')
    assert (root / 'GEMINI.md').read_text(encoding='utf-8').endswith('2019 cohort.\n')
    assert 'Kept CLAUDE.md:' in capsys.readouterr().out
    # session start does the same for the paper it opens, and registers it
    (root / 'GEMINI.md').write_text(old, encoding='utf-8')
    (root / 'CLAUDE.md').write_bytes('# Notizen \xfc\n'.encode('latin-1'))  # not UTF-8: the author's, never a crash
    spec = importlib.util.spec_from_file_location('session_contract', ENGINE / 'scripts' / 'hooks' / 'session_contract.py')
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    note = hook.refresh_agent_rules(root / 'drafts')
    assert 'AGENT RULES: removed GEMINI.md' in note and 'CLAUDE.md' not in note  # an unedited retired copy goes
    assert not (root / 'GEMINI.md').exists()
    assert (root / 'CLAUDE.md').read_bytes() == '# Notizen \xfc\n'.encode('latin-1')
    assert str((root / 'project.json').resolve()) in json.loads((lifecycle.home() / 'projects.json').read_text())
    assert hook.refresh_agent_rules(root) == ''  # current now: nothing to say
    assert hook.refresh_agent_rules(ENGINE) == ''  # the engine checkout is never touched
    # a deleted rule file is not recreated automatically
    (root / 'AGENTS.md').unlink()
    assert lifecycle.refresh_files(ENGINE, root, auto=True)[0] == [] and not (root / 'AGENTS.md').exists()
    # a paper pinned to another engine version is left alone
    (root / 'AGENTS.md').write_bytes(old.encode('utf-8'))  # LF bytes: differ from the CRLF .bak on every OS
    (root / 'project.json').write_text('{"artifacts": [], "engine": "<1.0"}', encoding='utf-8')
    changed, _kept, reason = lifecycle.refresh_files(ENGINE, root, auto=True)
    assert changed == [] and reason and (root / 'AGENTS.md').read_bytes() == old.encode('utf-8')
    # the manual command still replaces the author's file on request; an earlier, different .bak is kept
    assert lifecycle.refresh_rules(ENGINE, root) == 0
    assert (root / 'CLAUDE.md').read_text(encoding='utf-8') == bootstrap
    assert not (root / 'GEMINI.md').exists()  # retired: never written again
    assert (root / 'AGENTS.md.bak').read_bytes() == old.replace('\n', '\r\n').encode('utf-8')
    assert len(list(root.glob('AGENTS.md.*.bak'))) == 1


def test_an_unedited_gemini_md_is_removed_only_when_agents_md_takes_its_place(tmp_path, monkeypatch, capsys):
    old = '# manuwright agent instructions\n\nold rules\n'
    ship(monkeypatch, old)
    root = tmp_path / 'paper'
    root.mkdir()
    (root / 'project.json').write_text('{"artifacts": []}', encoding='utf-8')
    (root / 'CLAUDE.md').write_text('# My own notes\n', encoding='utf-8')
    (root / 'GEMINI.md').write_bytes(old.replace('\n', '\r\n').encode('utf-8'))  # Windows copy, unedited
    # no AGENTS.md: GEMINI.md is the paper's only ManuWright rules for Antigravity, so it stays
    assert 'GEMINI.md' not in lifecycle.rule_status(ENGINE, root)
    assert lifecycle.refresh_files(ENGINE, root, auto=True)[0] == [] and (root / 'GEMINI.md').exists()
    # once AGENTS.md is there, the unedited copy counts as stale and goes, with no .bak promised for it
    (root / 'AGENTS.md').write_text(old, encoding='utf-8')
    lifecycle.register(root / 'project.json')
    assert root in lifecycle.stale_papers(ENGINE)
    real_unlink = Path.unlink
    monkeypatch.setattr(Path, 'unlink', lambda self, *a, **k: (_ for _ in ()).throw(PermissionError('locked')))
    changed = lifecycle.refresh_files(ENGINE, root, auto=True)[0]  # a locked file does not hide the AGENTS.md update
    assert changed == ['AGENTS.md'] and (root / 'GEMINI.md').exists()
    monkeypatch.setattr(Path, 'unlink', real_unlink)
    assert lifecycle.refresh_rules(ENGINE, root) == 0  # the author's command removes it too
    out = capsys.readouterr().out
    assert not (root / 'GEMINI.md').exists() and not (root / 'GEMINI.md.bak').exists()
    assert 'removed GEMINI.md (an unedited ManuWright copy' in out and 'GEMINI.md.bak' not in out
    assert root not in lifecycle.stale_papers(ENGINE)
    (root / 'GEMINI.md').write_text(old + 'Antigravity: cite the 2019 cohort.\n', encoding='utf-8')  # edited: theirs
    assert lifecycle.refresh_rules(ENGINE, root) == 0 and (root / 'GEMINI.md').exists()


def test_register_never_replaces_an_unreadable_paper_list(tmp_path):
    registry = lifecycle.home() / 'projects.json'
    registry.parent.mkdir(parents=True, exist_ok=True)
    registry.write_text('["/a/project.json", ', encoding='utf-8')  # half-written by another session
    lifecycle.register(tmp_path / 'project.json')
    assert registry.read_text(encoding='utf-8') == '["/a/project.json", '
    registry.write_text('["/a/project.json"]', encoding='utf-8')
    lifecycle.register(tmp_path / 'project.json')
    assert json.loads(registry.read_text(encoding='utf-8')) == ['/a/project.json', str((tmp_path / 'project.json').resolve())]
    assert not list(registry.parent.glob('projects.*.tmp'))


def test_paper_gitignore_keeps_rule_backups_out_of_git(tmp_path):
    lifecycle.init(ENGINE, [str(tmp_path / 'paper')])
    assert '*.bak' in (tmp_path / 'paper' / '.gitignore').read_text(encoding='utf-8').splitlines()


def test_init_refuses_a_system_folder_and_explains(tmp_path, monkeypatch, capsys):
    windows = tmp_path / 'Windows'
    (windows / 'System32').mkdir(parents=True)
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: True)
    monkeypatch.setenv('SystemRoot', str(windows))
    monkeypatch.chdir(windows / 'System32')  # where an administrator PowerShell starts
    assert lifecycle.init(ENGINE, ['my-paper']) == 1
    err = capsys.readouterr().err
    assert 'system folder' in err and 'manuwright init my-paper' in err and 'Traceback' not in err
    assert not (windows / 'System32' / 'my-paper').exists()
    assert lifecycle.init(ENGINE, [str(tmp_path / 'Documents' / 'my-paper')]) == 0  # a full path elsewhere works


def test_init_reports_a_folder_it_cannot_create_without_a_traceback(tmp_path, monkeypatch, capsys):
    def denied(self, *a, **k):
        raise PermissionError(13, 'Access is denied')
    monkeypatch.setattr(lifecycle.Path, 'mkdir', denied)
    assert lifecycle.init(ENGINE, [str(tmp_path / 'locked' / 'paper')]) == 1
    err = capsys.readouterr().err
    assert 'could not create the paper folder' in err and 'Access is denied' in err and 'cd ' in err


def test_setup_offers_only_agents_found_and_their_models(monkeypatch, tmp_path, capsys):
    from manuwright import obsidian, models
    monkeypatch.setattr(obsidian, 'offer_connect', lambda: None)
    monkeypatch.setattr(models, 'openrouter_prices', lambda: {})
    monkeypatch.setattr(models, 'opencode_models', set)
    monkeypatch.setattr(models.shutil, 'which', lambda name: f'/bin/{name}' if name in ('codex', 'agy') else None)
    (tmp_path / 'config.toml').write_text('model = "gpt-6.1-sol"\n', encoding='utf-8')
    monkeypatch.setenv('CODEX_HOME', str(tmp_path))
    listing = 'Available models:\n* gemini-3.8-pro-high   Gemini 3.8 Pro\n  claude-sonnet-5-5\n'
    monkeypatch.setattr(models, '_list_output', lambda argv, timeout=30: listing if argv == ['agy', 'models'] else '')
    assert models.agent_models('agy')[0] == [('gemini-3.8-pro-high', 'gemini-3.8-pro-high'),
                                            ('claude-sonnet-5-5', 'claude-sonnet-5-5')]
    answers = iter(['', 'codex,agy', '2', '3', '0', '0', '', '-'])  # codex: its configured model; agy: second listed
    assert lifecycle.setup(['--custom'], ask=lambda _: next(answers)) == 0
    review = lifecycle.load('config.json', {})['review']
    assert review['reviewers'] == ['codex', 'agy']
    assert review['codex_model'] == 'gpt-6.1-sol' and review['agy_model'] == 'claude-sonnet-5-5'
    out = capsys.readouterr().out
    assert 'Found on this computer: Codex, Antigravity / Gemini; not found: claude, muse' in out
    answers = iter(['', '', '1', '4', 'my-model', '0', '0', '', '-'])  # keep agents; codex default; agy typed id
    assert lifecycle.setup(['--custom'], ask=lambda _: next(answers)) == 0
    review = lifecycle.load('config.json', {})['review']
    assert 'codex_model' not in review and review['agy_model'] == 'my-model'


def test_setup_proposes_the_reviewers_and_asks_once(monkeypatch, capsys):
    from manuwright import obsidian, models
    monkeypatch.setattr(obsidian, 'offer_connect', lambda: None)
    monkeypatch.setattr(models, 'installed_agents', lambda: ['claude', 'codex', 'agy'])
    monkeypatch.setattr(models, 'opencode_models', lambda: {'opencode-go/deepseek-v4-pro'})
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: '/bin/opencode' if name == 'opencode' else None)
    monkeypatch.setattr(models, 'openrouter_prices', lambda: {'qwen/qwen3.7-plus': (2e-7, 1e-6), 'meta/muse-spark-1.3': (1e-6, 6e-6)})
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.setattr(models, 'key_works', lambda key: True)
    answers = iter(['', 'sk-or-ok', '', '-'])  # accept the proposal, OpenRouter key, auto-update, journal list
    assert lifecycle.setup([], ask=lambda _: next(answers)) == 0
    data = lifecycle.load('config.json', {})
    assert data['main_model'] == models.WRITERS[0]  # Claude writes, so Claude is not a reviewer
    assert data['review']['reviewers'] == ['codex', 'agy', 'opencode:opencode-go/deepseek-v4-pro', 'openrouter']
    assert data['review']['openrouter_models'] == ['qwen/qwen3.7-plus', 'meta/muse-spark-1.3']
    out = capsys.readouterr().out
    assert 'recommended reviewers' in out and 'setup --custom' in out and 'read the whole draft' in out
    # a later run keeps reviewers the author changed unless they accept the new recommendation
    lifecycle.config(['set', 'review.reviewers', 'codex'])
    answers = iter(['n', '', '-'])
    assert lifecycle.setup([], ask=lambda _: next(answers)) == 0
    assert lifecycle.load('config.json', {})['review']['reviewers'] == ['codex']


def test_auto_reviewers_follow_the_main_model_and_installed_clis():
    from manuwright import models
    assert models.auto_reviewers([], set(), None) == ([], [m for _, _, m in models.AUTO_MODELS])
    reviewers, openrouter = models.auto_reviewers(['claude', 'codex', 'muse'], set(), 'openai/gpt-6-astra')
    assert reviewers == ['claude', 'muse'] and 'meta/muse-spark-1.3' not in openrouter  # Codex writes; Muse CLI used
    assert models.OPENROUTER_SETS['setup'][1] == [m for _, _, m in models.AUTO_MODELS]


def test_setup_keeps_an_explicit_reviewer_opt_out(monkeypatch):
    from manuwright import obsidian, models
    monkeypatch.setattr(obsidian, 'offer_connect', lambda: None)
    monkeypatch.setattr(models, 'installed_agents', lambda: [])
    monkeypatch.setattr(lifecycle.shutil, 'which', lambda name: None)
    monkeypatch.setattr(models, 'openrouter_prices', lambda: {})
    lifecycle.save('config.json', {'review': {'reviewers': []}})
    answers = iter(['', '', '-'])  # Enter at "Turn on the recommended reviewers? [y/N]" keeps review off
    assert lifecycle.setup([], ask=lambda _: next(answers)) == 0
    assert lifecycle.load('config.json', {})['review']['reviewers'] == []


def test_windows_update_window_installs_nothing_while_busy_and_honours_no_agents(fake_release, monkeypatch, capsys):
    import base64
    script = lifecycle.windows_update_script('1.0.0', '1.0.1', ['uv', 'tool', 'install', '--force', 'x@v1.0.1'])
    # after the wait, a still-busy install exits before uv deletes the environment
    assert script.index("if ((Busy).Count -gt 0) {") < script.index("& 'uv' 'tool' 'install'")
    assert 'exit 1' in script
    engine, calls = fake_release
    monkeypatch.setattr(lifecycle, 'install_command', lambda tag: ['uv', 'tool', 'install', '--force', f'x@v{tag}'])
    monkeypatch.setattr(lifecycle, 'on_windows', lambda: True)
    opened = []
    monkeypatch.setattr(lifecycle.subprocess, 'Popen', lambda argv, **kw: opened.append(argv))
    assert lifecycle.update(engine, ['--no-agents']) == 0
    sent = base64.b64decode(opened[0][opened[0].index('-EncodedCommand') + 1]).decode('utf-16-le')
    assert 'agents update' not in sent and 'refresh-rules' not in sent
    assert 'agents update' not in capsys.readouterr().out  # the fallback line installs only
