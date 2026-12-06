"""v1.11.3: the auxiliary tools follow the one path rule (harness/paths.py): a link on a path they write or read in
the paper or the library is refused, never followed (261206). Synthetic data only."""
import json
import os
import sys
from pathlib import Path

import pytest

from harness.project import checker

LINKS = pytest.mark.skipif(os.name == 'nt', reason='symlinks need privileges on Windows')


def put(root, name, data='x'):
    f = Path(root) / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(data, encoding='utf-8')
    return f


@LINKS
def test_env_build_never_writes_through_a_linked_data_folder(tmp_path, monkeypatch):
    from manuwright import analysis_env
    (tmp_path / 'outside').mkdir()
    paper = tmp_path / 'paper'
    paper.mkdir()
    (paper / 'data').symlink_to(tmp_path / 'outside')
    monkeypatch.setattr(analysis_env.shutil, 'which', lambda name: '/usr/bin/uv')
    with pytest.raises(ValueError):
        analysis_env.build(paper, 'demo', run=lambda *a, **k: None)
    assert not (tmp_path / 'outside/requirements.txt').exists()


@LINKS
def test_library_never_writes_through_a_link(tmp_path, monkeypatch):
    from manuwright import library
    monkeypatch.setenv('MANUWRIGHT_HOME', str(tmp_path / 'home'))
    template = put(tmp_path, 'style.docx')
    monkeypatch.setattr(library, 'docx_styles', lambda: {'s': {'settings': {}, 'template': str(template)}})
    paper = tmp_path / 'paper'
    paper.mkdir()
    (tmp_path / 'ext').mkdir()
    (paper / 'templates').symlink_to(tmp_path / 'ext')
    with pytest.raises(ValueError):
        library.apply_docx_style('s', paper)
    assert not (tmp_path / 'ext/s.docx').exists()

    # a linked terminology file in the new paper is not registered
    put(library.writing(), 'terminology.md', '# terms')
    (paper / 'Style').mkdir()
    (paper / 'Style/terminology.md').symlink_to(put(tmp_path, 'elsewhere/terms.md'))
    updates, _ = library.copy_into_paper(paper)
    assert 'terminology' not in updates

    # import skips a linked source file
    source = tmp_path / 'mine'
    put(source, 'own/a.md')
    (source / 'own/leak.md').symlink_to(put(tmp_path, 'secret.md'))
    assert library.writing_command(['import', str(source)]) == 0
    assert (library.writing() / 'own/a.md').exists() and not (library.writing() / 'own/leak.md').exists()


@LINKS
def test_init_refuses_a_broken_link_it_would_write_through(tmp_path, capsys):
    from manuwright import lifecycle
    from manuwright.cli import ENGINE
    paper = tmp_path / 'paper'
    (paper / 'drafts').mkdir(parents=True)
    (paper / 'drafts/draft_plan.md').symlink_to(tmp_path / 'created_by_init.md')
    assert lifecycle.init(ENGINE, [str(paper)]) == 1
    assert not (tmp_path / 'created_by_init.md').exists()
    assert not (paper / 'project.json').exists()


@pytest.mark.skipif(sys.platform != 'darwin', reason='/etc is a link to /private/etc on macOS')
def test_system_folder_sees_a_resolved_etc():
    from manuwright import lifecycle
    assert lifecycle.system_folder(Path('/etc/paper').resolve())


@LINKS
def test_obsidian_skips_a_linked_note(tmp_path):
    from manuwright import obsidian
    vault = tmp_path / 'vault'
    put(tmp_path, 'outside/ext.md', '---\ncitekey: leak2024\n---\n')
    (vault / 'References').mkdir(parents=True)
    (vault / 'References/link.md').symlink_to(tmp_path / 'outside/ext.md')
    assert obsidian.find_note(vault, 'leak2024') is None


def test_style_spec_is_searched_only_inside_the_paper(tmp_path):
    cs = checker('check_style')
    put(tmp_path, 'style_spec.md', '# foreign')
    paper = tmp_path / 'paper'
    put(paper, 'project.json', '{}')
    section = put(paper, 'Drafts/05_results.md')
    assert cs.nearest_spec(section) is None


def test_response_docx_goes_to_the_papers_output(tmp_path):
    cr = checker('compile_response_docx')
    put(tmp_path, 'project.json', '{}')
    letter = put(tmp_path, 'drafts/paper2/Revision/rev1/response_letter_REV1.md')
    assert cr.default_output_path(letter, '261206') == \
        tmp_path / 'output/paper2/revision/REV1/response_letter_REV1_261206.docx'


def test_track_changes_reads_the_given_manifest(tmp_path):
    tc = checker('track_changes')
    put(tmp_path, 'project.json', '{}')
    custom = put(tmp_path, 'custom.json', json.dumps({'docx': {'font_size': 'huge'}}))
    old, new = put(tmp_path, 'a.md', 'Old.'), put(tmp_path, 'b.md', 'New.')
    assert tc.main([str(old), str(new), '-o', str(tmp_path / 'o.docx'), '--project', str(custom)]) != 0


@LINKS
def test_signoff_outside_the_paper_does_not_count(tmp_path):
    ls = checker('library_sync')
    outside = put(tmp_path, 'outside/record.json', '{}')
    paper = tmp_path / 'paper'
    put(paper, 'project.json', json.dumps({'semantic_review': str(outside)}))
    assert not ls.signed_off(paper)
    put(paper, 'review/record.json', '{}')
    put(paper, 'project.json', json.dumps({'semantic_review': 'review/record.json'}))
    assert ls.signed_off(paper)


def test_lint_walks_upper_case_md_files(tmp_path):
    lint = checker('lint_manuscript')
    put(tmp_path, 'drafts/05_RESULTS.MD')
    put(tmp_path, 'drafts/draft_plan.md')
    assert [p.name for p in lint.iter_markdown_files([tmp_path / 'drafts'])] == ['05_RESULTS.MD']
