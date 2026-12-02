"""
.. module:: fill_script
   :synopsis: Writes fill_param_card.py, the standalone script that fills the param_card of
              a model (numpy only).

.. moduleauthor:: Lucas Heck <lucasdealexandri.heck@gmail.com>
"""

import ast
import inspect
from pathlib import Path

import sympy as sp
from sympy.printing.numpy import NumPyPrinter

from uvbuilder.models.slhaBuilder import (VEV, card_entries, input_parameters, mass_matrices,
                                          spectrum_blocks)
from uvbuilder.tools import card, spectrum

HEADER = '''#!/usr/bin/env python3
"""Fills the param_card of the model {name}: the masses, mixing matrices and DECAY Auto
of its new states, from the inputs set in the card. Written by uvbuilder build; needs only
numpy.

    python fill_param_card.py [CARD] [-o OUTPUT]

CARD: by default {name}_UFO/param_card.dat next to this script; OUTPUT: by default over
CARD. Every changed entry is logged to fill_param_card.log next to this script. The
inputs (block, key, name):

{inputs}
"""

import argparse
import logging
import math
import re
import sys
import warnings
from pathlib import Path

import numpy
import numpy as np
'''

MAIN = '''

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=f'Fills the param_card of the model {MODEL}.')
    parser.add_argument('card', nargs='?', type=Path,
                        default=Path(__file__).resolve().parent / f'{MODEL}_UFO' / 'param_card.dat')
    parser.add_argument('-o', '--output', type=Path, help='default: over the card')
    args = parser.parse_args(argv)
    warnings.formatwarning = lambda message, *_, **__: f'fill_param_card: warning: {message}\\n'
    log_file = Path(__file__).resolve().parent / 'fill_param_card.log'
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s', '%Y-%m-%dT%H:%M:%S%z'))
    log = logging.getLogger('fill_param_card')
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    try:
        before = entries(args.card)
        path = fill_card(args.card, args.output, NAMES, INPUTS, MIXING, HEADERS, PDGS,
                         spectrum(mass_matrices, BLOCKS, DIAGONALIZE), VEV)
    except (FileNotFoundError, ValueError) as error:
        log.error(f'{args.card}: {error}')
        print(f'fill_param_card: {error}', file=sys.stderr)
        return 1
    after = entries(path)
    changed = [key for key in after if after[key][0] != before.get(key, (None,))[0]]
    log.info(f'filled {args.card} -> {path}')
    for key in changed:
        log.info(f'{key[0]} {" ".join(map(str, key[1]))} {after[key][1]}: '
                 f'{before.get(key, ("-",))[0]} -> {after[key][0]}')
    if not changed:
        log.warning('nothing changed')
        warnings.warn(f'nothing changed in {path}')
    print(f'{path}:')
    for pdg in PDGS:
        print(f'  {NAMES[("MASS", (pdg,))]} = {float(after[("MASS", (pdg,))][0]):.6g} GeV')
    for block in sorted({key[0] for key in MIXING}):
        print(f'  {block}: {sum(key[0] == block for key in changed)} entries changed')
    print(f'  every change in {log_file}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
'''


def _body(module) -> str:
    '''Source of module without its docstring and imports.'''
    source = inspect.getsource(module)
    lines = source.splitlines()
    tree = ast.parse(source)
    drop = set()
    for i, node in enumerate(tree.body):
        docstring = i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
        if docstring or isinstance(node, (ast.Import, ast.ImportFrom)):
            drop.update(range(node.lineno - 1, node.end_lineno))
    return '\n'.join(l for n, l in enumerate(lines) if n not in drop).strip() + '\n'


def _constant(name, value) -> str:
    '''name = value, a dict one item per line.'''
    if not isinstance(value, dict):
        return f'{name} = {value!r}'
    items = ''.join(f'    {k!r}: {v!r},\n' for k, v in value.items())
    return f'{name} = {{\n{items}}}'


def _mass_matrices_code(fr_model) -> str:
    '''mass_matrices(values) -> {block: numpy matrix}: the matrices of
    slhaBuilder.mass_matrices, printed as numpy code.'''
    entries = input_parameters(fr_model)
    complex_names = {p.base for p in entries if p.part}
    lines = ['def mass_matrices(values):',
             "    '''{block: mass matrix} at the input values ({name: value}, R and I parts",
             "    of the complex couplings).'''",
             '    check_inputs(values, INPUT_NAMES)']
    for name in sorted({p.base for p in entries}):
        lines.append(f"    {name} = complex(values['R{name}'], values['I{name}'])" if name in complex_names
                     else f"    {name} = values['{name}']")
    lines.append('    v = VEV')
    printer = NumPyPrinter({'user_functions': {'conjugate': 'numpy.conj'}})
    lines.append('    return {')
    for key, (_, M) in mass_matrices(fr_model).items():
        rows = ',\n'.join('            [' + ', '.join(printer.doprint(x) for x in M.row(i)) + ']'
                          for i in range(M.rows))
        lines.append(f"        {key!r}: numpy.array([\n{rows}], dtype=complex),")
    lines.append('    }')
    return '\n'.join(lines) + '\n'


def write_fill_script(fr_model, path) -> Path:
    '''fill_param_card.py of the model at path: the code of tools/spectrum.py and
    tools/card.py, the model's entries and mass matrices, and a command line.'''
    entries = input_parameters(fr_model)
    inputs = '\n'.join(f'    {p.block.upper()} {p.order_block} {p.name}' for p in entries)
    constants = dict(MODEL=fr_model.name, VEV=VEV, INPUT_NAMES=[p.name for p in entries],
                     BLOCKS=spectrum_blocks(fr_model),
                     **{k.upper(): v for k, v in card_entries(fr_model).items()})
    model = '\n'.join(_constant(k, v) for k, v in constants.items())
    text = '\n\n'.join([HEADER.format(name=fr_model.name, inputs=inputs).rstrip() + '\n',
                        '# ---- uvbuilder/tools/spectrum.py ----\n\n' + _body(spectrum),
                        '# ---- uvbuilder/tools/card.py ----\n\n' + _body(card),
                        f'# ---- the model {fr_model.name} ----\n\n' + model + '\n',
                        _mass_matrices_code(fr_model).rstrip() + '\n']) + MAIN
    path = Path(path)
    path.write_text(text, encoding='utf-8')
    return path
