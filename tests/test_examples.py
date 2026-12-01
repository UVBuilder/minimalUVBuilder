"""The examples are the reference: building each examples/<folder>/<name>.dict gives exactly
the .fr and .md files stored in examples/ (the date of the .fr aside), with the
config.ini of its folder."""

import re
from pathlib import Path

import pytest

from uvbuilder.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'
PROTOMODELS = sorted(EXAMPLES.glob('*/*.dict'))


def _undated(text):
    return re.sub(r'Date    -> "[^"]*"', 'Date    -> ""', text)


@pytest.mark.parametrize('protomodel', PROTOMODELS, ids=lambda p: p.stem)
def test_example_is_reproduced(protomodel, tmp_path):
    config = protomodel.parent / 'config.ini'
    assert main(['build', '-i', str(protomodel), '-o', str(tmp_path), '-c', str(config)]) == 0
    built = sorted(p.name for p in tmp_path.iterdir() if p.is_dir())
    stored = sorted(p.name for p in protomodel.parent.iterdir() if p.is_dir())
    assert built == stored
    # the summary, below its first line (which names the output folder)
    summary = lambda folder: (folder / 'summary.txt').read_text(encoding='utf-8').split('\n', 1)[1]
    assert summary(tmp_path) == summary(protomodel.parent)
    for name in built:
        for suffix in ('.fr', '.md'):
            new = (tmp_path / name / f'{name}{suffix}').read_text(encoding='utf-8')
            old = (protomodel.parent / name / f'{name}{suffix}').read_text(encoding='utf-8')
            assert _undated(new) == _undated(old), f'{name}{suffix}'
