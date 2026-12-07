"""v1.11.4: fixes from the cloud review of v1.10.16 ... v1.11.3 (261207). Synthetic data only."""
import json

from harness.project import checker
from tests.test_paths import hook
from tests.test_review_v1111 import CLAIM, put
from tests.test_v1_10_features import module, paper


def test_hook_gates_a_paper_without_a_manifest_from_a_parent_or_drafts_folder(tmp_path):
    gates = hook()
    put(tmp_path, 'paper1/data/raw.csv', 'a\n1\n')
    put(tmp_path, 'paper1/drafts/notes.md', 'x')
    # a session opened above the paper, or inside its drafts/: the plan rules still apply
    assert gates.decide_path(str(tmp_path), str(tmp_path / 'paper1/data/py/model.py'))
    assert gates.decide_path(str(tmp_path / 'paper1/drafts'), str(tmp_path / 'paper1/drafts/05_results.md'))
    # the paper folder itself as cwd
    assert gates.decide_path(str(tmp_path / 'paper1'), 'drafts/05_results.md')


def test_cover_letter_and_dated_notes_are_not_sections(tmp_path):
    gates = hook()
    put(tmp_path, 'project.json', '{}')
    put(tmp_path, 'drafts/x.md', 'x')
    assert gates.decide_path(str(tmp_path), 'drafts/00_cover_letter.md') is None
    assert gates.decide_path(str(tmp_path), 'drafts/20240501_meeting.md') is None
    assert gates.decide_path(str(tmp_path), 'drafts/10_appendix.md')


def test_blocks_split_by_blank_lines_record_phase_once():
    gate = checker('check_gate')
    text = ('phase: Phase 4\nartifact: drafts/05_results.md\nstatus: PASS\nround: 1\n\n'
            'phase: Phase 4\nartifact: drafts/06_discussion.md\nstatus: PASS\n')
    entries = gate.parse_gate_entries(text)
    assert [e.fields['artifact'] for e in entries] == ['drafts/05_results.md', 'drafts/06_discussion.md']
    assert all(not e.duplicates and e.fields['phase'] == 'Phase 4' for e in entries)


def test_revision_gate_that_names_the_letter_as_artifact_still_binds(tmp_path):
    gate = checker('check_gate')
    resp = put(tmp_path, 'resp.md', '# L\n')
    ledger = put(tmp_path, 'g.GATE.md', 'artifact: resp.md\nstatus: PASS\nchecks:\n  revision_claims: PASS\n')
    result = gate.check_gate(ledger, max_round=2, base_dir=tmp_path, cross_checks=[('revision_claims', resp)])
    assert not any('mismatch' in f.reason for f in result.failures)


def test_hand_spelled_binding_source_is_kept(tmp_path, monkeypatch):
    bind = module('bind_results')
    config = paper(tmp_path, '# Results\n\nMean EBL was 178.4 mL after MIS-TLIF.\n')
    (tmp_path / 'review/bindings_overrides.json').write_text(json.dumps({'tables': {'results/outcomes.csv': {
        'timepoint': 'during surgery', 'population': 'all patients', 'comparison': 'MIS vs open', 'unit': 'mL'}}}),
        encoding='utf-8')
    monkeypatch.chdir(tmp_path)
    assert bind.main(['--write']) == 0
    manifest = tmp_path / 'review/result_bindings.json'
    data = json.loads(manifest.read_text(encoding='utf-8'))
    for record in data['results']:
        record['source']['file'] = './' + record['source']['file']
    manifest.write_text(json.dumps(data), encoding='utf-8')
    config = json.loads((tmp_path / 'project.json').read_text(encoding='utf-8'))
    assert bind.propose(tmp_path, config)['report']['kept']


def test_env_follows_a_moved_paper_but_not_another_paper(tmp_path):
    from manuwright.analysis_env import OWNER, claim_env
    env = tmp_path / 'envs/demo'
    env.mkdir(parents=True)
    (env / OWNER).write_text(str(tmp_path / 'gone') + '\n', encoding='utf-8')
    claim_env(env, tmp_path / 'moved')  # the old folder holds no paper any more
    assert (env / OWNER).read_text(encoding='utf-8').strip() == str((tmp_path / 'moved').resolve())
    put(tmp_path, 'other/project.json', '{}')
    (env / OWNER).write_text(str(tmp_path / 'other') + '\n', encoding='utf-8')
    try:
        claim_env(env, tmp_path / 'moved')
        raise AssertionError('another paper\'s env was taken')
    except ValueError:
        pass


def test_filled_korean_brackets_are_not_template_prompts():
    pv = checker('plan_validation')
    assert pv.find_placeholder('Primary outcome [주요 비교: A vs B]\n') is None
    assert pv.find_placeholder('- 결과 [측정 방법 및 시점]\n')


def test_revision_claims_reports_a_section_outside_the_paper(tmp_path):
    rc = checker('check_revision_claims')
    put(tmp_path, 'paper/project.json', '{}')
    put(tmp_path, 'paper/drafts/05_results.md', 'Old.')
    put(tmp_path, 'other/05_results.md', 'New.')
    letter = put(tmp_path, 'paper/drafts/revision/REV1/response_REV1.md',
                 CLAIM.format(tmp_path / 'other/05_results.md'))
    result = rc.check_revision_claims(letter, draft_root=tmp_path / 'paper/drafts', strict=True)
    assert not result.passed
