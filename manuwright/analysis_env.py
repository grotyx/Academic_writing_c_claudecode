"""Per-paper analysis environment: the paper's own Python and statistics packages, built with uv.

The system, Homebrew or pyenv Python can have broken or missing scipy/statsmodels; analysis then
depends on whichever machine runs it. `manuwright env` builds a uv-managed Python (never the
system one) with the packages in the paper's data/requirements.txt, outside the paper folder
(~/.manuwright/envs/<paper_id>, so cloud-synced folders stay small), and writes
data/environment.lock.txt with exact versions for the Methods section and reproducibility.
`manuwright run <script>` runs an analysis script with it from the paper folder.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PYTHON = '3.12'
DEFAULT_REQUIREMENTS = """# Analysis packages for this paper (manuwright env installs these; edit and rerun to change)
pandas
numpy
scipy
statsmodels
matplotlib
openpyxl
"""


def env_dir(paper_id):
    from manuwright.cli import ENGINE
    if str(ENGINE) not in sys.path:
        sys.path.insert(0, str(ENGINE))
    from harness.results import plain_name
    if not plain_name(paper_id):
        raise ValueError(f'paper_id must be a plain folder name, not {paper_id!r}')
    return Path(os.environ.get('MANUWRIGHT_HOME') or Path.home() / '.manuwright') / 'envs' / paper_id


def python_of(env):
    return env / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


def paper(args):
    from manuwright.lifecycle import find_manifest
    manifest = find_manifest(args)
    if not manifest or not manifest.is_file():
        raise ValueError('run inside a paper folder (manuwright init creates one) or pass --project PATH')
    config = json.loads(manifest.read_text(encoding='utf-8'))
    if not isinstance(config, dict):
        raise ValueError(f'{manifest} must hold a JSON object (the project manifest)')
    return manifest.parent, config.get('paper_id') or manifest.parent.name


OWNER = '.manuwright-paper'


def claim_env(env, root):
    """An environment belongs to one paper folder: two papers with the same paper_id (same folder name in different
    places) would otherwise install into, and run with, each other's packages."""
    marker = env / OWNER
    here = str(Path(root).resolve())
    owner = marker.read_text(encoding='utf-8').strip() if marker.is_file() else ''
    # a folder that no longer holds a paper (this paper moved or was renamed) gives the env up to this one
    if owner and owner != here and (Path(owner) / 'project.json').is_file():
        raise ValueError(f'the analysis environment {env} belongs to another paper folder ({owner}); give this '
                         'paper its own paper_id in project.json')
    if env.is_dir() and owner != here:
        marker.write_text(here + '\n', encoding='utf-8')


def build(root, paper_id, run=subprocess.run):
    if not shutil.which('uv'):
        raise ValueError('uv is needed for the analysis environment: https://docs.astral.sh/uv/ '
                         '(macOS: brew install uv, or curl -LsSf https://astral.sh/uv/install.sh | sh)')
    from manuwright.cli import path_rules
    rules = path_rules()
    # a link on the way (data/ -> elsewhere) is refused: these files are written
    requirements = rules.confined(root, root / 'data' / 'requirements.txt')
    lock = rules.confined(root, root / 'data' / 'environment.lock.txt')
    if not requirements.exists():
        requirements.parent.mkdir(parents=True, exist_ok=True)
        requirements.write_text(DEFAULT_REQUIREMENTS, encoding='utf-8')
        print(f'created {requirements} (edit it to add packages)')
    env = env_dir(paper_id)
    claim_env(env, root)
    managed = {**os.environ, 'UV_PYTHON_PREFERENCE': 'only-managed'}  # never a broken system/pyenv Python
    if not python_of(env).exists():
        print(f'Creating the analysis environment for {paper_id} (Python {PYTHON}, uv-managed) ...')
        run(['uv', 'venv', '--python', PYTHON, str(env)], check=True, env=managed)
        claim_env(env, root)
    print('Installing packages from data/requirements.txt ...')
    run(['uv', 'pip', 'install', '--python', str(python_of(env)), '-r', str(requirements)], check=True, env=managed)
    check = run([str(python_of(env)), '-c',
                 'import sys, pandas, scipy, statsmodels; print(sys.version.split()[0], pandas.__version__, '
                 'scipy.__version__, statsmodels.__version__)'], check=True, capture_output=True, text=True,
                encoding='utf-8', errors='replace')
    frozen = run(['uv', 'pip', 'freeze', '--python', str(python_of(env))], check=True, capture_output=True, text=True,
                 encoding='utf-8', errors='replace')
    python_version, pandas_v, scipy_v, statsmodels_v = check.stdout.split()
    lock.write_text(
        f'# Analysis environment for {paper_id}: Python {python_version}\n' + frozen.stdout, encoding='utf-8')
    print(f'Ready: Python {python_version}, pandas {pandas_v}, scipy {scipy_v}, statsmodels {statsmodels_v}.\n'
          f'Exact versions: data/environment.lock.txt. Run scripts with: manuwright run data/py/<script>.py')
    return env


