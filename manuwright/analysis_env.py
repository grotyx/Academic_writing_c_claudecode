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
    if marker.is_file() and marker.read_text(encoding='utf-8').strip() != here:
        raise ValueError(f'the analysis environment {env} belongs to another paper folder '
                         f'({marker.read_text(encoding="utf-8").strip()}); give this paper its own paper_id in '
                         'project.json')
    if env.is_dir() and not marker.is_file():
        marker.write_text(here + '\n', encoding='utf-8')


def build(root, paper_id, run=subprocess.run):
    if not shutil.which('uv'):
        raise ValueError('uv is needed for the analysis environment: https://docs.astral.sh/uv/ '
                         '(macOS: brew install uv, or curl -LsSf https://astral.sh/uv/install.sh | sh)')
    requirements = root / 'data' / 'requirements.txt'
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
    (root / 'data' / 'environment.lock.txt').write_text(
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


def plan_problem(root, script=None):
    """Why this paper's analysis plan does not allow running analysis, else None (the same check as the hook).
    A script under data/<paper>/ also needs that paper's own plan (multi-paper projects, Rule 7)."""
    from manuwright.cli import ENGINE
    config = json.loads((root / 'project.json').read_text(encoding='utf-8'))
    if not isinstance(config, dict):
        return 'project.json must hold a JSON object'
    name = config.get('analysis_plan') or 'data/analysis_plan.md'
    plan = (root / str(name)).resolve()
    if not plan.is_relative_to(root.resolve()):
        return f'analysis_plan escapes the paper folder: {name}'
    sys.path.insert(0, str(ENGINE / 'scripts' / 'hooks'))
    sys.path.insert(0, str(ENGINE / 'scripts'))
    try:
        from enforce_gates import plan_problem as check, analysis_plan_for, paper_folder
    finally:
        del sys.path[:2]
    # A script in a paper folder under data/ uses that paper's plan (as the hook does), any other script the
    # manifest's plan. A linked script is judged both where the link sits and where it leads; each plan applies.
    plans = [plan]
    if script is not None:
        script = Path(script)
        target = script.resolve()
        if not target.is_relative_to(root.resolve()):
            return f'{script} leads outside the paper folder; run scripts that live in it'
        data = (root / 'data').resolve()
        # where the script was asked for, inside the paper and with no link inside the paper followed (only a
        # link to the paper folder itself, /tmp -> /private/tmp, is folded); and where it really is
        asked = Path(os.path.normpath(os.path.abspath(script)))
        alias = next((parent for parent in [asked, *asked.parents] if parent.resolve() == root.resolve()), None)
        asked = root.resolve() / asked.relative_to(alias) if alias is not None else asked
        plans = []
        for place in dict.fromkeys([asked, target]):
            if place.is_relative_to(data) and paper_folder(data, place) != data:
                own = analysis_plan_for(place).resolve()
                if not own.is_relative_to(root.resolve()):
                    return f'analysis plan escapes the paper folder: {own}'
                plans.append(own)
            else:
                plans.append(plan)
    for item in dict.fromkeys(plans):
        problem = check(item, 'analysis')
        label = item.relative_to(root.resolve()).as_posix() if item.is_relative_to(root.resolve()) else str(item)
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
        problem = plan_problem(root, script)
        args = [str(script.resolve()), *args[1:]]  # the file that was checked runs, from the paper folder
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
