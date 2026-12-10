"""The UFO step (ufo.py): FeynRules is not run here, its output is a stored example UFO."""

import re
import shutil
from pathlib import Path

import pytest

from uvbuilder import ufo
from uvbuilder.cli import main
from tests.test_cli import FERMION, _config, _sddm
from tests.test_slhaBuilder import MAJORANA, _sddm_model, _template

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
    assert 'Block BSMMASSPAR' in (out / 'param_card.dat').read_text()


def test_missing_mathematica_or_feynrules(tmp_path, monkeypatch):
    monkeypatch.undo()                                          # the real check
    assert ufo.missing('no-such-wolframscript', str(tmp_path)) == 'wolframscript not found (no-such-wolframscript)'
    assert ufo.missing('python3', str(tmp_path)) == f'no FeynRules.m in {tmp_path}'
    (tmp_path / 'FeynRules.m').write_text('')
    assert ufo.missing('python3', str(tmp_path)) is None


def _fake_write_ufo(calls):
    """write_ufo without FeynRules: a UFO folder with the param_card MG5 would write for the
    SDDM (every input at 1)."""
    def fake(fr_file, wolframscript, feynrules):
        calls.append(Path(fr_file).name)
        out = Path(fr_file).with_name(f'{Path(fr_file).stem}_UFO')
        out.mkdir()
        _template(_sddm_model(MAJORANA), out / 'param_card.dat')
        return out
    return fake


class _Terminal:
    """stdin of a terminal (someone can answer)."""
    def isatty(self):
        return True


def test_build_writes_the_ufo_and_fills_the_card_as_the_config_says(tmp_path, monkeypatch, capsys):
    source = str(_sddm(tmp_path))
    yes = _config(tmp_path, FERMION + '[ufo]\nwrite: yes\nfill: yes\n', name='yes.ini')
    with pytest.warns(UserWarning, match=r'UFOs not written: not in the tests; set the \[ufo\] paths'):
        assert main(['build', '-i', source, '-o', str(tmp_path / 'none'), '-c', yes]) == 0
    assert not list((tmp_path / 'none' / 'sddm').glob('*_UFO'))
    calls = []
    monkeypatch.setattr(ufo, 'missing', lambda **paths: None)
    monkeypatch.setattr(ufo, 'write_ufo', _fake_write_ufo(calls))
    assert main(['build', '-i', source, '-o', str(tmp_path / 'ufo'), '-c', yes]) == 0
    assert calls == ['sddm.fr']
    out = capsys.readouterr().out
    assert 'writing the UFO of sddm (1/1)...' in out and '\n  MZ1 = ' in out
    assert f"{tmp_path / 'ufo' / 'sddm' / 'sddm_UFO'} written (" in out
    card = (tmp_path / 'ufo' / 'sddm' / 'sddm_UFO' / 'param_card.dat').read_text()
    assert re.search(r'DECAY +1000022 Auto', card) and '# rows (gauge): ' in card        # filled
    assert (tmp_path / 'ufo' / 'sddm' / 'fill_param_card.log').is_file()
    nofill = _config(tmp_path, FERMION + '[ufo]\nwrite: yes\nfill: no\n', name='nofill.ini')
    assert main(['build', '-i', source, '-o', str(tmp_path / 'nofill'), '-c', nofill]) == 0
    assert 'Auto' not in (tmp_path / 'nofill' / 'sddm' / 'sddm_UFO' / 'param_card.dat').read_text()
    off = _config(tmp_path, FERMION + '[ufo]\nwrite: no\n', name='off.ini')
    assert main(['build', '-i', source, '-o', str(tmp_path / 'off'), '-c', off]) == 0 and len(calls) == 2
    assert main(['build', '-i', source, '-o', str(tmp_path / 'ask'), '-c', _config(tmp_path)]) == 0
    assert 'Write the UFO: skipped, no terminal to ask' in capsys.readouterr().out and len(calls) == 2
    bad = _config(tmp_path, '[ufo]\nwrite: True\n', name='bad.ini')
    assert main(['build', '-i', source, '-c', bad]) == 1
    assert "ufo write 'True': yes, no, ask, or a list of model numbers" in capsys.readouterr().err


def test_build_asks_for_each_model(tmp_path, monkeypatch, capsys):
    source = str(_sddm(tmp_path))
    both = _config(tmp_path, '[dm]\nspins: scalar, fermion\n', name='both.ini')
    calls, prompts = [], []
    monkeypatch.setattr(ufo, 'missing', lambda **paths: None)
    monkeypatch.setattr(ufo, 'write_ufo', _fake_write_ufo(calls))
    monkeypatch.setattr('sys.stdin', _Terminal())
    def answer(replies):
        replies = iter(replies)
        return lambda prompt: prompts.append(prompt) or next(replies)
    # UFOs: an unknown reply asks again, then no to the first model, yes to the second; fill: yes to all
    monkeypatch.setattr('builtins.input', answer(['x', 'n', 'y', 'Y']))
    assert main(['build', '-i', source, '-o', str(tmp_path / 'one'), '-c', both]) == 0
    first, second = sorted(p.name for p in (tmp_path / 'one').iterdir() if p.is_dir())
    assert calls == [f'{second}.fr']
    options = '[y/n, Y/N: all models, or a list, e.g. 1-3,5] '
    assert prompts == [f'Write the UFO of {first}? {options}'] * 2 + \
                      [f'Write the UFO of {second}? {options}', f'Fill the param_card of {second}? {options}']
    assert 'Auto' in (tmp_path / 'one' / second / f'{second}_UFO' / 'param_card.dat').read_text()
    # Y writes every UFO after one question; N fills none
    prompts.clear()
    monkeypatch.setattr('builtins.input', answer(['Y', 'N']))
    assert main(['build', '-i', source, '-o', str(tmp_path / 'all'), '-c', both]) == 0
    assert calls[1:] == [f'{first}.fr', f'{second}.fr'] and len(prompts) == 2
    assert 'Auto' not in (tmp_path / 'all' / second / f'{second}_UFO' / 'param_card.dat').read_text()
    # a list answers for every model: UFO of model 2 only, after one question
    prompts.clear()
    monkeypatch.setattr('builtins.input', answer(['2', 'N']))
    assert main(['build', '-i', source, '-o', str(tmp_path / 'list'), '-c', both]) == 0
    assert calls[3:] == [f'{second}.fr'] and len(prompts) == 2


def test_build_warns_when_the_card_cannot_be_filled(tmp_path, monkeypatch):
    def fake(fr_file, wolframscript, feynrules):
        out = Path(fr_file).with_name(f'{Path(fr_file).stem}_UFO')
        out.mkdir()
        (out / 'param_card.dat').write_text('BLOCK MASS\n')                         # no inputs
        return out
    monkeypatch.setattr(ufo, 'missing', lambda **paths: None)
    monkeypatch.setattr(ufo, 'write_ufo', fake)
    yes = _config(tmp_path, FERMION + '[ufo]\nwrite: yes\nfill: yes\n', name='yes.ini')
    with pytest.warns(UserWarning, match='(?s)sddm: card left unfilled: fill_param_card: .*entries missing'):
        assert main(['build', '-i', str(_sddm(tmp_path)), '-o', str(tmp_path / 'out'), '-c', yes]) == 0