def main(args):
    """manuwright env [--project PATH]: build or update this paper's analysis environment."""
    try:
        root, paper_id = paper(args)
        build(root, paper_id)
    except (ValueError, subprocess.CalledProcessError, OSError) as exc:
        print(f'manuwright env: {exc}', file=sys.stderr)
        return 1
    return 0


def _hooks():
    """The plan-first hook module of the engine (the same rules for `manuwright run`), loaded by file."""
    import importlib.util
    from manuwright.cli import ENGINE
    if str(ENGINE) not in sys.path:
        sys.path.insert(0, str(ENGINE))
    if 'enforce_gates' not in sys.modules:
        spec = importlib.util.spec_from_file_location('enforce_gates', ENGINE / 'scripts' / 'hooks' / 'enforce_gates.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sys.modules['enforce_gates'] = module
    return sys.modules['enforce_gates']


def plan_problem(root, script=None):
    """Why this paper's analysis plan does not allow running analysis, else None: the plans the hook would ask for
    when the script was written (enforce_gates.analysis_plans), judged where the script is asked for and where it
    really is. A plan or its folder reached through a link is refused, as in the hook."""
    gates = _hooks()
    from harness import paths
    root = Path(root)
    config = json.loads((root / 'project.json').read_text(encoding='utf-8'))
    if not isinstance(config, dict):
        return 'project.json must hold a JSON object'
    plan = paths.absolute(config.get('analysis_plan') or 'data/analysis_plan.md', root)  # '..' after a link: refused
    plans = [plan]
    if script is not None:
        places = paths.places(Path(script))
        if paths.relative(root, places[-1]) is None:
            return f'{script} leads outside the paper folder; run scripts that live in it'
        plans = []
        for place in places:
            below = paths.parts(root, place)
            plans += gates.analysis_plans(root, place) if below and below[0] == 'data' and len(below) > 1 else [plan]
    for item in dict.fromkeys(plans):
        rel = paths.relative(root, item)
        label = rel.as_posix() if rel is not None else str(item)
        problem = gates.linked_plan(root, item) or gates.plan_problem(item, 'analysis')
        if problem == 'missing':
            return f'{label} does not exist; write it and get the author\'s approval first'
        if problem:
            return f'{label}: {problem}'
    return None


def run_script(args):
    """manuwright run <script.py> [args...]: run an analysis script with this paper's environment."""
    if not args:
        print('usage: manuwright run data/py/<script>.py [args...]', file=sys.stderr)
        return 2
    if args[0].startswith('-'):
        print('manuwright run: give the script first (python options such as -c, -m or -u are not taken)',
              file=sys.stderr)
        return 2
    try:
        root, paper_id = paper([])
        script = Path(args[0])
        script = script if script.is_absolute() or script.exists() else root / script
        problem = plan_problem(root, script)  # puts the engine on sys.path
        from harness import paths
        # the file that was checked runs, from the paper folder; a link loop: ValueError
        args = [str(paths.real(script, strict=True)), *args[1:]]
        if problem:
            print(f'manuwright run: BLOCKED (Rule 7): {problem}', file=sys.stderr)
            return 2
        if not script.is_file():
            print(f'manuwright run: script not found: {script}', file=sys.stderr)
            return 2
        claim_env(env_dir(paper_id), root)
        python = python_of(env_dir(paper_id))
        if not python.exists():
            build(root, paper_id)
    except (ValueError, subprocess.CalledProcessError, OSError) as exc:
        print(f'manuwright run: {exc}', file=sys.stderr)
        return 1
    return subprocess.call([str(python), *args], cwd=root)
