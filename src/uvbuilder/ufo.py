"""
.. module:: ufo
   :synopsis: The UFO and param_card of a model: FeynRules through wolframscript, then the
              Python 3 and QNUMBERS fixes.

.. moduleauthor:: Lucas Heck <lucasdealexandri.heck@gmail.com>
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

SCRIPT = Path(__file__).parent / 'data' / 'write_ufo.wl'
SM_MODEL = Path(__file__).parent / 'data' / 'SMMod.fr'


def missing(wolframscript: str, feynrules: str) -> Optional[str]:
    '''Why the UFOs cannot be written here, or None.'''
    if shutil.which(wolframscript) is None:
        return f'wolframscript not found ({wolframscript})'
    if not (Path(feynrules).expanduser() / 'FeynRules.m').is_file():
        return f'no FeynRules.m in {feynrules}'
    return None


def write_ufo(fr_file, wolframscript: str, feynrules: str) -> Path:
    '''<model>_UFO next to the .fr, with its param_card.dat: WriteUFO[LSM + LBSM] in a
    wolframscript process of its own (a fresh kernel), then to_python3, fix_qnumbers and
    write_param_card.'''
    fr_file = Path(fr_file).resolve()
    ufo = fr_file.with_name(f'{fr_file.stem}_UFO')
    run = subprocess.run([wolframscript, '-file', str(SCRIPT), str(Path(feynrules).expanduser()),
                          str(SM_MODEL), str(fr_file), str(ufo)], capture_output=True, text=True)
    if not (ufo / 'vertices.py').is_file():
        raise RuntimeError(f'FeynRules wrote no UFO for {fr_file.name}:\n{(run.stdout + run.stderr)[-2000:]}')
    to_python3(ufo)
    fix_qnumbers(ufo)
    write_param_card(ufo)
    return ufo


def to_python3(ufo: Path) -> None:
    '''The edits of MG5's `convert model` (do_convert_model in
    madgraph/interface/madgraph_interface.py) to object_library.py, the only Python 2 code
    FeynRules writes: .iteritems() -> .items(), raise X, "msg" -> raise X("msg").'''
    path = Path(ufo) / 'object_library.py'
    text = path.read_text().replace('.iteritems()', '.items()')
    path.write_text(re.sub(r'raise (\w+)\s*,\s*["\']([^"]+)["\']', r'raise \g<1>("\g<2>")', text))


def fix_qnumbers(ufo: Path) -> None:
    '''The UFO's write_param_card.py writes 2 * spin + 1 in QNUMBERS, but a UFO spin is
    already 2S+1.'''
    path = Path(ufo) / 'write_param_card.py'
    path.write_text(path.read_text().replace("'spin': 2 * part.spin + 1", "'spin': part.spin"))


def write_param_card(ufo: Path) -> Path:
    '''param_card.dat of the UFO, with the default values of the model, written by the
    UFO's own write_param_card.py.'''
    run = subprocess.run([sys.executable, 'write_param_card.py'], cwd=ufo, capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(f'{ufo}/write_param_card.py failed:\n{run.stderr[-2000:]}')
    return Path(ufo) / 'param_card.dat'
