"""The UFO step (ufo.py): FeynRules is not run here, its output is a stored example UFO."""

import re
import shutil
from pathlib import Path

import pytest

from uvbuilder import ufo
from uvbuilder.cli import main
from tests.test_cli import _config, _sddm

STOP_UFO = Path(__file__).resolve().parents[1] / 'examples' / 'stop' / 'stop_2' / 'stop_2_UFO'


def _qnumbers(card: Path) -> dict:
    """{pdg: number of spin states} of the QNUMBERS blocks of a card."""
    spins, pdg = {}, None
    for line in card.read_text().splitlines():
        if line.startswith('Block QNUMBERS'):
            pdg = int(line.split()[2])
        elif pdg is not None and line.split()[:1] == ['2']:
            spins[pdg], pdg = int(line.split()[1]), None
    return spins


def test_fixes_and_card_of_a_feynrules_ufo(tmp_path):
    out = shutil.copytree(STOP_UFO, tmp_path / 'stop_2_UFO', ignore=shutil.ignore_patterns('__pycache__', '*.dat'))
    library = out / 'object_library.py'
    py3 = library.read_text()
    library.write_text(re.sub(r'raise UFOError\(("[^"]+")\)', r'raise UFOError, \1', py3))   # as FeynRules writes it
    assert library.read_text().count('raise UFOError, "') == 2
    ufo.to_python3(out)
    assert library.read_text() == py3
    ufo.fix_qnumbers(out)
    spins = _qnumbers(ufo.write_param_card(out))
    assert spins[1000006] == 1 and spins[1000022] == 2        # stop scalar, DM Majorana fermion
    assert 'Block BSMMASS' in (out / 'param_card.dat').read_text()


def test_missing_mathematica_or_feynrules(tmp_path, monkeypatch):
    monkeypatch.undo()                                          # the real check
    assert ufo.missing('no-such-wolframscript', str(tmp_path)) == 'wolframscript not found (no-such-wolframscript)'
    assert ufo.missing('python3', str(tmp_path)) == f'no FeynRules.m in {tmp_path}'
    (tmp_path / 'FeynRules.m').write_text('')
    assert ufo.missing('python3', str(tmp_path)) is None


def test_build_writes_the_ufo_of_each_model_or_says_why_not(tmp_path, monkeypatch, capsys):
    source, config = str(_sddm(tmp_path)), _config(tmp_path)
    with pytest.warns(UserWarning, match=r'UFOs not written: not in the tests; set the \[ufo\] paths'):
        assert main(['build', '-i', source, '-o', str(tmp_path / 'none'), '-c', config]) == 0
    assert not list((tmp_path / 'none' / 'sddm').glob('*_UFO'))
    calls = []
    def fake(fr_file, wolframscript, feynrules):
        calls.append((Path(fr_file).name, wolframscript, feynrules))
        return Path(fr_file).with_name(f'{Path(fr_file).stem}_UFO')
    monkeypatch.setattr(ufo, 'missing', lambda **paths: None)
    monkeypatch.setattr(ufo, 'write_ufo', fake)
    assert main(['build', '-i', source, '-o', str(tmp_path / 'ufo'), '-c', config]) == 0
    assert calls == [('sddm.fr', 'wolframscript', '~/FeynRules')]
    assert 'sddm.md  sddm_UFO  [' in capsys.readouterr().out
    off = _config(tmp_path, '[dm]\nspins: fermion\n[ufo]\nwrite: False\n', name='off.ini')
    assert main(['build', '-i', source, '-o', str(tmp_path / 'off'), '-c', off]) == 0 and len(calls) == 1
    bad = _config(tmp_path, '[ufo]\nwrite: yes\n', name='bad.ini')
    assert main(['build', '-i', source, '-c', bad]) == 1
    assert "ufo write 'yes': True or False" in capsys.readouterr().err
