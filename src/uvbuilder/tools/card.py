"""
.. module:: card
   :synopsis: Reads the inputs of a param_card and writes its masses, mixing matrices and
              DECAY Auto. Imports only numpy, so fill_param_card.py carries a copy.

.. moduleauthor:: Lucas Heck <lucasdealexandri.heck@gmail.com>
"""

import math
import re
from pathlib import Path

import numpy as np

ROWS = '# rows (gauge): '


def number(text):
    '''float of text (Fortran exponents d, D accepted), or None.'''
    try:
        return float(text.replace('d', 'e').replace('D', 'E'))
    except ValueError:
        return None


def finite(x) -> bool:
    '''True for a finite number.'''
    try:
        return math.isfinite(x)
    except TypeError:
        return False


def check_inputs(values, expected) -> None:
    '''ValueError listing the names of expected missing from values, the names of values
    not expected, and the values that are not finite numbers.'''
    missing = [n for n in expected if n not in values]
    unknown = sorted(set(values) - set(expected))
    bad = sorted(n for n in set(expected) & set(values) if not finite(values[n]))
    if missing or unknown or bad:
        raise ValueError('input values:\n  ' + '\n  '.join(
            [f'missing parameter {n}' for n in missing] +
            [f'unknown parameter {n}' for n in unknown] +
            [f'{n} = {values[n]!r} is not a finite number' for n in bad]))


def spectrum(evaluate, blocks, diagonalize):
    '''compute(values) -> (masses, mixings): masses {pdg: mass} and mixings {matrix
    symbol: numpy matrix} of the blocks with more than one state. evaluate(values) gives
    {block: mass matrix}; blocks {block: (type, pdgs, mixing symbols)}, the pdgs in
    family order; diagonalize {type: function}.'''
    def compute(values):
        masses, mixings = {}, {}
        for key, matrix in evaluate(values).items():
            kind, pdgs, symbols = blocks[key]
            m, *rotations = diagonalize[kind](matrix, block=key)
            masses.update({pdg: float(mass) for pdg, mass in zip(pdgs, m)})
            if len(pdgs) > 1:
                mixings.update(dict(zip(symbols, rotations)))
        return masses, mixings
    return compute


def entries(path) -> dict:
    '''{(BLOCK, indices): (value, name)} of the numeric entries of a card, and
    {('DECAY', (pdg,)): (width, name)}; values as written.'''
    found, block = {}, None
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        code, _, comment = line.partition('#')
        fields, name = code.split(), ' '.join(comment.split()[:1])
        if fields and fields[0].upper() in ('BLOCK', 'DECAY'):
            block = fields[1].upper() if fields[0].upper() == 'BLOCK' else None
            if fields[0].upper() == 'DECAY' and len(fields) > 2:
                found[('DECAY', (int(fields[1]),))] = (fields[2], name)
            continue
        try:
            key = (block, tuple(int(f) for f in fields[:-1]))
        except ValueError:
            continue
        if block and fields:
            found[key] = (fields[-1], name)
    return found


def set_value(line, value) -> str:
    '''line with the last field before # replaced by value; layout and comment kept.'''
    code, sep, comment = line.partition('#')
    return re.sub(r'\S+(\s*)$', lambda m: value + m.group(1), code, count=1) + sep + comment


# written once in every filled card, below the header of the UFO's card
WARNING = ['#' * 114,
           '## PARAM_CARD FILLED BY UVBUILDER fill_param_card',
           "## !!!! WARNING: PLEASE NOTE THESE PARAMETERS ARE CONSISTENT, BUT PROBABLY WON'T MATCH YOUR PROTOMODEL VALUES !!!!",
           '#' * 114]


def fill_card(card, path, names, inputs, mixing, headers, pdgs, compute, vev, values=None) -> Path:
    '''Fill a param_card from its input entries, or from values ({name: value}, then
    written into them), and write it to path (by default over card):
      MASS entries of the BSM states and mixing entries   <- compute(values)
      DECAY of the BSM states (pdgs)                       <- Auto (BR lines dropped)
    names {(BLOCK, indices): name} are the entries to find, with the name MG5 writes in
    their comment; inputs the input entries among them; mixing {entry: (matrix, R or I,
    i, j)}; headers {BLOCK: comment line written under it}. Everything else is kept;
    block names are compared without case. Raises if an entry is missing or named
    otherwise (a card of another model), if an input is not a number, or if Gf
    (SMINPUTS 2) gives a vev other than vev.'''
    card = Path(card)
    path = card if path is None else Path(path)
    lines = card.read_text(encoding='utf-8').splitlines()
    found, wrong, block, gf = {}, [], None, None
    for n, line in enumerate(lines):
        fields = line.split('#', 1)[0].split()
        if fields and fields[0].upper() in ('BLOCK', 'DECAY'):
            block = fields[1].upper() if fields[0].upper() == 'BLOCK' else None
            continue
        try:
            key = (block, tuple(int(f) for f in fields[:-1]))
        except ValueError:
            continue
        if fields and key == ('SMINPUTS', (2,)):
            gf = number(fields[-1])
        if fields and key in names:
            written = line.partition('#')[2].split()[:1]
            if written != [names[key]]:
                wrong.append(f'{block} {" ".join(map(str, key[1]))} is '
                             f'{written[0] if written else "unnamed"}, expected {names[key]}')
            found[key] = n
    missing = [f'{b} {" ".join(map(str, i))}' for b, i in names if (b, i) not in found]
    problems = ([f'entries missing: {", ".join(missing)}'] if missing else []) + wrong
    if problems:
        raise ValueError(f'{card}:\n  ' + '\n  '.join(problems))
    if gf is None or abs((math.sqrt(2) * gf) ** -0.5 - vev) > 1e-6 * vev:
        raise ValueError(f'{card}: Gf (SMINPUTS 2) = {gf} does not give the vev {vev}')

    given = values is not None
    if not given:
        values, bad = {}, []
        for key, name in inputs.items():
            text = lines[found[key]].split('#', 1)[0].split()[-1]
            values[name] = number(text)
            if not finite(values[name]):
                bad.append(f'{key[0]} {" ".join(map(str, key[1]))} ({name}) is {text!r}, not a number')
        if bad:
            raise ValueError(f'{card}: invalid input values:\n  ' + '\n  '.join(bad))
    masses, mixings = compute(values)
    numbers = {key: values[name] for key, name in inputs.items()} if given else {}
    numbers.update({('MASS', (pdg,)): mass for pdg, mass in masses.items()})
    for key, (base, part, i, j) in mixing.items():
        numbers[key] = (mixings[base].imag if part == 'I' else mixings[base].real)[i, j]
    replace = {found[key]: set_value(lines[found[key]], f'{x:.16e}') for key, x in numbers.items()}

    out, block = [], None
    for n, line in enumerate(lines):
        fields = line.split('#', 1)[0].split()
        head = fields[0].upper() if fields else ''
        if line.startswith(ROWS):
            continue
        if head in ('BLOCK', 'DECAY'):
            block = fields[1].upper() if head == 'BLOCK' else None
            if head == 'DECAY' and int(fields[1]) in pdgs:
                block, line = 'DECAY', set_value(line, 'Auto')
            out.append(line)
            if block in headers:
                out.append(headers[block])
            continue
        if block == 'DECAY' and fields:
            continue
        out.append(replace.get(n, line))
    if WARNING[1] not in out:
        at = next((i + 2 for i, line in enumerate(out[:5]) if 'AUTOMATICALY GENERATED' in line), 0)
        out[at:at] = WARNING
    path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    return path
