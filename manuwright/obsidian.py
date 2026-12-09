"""Optional, recommended: connect the Obsidian "RefWright" plugin (MCP `rag-obsidian`).

manuwright never requires it; without the plugin every command here is a no-op or a hint.

manuwright obsidian status                    vaults with the plugin, and which agents are connected
manuwright obsidian install [--vault PATH | --new-vault PATH] [--enable-mcp] [--email ADDR] [--yes]
                                              plugin from its GitHub release (--new-vault creates the vault)
manuwright obsidian connect [--vault PATH] [--only a,b] [--dry-run] [--yes]
manuwright evidence import-obsidian <citekey>... [--vault PATH] [--evidence knowledge/evidence.md]

The vault is a discovery library. knowledge/evidence.md stays the only citable registry (Rule 1):
imported entries are marked abstract-only until someone reviews the full text.
"""
from __future__ import annotations
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

PLUGIN_ID = 'academic-paper-citation-manager'
SERVER = 'rag-obsidian'
AGENTS = ('claude', 'codex', 'opencode', 'agy', 'muse')


def obsidian_config():
    if sys.platform == 'darwin':
        return Path.home() / 'Library' / 'Application Support' / 'obsidian' / 'obsidian.json'
    if os.name == 'nt':
        return Path(os.environ.get('APPDATA', '')) / 'obsidian' / 'obsidian.json'
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'obsidian' / 'obsidian.json'


def bridge(vault):
    return Path(vault) / '.obsidian' / 'plugins' / PLUGIN_ID / 'mcp-bridge.cjs'


def has_plugin(vault):
    """The plugin is in the vault. Its MCP bridge file appears only once the plugin has run with MCP on,
    so a fresh install is recognised by its manifest; the bridge path is fixed either way."""
    return bridge(vault).is_file() or (bridge(vault).parent / 'manifest.json').is_file()


