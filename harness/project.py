"""Project manifests, immutable dependency snapshots, and verification profiles."""
from __future__ import annotations
import importlib.util
import json
import re
from pathlib import Path
from . import paths
from .results import inside, digest, plain_name, validate_bindings

REPO = Path(__file__).resolve().parents[1]
STUDY_TYPES = {'original_research', 'systematic_review', 'narrative_review', 'case_report'}
SEMANTIC_CHECKS = {'constraint', 'citation_semantics', 'data_semantics', 'logic', 'style', 'reporting'}


def checker(name):
    spec = importlib.util.spec_from_file_location(name, REPO / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_project(path, missing_ok=False):
    """missing_ok: status on a new paper, where the declared sections are not written yet."""
    path = Path(path).resolve()
    config = json.loads(path.read_text(encoding='utf-8'))
    if config.get('schema_version') != 1 or not config.get('paper_id'):
        raise ValueError('project requires schema_version: 1 and paper_id')
    if not plain_name(config['paper_id']):
        raise ValueError('paper_id must be a plain name (no path separators, dot segments or surrounding spaces)')
    if config.get('study_type') not in STUDY_TYPES:
        raise ValueError('unsupported study_type')
    artifacts = config.get('artifacts')
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError('artifacts must list manuscript sections in publication order')
    # supplements: supplementary tables/figures (e.g. drafts/supp_table_1.md) -- checked like tables,
    # built as separate supplementary files, never numbered as main Table N.
    listed = artifacts + config.get('tables', []) + config.get('supplements', []) + config.get('figures', [])
    resolved = [inside(path.parent, item) for item in listed]
    if len(resolved) != len(set(resolved)):
        raise ValueError('duplicate artifact paths')
    missing = [str(item.relative_to(path.parent)) for item in resolved if not item.is_file()]
    if missing and not missing_ok:
        raise ValueError('one or more declared artifacts are missing: ' + ', '.join(missing))
    for key in ('evidence', 'draft_plan'):
        if not inside(path.parent, config[key]).is_file():
            raise ValueError(f'missing {key}')
    if True:  # verify overwrites the state file (default review/state.json): it must never be an input
        state = inside(path.parent, config.get('state', 'review/state.json'))
        inputs = set(resolved) | {path} | {inside(path.parent, config[k]) for k in (
            'evidence', 'draft_plan', 'analysis_plan', 'result_bindings', 'response', 'comments', 'ai_usage',
            'checklist', 'terminology', 'style_spec', 'tracked_baseline', 'semantic_review', 'human_signoff')
            if isinstance(config.get(k), str) and config[k]}
        inputs |= {inside(path.parent, item) for key in ('dependencies', 'review_sources')
                   for item in config.get(key) or [] if isinstance(item, str) and item}
        # inputs that may not exist yet but are read once they do (cached reference metadata, figure provenance)
        inputs |= {inside(path.parent, config['evidence']).with_name('reference_metadata.json')}
        inputs |= {figure.with_name(figure.name + '.provenance.json')  # as written and as make_figure reads it
                   for item in config.get('figures') or [] if isinstance(item, str) and item
                   for figure in (path.parent / paths.key(item), inside(path.parent, item))}
        if (not state.is_relative_to((path.parent / 'review').resolve()) or state.suffix.lower() != '.json'
                or state.name.lower().endswith('.approval.json') or state in inputs):
            raise ValueError('state must be a .json file under review/ that is not also a project input')
    for key in ('analysis_not_applicable', 'numbers_not_applicable'):
        if key in config and not (isinstance(config[key], str) and config[key].strip()):
            raise ValueError(f'{key} must be a written reason, not true or a blank string')
    # a revision artifact, by where it is declared or where it really is (a link, "./", any case)
    declared = [a for key in ('artifacts', 'tables', 'supplements', 'figures') for a in config.get(key) or []
                if isinstance(a, str)]
    revision_inputs = config.get('comments') or any(
        in_revision(path.parent, place) for a in declared for place in (path.parent / paths.key(a), inside(path.parent, a)))
    if revision_inputs and not (config.get('response') and config.get('comments')):
        raise ValueError('a revision (reviewer comments or revision/REVn artifacts) needs both "response" and '
                         '"comments", or its revision checks would be skipped')
    if not config.get('analysis_plan') and not config.get('analysis_not_applicable'):
        raise ValueError('provide analysis_plan or an explicit analysis_not_applicable reason')
    if config['study_type'] == 'original_research' and not config.get('analysis_plan'):
        raise ValueError('original research requires an analysis plan')
    for item in config.get('numeric_artifacts', []):
        if inside(path.parent, item) not in resolved:
            raise ValueError('numeric_artifacts must be in artifacts, tables or supplements')
    if config.get('tracked_baseline'):  # the submitted manuscript_*.md a revision build is tracked against
        baseline = inside(path.parent, config['tracked_baseline'])
        if not baseline.is_file() or baseline.suffix.lower() != '.md':
            raise ValueError('tracked_baseline must be an existing .md file (the merged manuscript of an earlier build)')
    # numeric_allow: numbers that are not results ("12 months", "Python 3.12"), each with a reason
    allow = config.get('numeric_allow', [])
    if not isinstance(allow, list) or any(
            not isinstance(e, dict) or not isinstance(e.get('text'), str) or not e['text'].strip()
            or not re.search(r'\d', e['text']) or not isinstance(e.get('reason'), str) or not e['reason'].strip()
            or ('artifact' in e and (not isinstance(e['artifact'], str) or inside(path.parent, e['artifact']) not in resolved))
            for e in allow):
        raise ValueError('numeric_allow entries need "text" (with a number), a nonempty "reason" and, if given, '
                         'an "artifact" listed in artifacts, tables or supplements')
    unbound = config.get('figures_unbound', {})  # figures not drawn from results (flow diagram, photo), with a reason
    figures = {inside(path.parent, item) for item in config.get('figures', [])}
    if not isinstance(unbound, dict) or any(
            not isinstance(reason, str) or not reason.strip() or inside(path.parent, name) not in figures
            for name, reason in unbound.items()):
        raise ValueError('figures_unbound maps a figure listed in "figures" to a nonempty reason')
    number_of = re.compile(r'table[_\- ]?(\d+)', re.I)
    seen = {}
    for item in config.get('tables', []):
        if re.search(r'supp', Path(item).stem, re.I):
            raise ValueError(f'{item} looks supplementary: list it under "supplements", not "tables" '
                             '(a main table number must not be reused)')
        match = number_of.search(Path(item).stem)
        if match and match.group(1) in seen:
            raise ValueError(f'{item} and {seen[match.group(1)]} would both be Table {match.group(1)}')
        if match:
            seen[match.group(1)] = item
    listed = set(resolved[:len(artifacts)])
    if config.get('abstract') and inside(path.parent, config['abstract']) not in listed:
        raise ValueError('abstract must be one of the published artifacts')
    if not config.get('abstract') and any(re.search(r'abstract', Path(a).stem, re.I) for a in artifacts):
        raise ValueError('an abstract artifact is published; declare it in the abstract field')
    for key in ('terminology', 'style_spec'):
        if config.get(key) and not inside(path.parent, config[key]).is_file():
            raise ValueError(f'missing {key}')
    if config.get('journal') and config['journal'] not in checker('journal_styles').STYLES:
        raise ValueError('unknown journal preset: ' + str(config['journal']) + ' (see scripts/journal_styles.py)')
    outputs = {}  # what build will write for each declared file: two sources must not share one output
    cr = checker('check_crossrefs')
    named = [(item, 'title_page') for item in artifacts if Path(item).name.startswith('01_title')]
    named += [(item, 'table_' + (cr.TABLE_FILE_RE.search(Path(item).stem) or [None, Path(item).stem])[1])
              for item in config.get('tables', [])]
    named += [(item, 'supplementary_' + re.sub(r'^supp(?:lementary)?[_-]?', '', Path(item).stem, flags=re.I))
              for item in config.get('supplements', [])]
    named += [(item, 'figure_' + (cr.FIGURE_FILE_RE.search(Path(item).stem) or [None, Path(item).stem])[1]
               + Path(item).suffix.lower()) for item in config.get('figures', [])]
    for item, output in named:
        if output.casefold() in outputs:
            raise ValueError(f'{outputs[output.casefold()]} and {item} would both be built as {output}; rename one')
        outputs[output.casefold()] = item
    return path, config


def unwritten_sections(root, config):
    """Draft profile: drop declared files not written yet from config (in place) and name them."""
    gone = []
    for key in ('artifacts', 'tables', 'supplements', 'figures', 'numeric_artifacts'):
        kept = []
        for item in config.get(key, []):
            (kept if (root / item).is_file() else gone).append(item)
        config[key] = kept
    if config.get('abstract') and not (root / config['abstract']).is_file():
        config.pop('abstract')
    if gone:
        config['numeric_exemptions'] = {k: v for k, v in config.get('numeric_exemptions', {}).items() if k not in gone}
    return list(dict.fromkeys(gone))


def gate_problem(root, config):
    """Rule 9: the latest ledger entry for every gated file of this paper is a PASS whose recorded hash is still
    current. Ledgers sit in review/gates/ or, for one paper of several, review/<paper>/gates/; an entry for a file
    this project does not declare (another paper, a retired file) is not this paper's gate."""
    gate = checker('check_gate')
    declared = {gate.normalize_path(item) for key in ('artifacts', 'tables', 'supplements', 'figures')
                for item in config.get(key, [])}
    declared |= {gate.normalize_path(config[key]) for key in ('draft_plan', 'analysis_plan') if config.get(key)}
    latest = {}
    for ledger in paths.files(root / 'review', '.md'):
        if not ledger.name.endswith('.GATE.md') or ledger.name.startswith('_') or ledger.parent.name != 'gates':
            continue
        for entry in gate.parse_gate_entries(ledger.read_text(encoding='utf-8')):
            artifact = gate.normalize_path(entry.fields.get('artifact', ''))
            if artifact in declared:
                latest[artifact] = (entry, ledger.relative_to(root).as_posix())
    problems = []
    for artifact, (entry, ledger) in latest.items():
        status = gate.normalize_status(entry.fields.get('status', ''))
        if status != 'PASS':
            problems.append(f'{artifact} is {status or "unrecorded"} ({ledger})')
            continue
        if gate.round_problem(entry):  # the same limit `manuwright gate` applies
            problems.append(f'{artifact}: {gate.round_problem(entry)} ({ledger})')
            continue
        recorded = entry.provenance.get('artifact', '').strip().removeprefix('sha256:').lower()
        target = inside(root, artifact)
        if recorded and target.is_file() and not gate.hash_is_current(target, recorded):
            problems.append(f'{artifact} changed since its PASS ({ledger}): verify it again')
    return 'gate not passed: ' + '; '.join(problems) if problems else True


def snapshot(path, config):
    root = path.parent
    files = {path}
    def declared(item):  # the file, and where it is declared when that differs (a link in the path or the name)
        return {inside(root, item)} | ({root / paths.key(item)} if (root / paths.key(item)).exists() else set())

    for key in ('artifacts', 'tables', 'supplements', 'figures', 'dependencies'):
        for item in config.get(key, []):
            files.update(declared(item))
    for key in ('evidence', 'draft_plan', 'analysis_plan', 'result_bindings', 'abstract',
                'response', 'comments', 'ai_usage', 'checklist', 'terminology', 'style_spec', 'tracked_baseline'):
        if config.get(key):
            record = inside(root, config[key])
            # Submission records are written late; before they exist a draft profile must still
            # run. The submission profile blocks on their absence separately.
            if key in ('ai_usage', 'checklist', 'result_bindings') and not record.exists():
                continue
            files.update(declared(config[key]))
    reference = (config.get('docx') or {}).get('reference') if isinstance(config.get('docx'), dict) else None
    if reference:  # the Word template shapes the built manuscript
        files.add(inside(root, reference))
    metadata = inside(root, config['evidence']).with_name('reference_metadata.json') if config.get('evidence') else None
    if metadata and metadata.exists() and not metadata.is_symlink():  # cached PubMed metadata shapes the journal-formatted bibliography
        files.add(metadata)
    for key in ('draft_plan', 'analysis_plan'):
        if config.get(key):
            receipt = (root / paths.key(config[key])).with_suffix('.approval.json')  # next to the plan as declared
            if receipt.exists() and not receipt.is_symlink():
                files.add(receipt)
    # figures drawn by `manuwright figure`: their provenance and the spec/CSV it names
    files.update(checker('make_figure').dependencies(root, config.get('figures', [])))
    if config.get('results'):
        directory = inside(root, config['results'])
        if not directory.is_dir():
            raise ValueError('results directory not found')
        # the same CSV set check_numbers reads: regular files inside results/, never a link out of it
        files.update(paths.files(directory, '.csv'))
    if config.get('result_bindings') and inside(root, config['result_bindings']).exists():
        bindings = json.loads(inside(root, config['result_bindings']).read_text(encoding='utf-8'))
        files.update(inside(root, item['source']['file']) for item in bindings['results'])
    if config.get('response'):
        # the earlier versions check_revision_claims compares against, found by the same functions it uses
        found = []
        try:  # a linked revision folder is an error the revision check reports (BLOCKED)
            response = response_of(root, config)
            rc = checker('check_revision_claims')
            draft_root = rc.infer_draft_root(response, default=drafts_of(root))
            # every drafts folder the revision checks look in (the letter's, each artifact's own: drafts/paper2/)
            # and all its revision folders: a newer revised section anywhere changes what revision_scope accepts
            bases = {draft_root} | {rc.infer_draft_root(inside(root, item), default=draft_root)
                                    for key in ('artifacts', 'tables', 'supplements') for item in config.get(key) or []}
            if response.is_file():
                for claim in rc.parse_change_blocks(response.read_text(encoding='utf-8')):
                    revised = rc.resolve_revised_section_path(claim, response, draft_root)
                    original = rc.resolve_original_section_path(claim, response, draft_root, revised)
                    found += [f for f in (revised, original) if f is not None]
                    bases.add(rc.infer_draft_root(revised, default=draft_root) if revised else draft_root)
            for base in bases:
                found += paths.files(base, '.md', recursive=False)
                for number in rc.revision_numbers(base):
                    found += paths.files(rc.revision_folder(base, number) or base / '.none', '.md')
        except ValueError:
            pass
        files.update(f for f in found if f.is_file() and f.resolve().is_relative_to(root.resolve()))
    # Content and membership both matter; adding/deleting a dependency invalidates review. Keyed by the path
    # inside the paper ("review/../drafts/x.md" and "/tmp/..." spellings are one key); a linked file also
    # records the file it leads to, so pointing the link elsewhere changes the snapshot.
    result = {}
    for file in files:
        for place in (file, file.resolve()):
            key = paths.relative(root, place)
            if key is not None:
                result[key.as_posix()] = digest(file)  # one spelling on every OS
    result = dict(sorted(result.items()))
    # A review is also bound to the checker implementation and terminology rules.
    for folder in ('harness', 'scripts'):
        for file in sorted((REPO / folder).rglob('*.py')):
            result['@engine/' + file.relative_to(REPO).as_posix()] = digest(file)
    result['@engine/Style/terminology.md'] = digest(REPO / 'Style/terminology.md')
    return result


def version_tuple(text):
    """'1.10' -> (1, 10, 0): padded to three parts so ==1.10 matches 1.10.0."""
    parts = [int(part) for part in re.findall(r'\d+', str(text))[:3]]
    return tuple(parts + [0] * (3 - len(parts)))


def engine_problem(spec, version):
    """Check an optional manifest pin such as '>=1.8,<1.9' against an engine version."""
    ops = {'>=': lambda a, b: a >= b, '<=': lambda a, b: a <= b, '==': lambda a, b: a == b,
           '>': lambda a, b: a > b, '<': lambda a, b: a < b}
    for clause in filter(None, (c.strip() for c in str(spec).split(','))):
        match = re.fullmatch(r'(>=|<=|==|>|<)\s*v?(\d+(?:\.\d+){0,2})', clause)
        if not match:
            return f'invalid engine pin clause: {clause!r}'
        if not ops[match.group(1)](version_tuple(version), version_tuple(match.group(2))):
            return f'engine {version} does not satisfy project pin {spec!r}'
    return None


def explain(result, limit=5):
    """Checker result -> True, or the first few issues with artifact/line detail."""
    if result.passed:
        return True
    issues = getattr(result, 'failures', None) or getattr(result, 'issues', None) or []
    lines = ['; '.join(f'{k}={v}' for k, v in issue._asdict().items()) if hasattr(issue, '_asdict') else str(issue)
             for issue in issues[:limit]]
    more = f' (+{len(issues) - limit} more)' if len(issues) > limit else ''
    return (' | '.join(lines) or 'check failed') + more


def completion_problem(key, value):
    """Validate submission completion records (docs/harness_guide.md, Submission output)."""
    if not isinstance(value, dict) or not str(value.get('reviewed_by') or '').strip():
        return f'{key}: object with nonempty reviewed_by required'
    if key == 'ai_usage':
        problems = checker('ai_disclosure').record_problems(value)
        return ' | '.join(problems) if problems else None
    for field in ('guideline', 'version', 'source_url'):
        if not str(value.get(field) or '').strip():
            return f'checklist: missing {field}'
    items = value.get('items')
    if not isinstance(items, list) or not items:
        return 'checklist: items must be a nonempty list'
    seen, open_items = set(), []
    for item in items:
        ident = str(item.get('id') or '').strip() if isinstance(item, dict) else ''
        if not ident or ident in seen:
            return f'checklist: every item needs a unique nonempty id ({ident or "missing"})'
        seen.add(ident)
        if item.get('status') == 'PASS':
            if not str(item.get('location') or '').strip():
                return f'checklist item {ident}: PASS requires a manuscript location'
        elif item.get('status') == 'NOT_APPLICABLE':
            if not str(item.get('reason') or '').strip():
                return f'checklist item {ident}: NOT_APPLICABLE requires a reason'
        elif item.get('status') in ('FAIL', 'BLOCKED'):  # an honest "not met yet": valid, but not submittable
            what = str(item.get('item') or item.get('title') or item.get('reason') or '').strip()
            open_items.append(f"{ident} {item['status']}" + (f' ({what[:80]})' if what else ''))
        else:
            return f'checklist item {ident}: status must be PASS, NOT_APPLICABLE, FAIL or BLOCKED'
    return 'checklist: not met yet: ' + ', '.join(open_items) if open_items else None


def receipt_problem(path, dependencies, *, human=False):
    data = json.loads(path.read_text(encoding='utf-8'))
    expected = 'approved' if human else 'PASS'
    blank = lambda key: not (isinstance(data.get(key), str) and data[key].strip())  # noqa: E731
    if data.get('status') != expected or blank('reviewer'):
        return 'missing reviewer or successful status'
    if data.get('dependencies') != dependencies:
        return 'stale/incomplete review dependencies'
    if human:
        if blank('decision_reference'):
            return 'missing human decision reference'
    else:
        if data.get('method') not in {'independent', 'human'}:
            return 'independent or human semantic review is required'
        if any(data.get('checks', {}).get(key) != 'PASS' for key in SEMANTIC_CHECKS):
            return 'required semantic checks are missing or failed'
        if data.get('findings') != []:
            return 'unresolved semantic findings'
    return None


def response_of(root, config):
    """The response letter where it is declared; a link on the way is an error (the revision folders it names would
    be another paper's)."""
    return paths.confined(root, paths.absolute(config['response'], root))


def drafts_of(root):
    """The paper's drafts folder in any case (Drafts/); drafts/ when there is none yet."""
    return paths.child(root, 'drafts') or root / 'drafts'


def in_revision(root, file):
    """file lies in a revision/REV<n>/ folder below the paper folder (any case, '..' folded)."""
    below = paths.parts(root, file) or ()
    return any(a == 'revision' and re.fullmatch(r'rev\d+', b) for a, b in zip(below, below[1:]))


def revision_scope(root, config, artifacts):
    module = checker('check_revision_claims')
    response = response_of(root, config)
    draft_root = module.infer_draft_root(response, default=drafts_of(root))
    included = set(artifacts)
    for claim in module.parse_change_blocks(response.read_text(encoding='utf-8')):
        revised = module.resolve_revised_section_path(claim, response, draft_root)
        if revised is None or revised.resolve() not in included:
            return 'revision claim target is absent from submission artifacts'
    revision = module.infer_revision_id(response)
    for artifact in artifacts:
        stem = re.sub(r'_REV\d+$', '', artifact.stem, flags=re.I)
        # drafts/paper2/ for its own files: above its revision folder, or the folder of a first draft
        first_draft = artifact.parent if artifact.is_relative_to(drafts_of(root).resolve()) else draft_root
        base = module.infer_draft_root(artifact, default=first_draft)
        # the revision of the letter; a letter without one (review/response.md): the newest on disk
        top = int(revision[3:]) if revision else max(module.revision_numbers(base), default=0)
        latest = next((f.resolve() for n in range(top, 0, -1)
                       for f in [paths.section_file(module.revision_folder(base, n), stem, n)] if f is not None), None)
        if latest is not None and artifact != latest:
            return f'stale revision artifact: {artifact.name}; use {latest.name}'
    return True


def numeric_scope(root, config, artifacts, number_checker):
    included = {inside(root, name) for name in config.get('numeric_artifacts', [])}
    exemptions = config.get('numeric_exemptions', {})
    if not isinstance(exemptions, dict):
        return 'numeric_exemptions must map artifact paths to reasons'
    excluded = {inside(root, name): reason for name, reason in exemptions.items()}
    if any(p not in artifacts or p in included or not isinstance(reason, str) or not reason.strip()
           for p, reason in excluded.items()):
        return 'invalid numeric exemption: use an omitted artifact and a nonempty reason'
    tables = {inside(root, name) for name in config.get('tables', []) + config.get('supplements', [])}
    for artifact in artifacts:
        if artifact in included or artifact.name.startswith(('01_title', '08_references')):
            continue
        if not number_checker.iter_artifact_numbers(artifact):
            continue
        core = artifact in tables or bool(re.search(r'(?:abstract|results)', artifact.stem, re.I))
        if artifact not in excluded or core:
            return f'unchecked numeric artifact: {artifact.relative_to(root)}'
    return True


def verify(path, profile='draft'):
    path, config = load_project(path, missing_ok=profile == 'draft')
    root = path.parent
    checks = []
    def record(name, state, detail=''):
        checks.append({'check': name, 'status': state, 'detail': detail})
    unwritten = unwritten_sections(root, config) if profile == 'draft' else []
    if unwritten:  # a paper before or during drafting: check what exists (plans, tables), report the rest
        record('sections_written', 'BLOCKED', 'not written yet: ' + ', '.join(unwritten))
    def run(name, action):
        try:
            value = action()
            record(name, 'PASS' if value is None or value is True else 'FAIL', '' if value in (None, True) else str(value))
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError) as exc:
            record(name, 'BLOCKED', f'{type(exc).__name__}: {exc}' if not str(exc) else str(exc))
    if config.get('engine'):
        from . import __version__
        problem = engine_problem(config['engine'], __version__)
        record('engine_pin', 'BLOCKED' if problem else 'PASS', problem or '')
    artifacts = [inside(root, item) for item in config['artifacts'] + config.get('tables', []) + config.get('supplements', [])]
    initial = snapshot(path, config)
    state = paths.relative(root, inside(root, config.get('state', 'review/state.json')))
    if state is not None and state.as_posix() in initial:  # verify writes the state: it must not be an input
        raise ValueError(f'state {state.as_posix()} is also a project input (it would be overwritten); choose another')
    cc = checker('check_citations')
    run('citations', lambda: explain(cc.check_citations(artifacts, evidence_path=inside(root, config['evidence']))))
    lint = checker('lint_manuscript')
    def lint_check():
        registry = inside(root, config['terminology']) if config.get('terminology') else lint.TERMINOLOGY_FILE
        terms = lint.load_forbidden_terms(registry)
        issues = [issue for artifact in artifacts for issue in lint.lint_file(artifact, terms)]
        if not issues:
            return True
        shown = ' | '.join(f'{code} {Path(path).name}:{line} {message}' for code, path, line, message in issues[:5])
        return f'{len(issues)} lint findings: {shown}'
    run('manuscript_lint', lint_check)
    if config.get('style_spec'):
        style = checker('check_style')
        def style_check():
            targets = style.parse_spec_targets(inside(root, config['style_spec']))
            if not targets:
                raise ValueError('style_spec has no parsable Target Metrics')
            issues = [f'{a.name}: {msg}' for a in artifacts for msg in style.check_file(a, targets)[1]]
            return True if not issues else ' | '.join(issues)
        run('style_metrics', style_check)
    plan_module = checker('plan_validation')
    for key, kind in [('draft_plan', 'draft'), ('analysis_plan', 'analysis')]:
        if not config.get(key):
            record(key, 'NOT_APPLICABLE', config['analysis_not_applicable']); continue
        def validate_plan(key=key, kind=kind):
            plan = paths.confined(root, root / paths.key(config[key]))  # never a link (another paper's plan)
            text = plan.read_text(encoding='utf-8')
            missing = plan_module.validate_plan_content(text, kind)
            if missing:
                return 'missing/empty sections: ' + plan_module.describe_missing(missing)
            placeholder = plan_module.find_placeholder(text)
            if placeholder:
                return f'unfilled template placeholder: {placeholder.group(0)[:60]}'
            if not plan_module.has_checked_approval(text):
                return 'missing checked approval line'
            return plan_module.approval_problem(plan, required=profile != 'draft')
        run(key, validate_plan)
    numeric = config.get('numeric_artifacts', [])
    cn = checker('check_numbers')
    cn.select_manifest(root, config.get('numeric_allow', []))  # only this hashed, validated manifest exempts
    run('numeric_scope', lambda: numeric_scope(root, config, artifacts, cn))
    if config.get('numeric_allow'):
        def allowed():
            count, unmatched = cn.allow_report(root, config['numeric_allow'], artifacts)
            if unmatched and not unwritten:  # the text may sit in a section not written yet
                return 'numeric_allow text found nowhere (remove or fix it): ' + '; '.join(unmatched)
            record('numeric_allow', 'PASS', f'{count} number(s) exempted as non-results (see project.json reasons)')
            return 'recorded'
        try:
            outcome = allowed()
            if outcome != 'recorded':
                record('numeric_allow', 'FAIL', outcome)
        except (OSError, ValueError, KeyError) as exc:
            record('numeric_allow', 'BLOCKED', str(exc))
    if numeric:
        run('number_tokens', lambda: explain(cn.check_numbers([inside(root, item) for item in numeric],
            results_dir=inside(root, config['results']))))
        if config.get('result_bindings') and not inside(root, config['result_bindings']).exists():
            # manuwright init declares the file; `manuwright bind --write` writes it before submission
            record('result_bindings', 'BLOCKED' if profile != 'draft' else 'NOT_APPLICABLE',
                   f"{config['result_bindings']} not written yet: run `manuwright bind --write`.")
        elif config.get('result_bindings'):
            def bound():
                validate_bindings(root, inside(root, config['result_bindings']), config['paper_id'], numeric, cn,
                                  results_dir=inside(root, config['results']) if config.get('results') else None)
            run('result_bindings', bound)
        else:
            record('result_bindings', 'BLOCKED' if profile != 'draft' else 'NOT_APPLICABLE',
                   'Legacy token checking does not validate outcome/group/timepoint/unit; add result_bindings.')
    elif unwritten:
        record('numbers', 'NOT_APPLICABLE', 'no section with results written yet')
    elif config.get('numbers_not_applicable') and config['study_type'] != 'original_research':
        record('numbers', 'NOT_APPLICABLE', config['numbers_not_applicable'])
    else:
        record('numbers', 'BLOCKED', 'Declare numeric_artifacts or a justified non-research exemption.')
    if config.get('abstract'):
        body = [item for item in artifacts if item != inside(root, config['abstract'])]
        abstract = checker('check_abstract')
        abstract._cn.select_manifest(root, config.get('numeric_allow', []))  # its own copy of check_numbers
        run('abstract', lambda: explain(abstract.check_abstract(inside(root, config['abstract']), body)))
    else:
        record('abstract', 'NOT_APPLICABLE', 'No separate abstract declared.')
    cross = checker('check_crossrefs')
    def crossrefs():
        inventory = {'table': set(), 'figure': set()}
        for kind, field, pattern in [('table','tables',cross.TABLE_FILE_RE), ('figure','figures',cross.FIGURE_FILE_RE)]:
            for value in config.get(field, []):
                match = pattern.search(Path(value).stem)
                if not match:
                    return f'{field} filenames must contain a stable number: {value}'
                number = int(match.group(1))
                if number in inventory[kind]:
                    return f'duplicate {kind} number {number}'
                inventory[kind].add(number)
        body = [inside(root, value) for value in config['artifacts']
                if not Path(value).name.startswith(('01_title','08_references','09_figure_legends'))]
        mentions = [mention for art in body for mention in cross.find_mentions(art)]
        for kind in ('table','figure'):
            order = cross.first_mention_order(mentions, kind)
            if set(order) != inventory[kind]:
                return f'{kind} references differ from declared inventory (including empty inventory)'
            if order != sorted(order):
                return f'{kind} first appearances are out of order'
        return True
    if unwritten:  # a table is mentioned first in a section not written yet
        record('crossrefs', 'BLOCKED', 'sections not written yet')
    else:
        run('crossrefs', crossrefs)
    run('gates', lambda: gate_problem(root, config))
    def figures():
        drawn = checker('make_figure')
        notes, failed, blocked = [], [], []
        exempt = {str(inside(root, k)): v for k, v in config.get('figures_unbound', {}).items()}
        for value in config.get('figures', []):
            state, detail = drawn.check(root, config, inside(root, value))
            if state == 'fail':
                failed.append(detail)
            elif state == 'ok':
                notes.append(detail)
            elif str(inside(root, value)) in exempt:
                notes.append(f'{value} not drawn from results: {exempt[str(inside(root, value))]}')
            elif profile == 'draft':
                notes.append(f'{value} unbound (not drawn from results)')
            else:
                blocked.append(value)
        if failed:
            record('figures', 'FAIL', ' | '.join(failed))
        elif blocked:
            record('figures', 'BLOCKED', 'no provenance and no "figures_unbound" reason: ' + ', '.join(blocked)
                   + ' (draw it with manuwright figure, or give the reason)')
        else:
            record('figures', 'PASS' if config.get('figures') else 'NOT_APPLICABLE', '; '.join(notes))
    try:
        figures()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        record('figures', 'BLOCKED', str(exc))
    refs = checker('format_references')
    def bibliography():
        result = refs.build(artifacts, evidence_path=inside(root, config['evidence']), style='numbered',
                            journal=config.get('journal'))
        problems = result.unknown + result.missing_citation + result.incomplete_authors + result.unparsed
        if config.get('response'):  # the response letter gets its own reference list at build
            import tempfile
            from .build import letter_text  # what the built letter prints: no [CHANGE] blocks or comments
            with tempfile.TemporaryDirectory() as tmp:
                shown = Path(tmp) / 'response_visible.md'
                shown.write_text(letter_text(inside(root, config['response']).read_text(encoding='utf-8')),
                                 encoding='utf-8')
                letter = refs.build([shown], evidence_path=inside(root, config['evidence']), style='numbered')
            problems += [f'{i} (response letter)' for i in letter.unknown + letter.missing_citation]
        return True if not problems else 'bibliography incomplete for ' + ', '.join(problems)
    run('bibliography', bibliography)
    if profile == 'revision' or config.get('response'):
        run('revision_scope', lambda: revision_scope(root, config, artifacts))
        run('response_citations', lambda: explain(cc.check_citations([inside(root, config['response'])],
            evidence_path=inside(root, config['evidence']))))
        rc = checker('check_revision_claims')
        run('revision_claims', lambda: explain(rc.check_revision_claims(response_of(root, config), strict=True,
            draft_root=rc.infer_draft_root(response_of(root, config), default=drafts_of(root)))))
        run('response_coverage', lambda: explain(checker('check_response_coverage').check_response_coverage(
            inside(root, config['response']), comments_path=inside(root, config['comments']), strict=True)))
    if profile != 'draft':
        def semantic():
            return receipt_problem(inside(root, config['semantic_review']), initial)
        run('semantic_review', semantic)
    if profile == 'submission':
        run('human_signoff', lambda: receipt_problem(inside(root, config['human_signoff']), initial, human=True))
        def required_json(key):
            return completion_problem(key, json.loads(inside(root, config[key]).read_text(encoding='utf-8')))
        def ai_disclosure():
            failures, blocked = checker('ai_disclosure').check(root, config)
            if failures:
                return ' | '.join(failures)
            if blocked:
                raise ValueError(' | '.join(blocked))
        run('ai_disclosure', ai_disclosure)
        def reporting_checklist():  # items only the author can settle (funding, setting) are BLOCKED, not FAIL
            problem = required_json('checklist')
            if problem and problem.startswith('checklist: not met yet:') and ' FAIL' not in problem:
                raise ValueError(problem)
            return problem
        run('reporting_checklist', reporting_checklist)
        def docx_build():  # what would stop `manuwright build` after this PASS and the signoff
            from .build import build_problems
            problems = build_problems(root, config)
            return '; '.join(problems) if problems else None
        run('docx_build', docx_build)
    if snapshot(path, config) != initial:
        record('snapshot', 'FAIL', 'inputs changed during verification')
    status = 'FAIL' if any(x['status']=='FAIL' for x in checks) else 'BLOCKED' if any(x['status']=='BLOCKED' for x in checks) else 'PASS'
    return {'schema_version': 1, 'paper_id': config['paper_id'], 'profile': profile,
            'status': status, 'checks': checks, 'dependencies': initial}
