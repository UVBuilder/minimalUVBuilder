"""fill_param_card.py (fill_script.py): the generated script fills a card as write_card does."""

import ast
import re
import subprocess
import sys
from pathlib import Path

import pytest

from uvbuilder.config import build_options, read_config
from uvbuilder.fill_script import write_fill_script
from uvbuilder.modelBuilder.modelBuilder import ModelBuilder
from uvbuilder.models.slhaBuilder import card_entries, write_card
from uvbuilder.tools.card import set_value

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'
MODELS = ['stop/stop_1', 'stop/stop_2', 'sddm/sddm_2', 'idm/idm_1', 'idm/idm_2', 'ewinos/ew_ymi2l51r_5']


def _models(folder: Path) -> dict:
    """{name: FeynRulesModel} of the example in folder, built as uvbuilder build does."""
    source = next(folder.glob('*.dict'))
    options = build_options(read_config(source.stem, folder / 'config.ini'))
    builder = ModelBuilder(modelData=ast.literal_eval(source.read_text()),
                           possible_dm_reps=options['possible_dm_reps'])
    return {m.name: m for m in builder.generateFeynRulesModels(
        name=options['name'], author=options['author'], version=options['version'])}


def _scaled_inputs(card: Path, inputs, path: Path) -> Path:
    """card with every input value times 1.1, written to path."""
    lines, block = card.read_text().splitlines(), None
    for n, line in enumerate(lines):
        fields = line.split('#')[0].split()
        if fields and fields[0].upper() in ('BLOCK', 'DECAY'):
            block = fields[1].upper() if fields[0].upper() == 'BLOCK' else None
        elif block and fields and (block, tuple(int(f) for f in fields[:-1])) in inputs:
            lines[n] = set_value(line, f'{1.1 * float(fields[-1]):.8e}')
    path.write_text('\n'.join(lines) + '\n')
    return path


@pytest.mark.parametrize('model', MODELS, ids=lambda m: m.split('/')[1])
def test_script_fills_like_write_card(model, tmp_path, recwarn):
    name = Path(model).name
    frm = _models((EXAMPLES / model).parent)[name]
    script = write_fill_script(frm, tmp_path / 'fill_param_card.py')
    card = _scaled_inputs(EXAMPLES / model / f'{name}_UFO' / 'param_card.dat',
                          card_entries(frm)['inputs'], tmp_path / 'card.dat')
    run = subprocess.run([sys.executable, '-I', str(script), str(card), '-o', str(tmp_path / 'script.dat')],
                         capture_output=True, text=True)                 # -I: no uvbuilder on the path
    assert run.returncode == 0, run.stderr
    reference = write_card(frm, card, tmp_path / 'reference.dat')
    assert (tmp_path / 'script.dat').read_text() == reference.read_text()


def test_script_rejects_the_card_of_another_model(tmp_path):
    script = write_fill_script(_models(EXAMPLES / 'sddm')['sddm_2'], tmp_path / 'fill_param_card.py')
    other = EXAMPLES / 'stop' / 'stop_2' / 'stop_2_UFO' / 'param_card.dat'
    run = subprocess.run([sys.executable, '-I', str(script), str(other), '-o', str(tmp_path / 'x.dat')],
                         capture_output=True, text=True)
    assert run.returncode == 1 and 'is IzPhiC3I1Y4B1ChiI1Y0uRbar, expected IyChiI1Y0ChiI2Y3' in run.stderr


def test_script_logs_every_change_and_prints_a_summary(tmp_path):
    frm = _models(EXAMPLES / 'sddm')['sddm_2']
    script = write_fill_script(frm, tmp_path / 'fill_param_card.py')
    card = _scaled_inputs(EXAMPLES / 'sddm' / 'sddm_2' / 'sddm_2_UFO' / 'param_card.dat',
                          card_entries(frm)['inputs'], tmp_path / 'card.dat')
    run = subprocess.run([sys.executable, '-I', str(script), str(card)], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    lines = run.stdout.splitlines()
    assert lines[0] == f'{card}:' and lines[1].startswith('  MZ1 = ') and lines[-1].endswith('fill_param_card.log')
    assert any(re.fullmatch(r'  UMIXMZ1Z2Z3: [1-9]\d* entries changed', line) for line in lines)
    log = (tmp_path / 'fill_param_card.log').read_text().splitlines()
    assert re.match(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4} INFO filled ', log[0])
    assert any(' INFO MASS 1000022 MZ1: ' in line for line in log)
    rerun = subprocess.run([sys.executable, '-I', str(script), str(card)], capture_output=True, text=True)
    assert 'fill_param_card: warning: nothing changed' in rerun.stderr
    assert 'WARNING nothing changed' in (tmp_path / 'fill_param_card.log').read_text()