def find_vaults():
    """Vaults known to Obsidian that have the plugin."""
    try:
        data = json.loads(obsidian_config().read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [Path(v['path']) for v in data.get('vaults', {}).values() if has_plugin(v['path'])]


def opencode_config():
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'opencode' / 'opencode.json'


def muse_config():
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'muse' / 'settings.json'


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


# Agent CLIs run detached from the terminal: an agent TUI that grabs the tty and is then killed
# leaves it in raw mode, where Enter never completes a line and the next prompt looks frozen.
def native(argv):
    """argv with the program resolved on PATH. On Windows, npm-installed agent CLIs are .cmd
    shims that shutil.which finds but CreateProcess does not, so a bare name fails with
    FileNotFoundError [WinError 2]. A .cmd runs through cmd.exe, which drops the outer quotes of a
    line holding more than two ("C:\\Users\\First Last\\...\\codex.cmd" ... "--vault" "...") unless
    /s keeps the line whole, so it gets one string with the whole line quoted once more."""
    resolved = [shutil.which(argv[0]) or argv[0], *argv[1:]]
    if os.name == 'nt' and resolved[0].lower().endswith(('.cmd', '.bat')):
        # cmd.exe reads & | < > ^ ( ) as its own unless quoted: "R&D Library" must stay one path
        quoted = [q if q.startswith('"') or not re.search(r'[&|<>^()]', a) else f'"{a}"'
                  for a in resolved for q in [subprocess.list2cmdline([a])]]
        return f'cmd.exe /d /s /c "{" ".join(quoted)}"'
    return resolved


DETACHED = dict(stdin=subprocess.DEVNULL, start_new_session=True)


def restore_terminal():
    """Put the terminal back in normal (cooked, echoing) mode if a child left it raw."""
    if os.name == 'posix' and sys.stdin.isatty():
        subprocess.call(['stty', 'sane'], stdin=sys.stdin)


def nfc(value):
    """Text, or JSON-like data, in Unicode NFC: macOS may hand the same path over in NFD ("개인" as jamo), and
    the two spellings name one folder."""
    if isinstance(value, str):
        return unicodedata.normalize('NFC', value)
    return json.loads(unicodedata.normalize('NFC', json.dumps(value, ensure_ascii=False)))


def connected(agent, vault=None):
    """True/False when known, None when the agent is not installed. With a vault: True only when the
    registration runs this vault's bridge (a stale or other-vault entry counts as not connected)."""
    exe = agent
    if not shutil.which(exe):
        return None
    if agent in ('opencode', 'muse'):
        data = read_json(opencode_config() if agent == 'opencode' else muse_config()) or {}
        entry = ((data.get('mcp') if agent == 'opencode' else data.get('mcpServers')) or {}).get(SERVER)
        return entry is not None and (vault is None or nfc(entry) == nfc(steps(agent, vault)[0][3]))
    argv = {'claude': ['claude', 'mcp', 'get', SERVER], 'codex': ['codex', 'mcp', 'get', SERVER],
            'agy': ['agy', 'mcp', 'list']}[agent]
    try:
        done = subprocess.run(native(argv), capture_output=True, text=True, encoding='utf-8',
                              errors='replace', timeout=20, **DETACHED)
    except (OSError, subprocess.TimeoutExpired):
        return False
    out = done.stdout
    if agent == 'agy':  # one table row per server: NAME TYPE STATUS COMMAND/URL
        out = next((line for line in out.splitlines() if line.split()[:1] == [SERVER]), '')
        found = bool(out)
        if found and vault is not None and out.split()[2:3] != ['enabled']:
            return False  # disabled: `agy mcp add` turns it back on
    else:
        found = done.returncode == 0
    if not found or vault is None:
        return found
    norm = lambda text: (nfc(text).replace('\\\\', '\\').lower() if os.name == 'nt'  # codex may print C:\\\\...
                         else nfc(text))
    # this vault's bridge, run by a node given as a path (any install; a bare "node" breaks in GUI apps)
    vault_arg = agent != 'agy' or norm(out).rstrip().endswith(norm(f'--vault {vault}'))  # one agy row: bridge AND vault
    return vault_arg and norm(str(bridge(vault))) in norm(out) and bool(re.search(r'[/\\]node(\.exe)?\b', out, re.I))


def node_path():
    """Absolute node: agents started from the Dock or VS Code do not see the shell's PATH. Besides
    PATH, the places the installers (install/install.sh|.ps1) and the usual installers put it. The
    installers' own Node.js comes first: they add it only when the one on PATH is missing or too old."""
    home, local = Path.home(), Path(os.environ.get('LOCALAPPDATA', ''))
    own = local / 'manuwright' / 'node' / 'node.exe' if os.name == 'nt' else home / '.manuwright' / 'node' / 'bin' / 'node'
    if own.is_file():
        return str(own)
    found = shutil.which('node')
    if found:
        return found
    places = ([Path(os.environ.get('ProgramFiles', '')) / 'nodejs' / 'node.exe'] if os.name == 'nt' else
              [home / '.local' / 'bin' / 'node', Path('/opt/homebrew/bin/node'), Path('/usr/local/bin/node')])
    return next((str(p) for p in places if p.is_file()), 'node')


def steps(agent, vault):
    command = [node_path(), str(bridge(vault)), '--vault', str(vault)]
    if agent == 'claude':
        return [['claude', 'mcp', 'add', '-s', 'user', '--transport', 'stdio', SERVER, '--', *command]]
    if agent == 'codex':
        return [['codex', 'mcp', 'add', SERVER, '--', *command]]
    if agent == 'agy':
        return [['agy', 'mcp', 'add', SERVER, *command]]
    if agent == 'opencode':
        return [('json', opencode_config(), ('mcp', SERVER), {'type': 'local', 'command': command, 'enabled': True})]
    if agent == 'muse':
        return [('json', muse_config(), ('mcpServers', SERVER), {'command': command[0], 'args': command[1:]})]
    raise ValueError(agent)


def write_json_entry(path, keys, value):
    data = read_json(path)
    if data is None and path.exists():
        raise ValueError(f'{path} is not valid JSON; not touching it')
    data = data or {}
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + '.manuwright.bak'))
    data.setdefault(keys[0], {})[keys[1]] = value
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def pick_vault(args):
    if '--vault' in args:
        return Path(args[args.index('--vault') + 1]).expanduser().resolve()
    vaults = find_vaults()
    if '--new-vault' in args and vaults:
        return library_vault(Path(args[args.index('--new-vault') + 1]).expanduser().resolve(), vaults)
    if len(vaults) == 1:
        return vaults[0]
    if not vaults:
        return None
    for i, v in enumerate(vaults, 1):
        print(f'  {i}. {v}')
    if not sys.stdin.isatty():
        print('Several vaults have the plugin; choose one with --vault.', file=sys.stderr)
        return None
    choice = input('Vault number: ').strip()
    return vaults[int(choice) - 1] if choice.isdigit() and 0 < int(choice) <= len(vaults) else None


