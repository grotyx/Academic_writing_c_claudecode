"""manuwright init / rules / update / config (docs/distribution_plan.md, phase 3).

Update policy: check automatically, apply explicitly. Opt-in auto-update applies
only patch releases, and only when no known project pins the engine away from
the new version or holds a fresh semantic review / human signoff that an
engine change would invalidate.
"""
from __future__ import annotations
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_URL = 'https://github.com/grotyx/Academic_writing_c_claudecode'


def home():
    return Path(os.environ.get('MANUWRIGHT_HOME') or Path.home() / '.manuwright')


def load(name, default):
    try:
        return json.loads((home() / name).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def save(name, data):
    home().mkdir(parents=True, exist_ok=True)
    (home() / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def engine_api(engine):
    """Import the engine's harness package (installed or checkout) without copying code."""
    # the engine first and the current folder off the path: a paper's own harness/ folder must never load
    sys.path[:] = [str(engine)] + [p for p in sys.path if p not in ('', '.', str(engine))]
    import harness
    from harness import project
    return harness.__version__, project


# --- project registry -------------------------------------------------------

def register(manifest):
    """Add a paper to ~/.manuwright/projects.json. Read-merge-replace runs under a lock file, so two agent
    sessions registering different papers at once both keep their entry."""
    home().mkdir(parents=True, exist_ok=True)
    lock = home() / 'projects.lock'
    for _ in range(50):  # up to about 5 s
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > 30:  # left by a crashed process
                    lock.unlink(missing_ok=True)
                    continue
            except OSError:
                pass
            time.sleep(0.1)
    else:
        return  # registry is a convenience; never block a command on it
    try:
        _register(manifest)
    finally:
        lock.unlink(missing_ok=True)


def _register(manifest):
    path = str(Path(manifest).resolve())
    registry = home() / 'projects.json'
    if registry.exists():
        try:
            known = json.loads(registry.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return  # unreadable right now (locked, half-written): never replace the list with one paper
        if not isinstance(known, list):
            return
    else:
        known = []
    if path not in known:
        home().mkdir(parents=True, exist_ok=True)
        temporary = registry.with_name(f'projects.{os.getpid()}.tmp')
        temporary.write_text(json.dumps(known + [path], indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        os.replace(temporary, registry)  # atomic: a concurrent reader never sees a half-written file


def known_projects():
    return [Path(p) for p in load('projects.json', []) if Path(p).is_file()]


def fresh_reviews(project_api, manifests):
    """Manifests whose semantic review or human signoff is valid right now."""
    fresh = []
    for manifest in manifests:
        try:
            path, config = project_api.load_project(manifest)
            deps = project_api.snapshot(path, config)
        except (OSError, ValueError, KeyError, TypeError):
            continue
        for key in ('semantic_review', 'human_signoff'):
            receipt = path.parent / config.get(key, '') if config.get(key) else None
            try:
                if receipt and json.loads(receipt.read_text(encoding='utf-8')).get('dependencies') == deps:
                    fresh.append(path); break
            except (OSError, ValueError):
                pass
    return fresh


# --- releases ---------------------------------------------------------------

def latest_release():
    """Newest release: the PyPI version and the newest vX.Y.Z git tag (git is optional), or None when offline."""
    import urllib.request
    found = []
    try:
        with urllib.request.urlopen('https://pypi.org/pypi/manuwright/json', timeout=10) as response:
            found.append(json.loads(response.read().decode('utf-8'))['info']['version'])
    except (OSError, ValueError, KeyError):
        pass
    try:
        out = subprocess.run(['git', 'ls-remote', '--tags', '--refs', REPO_URL], capture_output=True,
                             text=True, encoding='utf-8', errors='replace', timeout=20).stdout
        found += re.findall(r'refs/tags/v(\d+\.\d+\.\d+)$', out, re.M)
    except (OSError, subprocess.TimeoutExpired):
        pass
    found = [v for v in found if re.fullmatch(r'\d+\.\d+\.\d+', v)]
    return max(found, key=lambda t: tuple(map(int, t.split('.'))), default=None)


def auto_blockers(project_api, current, new, manifests):
    """Reasons an automatic update must not run (empty list = safe)."""
    cur, nxt = project_api.version_tuple(current), project_api.version_tuple(new)
    reasons = []
    if nxt[:2] != cur[:2]:
        reasons.append(f'{new} is a minor/major release; auto-update applies patches only')
    for manifest in manifests:
        try:
            pin = json.loads(manifest.read_text(encoding='utf-8')).get('engine')
        except (OSError, ValueError):
            continue
        if pin and project_api.engine_problem(pin, new):
            reasons.append(f'{manifest} pins engine {pin!r}')
    for path in fresh_reviews(project_api, manifests):
        reasons.append(f'{path} has a fresh review that the update would invalidate')
    return reasons


def native(argv):
    """argv with the program resolved on PATH (a Windows .cmd shim as one cmd.exe line): see obsidian.native."""
    try:
        from manuwright import obsidian
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from manuwright import obsidian
    return obsidian.native(argv)


def on_windows():
    return os.name == 'nt'


def on_pypi(tag):
    """True when PyPI already serves manuwright==tag (the release job publishes it a few minutes after the tag)."""
    import urllib.request
    try:
        with urllib.request.urlopen(f'https://pypi.org/pypi/manuwright/{tag}/json', timeout=10) as response:
            return response.status == 200
    except (OSError, ValueError):
        return False


def install_command(tag):
    # PyPI first: no git needed, and the same files as the tag. The git tag is the fallback while PyPI catches up.
    source = f'manuwright=={tag}' if on_pypi(tag) else f'git+{REPO_URL}@v{tag}'
    if shutil.which('uv') and 'uv' in Path(sys.prefix).parts:
        # --refresh: right after a release a cached index does not list it yet ("no version of ...")
        return ['uv', 'tool', 'install', '--force', '--refresh', source]
    return [sys.executable, '-m', 'pip', 'install', '--upgrade', source]


def windows_update_line(command, refresh=True):
    """The one line a Windows user pastes into PowerShell when the update window cannot be opened."""
    if not refresh:  # --no-agents: install only
        return ' '.join(command)
    return f'{" ".join(command)}; if ($?) {{ manuwright agents update; manuwright init --refresh-rules --all --auto }}'


def _ps(text):
    return "'" + str(text).replace("'", "''") + "'"


def windows_update_script(current, target, command, refresh=True):
    """PowerShell for the update window: wait until no process runs from this install, install, refresh.
    If ManuWright is still running after the wait, nothing is installed: uv would delete the environment
    and fail to replace the locked files, leaving a broken install."""
    exe = shutil.which('manuwright') or ''
    install = '& ' + ' '.join(_ps(part) for part in command)
    refresh_block = ('  & manuwright agents update\n  & manuwright init --refresh-rules --all --auto\n' if refresh else '')
    return f"""$Host.UI.RawUI.WindowTitle = 'ManuWright update'
$envDir = {_ps(os.path.join(sys.prefix, ''))}
$exe = {_ps(exe)}
function Busy {{ @(Get-Process -ErrorAction SilentlyContinue | Where-Object {{ $_.Path -and ($_.Path.StartsWith($envDir, [StringComparison]::OrdinalIgnoreCase) -or ($exe -and $_.Path -ieq $exe)) }}) }}
Write-Host 'ManuWright {current} -> {target}'
$waited = 0
while ((Busy).Count -gt 0 -and $waited -lt 120) {{
  if ($waited -eq 5) {{ Write-Host 'Waiting for ManuWright to close. If this does not finish, close Claude Code / Codex sessions.' }}
  Start-Sleep -Seconds 1; $waited++
}}
if ((Busy).Count -gt 0) {{
  Write-Host ''; Write-Host 'ManuWright is still running, so nothing was installed. Close Claude Code / Codex sessions, then run `manuwright update` again.'
  Read-Host 'Press Enter to close'
  exit 1
}}
{install}
if ($LASTEXITCODE -eq 0) {{
{refresh_block}  Write-Host ''; Write-Host 'ManuWright {target} is installed. You can close this window.'
}} else {{
  Write-Host ''; Write-Host 'The install did not finish (see above). Close Claude Code / Codex sessions, then run this line here:'
  Write-Host {_ps(windows_update_line(command, refresh))}
}}
Read-Host 'Press Enter to close'
"""


def launch_windows_update(current, target, command, refresh=True):
    """Open the update window (its own console, so it outlives this process). False when it cannot start."""
    import base64
    script = windows_update_script(current, target, command, refresh)
    encoded = base64.b64encode(script.encode('utf-16-le')).decode('ascii')
    try:
        subprocess.Popen(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-EncodedCommand', encoded],
                         creationflags=getattr(subprocess, 'CREATE_NEW_CONSOLE', 0x10), close_fds=True)
    except OSError:
        return False
    return True


def update(engine, args):
    """manuwright update [--check] [--auto] [--to X.Y.Z] [--no-agents]"""
    current, api = engine_api(engine)
    auto = '--auto' in args
    if (engine / '.git').exists():
        if not auto:
            print('manuwright: running from a source checkout (Track A); update with git pull.')
        return 0 if auto else 1
    state = load('state.json', {})
    if auto and os.environ.get('MANUWRIGHT_NO_UPDATE_CHECK'):
        return 0
    if auto and state.get('last_check'):
        last = datetime.fromisoformat(state['last_check'])
        if datetime.now(timezone.utc) - last < timedelta(days=1):
            return 0
    if '--to' in args and args.index('--to') + 1 >= len(args):
        print('manuwright update: --to needs a version (X.Y.Z)', file=sys.stderr)
        return 2
    target = args[args.index('--to') + 1].removeprefix('v') if '--to' in args else latest_release()
    if '--to' in args and not re.fullmatch(r'\d+\.\d+\.\d+', target or ''):
        print(f'manuwright update: --to needs a version such as 1.10.14, not {target!r}', file=sys.stderr)
        return 2
    save('state.json', {**state, 'last_check': datetime.now(timezone.utc).isoformat(), 'latest': target})
    if not target:
        print('manuwright: no release found (offline or no tags yet).', file=sys.stderr if auto else sys.stdout)
        return 0 if auto else 1
    target = target.lstrip('v')
    newer = api.version_tuple(target) > api.version_tuple(current)
    if '--check' in args or (not newer and '--to' not in args):
        print(f'ManuWright {current}; latest {target}' + ('' if newer else ' (up to date)'))
        return 0
    manifests = known_projects()
    if auto:
        if not load('config.json', {}).get('auto_update'):
            print(f'ManuWright {target} available: run `manuwright update`.')
            return 0
        blockers = auto_blockers(api, current, target, manifests)
        if blockers:
            print(f'ManuWright {target} available, not auto-applied:\n  - ' + '\n  - '.join(blockers)
                  + '\n  Run `manuwright update` when ready.')
            return 0
    stale = fresh_reviews(api, manifests)
    for path in stale:
        print(f'note: {path} review/signoff will need re-review after this update.')
    command = install_command(target)
    if on_windows() and command[0] == 'uv':
        # uv deletes the tool environment before reinstalling, and Windows cannot replace a running
        # manuwright.exe: installing from this process left a half-removed install. A separate PowerShell
        # window waits until no manuwright process is running, then installs and refreshes everything.
        refresh = '--no-agents' not in args
        line = windows_update_line(command, refresh)
        if auto:  # never pop a window from a session hook
            print(f'ManuWright {target} available: run `manuwright update`.')
            return 0
        if launch_windows_update(current, target, command, refresh):
            print(f'ManuWright {current} -> {target}: a PowerShell window opened. It waits for ManuWright to close, '
                  'installs the new version' + (', then refreshes the agent adapters and the agent rules of your papers'
                                                if refresh else ' (no refresh: --no-agents)') + '; '
                  'follow it there. If no window appeared, close agent sessions (Claude Code, Codex, ...) and paste '
                  f'this line into a new PowerShell window:\n  {line}')
        else:
            print(f'ManuWright {current} -> {target}: Windows cannot replace ManuWright while it is running.\n'
                  'Close agent sessions (Claude Code, Codex, ...) and paste this line into a new PowerShell window '
                  f'(it installs, then refreshes the agent adapters and your papers\' agent rules):\n  {line}')
        return 0
    log = home() / 'update.log'
    home().mkdir(parents=True, exist_ok=True)
    if '--background' in args:  # session hooks have short timeouts; never kill an install midway
        handle = log.open('a', encoding='utf-8')
        handle.write(f'{datetime.now(timezone.utc).isoformat()} {current} -> {target} started (auto, background)\n')
        handle.flush()
        subprocess.Popen(command, stdout=handle, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         start_new_session=True)
        print(f'ManuWright {current} -> {target}: auto-update running in the background '
              f'(log: {log}). New sessions use it; then run `manuwright agents update`.')
        return 0
    print('running: ' + ' '.join(command))
    code = subprocess.call(command)
    if code != 0 and command[-1] == f'manuwright=={target}':
        # PyPI's package index can lag its JSON API for minutes after a release: the same version from its git tag
        command = command[:-1] + [f'git+{REPO_URL}@v{target}']
        print('PyPI did not serve it yet; the same release from its git tag: ' + ' '.join(command))
        code = subprocess.call(command)
    with log.open('a', encoding='utf-8') as handle:
        handle.write(f'{datetime.now(timezone.utc).isoformat()} {current} -> {target} exit={code}'
                     f'{" auto" if auto else ""}\n')
    if code != 0:
        return code
    print(f'ManuWright {current} -> {target}. Roll back: manuwright update --to {current}')
    if '--no-agents' in args:
        print('Agent adapters and paper agent rules not refreshed (--no-agents): run `manuwright agents update` '
              'and `manuwright init --refresh-rules --all --auto`.')
        return 0
    # Run the newly installed CLI, not this process: its code (and even its Python) is the old one.
    print('Refreshing the agent adapters: manuwright agents update', flush=True)
    if subprocess.call([shutil.which('manuwright') or 'manuwright', 'agents', 'update']):
        print('Agent refresh reported a problem above; fix it and run `manuwright agents update` again.')
    if known_projects():
        # Automatic: only unedited earlier manuwright copies are replaced (.bak kept); a file the author wrote
        # or edited is reported, never replaced. Run through the new CLI, which carries the new rules.
        print('Updating the agent rules of your paper folders: manuwright init --refresh-rules --all --auto', flush=True)
        if subprocess.call([shutil.which('manuwright') or 'manuwright', 'init', '--refresh-rules', '--all', '--auto']):
            print('The paper rule refresh reported a problem above; run `manuwright init --refresh-rules --all --auto` again.')
    print('Paper folders you open later in Claude Code or Codex also update their agent rules themselves.')
    return 0


REVIEW_AGENTS = ('claude', 'codex', 'opencode', 'muse', 'agy')
CONFIG_KEYS = {  # key -> (path in config.json, kind)
    'auto-update': (('auto_update',), 'onoff'),
    'writing-mode': (('writing_mode',), ('academic', 'strict', 'off')),
    'library-sync': (('library_sync',), ('auto', 'ask', 'off')),
    'main-model': (('main_model',), 'text'),
    'review.reviewers': (('review', 'reviewers'), 'list'),
    'review.openrouter-models': (('review', 'openrouter_models'), 'list'),
    **{f'review.{a}-model': (('review', f'{a}_model'), 'text') for a in REVIEW_AGENTS},
    # Saved default DOCX style; a project.json "docx" block overrides it per paper/journal.
    'docx.font': (('docx', 'font'), 'text'),
    **{f'docx.{k.replace("_", "-")}': (('docx', k), 'number')
       for k in ('size', 'heading_size', 'subheading_size', 'line_spacing', 'margin_inches')},
    'docx.line-numbers': (('docx', 'line_numbers'), ('continuous', 'page', 'off')),
    'docx.page-numbers': (('docx', 'page_numbers'), ('center', 'right', 'off')),
}
CONFIG_USAGE = ('usage: manuwright config [set <key> <value> | unset <key>]\n  keys: '
                + ', '.join(CONFIG_KEYS) + '\n  lists are comma-separated; reviewers are agent[:model] '
                '(openrouter:<id>, claude, codex, opencode, muse, agy)\n  docx.* is your default Word style; '
                'a project.json "docx" block overrides it for one paper')


def apply_setting(data, key, value):
    """Set (value) or clear (None) one CONFIG_KEYS entry in data. False if the value is invalid."""
    path, kind = CONFIG_KEYS[key]
    parent = data
    for part in path[:-1]:
        parent = parent.setdefault(part, {})
    if value is None:
        parent.pop(path[-1], None)
        return True
    if ((kind == 'onoff' and value not in {'on', 'off'}) or (isinstance(kind, tuple) and value not in kind)
            or (kind == 'number' and not (re.fullmatch(r'\d+(\.\d+)?', value) and float(value) > 0))):
        return False
    parent[path[-1]] = (value == 'on' if kind == 'onoff' else
                        [v.strip() for v in value.split(',') if v.strip()] if kind == 'list' else
                        float(value) if kind == 'number' else value)
    return True


def show_setting(data, key):
    value = data
    for part in CONFIG_KEYS[key][0]:
        value = value.get(part) if isinstance(value, dict) else None
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'on' if value else 'off'
    if isinstance(value, list):
        return ','.join(value)
    return f'{value:g}' if isinstance(value, float) else str(value)


def config(args):
    """manuwright config [set <key> <value> | unset <key>]"""
    data = load('config.json', {})
    if args[:1] in (['set'], ['unset']) and len(args) >= 2 and args[1] in CONFIG_KEYS:
        if (len(args) != (2 if args[0] == 'unset' else 3)
                or not apply_setting(data, args[1], None if args[0] == 'unset' else args[2])):
            print(CONFIG_USAGE, file=sys.stderr)
            return 2
        save('config.json', data)
    elif args:
        print(CONFIG_USAGE, file=sys.stderr)
        return 2
    print(json.dumps({'home': str(home()), **data, 'projects': [str(p) for p in known_projects()]},
                     indent=2, ensure_ascii=False))
    return 0


SETUP_HELP = {
    'main-model': 'model that writes your manuscripts (reviewers using it are flagged)',
    'review.reviewers': 'default reviewers, comma-separated: claude, codex, opencode, muse, agy, openrouter[:model]',
    'review.openrouter-models': 'OpenRouter models for a bare "openrouter" reviewer, comma-separated',
    'docx.font': 'Word font', 'docx.size': 'body text size (pt)', 'docx.heading-size': 'section heading size (pt)',
    'docx.subheading-size': 'subheading size (pt)', 'docx.line-spacing': 'line spacing (2 = double)',
    'docx.margin-inches': 'page margins (inches)', 'docx.line-numbers': 'line numbers: continuous, page, off',
    'docx.page-numbers': 'page numbers: center, right, off',
    'auto-update': 'install patch updates automatically: on/off',
    'writing-mode': 'academic writing mode: academic (cards + findings after each edit), strict (also blocks), off',
}


KEY_SAVED = []  # set when this run of setup stored a key


def models_masked_input(prompt):
    from manuwright import models
    return models.masked_input(prompt)


def openrouter_key_step(secret, ask=input):
    """Make sure OpenRouter reviewers have a key: environment, saved key, or ask (hidden input)."""
    from manuwright import models
    if os.environ.get('OPENROUTER_API_KEY'):
        print('  OpenRouter key: using the OPENROUTER_API_KEY environment variable.')
        return
    secrets = load('secrets.json', {})
    secrets = secrets if isinstance(secrets, dict) else {}
    saved = secrets.get('openrouter_api_key')
    hint = f' (saved: ...{saved[-4:]}; Enter keeps it)' if saved else ' (Enter to skip)'
    print('  Paste the key, or copy it and just press Enter to read it from the clipboard.')
    key = secret(f'  OpenRouter API key, from https://openrouter.ai/keys{hint}: ').strip()
    clipped = '' if key else models.clipboard_key()
    if clipped and clipped != saved:
        answer = ask(f'  Use the key on the clipboard, {models.mask(clipped)}? [Y/n]: ').strip().lower()
        key = clipped if answer in ('', 'y', 'yes') else ''
    if not key:
        if not saved:
            print('  No key: OpenRouter reviewers will be skipped until you set one (run setup again).')
        return
    print(f'  Received key {models.mask(key)}. Checking it with OpenRouter...')
    works = models.key_works(key)
    if works is False:
        print('  OpenRouter rejected this key; it was not saved.')
        return
    secrets['openrouter_api_key'] = key
    home().mkdir(parents=True, exist_ok=True)
    path, staged = home() / 'secrets.json', home() / '.secrets.json.new'
    staged.unlink(missing_ok=True)
    fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)  # owner-only from the first byte
    with os.fdopen(fd, 'w', encoding='utf-8') as handle:
        json.dump(secrets, handle)
    os.replace(staged, path)  # never a moment where the key sits in a wider-readable file
    KEY_SAVED.append(True)
    print('  Key saved to ' + str(home() / 'secrets.json') + (' (checked with OpenRouter).' if works else
          ' (could not reach OpenRouter to check it).'))


def setup(args, ask=input, secret=None):
    """manuwright setup: one interactive pass over models, reviewers, Word style, updates and Obsidian."""
    if not sys.stdin.isatty() and ask is input:
        print('manuwright setup is interactive; run it in a terminal, or use: manuwright config set <key> <value>',
              file=sys.stderr)
        return 2
    data = load('config.json', {})
    print('manuwright setup. Enter keeps the value in [brackets]; "-" clears it (engine default).\n')

    def prompt(key):
        while True:
            answer = ask(f'{SETUP_HELP.get(key, key)}\n  {key} [{show_setting(data, key)}]: ').strip()
            if not answer or apply_setting(data, key, None if answer == '-' else answer):
                return
            print('  not valid here; try again.')

    KEY_SAVED.clear()
    if secret is None:
        secret = models_masked_input if ask is input else ask
    try:
        return _setup_steps(data, prompt, ask, secret, custom='--custom' in args)
    except (EOFError, KeyboardInterrupt):
        print('\nSetup stopped; settings not saved' + (' (the OpenRouter key you entered was saved).' if KEY_SAVED else '.'))
        return 1


def main_model_step(data, ask, models):
    """Numbered main-model choice (terminals without the arrow menu, e.g. Windows): a number picks a
    listed model, any other text is a model id, Enter keeps, "-" clears."""
    options = models.writer_options(data.get('main_model'))
    print(SETUP_HELP['main-model'])
    for i, (value, label) in enumerate(options, 1):
        print(f"   {i}. {label}{'  (current)' if value == data.get('main_model') else ''}")
    while True:
        answer = ask(f"  main-model: number or model id [{show_setting(data, 'main-model')}]: ").strip()
        if not answer:
            return
        if answer.isdigit():
            if 1 <= int(answer) <= len(options):
                data['main_model'] = options[int(answer) - 1][0]
                return
        elif answer in models.AGENTS:
            print(f'  {answer} is an agent, not a model: pick the model you write with by number.')
            continue
        elif apply_setting(data, 'main-model', None if answer == '-' else answer):
            return
        print('  not valid here; try again.')


def agent_model_step(data, agent, ask, models):
    """Which model an agent reviewer runs: the models found for that CLI, its own default, or a typed id."""
    review = data.setdefault('review', {})
    key = f'{agent}_model'
    found, source = models.agent_models(agent)
    current = review.get(key) or ''
    options = ([('', f"{agent}'s own default model")] + found
               + ([(current, f'{current}  (current)')] if current and current not in dict(found) else [])
               + [('?', 'other: type a model id')])
    label = models.AGENT_LABELS[agent].split(' (')[0]
    choice = models.select_one(f'{label} reviewer model ({source})', options, current, ask)
    if choice == '?':
        choice = ask(f'  {agent} model id (as `{agent} --model` takes it; Enter keeps): ').strip() or None
    if choice is None:
        return
    if choice:
        review[key] = choice
    else:
        review.pop(key, None)


def auto_reviewer_step(data, ask, secret, models):
    """Main model and reviewers without menus: Claude writes; the recommended reviewers are set."""
    review = data.setdefault('review', {})
    if not data.get('main_model'):
        data['main_model'] = models.WRITERS[0]
    found = models.installed_agents()
    known = models.opencode_models() if shutil.which('opencode') else set()
    reviewers, openrouter = models.auto_reviewers(found, known, data['main_model'])
    proposed = reviewers + (['openrouter'] if openrouter else [])
    current = review.get('reviewers', [])
    print(f"  main model: {data['main_model']}")
    print('  recommended reviewers: ' + ', '.join(reviewers + openrouter))
    if openrouter:
        prices = models.openrouter_prices()
        cost = sum(models.review_cost(prices[m]) for m in openrouter if m in prices)
        print('    on OpenRouter (pay per use' + (f', about ${cost:.2f} a review' if cost else '') + '): '
              + ', '.join(openrouter))
        for warning in models.check(openrouter, set(prices)):
            print(warning + ' Run `manuwright update` for a newer list, or `manuwright setup --custom`.')
    if not proposed:
        return
    # Reviewers receive the whole draft, so nothing is saved without a yes. An empty list that was saved
    # on purpose is an opt-out: it stays unless the author types y.
    print('  The reviewers read the whole draft: each agent sends it to its own provider on your plan'
          + (', and OpenRouter sends it to the listed models' if openrouter else '') + '.')
    if 'reviewers' in review and current == proposed and review.get('openrouter_models', []) == openrouter:
        return
    if 'reviewers' in review and not current:
        print('  your reviewers now: none (you turned review off)')
        if ask('  Turn on the recommended reviewers? [y/N]: ').strip().lower() not in ('y', 'yes'):
            return
    else:
        if current:
            print(f"  your reviewers now: {', '.join(current)}")
        question = '  Use the recommended reviewers instead? [Y/n]: ' if current else '  Use these reviewers? [Y/n]: '
        if ask(question).strip().lower() in ('n', 'no'):
            if 'reviewers' not in review:
                review['reviewers'] = []  # remembered as a choice, so the next setup asks again rather than assumes
            return
    review['reviewers'] = proposed
    if openrouter:
        review['openrouter_models'] = openrouter
        openrouter_key_step(secret, ask)
    else:
        review.pop('openrouter_models', None)
    print('  (`manuwright setup --custom` picks the models and reviewers yourself)')


def _setup_steps(data, prompt, ask, secret, custom=False):
    try:
        from manuwright import models
    except ImportError:  # lifecycle loaded from an engine folder (see agents())
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from manuwright import models
    print('1. Models and reviewers')
    if not custom:
        auto_reviewer_step(data, ask, secret, models)
        return _setup_rest(data, prompt, ask)
    review = data.setdefault('review', {})
    current = [r.strip() for r in review.get('reviewers', [])]
    local = [r for r in current if r.split(':')[0] in models.AGENTS]
    menu = models.can_menu() and ask is input
    found = models.installed_agents()
    missing = [a for a in models.AGENTS if a not in found]
    if menu:
        main = data.get('main_model')
        print('Reviewers read the finished draft in the independent review step (critical review). '
              'Pick 3-5 that differ from the model you write with.')
        picked = models.pick('Main model: the model you WRITE with (not a reviewer; a reviewer on it is flagged)',
                             models.writer_options(main) + [('', 'other: type a model id')], {main}, single=True)
        if picked == ['']:
            prompt('main-model')
        elif picked:
            data['main_model'] = picked[0]
    else:
        main_model_step(data, ask, models)
    print('Agent reviewers run on the plan you are signed in with (no API cost). Found on this computer: '
          + (', '.join(models.AGENT_LABELS[a].split(' (')[0] for a in found) or 'none')
          + (f"; not found: {', '.join(missing)} (install one, then run setup again)" if missing else '') + '.')
    if menu and found:
        picked = models.pick('Agent reviewers found on this computer',
                             [(a, models.AGENT_LABELS[a]) for a in found], set(local))
        if picked is not None:
            local = picked + [a for a in local if a.split(':')[0] not in found]
    elif found:
        answer = ask(f"  agent reviewers, comma-separated ({', '.join(found)}; empty keeps, - none) "
                     f"[{','.join(local) or 'none'}]: ").strip()
        if answer:
            local = [] if answer == '-' else [a.strip() for a in answer.split(',') if a.strip()]
            for agent in local:
                if agent.split(':')[0] not in found:
                    print(f'  note: {agent} is not installed on this computer; it is kept, but its reviews will '
                          'fail until it is.')
    for agent in [a for a in local if a in found]:
        agent_model_step(data, agent, ask, models)
    print('Checking the current OpenRouter and opencode model lists...')
    prices = models.openrouter_prices()
    openrouter = models.choose('OpenRouter', models.OPENROUTER_SETS, review.get('openrouter_models', [])
                               if 'openrouter' in current else [], set(prices), prices, ask)
    if openrouter is None:
        openrouter = review.get('openrouter_models', []) if 'openrouter' in current else []
    if openrouter:
        openrouter_key_step(secret, ask)
    opencode_now = [r.split(':', 1)[1] for r in current if r.startswith('opencode:')]
    opencode = models.choose('opencode', models.OPENCODE_SETS, opencode_now, models.opencode_models(), None, ask)
    if opencode is None:
        opencode = opencode_now
    if openrouter:
        review['openrouter_models'] = openrouter
    review['reviewers'] = local + (['openrouter'] if openrouter else []) + [f'opencode:{m}' for m in opencode]
    print(f"  reviewers: {', '.join(review['reviewers']) or 'none'}")
    return _setup_rest(data, prompt, ask)


def journal_tool():
    """scripts/journal_fit.py of this engine (installed wheel or checkout)."""
    here = Path(__file__).resolve().parent
    scripts = here / 'scripts' if (here / 'scripts').is_dir() else here.parent / 'scripts'
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    spec = importlib.util.spec_from_file_location('journal_fit', scripts / 'journal_fit.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def journal_list_step(ask):
    """Offer to build the journal list (`journal suggest --mine`) once; Enter skips."""
    try:
        tool = journal_tool()
        if tool.list_path().is_file():
            return
    except Exception:
        return
    print('\n3. Journal list (optional): the journals of your field in the top half of their category, for '
          '`manuwright journal suggest --mine`. Built on this computer from the SCIE ranking table (about a minute).')
    answer = ask(f"  field: Enter = detect from your papers' references; or {', '.join(tool.PRESETS)}; or JCR "
                 "categories separated by ';' (`manuwright journal list --categories`); - skips: ").strip()
    if answer == '-':
        print('  skipped; later: manuwright journal list --build')
        return
    if not answer:
        settings = {'auto': True}
    elif answer in tool.PRESETS:
        settings = {**tool.PRESETS[answer], 'label': answer}
    else:
        settings = {'rules': [c.strip() for c in answer.split(';') if c.strip()]}
    def consent(n_pmids, n_papers):
        return ask(f'  Look up the journals of {n_pmids} reference PMIDs from {n_papers} registered paper(s) at NCBI '
                   'PubMed to detect your field? Only the PMID numbers are sent. [Y/n]: ').strip().lower() not in ('n', 'no')
    try:
        count, message = tool.journal_list.build(settings, target_ta=tool.STYLE_TA, confirm=consent)
    except (OSError, ValueError) as exc:
        count, message = 0, f'could not reach the ranking site ({exc}); later: manuwright journal list --build'
    print('  ' + message)


def _setup_rest(data, prompt, ask):
    print('\n2. Updates')
    if 'auto_update' in data:
        prompt('auto-update')
    else:  # first setup: recommend on; Enter accepts
        while True:
            answer = ask(f"{SETUP_HELP['auto-update']} (recommended: on; on Windows it announces new releases "
                         "and `manuwright update` installs them)\n  auto-update [on]: ").strip().lower()
            if answer in ('', 'on', 'off'):
                data['auto_update'] = answer != 'off'
                break
            print('  not valid here; try again.')
    save('config.json', data)
    print(f'\nSaved to {home() / "config.json"}.')
    journal_list_step(ask)
    print('\n4. Obsidian reference library (optional, recommended)')
    print('Word style and reference format belong to each paper: run `manuwright target` inside a paper folder.')
    try:
        from manuwright import obsidian
    except ImportError:  # lifecycle loaded from an engine folder (see agents())
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from manuwright import obsidian
    obsidian.offer_connect()
    return 0

# --- per-paper settings -----------------------------------------------------

DOCX_DEFAULT_TEXT = 'Times New Roman 10 pt, double spacing, 1-inch margins, line numbers, page numbers centred'
FONTS = ['Times New Roman', 'Arial', 'Calibri', 'Cambria', 'Helvetica']


def find_manifest(args):
    if '--project' in args:
        index = args.index('--project') + 1
        return Path(args[index]).resolve() if index < len(args) else None
    return engine_paths().manifest(Path.cwd())  # one rule for the governing manifest, project.<paper>.json too


def engine_paths():
    """The engine's harness.paths (installed: manuwright/harness, checkout: harness/), never a paper's own copy."""
    here = Path(__file__).resolve().parent
    engine_api(here if (here / 'scripts').is_dir() else here.parent)
    from harness import paths
    return paths


def target(engine, args, ask=input):
    """manuwright target [--project PATH]: this paper's target journal and Word style, saved in its project.json."""
    from manuwright import models
    path = find_manifest(args)
    if not path or not path.is_file():
        print('manuwright target: no project.json here or above; run it inside a paper folder '
              '(manuwright init <folder> creates one) or pass --project PATH.', file=sys.stderr)
        return 2
    if '--journal' in args:  # without questions (an AI agent, a script): the journal only
        spec = importlib.util.spec_from_file_location('journal_styles', engine / 'scripts' / 'journal_styles.py')
        styles = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(styles)
        index = args.index('--journal') + 1
        name = args[index] if index < len(args) else ''
        by_label = {v['label'].casefold(): k for k, v in styles.STYLES.items()}  # "The Spine Journal" -> spine-j
        name = by_label.get(name.strip().casefold(), name)
        if name != 'none' and name not in styles.STYLES:
            print(f'manuwright target: unknown journal {name!r}. Known: '
                  + ', '.join(f"{k} ({v['label']})" for k, v in styles.STYLES.items()) + ', or none', file=sys.stderr)
            return 2
        config = json.loads(path.read_text(encoding='utf-8'))
        if name == 'none':
            config.pop('journal', None)
        else:
            config['journal'] = name
        path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print(f'Target journal: {styles.STYLES[name]["label"] if name != "none" else "none"} (saved in {path}). '
              'The Word style stays as it is; `manuwright target` in a terminal changes it.')
        return 0
    if not sys.stdin.isatty() and ask is input:
        print('manuwright target asks questions; run it in a terminal, set the journal with '
              '`manuwright target --journal <id>`, or edit "journal" and "docx" in '
              f'{path}', file=sys.stderr)
        return 2
    config = json.loads(path.read_text(encoding='utf-8'))
    before = json.dumps(config, sort_keys=True)
    spec = importlib.util.spec_from_file_location('journal_styles', engine / 'scripts' / 'journal_styles.py')
    styles = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(styles)
    print(f'Settings for this paper only ({path})\n')
    try:
        journal = models.select_one(
            '1. Target journal: reference list format and in-text markers',
            [(name, f"{style['label']}  ({name})") for name, style in styles.STYLES.items()]
            + [('', 'None: keep the registered citation strings, numbered [1]')], config.get('journal', ''), ask)
        if journal is not None:
            if journal:
                config['journal'] = journal
            else:
                config.pop('journal', None)
        docx = dict(config.get('docx', {}))
        now = ', '.join(f'{k}={v}' for k, v in docx.items()) or f'default ({DOCX_DEFAULT_TEXT})'
        from manuwright import library
        saved = library.docx_styles()
        label = lambda key: styles.STYLES[key]['label'] if key in styles.STYLES else key
        target_journal = config.get('journal')
        ranked = sorted(saved.items(), key=lambda item: (
            0 if item[1]['journal'] and item[1]['journal'] == target_journal else
            1 if item[1]['for'] in ('team', 'personal') else 2, item[0]))
        matching = [n for n, s in ranked if s['journal'] and s['journal'] == target_journal]
        if matching:
            print(f"  You have a saved Word style for {label(target_journal)}: {matching[0]} (listed first).")
        action = models.select_one(f'2. Word style for this paper (now: {now})',
                                   [('keep', 'Keep as it is'), ('default', f'Default: {DOCX_DEFAULT_TEXT}')]
                                   + [(f'lib:{n}', library.describe_style(n, s, label)
                                       + ('   <- suggested for this journal' if n in matching else ''))
                                      for n, s in ranked]
                                   + [('custom', "Set this paper's own style")], 'keep', ask)
        if action == 'default':
            docx = {}
        elif action and action.startswith('lib:'):
            docx = library.apply_docx_style(action[4:], path.parent)
        elif action == 'custom':
            docx = {k: v for k, v in docx.items() if k != 'reference'}  # own style replaces a template
            font = models.select_one('Font', [(f, f) for f in FONTS] + [('other', 'other: type a font name')],
                                     docx.get('font', 'Times New Roman'), ask)
            if font == 'other':
                font = ask('  Font name: ').strip() or None
            choices = [
                ('size', 'Body text size (pt)', [(10, '10'), (11, '11'), (12, '12')], 10),
                ('line_spacing', 'Line spacing', [(1.0, 'single'), (1.5, '1.5'), (2.0, 'double')], 2.0),
                ('margin_inches', 'Margins', [(1.0, '1 inch (2.54 cm)'), (0.79, '2 cm'), (1.18, '3 cm')], 1.0),
                ('line_numbers', 'Line numbers', [('continuous', 'continuous'), ('page', 'restart each page'),
                                                  ('off', 'off')], 'continuous'),
                ('page_numbers', 'Page numbers', [('center', 'bottom centre'), ('right', 'bottom right'),
                                                  ('off', 'off')], 'center'),
            ]
            if font:
                docx['font'] = font
            for key, title, options, default in choices:
                value = models.select_one(title, options, docx.get(key, default), ask)
                if value is not None:
                    docx[key] = value
            where = models.select_one('Save this style to your library?',
                                      ([('journal', f'Yes, for {label(target_journal)} papers')] if target_journal else [])
                                      + [('team', 'Yes, as a team style'), ('personal', 'Yes, as my style'),
                                         ('no', 'No')], 'no', ask)
            if where in ('journal', 'team', 'personal'):
                default = target_journal if where == 'journal' else where
                name = ask(f'  Name [{default}]: ').strip() or default
                try:
                    saved_name = library.save_docx_style(name, docx, scope=where,
                                                         journal=target_journal if where == 'journal' else None)
                    print(f'  saved as "{saved_name}"')
                except ValueError as exc:
                    print(f'  not saved: {exc}')
        if docx:
            config['docx'] = docx
        else:
            config.pop('docx', None)
    except (EOFError, KeyboardInterrupt):
        print('\nStopped; project.json unchanged.')
        return 1
    if json.dumps(config, sort_keys=True) == before:
        print('\nNothing changed.')
        return 0
    path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f"\nSaved to {path}: journal={config.get('journal', 'none')}, "
          f"Word style={config.get('docx', 'default')}.\n"
          'project.json is part of the review record: reviews or sign-off made before this change are now stale; '
          'run `manuwright verify` and renew them before the submission build.')
    return 0


project = target  # earlier name, kept working


# --- init / rules -----------------------------------------------------------

ANALYSIS_PLAN = """# Analysis Plan

## Research Question

## Study Population

## Variable Definitions

## Statistical Methods

## Significance and Multiple Comparisons

## Missing Data

- [ ] 사용자 승인 완료
"""


BOOTSTRAP_FILES = ('AGENTS.md', 'CLAUDE.md')
RETIRED_FILES = ('GEMINI.md',)  # Antigravity reads AGENTS.md; an unedited copy is removed, an edited one kept


def _rule_hash(data):
    """sha256 of a rule file's text with LF line endings and no BOM; None when it is not UTF-8."""
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return None
    return hashlib.sha256(text.lstrip('\ufeff').replace('\r\n', '\n').encode('utf-8')).hexdigest()


def known_bootstraps(engine):
    """Hashes of every agent_bootstrap.md manuwright has shipped, oldest first (docs/agent_bootstrap.sha256)."""
    try:
        lines = (engine / 'docs' / 'agent_bootstrap.sha256').read_text(encoding='utf-8').splitlines()
    except OSError:
        lines = []
    known = [line.strip() for line in lines if re.fullmatch(r'[0-9a-f]{64}', line.strip())]
    current = _rule_hash((engine / 'docs' / 'agent_bootstrap.md').read_bytes())
    return known if current in known else known + [current]


def is_template_checkout(root):
    """A clone of the engine template: CLAUDE.md imports WORKFLOW.md. Its rule files are never refreshed."""
    return any('@WORKFLOW.md' in (root / n).read_text(encoding='utf-8', errors='replace')
               for n in BOOTSTRAP_FILES if (root / n).is_file() and not (root / n).is_symlink())


def rule_status(engine, root):
    """{rule file: 'current' | 'outdated' | 'missing' | 'yours' | 'link', plus 'retired'}. Only an exact copy of
    a version manuwright shipped is 'outdated' (safe to replace); an edited copy, a file the author wrote, a file
    that is not UTF-8 or one written by a newer engine than this one is 'yours'. A retired file (GEMINI.md) is
    listed as 'retired' only when it is such an exact copy and AGENTS.md is there to take its place."""
    known = known_bootstraps(engine)
    status = {}
    for name in BOOTSTRAP_FILES:
        path = root / name
        if path.is_symlink():  # never read through a link; refresh leaves it alone
            status[name] = 'link'
            continue
        if not path.is_file():
            status[name] = 'missing'
            continue
        digest = _rule_hash(path.read_bytes())
        status[name] = 'current' if digest == known[-1] else 'outdated' if digest in known else 'yours'
    agents = root / 'AGENTS.md'
    for name in RETIRED_FILES:
        path = root / name
        if (agents.is_file() and not agents.is_symlink() and path.is_file() and not path.is_symlink()
                and _rule_hash(path.read_bytes()) in known):
            status[name] = 'retired'
    return status


def _backup(path):
    """Copy the file's bytes to name.bak; an earlier, different .bak is kept under a dated name; never a link."""
    from manuwright.cli import ENGINE
    if str(ENGINE) not in sys.path:  # installed: the engine (and harness/) lives inside the manuwright package
        sys.path.insert(0, str(ENGINE))
    from harness import paths
    paths.keep_backup(path)


def pin_problem(engine, root):
    """The paper's engine pin (project.json "engine") when this engine does not satisfy it, else None."""
    try:
        spec = json.loads((root / 'project.json').read_text(encoding='utf-8')).get('engine')
        if not spec:
            return None
        engine_version, project_api = engine_api(engine)
        return project_api.engine_problem(spec, engine_version)
    except Exception:
        return None


def refresh_files(engine, root, auto=False):
    """Update the paper's rule files; returns (changed, kept, reason). auto (update, session start): only exact
    copies of an earlier manuwright version are replaced, missing files are not recreated, and a paper pinned
    to another engine version is left alone. Without auto (the author's command) every differing file is
    replaced and missing ones are written. Replaced files keep a .bak copy."""
    if is_template_checkout(root):
        return [], [], 'this folder is a template checkout; update it with `git pull` instead'
    pinned = pin_problem(engine, root) if auto else None
    if pinned:
        return [], [], pinned
    bootstrap = (engine / 'docs' / 'agent_bootstrap.md').read_text(encoding='utf-8')
    changed, kept = [], []
    for name, state in rule_status(engine, root).items():
        if state in ('current', 'link') or (auto and state == 'missing'):
            continue  # a link is never followed (it could lead outside the paper)
        if auto and state == 'yours':
            kept.append(name)
            continue
        target = root / name
        if state == 'retired':  # an exact copy manuwright wrote, so nothing of the author's is lost
            try:
                target.unlink()
            except OSError:  # locked (Windows): try again next time, still report the other files
                continue
            changed.append(f'removed {name}')
            continue
        if target.is_symlink():  # writing through a link would replace a file outside the paper
            kept.append(name)
            continue
        if target.exists():
            _backup(target)
        target.write_text(bootstrap, encoding='utf-8')
        changed.append(name)
    return changed, kept, None


def rule_changes(changed):
    """'updated AGENTS.md (previous copy saved as .bak), removed GEMINI.md (an unedited ManuWright copy; agents
    read AGENTS.md)' for the names refresh_files returns."""
    updated = [c for c in changed if not c.startswith('removed ')]
    removed = [c[len('removed '):] for c in changed if c.startswith('removed ')]
    parts = [f"updated {', '.join(updated)} (previous {'copy' if len(updated) == 1 else 'copies'} saved as .bak)"] if updated else []
    if removed:
        parts.append(f"removed {', '.join(removed)} (an unedited ManuWright copy; agents read AGENTS.md)")
    return ', '.join(parts)


def refresh_rules(engine, root, auto=False):
    """Bring an existing paper's agent rule files up to this engine version (old copies kept as .bak)."""
    changed, kept, reason = refresh_files(engine, root, auto)
    if reason:
        print(f'kept the agent rules: {reason}.')
        return 0
    print(f"Agent rules {rule_changes(changed) if changed else 'current'}."
          ' Nothing else in the paper was changed.'
          + (f" Kept {', '.join(kept)}: you wrote or edited {'it' if len(kept) == 1 else 'them'}, so "
             f"{'it was' if len(kept) == 1 else 'they were'} not replaced; `manuwright init --refresh-rules` "
             f"in that folder replaces {'it' if len(kept) == 1 else 'them'} (with a .bak copy)." if kept else ''))
    return 0


def stale_papers(engine):
    """Registered papers holding an unedited earlier manuwright version of a rule file (what --auto refreshes).
    Template checkouts, pinned papers and files the author wrote are not counted."""
    stale = []
    for root in dict.fromkeys(m.parent for m in known_projects()):
        try:
            if is_template_checkout(root) or pin_problem(engine, root):
                continue
            if {'outdated', 'retired'} & set(rule_status(engine, root).values()):
                stale.append(root)
        except OSError:
            continue
    return stale


def refresh_all(engine, auto=False):
    """`manuwright init --refresh-rules --all [--auto]`: refresh every registered paper folder."""
    roots = list(dict.fromkeys(m.parent for m in known_projects()))
    if not roots:
        print('No registered paper folders yet (a paper registers when `manuwright verify` runs in it). '
              'Run `manuwright init --refresh-rules` inside a paper folder instead.')
        return 0
    for root in roots:
        print(f'{root}: ', end='', flush=True)
        try:
            refresh_rules(engine, root, auto=auto)
        except OSError as exc:  # one unreadable folder must not stop the others
            print(f'skipped ({exc}).')
    return 0


EVIDENCE_STARTER = """# Evidence

<!-- One entry per source; cite it in drafts as [EVID:<Evidence ID>]. `manuwright search "<query>"` and
`manuwright search doi <doi>` print ready-made entries. Example (delete it when you add your own):

### [1] Kim et al., 2020
- **Evidence ID:** kim_2020_pmid12345678
- **Citation:** Kim A, Lee B. Title of the paper. Spine J. 2020;20:100-110.
- **DOI:** 10.xxxx/xxxxx
- **PMID:** 12345678
- **Source Status:** verified            (verified | full-text-reviewed | abstract-only | todo)
- **Claim Strength:** observed           (speculative | observed | supported | strong)
- **Allowed Wording:** was associated with
- **Study Design:** retrospective cohort, n = 412
- **Main Findings:** ...
-->
"""


PAPER_GITIGNORE = """# manuwright: copyright-protected or private material stays on this computer
*.bak
knowledge/pdf/
Style/PDF/
Style/profile/
**/Style/profile/
# the author profile (names, e-mail, ORCID, grant numbers) and private style anchors from the personal library
profile/
Style/own/
Style/landmark/
Style/target_journal/
Style/pending_style_rules.md
# patient-level data never goes to a repository (results/*.csv summaries are tracked)
data/**/*.csv
data/**/*.tsv
data/**/*.xlsx
data/**/*.xls
data/**/*.parquet
data/**/*.sav
data/**/*.dta
data/**/*.rds
data/**/*.sas7bdat
# secrets and local environments
.env
.env.*
.venv/
"""


def system_folder(root):
    """The system folder root lies in (C:\\Windows, Program Files, /usr, ...), or None. An administrator
    PowerShell starts in C:\\Windows\\System32, so `manuwright init my-paper` there would land in it."""
    if on_windows():
        bases = [os.environ.get(k) for k in ('SystemRoot', 'windir', 'ProgramFiles', 'ProgramFiles(x86)')]
    else:
        bases = ['/usr', '/bin', '/sbin', '/etc', '/System', '/Library', '/opt/homebrew']
    target = os.path.normcase(str(root))
    for written in filter(None, bases):
        for base in dict.fromkeys(os.path.normcase(p) for p in (os.path.abspath(written), os.path.realpath(written))):
            try:  # /etc and /private/etc (macOS) alike
                if os.path.commonpath([target, base]) == base:
                    return base
            except ValueError:  # another drive
                continue
    return None


INIT_HINT = ('Make the paper in your own folder instead, for example:\n'
             + ('  cd ~\\Documents\n  manuwright init my-paper\n'
                '(or give the full path: manuwright init "$HOME\\Documents\\my-paper")'
                if os.name == 'nt' else
                '  cd ~/Documents\n  manuwright init my-paper\n'
                '(or give the full path: manuwright init ~/Documents/my-paper)'))


def init(engine, args):
    """manuwright init [folder] [--refresh-rules [--all] [--auto]]: starter paper folder; never overwrites, never
    approves. --refresh-rules updates the agent rules; --auto replaces only unedited earlier manuwright copies."""
    refresh = '--refresh-rules' in args
    auto = '--auto' in args
    if refresh and '--all' in args:
        return refresh_all(engine, auto=auto)
    args = [a for a in args if a not in ('--refresh-rules', '--all', '--auto')]
    root = Path(args[0] if args else '.').resolve()
    if (root / 'project.json').exists():
        if refresh:
            return refresh_rules(engine, root, auto=auto)
        print(f'manuwright: {root / "project.json"} already exists; nothing changed. After an update, '
              f'`manuwright init --refresh-rules` brings this paper\'s agent rules (AGENTS.md, CLAUDE.md) '
              'up to date.', file=sys.stderr)
        return 1
    if refresh:  # refreshing rules never turns a folder into a new paper
        print(f'manuwright: {root} has no project.json, so it is not a ManuWright paper folder; nothing changed. '
              'A copied template folder (its own scripts/ and CLAUDE.md) moves to the installed engine as in '
              'docs/migration_guide.md; `manuwright init` without --refresh-rules starts a new paper here.',
              file=sys.stderr)
        return 1
    system = system_folder(root)
    if system:
        why = ' (PowerShell started as administrator opens in C:\\Windows\\System32)' if on_windows() else ''
        print(f'manuwright: {root} is inside a system folder ({system}); a paper does not belong there{why}.\n'
              + INIT_HINT, file=sys.stderr)
        return 1
    try:
        return _create_paper(engine, root)
    except ValueError as exc:
        print(f'manuwright: {exc}', file=sys.stderr)
        return 1
    except OSError as exc:
        print(f'manuwright: could not create the paper folder {root}: {exc.strerror or exc}.\n' + INIT_HINT,
              file=sys.stderr)
        return 1


def _create_paper(engine, root):
    from manuwright import analysis_env
    manifest = json.loads((engine / 'docs' / 'project.example.json').read_text(encoding='utf-8'))
    bootstrap = (engine / 'docs' / 'agent_bootstrap.md').read_text(encoding='utf-8')
    manifest['paper_id'] = re.sub(r'[^a-z0-9]+', '_', root.name.lower()).strip('_') or 'paper'
    files = {
        'project.json': json.dumps(manifest, indent=2, ensure_ascii=False) + '\n',
        'drafts/draft_plan.md': (engine / 'docs' / 'draft_plan_template.md').read_text(encoding='utf-8'),
        'data/analysis_plan.md': ANALYSIS_PLAN,
        'data/requirements.txt': analysis_env.DEFAULT_REQUIREMENTS,
        'knowledge/evidence.md': EVIDENCE_STARTER,
        '.gitignore': PAPER_GITIGNORE,
        'AGENTS.md': bootstrap,
        'CLAUDE.md': bootstrap,
        'review/gates/_TEMPLATE.GATE.md': (engine / 'review' / 'gates' / '_TEMPLATE.GATE.md').read_text(encoding='utf-8'),
    }
    folders = ('data', 'drafts', 'knowledge/pdf', 'results', 'review/gates', 'output')
    from manuwright.cli import path_rules
    rules = path_rules()
    linked = [name for name in (*folders, *files) if rules.linked(root, root / name)]
    if linked:  # init would write through it, possibly outside the paper (a broken link too)
        raise ValueError(f'{linked[0]} is or passes through a link; replace it with the real folder or file, '
                         'then run init again')
    for folder in folders:
        (root / folder).mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        target = root / name
        if target.exists() or target.is_symlink():
            print(f'kept existing {name}')
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8')
        print(f'created {name}')
    from manuwright import library
    updates, copied = library.copy_into_paper(root)
    registry = root / 'Style' / 'terminology.md'
    if not registry.exists() and not rules.linked(root, registry):  # no registry in the library: the engine's
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text((engine / 'Style' / 'terminology.md').read_text(encoding='utf-8'), encoding='utf-8')
        updates['terminology'] = 'Style/terminology.md'
        print('created Style/terminology.md')
    if updates:
        manifest_path = root / 'project.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        manifest.update(updates)
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    for name in copied:
        print(f'copied {name} from your library')
    register(root / 'project.json')
    print('\nSet the target journal and this paper\'s Word style any time: cd into the folder and run '
          '`manuwright target`.')
    try:
        listed = journal_tool().my_list()
        print(f'Your journal list ({len(listed)} journals) applies to this paper: `manuwright journal suggest --mine`.'
              if listed else 'No journal list yet (optional, once for all papers): '
              '`manuwright journal list --build` (detects your field from your references).')
    except Exception:
        pass
    print(f'\nNext: fill drafts/draft_plan.md and data/analysis_plan.md, get approval, then edit '
          f'project.json artifacts. `manuwright verify --project {root / "project.json"}` reports what is missing.')
    return 0


def rules(engine, args):
    """manuwright rules [keyword] | --path"""
    workflow = engine / 'WORKFLOW.md'
    if args[:1] == ['--path']:
        print(workflow)
        return 0
    text = workflow.read_text(encoding='utf-8')
    if not args:
        print(text.rstrip() + guide_footer(engine, text))
        return 0
    keyword = ' '.join(args).lower()
    parts = re.split(r'(?m)^(?=#{2,3} )', text)
    hits = [part for part in parts if keyword in part.splitlines()[0].lower()]
    print('\n'.join(hits).rstrip() + guide_footer(engine, '\n'.join(hits)) if hits else
          f'No section heading contains {keyword!r}. Headings:\n'
          + '\n'.join(line for line in text.splitlines() if line.startswith(('## ', '### '))))
    return 0 if hits else 1


# --- engine guides (docs/) --------------------------------------------------
# The rules cite guides as `docs/<name>.md`. Those live in the installed engine, not in the
# paper folder, so agents read them with `manuwright guide <name>` instead of opening a path.

def guide_files(engine):
    """{name: path} for every guide, name relative to docs/ without .md (e.g. 'writing_guide')."""
    root = engine / 'docs'
    return {p.relative_to(root).with_suffix('').as_posix(): p for p in sorted(root.rglob('*.md'))}


def guide_title(path):
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('#'):
            return line.lstrip('#').strip()
    return ''


# A guide mention ends at ".md" not followed by another identifier character. Not \b: in Python 3
# Hangul is a word character, so "writing_guide.md에" (a Korean particle right after) must still match.
GUIDE_MENTION = re.compile(r'([A-Za-z0-9_./\\-]+?)\.md(?![A-Za-z0-9_])')


def guide_key(raw, files, base=''):
    """The guide a path or name refers to, or None. Accepts docs/x.md, ./docs/x.md, an absolute engine
    path, a bare name, any case, and (with base) a name relative to the citing guide's own folder."""
    key = raw.replace('\\', '/')
    key = re.sub(r'\.md$', '', key)
    if 'docs/' in key.lower():
        key = key[key.lower().rindex('docs/') + 5:]
    key = key.lstrip('./').strip('/')
    lower = {n.lower(): n for n in files}
    for candidate in ([f'{base}/{key}'] if base else []) + [key]:
        if candidate.lower() in lower:
            return lower[candidate.lower()]
    return None


def guide_refs(files, text, base=''):
    """Guides that text cites, in order of first mention, existing ones only."""
    found = (guide_key(m, files, base) for m in GUIDE_MENTION.findall(text))
    return [n for n in dict.fromkeys(found) if n]


def guide_footer(engine, text):
    refs = guide_refs(guide_files(engine), text)
    if not refs:
        return ''
    return ('\n\n--- Guides cited above (they live in the engine, not in this folder). Read the one for this '
            'step with `manuwright guide <name>`, or all at once: `manuwright guide ' + ' '.join(refs) + '`\n'
            + '\n'.join(f'  {n}' for n in refs))


def guide(engine, args):
    """manuwright guide [name ...]: list the engine guides, or print one or more in full."""
    files = guide_files(engine)
    if not args:
        print('Engine guides (the rules cite them as docs/<name>.md). Print one: manuwright guide <name>')
        for name, path in files.items():
            print(f'  {name:<32} {guide_title(path)}')
        return 0
    wanted, missing = [], []
    for arg in args:
        match = guide_key(arg, files)
        (wanted if match else missing).append(match or arg)
    wanted = list(dict.fromkeys(wanted))
    for i, name in enumerate(wanted):  # print every guide that exists, even if another name was wrong
        text = files[name].read_text(encoding='utf-8')
        base = name.rpartition('/')[0]
        cited = [n for n in guide_refs(files, text, base) if n != name and n not in wanted]
        print(('\n\n' if i else '') + f'===== docs/{name}.md =====\n' + text.rstrip()
              + (f'\n\n--- This guide also cites: {", ".join(cited)} (manuwright guide <name>)' if cited else ''))
    if missing:
        import difflib
        for arg in missing:
            key = re.sub(r'\.md$', '', arg.replace('\\', '/')).rpartition('docs/')[2].lstrip('./')
            close = difflib.get_close_matches(key, list(files), n=3, cutoff=0.5)
            print(f'No guide {arg!r}.' + (f' Did you mean: {", ".join(close)}?' if close else '')
                  + ' List them with `manuwright guide`.', file=sys.stderr)
        return 1
    return 0


MODE_HELP = {
    'academic': 'section style cards at session start and on drafting requests; academic-prose findings after '
                'each edit (default)',
    'strict': 'as academic, and a write to a manuscript section whose new text has high-severity findings is '
              'blocked until it is rewritten',
    'off': 'no style cards and no academic-prose findings (terminology lint still runs)',
}


def mode(args):
    """manuwright mode [academic|strict|off]: show or set the academic writing mode."""
    data = load('config.json', {})
    if args:
        if len(args) != 1 or args[0] not in MODE_HELP:
            print('usage: manuwright mode [academic|strict|off]', file=sys.stderr)
            return 2
        data['writing_mode'] = args[0]
        save('config.json', data)
    current = data.get('writing_mode') if data.get('writing_mode') in MODE_HELP else 'academic'
    print(f'Writing mode: {current}: {MODE_HELP[current]}.')
    override = os.environ.get('MANUWRIGHT_WRITING_MODE', '').strip().lower()
    if override in MODE_HELP and override != current:
        print(f'MANUWRIGHT_WRITING_MODE={override} overrides it in this shell.')
    if not args:
        print('Change it: manuwright mode academic|strict|off. Cards: manuwright style card <section>; '
              'learn a corpus: manuwright style learn <papers>.')
    return 0


# --- health check ------------------------------------------------------------

def _run_text(argv):
    """Output of a quick agent CLI query, or None when it cannot run."""
    try:
        done = subprocess.run(native(argv), capture_output=True, text=True, encoding='utf-8', errors='replace',
                              timeout=30, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def _same_path(a, b):
    try:
        return Path(str(a).removeprefix('\\\\?\\')).resolve() == Path(b).resolve()
    except (OSError, ValueError):
        return False


def adapter_checks(engine, current, only=None):
    """[(ok, label, detail)] for each installed agent: marketplace points at this engine, plugin version.
    only: probe just these agents (an unchosen older CLI may hang or answer in another format)."""
    rows = []
    which = lambda agent: (only is None or agent in only) and shutil.which(agent)
    if which('claude'):
        markets = _run_text(['claude', 'plugin', 'marketplace', 'list', '--json'])
        plugins = _run_text(['claude', 'plugin', 'list', '--json'])
        try:
            market = next((m for m in json.loads(markets or '[]') if m.get('name') == 'manuwright'), None)
            plugin = next((p for p in json.loads(plugins or '[]') if p.get('id') == 'manuwright@manuwright'), None)
        except ValueError:
            market = plugin = None
        if markets is None or plugins is None:
            rows.append((None, 'Claude Code', 'could not query `claude plugin`'))
        elif not market or not plugin:
            rows.append((False, 'Claude Code', 'ManuWright plugin not installed'))
        elif not _same_path(market.get('path', ''), engine):
            rows.append((False, 'Claude Code', f"marketplace points at {market.get('path')}, not this engine"))
        elif plugin.get('version') != current:
            rows.append((False, 'Claude Code', f"plugin {plugin.get('version')} != CLI {current}"))
        else:
            rows.append((True, 'Claude Code', f'plugin {current}' + (' (restart Claude Code if it was open)'
                                                                      if plugin.get('errors') else '')))
    if which('codex'):
        markets = _run_text(['codex', 'plugin', 'marketplace', 'list'])
        plugins = _run_text(['codex', 'plugin', 'list'])
        root = next((line.split(None, 1)[1].strip() for line in (markets or '').splitlines()
                     if line.split()[:1] == ['manuwright'] and len(line.split()) > 1), None)
        # STATUS ("installed, enabled") and SOURCE may contain spaces, so match the version token itself.
        version = next((m.group(1) for line in (plugins or '').splitlines() if line.startswith('manuwright@manuwright')
                        for m in [re.search(r'\s(\d+\.\d+\.\d+)\s', line)] if m), None)
        if markets is None or plugins is None:
            rows.append((None, 'Codex', 'could not query `codex plugin`'))
        elif not root or not version:
            rows.append((False, 'Codex', 'ManuWright plugin not installed'))
        elif not _same_path(root, engine):
            rows.append((False, 'Codex', f'marketplace points at {root}, not this engine'))
        elif version != current:
            rows.append((False, 'Codex', f'plugin {version} != CLI {current}'))
        else:
            rows.append((True, 'Codex', f'plugin {current}'))
    if which('opencode'):
        stale = [s.name for _, s, target in agent_steps(engine, 'opencode', 'update')
                 if not (target / 'SKILL.md').is_file()
                 or (target / 'SKILL.md').read_bytes() != (s / 'SKILL.md').read_bytes()]
        rows.append((not stale, 'opencode', 'skills current' if not stale else 'skills out of date: ' + ', '.join(stale)))
    for agent, label in (('agy', 'Antigravity'), ('muse', 'Muse')):
        if which(agent):
            rows.append((None, label, 'installed (version not queryable; `manuwright agents update` refreshes it)'))
    return rows


def vscode_installed():
    if shutil.which('code'):
        return True
    if sys.platform == 'darwin':
        return any((d / 'Visual Studio Code.app').exists() for d in (Path('/Applications'), Path.home() / 'Applications'))
    return os.name == 'nt' and any((Path(os.environ.get(v, '')) / sub).exists() for v, sub in (
        ('LOCALAPPDATA', 'Programs/Microsoft VS Code'), ('ProgramFiles', 'Microsoft VS Code')))


def vscode_extensions():
    """Ids of the VS Code extensions installed now: VS Code's own list (extensions.json), else the
    folders minus those it marked for removal (.obsolete), which stay on disk until it restarts."""
    from manuwright.obsidian import read_json
    folder = Path.home() / '.vscode' / 'extensions'
    listed = read_json(folder / 'extensions.json')
    if isinstance(listed, list):
        return {str((e.get('identifier') or {}).get('id', '')).lower() for e in listed if isinstance(e, dict)}
    removed = read_json(folder / '.obsolete') or {}
    names = [p.name for p in folder.iterdir() if p.is_dir() and p.name not in removed] if folder.is_dir() else []
    return {re.sub(r'-\d.*$', '', n).lower() for n in names}  # anthropic.claude-code-2.1.3-darwin-arm64


def environment_checks(setup=False, only=None):
    """[(ok, label, detail, fix)] for what the one-line installer (install/install.sh|.ps1) sets up.
    With setup (the installer's own check) the library and the VS Code extension are required.
    only: the agents to check (the installer passes the ones the user chose); default all installed."""
    from manuwright import obsidian
    installer = 'rerun the installer (docs/manual.md, "Install")'
    missing = False if setup else None
    mine = [a for a in AGENTS if shutil.which(a) and (only is None or a in only)]
    rows = [] if mine else [
        (False, 'AI agent', 'none installed (Claude Code, Codex or Antigravity)', installer)]
    node = obsidian.node_path()
    rows += [(node != 'node', 'Node.js', node if node != 'node' else 'missing (the library connection runs on it)',
             None if node != 'node' else installer)]
    if vscode_installed():
        present = vscode_extensions()
        # the extension of each checked agent that has one (Antigravity runs in VS Code's terminal)
        wanted = [(name, ext) for agent, name, ext in (('claude', 'Claude Code', 'anthropic.claude-code'),
                                                      ('codex', 'Codex', 'openai.chatgpt')) if agent in mine]
        lacking = [(name, ext) for name, ext in wanted if ext not in present]
        has = not lacking
        found = shutil.which('code') or next((str(p) for p in (
            Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs/Microsoft VS Code/bin/code.cmd',
            Path(os.environ.get('ProgramFiles', '')) / 'Microsoft VS Code/bin/code.cmd',
            Path('/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code'),
            Path.home() / 'Applications/Visual Studio Code.app/Contents/Resources/app/bin/code') if p.exists()), None)
        code = (f'& "{found}"' if os.name == 'nt' else f'"{found}"') if found else 'code'  # pastes whole, spaces included
        rows.append((True if has else missing, 'VS Code',
                     (' and '.join(n for n, _ in wanted) + ' extension installed' if wanted else 'installed') if has else
                     'installed; ' + ' and '.join(n for n, _ in lacking) + ' extension not found', None if has else
                     '; '.join(f'{code} --install-extension {ext}' for _, ext in lacking)))
    else:
        rows.append((missing, 'VS Code', 'not installed' + ('' if setup else ' (optional: the recommended window)'),
                     installer if setup else None))
    vaults = obsidian.find_vaults()
    if not vaults:
        rows.append((missing, 'Obsidian library', 'no vault with RefWright' + ('' if setup else ' (optional)'),
                     'manuwright obsidian install'))
        return rows
    agents = mine
    # the library every checked agent is registered for (this vault's bridge, node given as a path)
    linked = next((v for v in vaults if agents and all(obsidian.connected(a, v) for a in agents)), None)
    vault = linked or vaults[0]
    unlinked = [a for a in agents if not linked and not obsidian.connected(a, vault)]
    mcp = (obsidian.read_json(obsidian.bridge(vault).parent / 'data.json') or {}).get('mcpEnabled')
    ok = bool(mcp) and linked is not None
    rows.append((ok, 'Obsidian library', f'{vault}' + ('' if mcp else '; MCP access off')
                 + ('' if linked or not agents else f'; not connected to {" and ".join(unlinked)}'),
                 None if ok else ('turn on Settings > RefWright > External AI (MCP)' if not mcp else 'manuwright obsidian connect')))
    return rows


def check(engine, args):
    """manuwright check: one readable report of what an update or setup should have left in place."""
    from manuwright import models
    current, _ = engine_api(engine)
    data = load('config.json', {})
    rows = []
    latest = latest_release()
    if latest is None:
        rows.append((None, 'Version', f'{current} (could not reach GitHub to compare)', None))
    else:
        newer = tuple(map(int, latest.lstrip('v').split('.'))) > tuple(map(int, current.split('.')))
        # a pinned installer (install/install.sh|.ps1) must not fail its own check once a newer release ships
        rows.append((None if newer and '--setup' in args else not newer, 'Version',
                     f'{current}' + (f', newer release {latest}' if newer else ' (latest)'), 'manuwright update' if newer else None))
    agents_fix = 'manuwright agents update'
    # --only claude,codex: the installer checks the agents the user chose, not an older one left on the computer
    only = args[args.index('--only') + 1].split(',') if '--only' in args and args.index('--only') + 1 < len(args) else None
    rows += [(ok, label, detail, agents_fix if ok is False else None) for ok, label, detail in adapter_checks(engine, current, only)]
    rows += environment_checks(setup='--setup' in args, only=only)
    if '--setup' in args:  # the installer's last screen: only what it set up, no optional preferences
        return report(rows)
    main = data.get('main_model')
    if not main:
        rows.append((False, 'Main model', 'not set', 'manuwright setup'))
    elif main in models.AGENTS:
        rows.append((False, 'Main model', f'{main!r} is an agent, not a model id', 'manuwright setup'))
    else:
        rows.append((True, 'Main model', main, None))
    reviewers = data.get('review', {}).get('reviewers', [])
    if 'openrouter' in reviewers:
        has_key = bool(os.environ.get('OPENROUTER_API_KEY') or load('secrets.json', {}).get('openrouter_api_key'))
        rows.append((has_key, 'OpenRouter key', 'saved' if has_key else 'missing (OpenRouter reviewers are skipped)',
                     None if has_key else 'manuwright setup'))
    auto = data.get('auto_update')
    rows.append((bool(auto), 'Auto-update', 'on' + (' (announces releases; `manuwright update` installs them)'
                                                    if on_windows() else '') if auto else 'off',
                 None if auto else 'manuwright config set auto-update on'))
    writing_mode = data.get('writing_mode') if data.get('writing_mode') in MODE_HELP else 'academic'
    rows.append((True if writing_mode != 'off' else None, 'Writing mode',
                 writing_mode if writing_mode != 'off' else 'off (manuwright mode academic turns it on)', None))
    try:
        profile = json.loads((home() / 'library' / 'writing' / 'profile' / 'style_profile.json').read_text(encoding='utf-8'))
        docs = profile.get('documents', 0)
        rows.append((True if docs >= 3 else None, 'Learned style', f"{docs} document(s), {profile.get('learned', '')}"
                     + ('' if docs >= 3 else ' (too few to change any check: learn from 3 or more papers)'), None))
    except (OSError, ValueError):
        rows.append((None, 'Learned style', 'none yet (optional: manuwright style learn <your or landmark papers>)', None))
    library = home() / 'library'
    sync_mode = data.get('library_sync') if data.get('library_sync') in ('auto', 'ask', 'off') else 'auto'
    try:
        rules_file = (library / 'writing' / 'terminology.md').read_text(encoding='utf-8')
        learned = sum(1 for line in rules_file.splitlines() if line.startswith('| ') and '|---' not in line
                      and 'Preferred Term' not in line and 'Forbidden Terms' not in line)
    except OSError:
        learned = 0
    try:
        notes = sum(1 for line in (library / 'notes.md').read_text(encoding='utf-8').splitlines() if line.startswith('- '))
    except OSError:
        notes = 0
    rows.append((True if sync_mode != 'off' else None, 'Library sync',
                 f'{sync_mode}: {learned} wording-rule row(s), {notes} note(s), team profile '
                 f"{'yes' if (library / 'profile' / 'authors.md').is_file() else 'no'} ({library})", None))
    try:
        listed = journal_tool().my_list()
    except Exception:
        listed = None
    if listed is not None:
        rows.append((None, 'Journal list', f'{len(listed)} journals (journal suggest --mine)' if listed else
                     'none yet (optional): manuwright journal list --build (detects your field)', None))
    stale = stale_papers(engine)
    rows.append((not stale, 'Paper agent rules', 'all registered papers current' if not stale else
                 f'{len(stale)} out of date: ' + ', '.join(str(p) for p in stale),
                 None if not stale else 'manuwright init --refresh-rules --all --auto'))
    return report(rows)


def report(rows):
    marks = {True: '✓', False: '✗', None: '·'}
    for ok, label, detail, fix in rows:
        print(f'{marks[ok]} {label:<18} {detail}' + (f'\n    fix: {fix}' if fix else ''))
    problems = sum(ok is False for ok, *_ in rows)
    print(f'\n{problems} item(s) to fix.' if problems else '\nAll good.')
    return 1 if problems else 0


# --- agent adapters ---------------------------------------------------------

AGENTS = ('claude', 'codex', 'agy', 'opencode', 'muse')


def agent_steps(engine, agent, mode):
    """Native commands (or a copy step) that install/update this engine's adapters for one agent.

    The installed engine folder is itself the plugin/marketplace root, so adapters always
    match the CLI version that installed them. That folder moves when a reinstall picks another
    Python (.../python3.11/site-packages -> .../python3.12/...), so update re-adds the marketplace
    from the current folder: both CLIs re-point an existing `manuwright` marketplace on add.
    """
    root, skills = str(engine), sorted(p for p in (engine / 'skills').iterdir() if (p / 'SKILL.md').is_file())
    if agent == 'claude':
        steps = [['claude', 'plugin', 'marketplace', 'add', root], ['claude', 'plugin', 'install', 'manuwright@manuwright']]
        return steps + ([['claude', 'plugin', 'update', 'manuwright@manuwright']] if mode == 'update' else [])
    if agent == 'codex':
        return [['codex', 'plugin', 'marketplace', 'add', root], ['codex', 'plugin', 'add', 'manuwright@manuwright']]
    if agent == 'agy':
        return [['agy', 'plugin', 'install', root]]
    if agent == 'muse':
        return [['muse', 'skills', 'install', str(s), '--scope', 'user', '--force'] for s in skills]
    if agent == 'opencode':
        base = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'opencode' / 'skills'
        return [('copy', s, base / s.name) for s in skills]
    raise ValueError(agent)


def agents(engine, args):
    """manuwright agents install|update [--only a,b] [--dry-run]"""
    if not args or args[0] not in {'install', 'update'}:
        print('usage: manuwright agents install|update [--only claude,codex,agy,opencode,muse] [--dry-run]',
              file=sys.stderr)
        return 2
    mode, dry = args[0], '--dry-run' in args
    if '--only' in args and args.index('--only') + 1 >= len(args):
        print('manuwright agents: --only needs a value (claude,codex,...)', file=sys.stderr)
        return 2
    chosen = args[args.index('--only') + 1].split(',') if '--only' in args else list(AGENTS)
    unknown = set(chosen) - set(AGENTS)
    if unknown:
        print(f'unknown agent(s): {", ".join(sorted(unknown))}', file=sys.stderr)
        return 2
    failed = 0
    for agent in chosen:
        executable = 'opencode' if agent == 'opencode' else agent
        if not shutil.which(executable):
            print(f'[{agent}] not installed; skipped', flush=True)
            continue
        for step in agent_steps(engine, agent, mode):
            if step[0] == 'copy':
                print(f'[{agent}] copy {step[1]} -> {step[2]}', flush=True)
                if not dry:
                    shutil.rmtree(step[2], ignore_errors=True)
                    shutil.copytree(step[1], step[2])
                continue
            print(f'[{agent}] ' + ' '.join(step), flush=True)
            if not dry:
                try:
                    code = subprocess.call(native(step))
                    if code and step[:4] == ['codex', 'plugin', 'marketplace', 'add']:
                        # Codex refuses to re-point a marketplace whose old folder still exists
                        # ("already added from a different source"): remove it, then add again.
                        print(f'[{agent}] codex plugin marketplace remove manuwright (then add again)', flush=True)
                        subprocess.call(native(['codex', 'plugin', 'marketplace', 'remove', 'manuwright']))
                        code = subprocess.call(native(step))
                except OSError as exc:
                    code = f'{type(exc).__name__}: {exc}'
                if code:
                    failed += 1
                    print(f'[{agent}] exit {code}; continuing with the next agent')
                    break
    print('Mandatory rules come from each paper folder (CLAUDE.md / AGENTS.md, see manuwright init).')
    if mode == 'install' and not dry:
        try:
            from manuwright import obsidian
        except ImportError:
            sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
            from manuwright import obsidian
        obsidian.offer_connect()
    return 1 if failed else 0