def status(args):
    vaults = find_vaults()
    print('Vaults with the plugin:' if vaults else f'No vault with the {PLUGIN_ID} plugin found.')
    for v in vaults:
        print(f'  {v}')
    for agent in AGENTS:
        state = connected(agent)
        print(f'  [{agent}] ' + {None: 'not installed', True: 'connected', False: 'not connected'}[state])
    return 0


def connect(args):
    vault = pick_vault(args)
    if vault is None or not has_plugin(vault):
        print(f'No vault with the {PLUGIN_ID} plugin selected. Install the plugin in Obsidian first '
              '(Community plugins) and enable Settings > External AI (MCP).', file=sys.stderr)
        return 1
    if '--only' in args and args.index('--only') + 1 >= len(args):
        print('manuwright obsidian connect: --only needs a value (claude,codex,...)', file=sys.stderr)
        return 2
    chosen = args[args.index('--only') + 1].split(',') if '--only' in args else list(AGENTS)
    unknown = sorted(set(chosen) - set(AGENTS))
    if unknown:
        print(f'unknown agent(s): {", ".join(unknown)} (choose from {", ".join(AGENTS)})', file=sys.stderr)
        return 2
    dry = '--dry-run' in args
    print(f'Vault: {vault}')
    if not dry and '--yes' not in args and sys.stdin.isatty():
        if input(f'Register MCP server "{SERVER}" for {", ".join(chosen)}? [y/N] ').strip().lower() not in {'y', 'yes'}:
            print('Nothing changed.')
            return 0
    failed = 0
    for agent in chosen:
        state = connected(agent, vault)
        if state is None:
            print(f'[{agent}] not installed; skipped', flush=True)
            continue
        if state:
            print(f'[{agent}] already connected; skipped', flush=True)
            continue
        if agent in ('claude', 'codex') and connected(agent):  # registered, but for another path or node
            print(f'[{agent}] re-registering {SERVER} for this vault', flush=True)
            if not dry:
                remove = [agent, 'mcp', 'remove'] + (['-s', 'user'] if agent == 'claude' else []) + [SERVER]
                try:
                    subprocess.call(native(remove), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **DETACHED)
                except OSError:
                    pass
        for step in steps(agent, vault):
            if step[0] == 'json':
                print(f'[{agent}] add {SERVER} to {step[1]} (backup: *.manuwright.bak)', flush=True)
                if not dry:
                    try:
                        write_json_entry(step[1], step[2], step[3])
                    except ValueError as exc:
                        print(f'[{agent}] {exc}', flush=True)
                        failed += 1
                continue
            print(f'[{agent}] ' + ' '.join(step), flush=True)
            if dry:
                continue
            try:
                code = subprocess.call(native(step), **DETACHED)
            except OSError as exc:
                print(f'[{agent}] {exc}', flush=True)
                code = 1
            if code:
                failed += 1
    if not (read_json(bridge(vault).parent / 'data.json') or {}).get('mcpEnabled'):
        print('MCP access is off in this vault: turn on Settings > RefWright > External AI (MCP).')
    print('Obsidian must be open with Settings > RefWright > External AI (MCP) enabled. '
          'Restart the agents to load the server. Cite only [EVID:id] entries from knowledge/evidence.md; '
          'bring vault references in with `manuwright evidence import-obsidian <citekey>`.')
    return 1 if failed else 0


# Direct asset links, not api.github.com: the API allows 60 calls an hour per address, which one workshop
# on a shared hospital network uses up.
RELEASE_PAGE = 'https://github.com/grotyx/rag-obsidian/releases/latest'
RELEASE_DOWNLOAD = 'https://github.com/grotyx/rag-obsidian/releases/download/'
ASSETS = ('main.js', 'manifest.json', 'styles.css')


def all_vaults():
    try:
        data = json.loads(obsidian_config().read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [Path(v['path']) for v in data.get('vaults', {}).values() if Path(v['path']).is_dir()]


def obsidian_app_installed():
    if sys.platform == 'darwin':
        return Path('/Applications/Obsidian.app').exists() or (Path.home() / 'Applications' / 'Obsidian.app').exists()
    if os.name == 'nt':  # before its first start Obsidian has no obsidian.json and is not on PATH
        places = [Path(os.environ.get(v, '')) / sub for v, sub in (('LOCALAPPDATA', 'Programs/Obsidian/Obsidian.exe'),
                                                                   ('ProgramFiles', 'Obsidian/Obsidian.exe'))]
        if any(p.is_file() for p in places):
            return True
    return obsidian_config().exists() or bool(shutil.which('obsidian'))


def download_release(target):
    """Latest plugin release assets -> target folder. Returns the version."""
    import urllib.request
    with urllib.request.urlopen(RELEASE_PAGE, timeout=30) as response:  # redirects to .../releases/tag/<tag>
        tag = response.geturl().rstrip('/').rsplit('/', 1)[-1]
    if not re.fullmatch(r'v?\d+\.\d+\.\d+', tag):
        raise ValueError(f'could not tell the latest release from {RELEASE_PAGE}')
    staged = {}
    for name in ASSETS:  # one release for all three, all downloaded before any is written: no half or mixed plugin
        with urllib.request.urlopen(f'{RELEASE_DOWNLOAD}{tag}/{name}', timeout=60) as response:
            staged[name] = response.read()
    try:
        version = json.loads(staged['manifest.json'].decode('utf-8'))['version']
    except (ValueError, KeyError, TypeError):
        raise ValueError('the release manifest.json is not valid') from None
    target.mkdir(parents=True, exist_ok=True)
    for name in sorted(ASSETS, key=lambda n: n == 'manifest.json'):  # manifest.json (marks it installed) last
        (target / name).write_bytes(staged[name])
    return version


def enable_plugin(vault, enable_mcp, email=None):
    listing = Path(vault) / '.obsidian' / 'community-plugins.json'
    enabled = read_json(listing)
    if enabled is None and listing.exists():
        raise ValueError(f'{listing} is not valid JSON; not touching it')
    enabled = enabled or []
    if PLUGIN_ID not in enabled:
        if listing.exists():
            shutil.copy2(listing, listing.with_suffix('.json.manuwright.bak'))
        listing.parent.mkdir(parents=True, exist_ok=True)
        listing.write_text(json.dumps(enabled + [PLUGIN_ID], indent=2) + '\n', encoding='utf-8')
    settings_file = Path(vault) / '.obsidian' / 'plugins' / PLUGIN_ID / 'data.json'
    if enable_mcp or email:
        data = read_json(settings_file)
        if data is None and settings_file.exists():
            raise ValueError(f'{settings_file} is not valid JSON; not touching it')
        data = data or {}
        if enable_mcp:
            data['mcpEnabled'] = True
        if email:
            data['openalexMailto'] = email  # RefWright "Contact e-mail": PubMed, OpenAlex, Unpaywall
        settings_file.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def ask(question, args):
    if '--yes' in args:
        return True
    if not sys.stdin.isatty():
        return False
    restore_terminal()
    try:
        return input(question + ' [y/N] ').strip().lower() in {'y', 'yes'}
    except (EOFError, KeyboardInterrupt):
        print()
        return False


def library_vault(wanted, with_plugin):
    """The one library the installer uses: the wanted folder if it already has the plugin, else the
    first vault that has it (a rerun, or someone who already had a library), never a second one."""
    same = [v for v in with_plugin if v.resolve() == wanted.resolve()]
    return same[0] if same else with_plugin[0]


def obsidian_running():
    if sys.platform == 'darwin':
        return subprocess.call(['pgrep', '-x', 'Obsidian'], stdout=subprocess.DEVNULL) == 0
    if os.name == 'nt':
        done = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Obsidian.exe'], capture_output=True, text=True)
        return 'Obsidian.exe' in done.stdout
    return subprocess.call(['pgrep', '-x', 'obsidian'], stdout=subprocess.DEVNULL) == 0


def create_vault(path):
    """Make a folder a vault Obsidian opens on its next start: listed in obsidian.json as the open one
    (an existing entry is only marked open). Obsidian rewrites obsidian.json while it runs, so this
    only happens while it is closed."""
    path.mkdir(parents=True, exist_ok=True)
    (path / '.obsidian').mkdir(exist_ok=True)
    config = obsidian_config()
    data = read_json(config)
    if data is None and config.exists():
        raise ValueError(f'{config} is not valid JSON; not touching it')
    data = data or {}
    vaults = data.setdefault('vaults', {})
    mine = next((v for v in vaults.values() if Path(v.get('path', '')).resolve() == path.resolve()), None)
    if mine is None or not mine.get('open'):
        for v in vaults.values():
            v.pop('open', None)
        if mine is None:
            import secrets
            import time
            vaults[secrets.token_hex(8)] = {'path': str(path), 'ts': int(time.time() * 1000), 'open': True}
        else:
            mine['open'] = True
        if config.exists():
            shutil.copy2(config, config.with_suffix('.json.manuwright.bak'))
        config.parent.mkdir(parents=True, exist_ok=True)
        staged = config.with_suffix('.json.manuwright.tmp')
        staged.write_text(json.dumps(data) + '\n', encoding='utf-8')
        os.replace(staged, config)


def install(args):
    """Install the plugin into a vault from its latest GitHub release (asks first)."""
    if not obsidian_app_installed():
        print('Obsidian is not installed. Get it from https://obsidian.md' +
              (' or run: brew install --cask obsidian' if sys.platform == 'darwin' and shutil.which('brew') else '') +
              '. Open it once, create or open a vault, then run: manuwright obsidian install')
        if sys.platform == 'darwin' and shutil.which('brew') and ask('Install Obsidian with Homebrew now?', [a for a in args if a != '--yes']):
            if subprocess.call(['brew', 'install', '--cask', 'obsidian']):
                return 1
            print('Obsidian installed. Open it, create or open a vault, then run: manuwright obsidian install')
        return 1
    if '--new-vault' in args and '--vault' not in args:
        wanted = Path(args[args.index('--new-vault') + 1]).expanduser().resolve()
        with_plugin = find_vaults()
        chosen = library_vault(wanted, with_plugin) if with_plugin else wanted  # a rerun makes no second library
        if obsidian_running():
            print('Quit Obsidian first (it rewrites its vault list while open), then run this again.')
            return 1
        try:
            create_vault(chosen)  # registers a new folder; marks an existing library as the one to open
        except (OSError, ValueError) as exc:
            print(f'Could not set up the vault: {exc}', file=sys.stderr)
            return 1
        print(f'Library vault: {chosen}')
        args = args + ['--vault', str(chosen)]
    vaults = [Path(args[args.index('--vault') + 1]).expanduser().resolve()] if '--vault' in args else all_vaults()
    if not vaults:
        print('No Obsidian vault found. Open Obsidian, create or open a vault, then run: manuwright obsidian install')
        return 1
    if len(vaults) > 1 and '--vault' not in args:
        for i, v in enumerate(vaults, 1):
            print(f'  {i}. {v}' + ('  (plugin installed)' if bridge(v).is_file() or (v / '.obsidian' / 'plugins' / PLUGIN_ID / 'manifest.json').exists() else ''))
        if not sys.stdin.isatty():
            print('Several vaults found; choose one with --vault.', file=sys.stderr)
            return 1
        choice = input('Install into vault number: ').strip()
        if not (choice.isdigit() and 0 < int(choice) <= len(vaults)):
            print('Nothing changed.')
            return 0
        vaults = [vaults[int(choice) - 1]]
    vault = vaults[0]
    target = vault / '.obsidian' / 'plugins' / PLUGIN_ID
    email = args[args.index('--email') + 1] if '--email' in args else None
    if all((target / name).exists() for name in ASSETS):
        print(f'Plugin already installed in {vault}. Update it inside Obsidian (Community plugins).')
        if '--enable-mcp' in args or email:  # a rerun of the installer finishes what an earlier run left
            try:
                enable_plugin(vault, '--enable-mcp' in args, email)
            except (OSError, ValueError) as exc:
                print(f'Could not update its settings: {exc}', file=sys.stderr)
                return 1
        return 0
    enable_mcp = '--enable-mcp' in args
    if not ask(f'Install "RefWright" (latest release, github.com/grotyx/rag-obsidian) into {vault}?', args):
        print('Nothing changed.')
        return 0
    if not enable_mcp and sys.stdin.isatty() and '--yes' not in args:
        enable_mcp = ask('Also turn on its MCP access so agents can use the library? '
                         '(local server; Obsidian must be open)', args)
    try:
        version = download_release(target)
        enable_plugin(vault, enable_mcp, email)
    except (OSError, ValueError) as exc:
        print(f'Install failed: {exc}', file=sys.stderr)
        return 1
    print(f'Installed plugin {version} into {vault}' + (' with MCP access on.' if enable_mcp else '.'))
    print('Next: restart Obsidian (if it asks about community plugins or restricted mode, allow them), '
          + ('' if enable_mcp else 'turn on Settings > RefWright > External AI (MCP), ')
          + 'then run: manuwright obsidian connect')
    return 0


def offer_connect():
    """Called after `manuwright agents install`: ask, never install or connect silently."""
    vaults = find_vaults()
    if not vaults:
        print(f'\nOptional (recommended): the Obsidian plugin "RefWright" gives every agent a '
              'searchable reference library (PubMed import, AI summaries, citekeys). Not required; '
              'ManuWright works without it. https://github.com/grotyx/rag-obsidian')
        if sys.stdin.isatty() and ask('Install it now?', []):
            install([])
        else:
            print('Install later with: manuwright obsidian install')
        return
    missing = [a for a in AGENTS if connected(a) is False]
    if not missing:
        print(f'Obsidian library connected ({vaults[0]}).')
        return
    print(f'\nObsidian "{PLUGIN_ID}" found ({vaults[0]}{" and others" if len(vaults) > 1 else ""}). '
          f'Not yet connected: {", ".join(missing)}.')
    if not sys.stdin.isatty():
        print('Connect later with: manuwright obsidian connect')
        return
    if ask('Connect the Obsidian reference library to these agents now?', []):
        connect(['--only', ','.join(missing), '--yes'] + (['--vault', str(vaults[0])] if len(vaults) == 1 else []))


# --- evidence import --------------------------------------------------------

def frontmatter(text):
    match = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.S)
    if not match:
        return None, text
    import_yaml = None
    try:
        import yaml  # optional; plain parser below covers the plugin's CSL fields
        import_yaml = yaml.safe_load(match.group(1))
    except Exception:
        import_yaml = None
    return (import_yaml if isinstance(import_yaml, dict) else simple_yaml(match.group(1))), match.group(2)


def simple_yaml(block):
    """Enough YAML for the plugin's CSL notes: scalars, author list of family/given, issued date-parts."""
    data, authors, current, years = {}, [], None, []
    for line in block.splitlines():
        if re.match(r'^[A-Za-z][\w-]*:', line):
            key, _, value = line.partition(':')
            current = key.strip()
            value = value.strip()
            if current == 'author' and value:  # author: ["Smith, John"] or author: "Smith, John"
                # every item, quoted or not, in order; a "# comment" after the list or value is not part of it
                listed = re.fullmatch(r'\[((?:"[^"]*"|\'[^\']*\'|[^\]"\'])*)\]\s*(?:#.*)?', value)
                if listed:
                    for item in re.findall(r'\s*("[^"]*"|\'[^\']*\'|[^,]+)\s*(?:,|$)', listed.group(1)):
                        item = item.strip()
                        item = item[1:-1] if len(item) >= 2 and item[0] == item[-1] and item[0] in '"\'' else item
                        if item.strip():
                            authors.append(item.strip())
                else:
                    value = re.sub(r'\s+#.*$', '', value) if not value.startswith(('"', "'")) else value
                    authors.append(value.strip('"').strip("'"))
                continue
            value = value.strip('"').strip("'")
            if value:
                data[current] = value
        elif current == 'author':
            m = re.match(r'\s*-?\s*(family|given|literal):\s*(.+)', line)
            plain = re.match(r'\s*-\s*(?![\w-]+:)(.+)', line)  # - "Smith, John"
            if not m and plain:
                authors.append(plain.group(1).strip().strip('"').strip("'"))
            elif m:
                if m.group(1) in ('family', 'literal') or not authors or not isinstance(authors[-1], dict):
                    authors.append({})
                authors[-1][m.group(1)] = m.group(2).strip().strip('"').strip("'")
        elif current == 'issued':
            m = re.search(r'-\s*(\d{4})\b', line)
            if m and not years:
                years.append(m.group(1))
    data['author'] = authors
    if years:
        data['issued'] = {'date-parts': [[int(years[0])]]}
    return data


def author_list(fm):
    """CSL authors as dicts; a plain string ("Smith, John" or "John Smith") becomes family/given."""
    out = []
    raw = fm.get('author')
    for a in raw if isinstance(raw, list) else [raw] if isinstance(raw, str) else []:
        if isinstance(a, dict):
            out.append(a)
        elif isinstance(a, str) and a.strip():
            family, comma, given = a.partition(',')
            out.append({'family': family.strip(), 'given': given.strip()} if comma else {'literal': a.strip()})
    return out


def initials(given):
    """Vancouver initials: 'Bao Zhen' -> BZ, and PubMed's own initials stay whole ('BZ', 'B.Z.', 'EJJ')."""
    parts = given.replace('-', ' ').replace('.', ' ').split()
    return ''.join(x if x.isalpha() and x.isupper() and len(x) <= 4 else x[0] for x in parts)


def csl_citation(fm):
    fm = dict(fm, author=author_list(fm))
    names = [(a.get('family') or a.get('literal', '')) + (' ' + initials(a['given']) if a.get('given') else '')
             for a in fm.get('author') or [] if isinstance(a, dict)]
    authors = ', '.join(names[:6]) + (', et al' if len(names) > 6 else '')
    year = str(((fm.get('issued') or {}).get('date-parts') or [['']])[0][0])
    parts = f"{authors}. {str(fm.get('title', '')).rstrip('.')}. {fm.get('container-title-short') or fm.get('container-title', '')}. {year}"
    if fm.get('volume'):
        parts += f";{fm['volume']}" + (f"({fm['issue']})" if fm.get('issue') else '') + (f":{fm['page']}" if fm.get('page') else '')
    return parts + '.', year


def summary_sections(body):
    match = re.search(r'^## Summary\s*\n(.*?)(?=^## |\Z)', body, re.S | re.M)
    text = match.group(1) if match else ''
    get = lambda name: (re.search(rf'\*\*{name}[^*]*\*\*\s*\n(.+?)(?=\n\*\*|\Z)', text, re.S) or [None, ''])[1].strip()
    return get('Background'), get('Methods'), get('Results'), get('Conclusions')


def references_folder(vault):
    data = read_json(Path(vault) / '.obsidian' / 'plugins' / PLUGIN_ID / 'data.json') or {}
    folder = (Path(vault) / str(data.get('referencesFolder') or 'References')).resolve()
    # a setting such as "../.." must not turn the search into a scan of the whole disk
    return folder if folder.is_relative_to(Path(vault).resolve()) else Path(vault) / 'References'


def evidence_id(citekey):
    """The Evidence ID for a citekey: characters [EVID:id] accepts (smith:2020 -> smith_2020)."""
    return re.sub(r'[^A-Za-z0-9_.-]+', '_', citekey).strip('_') or 'citekey'


def find_note(vault, citekey):
    from manuwright.cli import path_rules
    for note in path_rules().files(references_folder(vault), '.md'):  # a linked note may lead outside the vault
        head = note.read_text(encoding='utf-8', errors='replace')[:400]
        if re.search(rf'^citekey:\s*["\']?{re.escape(citekey)}["\']?\s*$', head, re.M):
            return note
    return None


def evidence_entry(citekey, note):
    fm, body = frontmatter(note.read_text(encoding='utf-8'))
    fm = fm or {}
    citation, year = csl_citation(fm)
    authors = author_list(fm)  # author: ["Smith, John"] (a plain string list) is valid frontmatter too
    first = authors[0] if authors else {}
    if 'family' not in first:
        words = str(first.get('literal') or '').split()
        first = {'family': words[-1]} if words else {}
    background, methods, results, conclusions = summary_sections(body)
    design = fm.get('design') or 'not recorded in the Obsidian note'
    basis = {'pmc-fulltext': 'PMC full text', 'pubmed-abstract': 'PubMed abstract'}.get(
        str(fm.get('summary_source') or '').strip(), str(fm.get('summary_source') or 'not recorded'))
    return f"""### {first.get('family', citekey)} et al., {year}
- **Evidence ID:** {evidence_id(citekey)}
- **Citation:** {citation}
- **DOI:** {fm.get('DOI', '')}
- **PMID:** {str(fm.get('PMID', '')).strip('"')}
- **Source Status:** abstract-only
- **Claim Strength:** [TODO: speculative | observed | supported | strong]
- **Imported from:** Obsidian note `{note.name}` (AI summary of the {basis}; verify before relying on it; Source Status stays abstract-only until a person reads the full text, then full-text-reviewed)

- **Study Design:** {design}
- **Objective:** {background or 'See abstract.'}
- **Population:** See methods summary.
- **Intervention/Method:** {methods or 'See abstract.'}

- **Main Findings:**
  - {results or 'See abstract.'}

- **Key Points:**
  - {conclusions or 'See abstract.'}

- **Limitations:** [TODO: the study's limitations, from the paper]
- **Relevance:** Imported for this manuscript; state the citation purpose in drafts/draft_plan.md.

---
"""


def import_evidence(args):
    keys = [a for a in args if not a.startswith('--') and a not in {
        args[i + 1] for i, x in enumerate(args[:-1]) if x in ('--vault', '--evidence')}]
    vault = pick_vault(args)
    evidence = Path(args[args.index('--evidence') + 1] if '--evidence' in args else 'knowledge/evidence.md')
    if not keys or vault is None:
        print('usage: manuwright evidence import-obsidian <citekey>... [--vault PATH] [--evidence FILE]', file=sys.stderr)
        return 2
    existing = evidence.read_text(encoding='utf-8') if evidence.exists() else '# Evidence\n'
    added, missing = [], []
    for key in keys:
        if re.search(rf'\*\*Evidence ID:\*\*\s*{re.escape(evidence_id(key))}\s*$', existing, re.M):
            print(f'{key}: already in {evidence}; skipped')
            continue
        note = find_note(vault, key)
        if note is None:
            missing.append(key)
            continue
        existing = existing.rstrip('\n') + '\n\n' + evidence_entry(key, note)
        added.append(evidence_id(key))
    if added:
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text(existing, encoding='utf-8')
    print(f'added {len(added)} to {evidence}: {", ".join(added) or "-"}' + (f'; not found: {", ".join(missing)}' if missing else ''))
    if added:
        print(f'Cite them as [EVID:{added[0]}]. Check each summary against the paper before citing.')
    return 1 if missing else 0
