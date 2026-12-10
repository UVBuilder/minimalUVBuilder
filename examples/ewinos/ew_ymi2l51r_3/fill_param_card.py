#!/usr/bin/env python3
"""Fills the param_card of the model ew_ymi2l51r_3: the masses, mixing matrices and DECAY Auto
of its new states, from the inputs set in the card. Written by uvbuilder build; needs only
numpy.

    python fill_param_card.py [CARD] [-o OUTPUT]

CARD: by default ew_ymi2l51r_3_UFO/param_card.dat next to this script; OUTPUT: by default over
CARD. Every changed entry is logged to fill_param_card.log next to this script. The
inputs (block, key, name):

    BSMMASSPAR 1 M2PhiI2Y3F1
    BSMMASSPAR 2 M2PhiI2Y3F2
    BSMQUARTIC 1 RlambdaPhiI2Y3F1PhiI2Y3F1
    IMBSMQUARTIC 1 IlambdaPhiI2Y3F1PhiI2Y3F1
    BSMQUARTIC 2 lambdaPhiI2Y3F1PhiI2Y3F1barP1
    BSMQUARTIC 3 lambdaPhiI2Y3F1PhiI2Y3F1barP2
    BSMQUARTIC 4 RlambdaPhiI2Y3F1PhiI2Y3F2
    IMBSMQUARTIC 4 IlambdaPhiI2Y3F1PhiI2Y3F2
    BSMQUARTIC 5 RlambdaPhiI2Y3F1PhiI2Y3F2barP1
    IMBSMQUARTIC 5 IlambdaPhiI2Y3F1PhiI2Y3F2barP1
    BSMQUARTIC 6 RlambdaPhiI2Y3F1PhiI2Y3F2barP2
    IMBSMQUARTIC 6 IlambdaPhiI2Y3F1PhiI2Y3F2barP2
    BSMQUARTIC 7 RlambdaPhiI2Y3F2PhiI2Y3F2
    IMBSMQUARTIC 7 IlambdaPhiI2Y3F2PhiI2Y3F2
    BSMQUARTIC 8 lambdaPhiI2Y3F2PhiI2Y3F2barP1
    BSMQUARTIC 9 lambdaPhiI2Y3F2PhiI2Y3F2barP2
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


# ---- uvbuilder/tools/spectrum.py ----

TOLERANCE = 1e-8


def _largest(column) -> int:
    '''Index of the entry of largest modulus (first one among numerically equal).'''
    size = np.round(np.abs(column), 10)
    return int(np.argmax(size))


def _phases(U, sign_only=False) -> np.ndarray:
    '''Column factors that apply the phase convention to U: the entry of largest modulus of
    each column becomes real and positive; with sign_only (real scalars, Majorana
    fermions) only its sign is fixed: a positive real part, or a positive imaginary part
    if the real part vanishes.'''
    factors = np.ones(U.shape[1], dtype=complex)
    for j in range(U.shape[1]):
        z = U[_largest(U[:, j]), j]
        if sign_only:
            reference = z.real if abs(z.real) > TOLERANCE * abs(z) else z.imag
            factors[j] = -1 if reference < 0 else 1
        else:
            factors[j] = np.conj(z) / abs(z)
    return factors


def _check_masses(masses, block) -> None:
    '''Positive masses (relative tolerance TOLERANCE); degenerate ones are only warned
    about, since their mixing matrix is then not unique.'''
    scale = max(float(np.max(masses)), 1.0)
    if masses[0] <= TOLERANCE * scale:
        raise ValueError(f'{block}: zero mass ({masses[0]:.3e} GeV)')
    for low, high in zip(masses[:-1], masses[1:]):
        if high - low <= TOLERANCE * scale:
            warnings.warn(f'{block}: degenerate masses ({low:.10g}, {high:.10g} GeV): '
                          'the mixing matrix is not unique')


def _scalar_masses(squared, block) -> np.ndarray:
    '''Masses from the squared masses; ValueError for a negative physical mass squared
    (and the checks of _check_masses).'''
    scale = max(float(np.max(np.abs(squared))), 1.0)
    if squared[0] < -TOLERANCE * scale:
        raise ValueError(f'{block}: negative physical mass squared ({squared[0]:.6g} GeV^2)')
    masses = np.sqrt(np.clip(squared, 0, None))
    _check_masses(masses, block)
    return masses


def diagonalize_real_scalar(M2, block='real scalar block'):
    '''(m, O) with O^T M2 O = diag(m^2), m ascending, O real orthogonal. M2 may be
    given complex: its imaginary part must vanish.'''
    M2 = np.asarray(M2, dtype=complex)
    if np.max(np.abs(M2.imag)) > TOLERANCE * max(np.max(np.abs(M2)), 1.0):
        raise ValueError(f'{block}: real scalar mass matrix with an imaginary part')
    squared, O = np.linalg.eigh(M2.real)
    masses = _scalar_masses(squared, block)
    return masses, O * _phases(O, sign_only=True).real


def diagonalize_complex_scalar(M2, block='complex scalar block'):
    '''(m, U) with U^dag M2 U = diag(m^2), m ascending, U unitary.'''
    squared, U = np.linalg.eigh(np.asarray(M2, dtype=complex))
    masses = _scalar_masses(squared, block)
    return masses, U * _phases(U)


def diagonalize_dirac(M, block='Dirac block'):
    '''(m, U, V) with U^T M V = diag(m), m ascending, U and V unitary. From the SVD
    M = A diag(m) B^dag: U = A^*, V = B. The phase convention is applied to U, and V
    takes the opposite phases so that U^T M V is unchanged.'''
    A, singular, Bh = np.linalg.svd(np.asarray(M, dtype=complex))
    order = np.argsort(singular)
    masses, U, V = singular[order], A.conj()[:, order], Bh.conj().T[:, order]
    _check_masses(masses, block)
    factors = _phases(U)
    return masses, U * factors, V * factors.conj()


def _takagi_rotation(a11, a22, a12):
    '''2x2 Jacobi rotation of Hahn, physics/0607103, eqs. (18)-(31): returns (c, s, e) of
    R = [[c, s e], [-s e^*, c]] with R^* A R^dag diagonal, s = t c, e = e^{i phi}.'''
    numerator = np.conj(a11) * a12 + a22 * np.conj(a12)
    e = numerator / abs(numerator) if abs(numerator) > 0 else 1.0
    delta = (e * a11 - np.conj(e) * a22) / 2          # Delta-tilde, proportional to a12
    ratio = (delta / a12).real
    t = 1.0 / (ratio + np.copysign(np.hypot(ratio, 1.0), ratio))   # larger denominator
    c = 1.0 / np.sqrt(1.0 + t * t)
    return c, t * c, e


def takagi(M, block='Majorana block', max_sweeps=50):
    '''(m, U) with U^T M U = diag(m), m ascending and positive, U unitary, for a complex
    symmetric M. Cyclic Jacobi sweeps with the 2x2 rotations of Hahn (physics/0607103,
    sec. 4.2): R^* A R^dag zeroes A_pq; the product W of the rotations gives
    W^* M W^dag = diag(sigma); the phases of sigma are moved into W, and U = W^dag.'''
    A = np.array(M, dtype=complex)
    if np.max(np.abs(A - A.T)) > TOLERANCE * max(np.max(np.abs(A)), 1.0):
        raise ValueError(f'{block}: Majorana mass matrix is not symmetric')
    n = len(A)
    W = np.eye(n, dtype=complex)
    norm = np.linalg.norm(A)
    for _ in range(max_sweeps):
        off = np.linalg.norm(A - np.diag(np.diag(A)))
        if off <= 1e-15 * norm:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(A[p, q]) <= 1e-18 * norm:
                    continue
                c, s, e = _takagi_rotation(A[p, p], A[q, q], A[p, q])
                R = np.eye(n, dtype=complex)
                R[p, p] = R[q, q] = c
                R[p, q], R[q, p] = s * e, -s * np.conj(e)
                A = R.conj() @ A @ R.conj().T
                A = (A + A.T) / 2
                W = R @ W
    else:
        raise ValueError(f'{block}: Takagi factorization did not converge')
    sigma = np.diag(A)
    W = np.exp(1j * np.angle(sigma) / 2)[:, None] * W  # (P W)^* M (P W)^dag = diag(|sigma|)
    masses, U = np.abs(sigma), W.conj().T
    order = np.argsort(masses)
    masses, U = masses[order], U[:, order]
    _check_masses(masses, block)
    return masses, U * _phases(U, sign_only=True)


DIAGONALIZE = {'RealScalar': diagonalize_real_scalar, 'ComplexScalar': diagonalize_complex_scalar,
               'MajoranaSpinor': takagi, 'DiracSpinor': diagonalize_dirac}


# ---- uvbuilder/tools/card.py ----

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


# ---- the model ew_ymi2l51r_3 ----

MODEL = 'ew_ymi2l51r_3'
VEV = 246.220569073486
INPUT_NAMES = ['M2PhiI2Y3F1', 'M2PhiI2Y3F2', 'RlambdaPhiI2Y3F1PhiI2Y3F1', 'IlambdaPhiI2Y3F1PhiI2Y3F1', 'lambdaPhiI2Y3F1PhiI2Y3F1barP1', 'lambdaPhiI2Y3F1PhiI2Y3F1barP2', 'RlambdaPhiI2Y3F1PhiI2Y3F2', 'IlambdaPhiI2Y3F1PhiI2Y3F2', 'RlambdaPhiI2Y3F1PhiI2Y3F2barP1', 'IlambdaPhiI2Y3F1PhiI2Y3F2barP1', 'RlambdaPhiI2Y3F1PhiI2Y3F2barP2', 'IlambdaPhiI2Y3F1PhiI2Y3F2barP2', 'RlambdaPhiI2Y3F2PhiI2Y3F2', 'IlambdaPhiI2Y3F2PhiI2Y3F2', 'lambdaPhiI2Y3F2PhiI2Y3F2barP1', 'lambdaPhiI2Y3F2PhiI2Y3F2barP2']
BLOCKS = {
    'UMixCC1C2': ('ComplexScalar', [1000024, 1000037], ['UMixCC1C2']),
    'UMixRN1N2N3N4': ('RealScalar', [1000022, 1000023, 1000025, 1000035], ['UMixRN1N2N3N4']),
}
NAMES = {
    ('BSMMASSPAR', (1,)): 'M2PhiI2Y3F1',
    ('BSMMASSPAR', (2,)): 'M2PhiI2Y3F2',
    ('BSMQUARTIC', (1,)): 'RlambdaPhiI2Y3F1PhiI2Y3F1',
    ('IMBSMQUARTIC', (1,)): 'IlambdaPhiI2Y3F1PhiI2Y3F1',
    ('BSMQUARTIC', (2,)): 'lambdaPhiI2Y3F1PhiI2Y3F1barP1',
    ('BSMQUARTIC', (3,)): 'lambdaPhiI2Y3F1PhiI2Y3F1barP2',
    ('BSMQUARTIC', (4,)): 'RlambdaPhiI2Y3F1PhiI2Y3F2',
    ('IMBSMQUARTIC', (4,)): 'IlambdaPhiI2Y3F1PhiI2Y3F2',
    ('BSMQUARTIC', (5,)): 'RlambdaPhiI2Y3F1PhiI2Y3F2barP1',
    ('IMBSMQUARTIC', (5,)): 'IlambdaPhiI2Y3F1PhiI2Y3F2barP1',
    ('BSMQUARTIC', (6,)): 'RlambdaPhiI2Y3F1PhiI2Y3F2barP2',
    ('IMBSMQUARTIC', (6,)): 'IlambdaPhiI2Y3F1PhiI2Y3F2barP2',
    ('BSMQUARTIC', (7,)): 'RlambdaPhiI2Y3F2PhiI2Y3F2',
    ('IMBSMQUARTIC', (7,)): 'IlambdaPhiI2Y3F2PhiI2Y3F2',
    ('BSMQUARTIC', (8,)): 'lambdaPhiI2Y3F2PhiI2Y3F2barP1',
    ('BSMQUARTIC', (9,)): 'lambdaPhiI2Y3F2PhiI2Y3F2barP2',
    ('MASS', (1000024,)): 'MC1',
    ('MASS', (1000037,)): 'MC2',
    ('MASS', (1000022,)): 'MN1',
    ('MASS', (1000023,)): 'MN2',
    ('MASS', (1000025,)): 'MN3',
    ('MASS', (1000035,)): 'MN4',
    ('UMIXCC1C2', (1, 1)): 'RUMixCC1C21x1',
    ('UMIXCC1C2', (1, 2)): 'RUMixCC1C21x2',
    ('UMIXCC1C2', (2, 1)): 'RUMixCC1C22x1',
    ('UMIXCC1C2', (2, 2)): 'RUMixCC1C22x2',
    ('IMUMIXCC1C2', (1, 1)): 'IUMixCC1C21x1',
    ('IMUMIXCC1C2', (1, 2)): 'IUMixCC1C21x2',
    ('IMUMIXCC1C2', (2, 1)): 'IUMixCC1C22x1',
    ('IMUMIXCC1C2', (2, 2)): 'IUMixCC1C22x2',
    ('UMIXRN1N2N3N4', (1, 1)): 'UMixRN1N2N3N41x1',
    ('UMIXRN1N2N3N4', (1, 2)): 'UMixRN1N2N3N41x2',
    ('UMIXRN1N2N3N4', (1, 3)): 'UMixRN1N2N3N41x3',
    ('UMIXRN1N2N3N4', (1, 4)): 'UMixRN1N2N3N41x4',
    ('UMIXRN1N2N3N4', (2, 1)): 'UMixRN1N2N3N42x1',
    ('UMIXRN1N2N3N4', (2, 2)): 'UMixRN1N2N3N42x2',
    ('UMIXRN1N2N3N4', (2, 3)): 'UMixRN1N2N3N42x3',
    ('UMIXRN1N2N3N4', (2, 4)): 'UMixRN1N2N3N42x4',
    ('UMIXRN1N2N3N4', (3, 1)): 'UMixRN1N2N3N43x1',
    ('UMIXRN1N2N3N4', (3, 2)): 'UMixRN1N2N3N43x2',
    ('UMIXRN1N2N3N4', (3, 3)): 'UMixRN1N2N3N43x3',
    ('UMIXRN1N2N3N4', (3, 4)): 'UMixRN1N2N3N43x4',
    ('UMIXRN1N2N3N4', (4, 1)): 'UMixRN1N2N3N44x1',
    ('UMIXRN1N2N3N4', (4, 2)): 'UMixRN1N2N3N44x2',
    ('UMIXRN1N2N3N4', (4, 3)): 'UMixRN1N2N3N44x3',
    ('UMIXRN1N2N3N4', (4, 4)): 'UMixRN1N2N3N44x4',
}
INPUTS = {
    ('BSMMASSPAR', (1,)): 'M2PhiI2Y3F1',
    ('BSMMASSPAR', (2,)): 'M2PhiI2Y3F2',
    ('BSMQUARTIC', (1,)): 'RlambdaPhiI2Y3F1PhiI2Y3F1',
    ('IMBSMQUARTIC', (1,)): 'IlambdaPhiI2Y3F1PhiI2Y3F1',
    ('BSMQUARTIC', (2,)): 'lambdaPhiI2Y3F1PhiI2Y3F1barP1',
    ('BSMQUARTIC', (3,)): 'lambdaPhiI2Y3F1PhiI2Y3F1barP2',
    ('BSMQUARTIC', (4,)): 'RlambdaPhiI2Y3F1PhiI2Y3F2',
    ('IMBSMQUARTIC', (4,)): 'IlambdaPhiI2Y3F1PhiI2Y3F2',
    ('BSMQUARTIC', (5,)): 'RlambdaPhiI2Y3F1PhiI2Y3F2barP1',
    ('IMBSMQUARTIC', (5,)): 'IlambdaPhiI2Y3F1PhiI2Y3F2barP1',
    ('BSMQUARTIC', (6,)): 'RlambdaPhiI2Y3F1PhiI2Y3F2barP2',
    ('IMBSMQUARTIC', (6,)): 'IlambdaPhiI2Y3F1PhiI2Y3F2barP2',
    ('BSMQUARTIC', (7,)): 'RlambdaPhiI2Y3F2PhiI2Y3F2',
    ('IMBSMQUARTIC', (7,)): 'IlambdaPhiI2Y3F2PhiI2Y3F2',
    ('BSMQUARTIC', (8,)): 'lambdaPhiI2Y3F2PhiI2Y3F2barP1',
    ('BSMQUARTIC', (9,)): 'lambdaPhiI2Y3F2PhiI2Y3F2barP2',
}
MIXING = {
    ('UMIXCC1C2', (1, 1)): ('UMixCC1C2', 'R', 0, 0),
    ('UMIXCC1C2', (1, 2)): ('UMixCC1C2', 'R', 0, 1),
    ('UMIXCC1C2', (2, 1)): ('UMixCC1C2', 'R', 1, 0),
    ('UMIXCC1C2', (2, 2)): ('UMixCC1C2', 'R', 1, 1),
    ('IMUMIXCC1C2', (1, 1)): ('UMixCC1C2', 'I', 0, 0),
    ('IMUMIXCC1C2', (1, 2)): ('UMixCC1C2', 'I', 0, 1),
    ('IMUMIXCC1C2', (2, 1)): ('UMixCC1C2', 'I', 1, 0),
    ('IMUMIXCC1C2', (2, 2)): ('UMixCC1C2', 'I', 1, 1),
    ('UMIXRN1N2N3N4', (1, 1)): ('UMixRN1N2N3N4', '', 0, 0),
    ('UMIXRN1N2N3N4', (1, 2)): ('UMixRN1N2N3N4', '', 0, 1),
    ('UMIXRN1N2N3N4', (1, 3)): ('UMixRN1N2N3N4', '', 0, 2),
    ('UMIXRN1N2N3N4', (1, 4)): ('UMixRN1N2N3N4', '', 0, 3),
    ('UMIXRN1N2N3N4', (2, 1)): ('UMixRN1N2N3N4', '', 1, 0),
    ('UMIXRN1N2N3N4', (2, 2)): ('UMixRN1N2N3N4', '', 1, 1),
    ('UMIXRN1N2N3N4', (2, 3)): ('UMixRN1N2N3N4', '', 1, 2),
    ('UMIXRN1N2N3N4', (2, 4)): ('UMixRN1N2N3N4', '', 1, 3),
    ('UMIXRN1N2N3N4', (3, 1)): ('UMixRN1N2N3N4', '', 2, 0),
    ('UMIXRN1N2N3N4', (3, 2)): ('UMixRN1N2N3N4', '', 2, 1),
    ('UMIXRN1N2N3N4', (3, 3)): ('UMixRN1N2N3N4', '', 2, 2),
    ('UMIXRN1N2N3N4', (3, 4)): ('UMixRN1N2N3N4', '', 2, 3),
    ('UMIXRN1N2N3N4', (4, 1)): ('UMixRN1N2N3N4', '', 3, 0),
    ('UMIXRN1N2N3N4', (4, 2)): ('UMixRN1N2N3N4', '', 3, 1),
    ('UMIXRN1N2N3N4', (4, 3)): ('UMixRN1N2N3N4', '', 3, 2),
    ('UMIXRN1N2N3N4', (4, 4)): ('UMixRN1N2N3N4', '', 3, 3),
}
HEADERS = {
    'UMIXCC1C2': '# rows (gauge): PhiI2Y3q3F1 PhiI2Y3q3F2; columns (mass): C1 C2',
    'IMUMIXCC1C2': '# rows (gauge): PhiI2Y3q3F1 PhiI2Y3q3F2; columns (mass): C1 C2',
    'UMIXRN1N2N3N4': '# rows (gauge): PhiI2Y3q0F1_R PhiI2Y3q0F1_I PhiI2Y3q0F2_R PhiI2Y3q0F2_I; columns (mass): N1 N2 N3 N4',
}
PDGS = [1000022, 1000023, 1000024, 1000025, 1000035, 1000037]


def mass_matrices(values):
    '''{block: mass matrix} at the input values ({name: value}, R and I parts
    of the complex couplings).'''
    check_inputs(values, INPUT_NAMES)
    M2PhiI2Y3F1 = values['M2PhiI2Y3F1']
    M2PhiI2Y3F2 = values['M2PhiI2Y3F2']
    lambdaPhiI2Y3F1PhiI2Y3F1 = complex(values['RlambdaPhiI2Y3F1PhiI2Y3F1'], values['IlambdaPhiI2Y3F1PhiI2Y3F1'])
    lambdaPhiI2Y3F1PhiI2Y3F1barP1 = values['lambdaPhiI2Y3F1PhiI2Y3F1barP1']
    lambdaPhiI2Y3F1PhiI2Y3F1barP2 = values['lambdaPhiI2Y3F1PhiI2Y3F1barP2']
    lambdaPhiI2Y3F1PhiI2Y3F2 = complex(values['RlambdaPhiI2Y3F1PhiI2Y3F2'], values['IlambdaPhiI2Y3F1PhiI2Y3F2'])
    lambdaPhiI2Y3F1PhiI2Y3F2barP1 = complex(values['RlambdaPhiI2Y3F1PhiI2Y3F2barP1'], values['IlambdaPhiI2Y3F1PhiI2Y3F2barP1'])
    lambdaPhiI2Y3F1PhiI2Y3F2barP2 = complex(values['RlambdaPhiI2Y3F1PhiI2Y3F2barP2'], values['IlambdaPhiI2Y3F1PhiI2Y3F2barP2'])
    lambdaPhiI2Y3F2PhiI2Y3F2 = complex(values['RlambdaPhiI2Y3F2PhiI2Y3F2'], values['IlambdaPhiI2Y3F2PhiI2Y3F2'])
    lambdaPhiI2Y3F2PhiI2Y3F2barP1 = values['lambdaPhiI2Y3F2PhiI2Y3F2barP1']
    lambdaPhiI2Y3F2PhiI2Y3F2barP2 = values['lambdaPhiI2Y3F2PhiI2Y3F2barP2']
    v = VEV
    return {
        'UMixCC1C2': numpy.array([
            [M2PhiI2Y3F1 + (1/4)*lambdaPhiI2Y3F1PhiI2Y3F1barP1*v**2 + (1/12)*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F1barP2*v**2, (1/12)*v**2*(3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) + numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2))],
            [(1/12)*v**2*(3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 + numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2), M2PhiI2Y3F2 + (1/4)*lambdaPhiI2Y3F2PhiI2Y3F2barP1*v**2 + (1/12)*numpy.sqrt(3)*lambdaPhiI2Y3F2PhiI2Y3F2barP2*v**2]], dtype=complex),
        'UMixRN1N2N3N4': numpy.array([
            [M2PhiI2Y3F1 + (1/6)*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F1*v**2 + (1/4)*lambdaPhiI2Y3F1PhiI2Y3F1barP1*v**2 - 1/12*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F1barP2*v**2 + (1/6)*numpy.sqrt(3)*v**2*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F1), (1/6)*numpy.sqrt(3)*1j*v**2*(lambdaPhiI2Y3F1PhiI2Y3F1 - numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F1)), (1/24)*v**2*(2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 + 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 - numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 + 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) + 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) - numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2)), (1/24)*1j*v**2*(2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 - 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 + numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 - 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) + 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) - numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2))],
            [(1/6)*numpy.sqrt(3)*1j*v**2*(lambdaPhiI2Y3F1PhiI2Y3F1 - numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F1)), M2PhiI2Y3F1 - 1/6*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F1*v**2 + (1/4)*lambdaPhiI2Y3F1PhiI2Y3F1barP1*v**2 - 1/12*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F1barP2*v**2 - 1/6*numpy.sqrt(3)*v**2*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F1), (1/24)*1j*v**2*(2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 + 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 - numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 - 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) - 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) + numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2)), (1/24)*v**2*(-2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 + 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 - numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 - 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) + 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) - numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2))],
            [(1/24)*v**2*(2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 + 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 - numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 + 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) + 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) - numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2)), (1/24)*1j*v**2*(2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 + 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 - numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 - 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) - 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) + numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2)), M2PhiI2Y3F2 + (1/6)*numpy.sqrt(3)*lambdaPhiI2Y3F2PhiI2Y3F2*v**2 + (1/4)*lambdaPhiI2Y3F2PhiI2Y3F2barP1*v**2 - 1/12*numpy.sqrt(3)*lambdaPhiI2Y3F2PhiI2Y3F2barP2*v**2 + (1/6)*numpy.sqrt(3)*v**2*numpy.conj(lambdaPhiI2Y3F2PhiI2Y3F2), (1/6)*numpy.sqrt(3)*1j*v**2*(lambdaPhiI2Y3F2PhiI2Y3F2 - numpy.conj(lambdaPhiI2Y3F2PhiI2Y3F2))],
            [(1/24)*1j*v**2*(2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 - 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 + numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 - 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) + 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) - numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2)), (1/24)*v**2*(-2*numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2 + 3*lambdaPhiI2Y3F1PhiI2Y3F2barP1 - numpy.sqrt(3)*lambdaPhiI2Y3F1PhiI2Y3F2barP2 - 2*numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2) + 3*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP1) - numpy.sqrt(3)*numpy.conj(lambdaPhiI2Y3F1PhiI2Y3F2barP2)), (1/6)*numpy.sqrt(3)*1j*v**2*(lambdaPhiI2Y3F2PhiI2Y3F2 - numpy.conj(lambdaPhiI2Y3F2PhiI2Y3F2)), M2PhiI2Y3F2 - 1/6*numpy.sqrt(3)*lambdaPhiI2Y3F2PhiI2Y3F2*v**2 + (1/4)*lambdaPhiI2Y3F2PhiI2Y3F2barP1*v**2 - 1/12*numpy.sqrt(3)*lambdaPhiI2Y3F2PhiI2Y3F2barP2*v**2 - 1/6*numpy.sqrt(3)*v**2*numpy.conj(lambdaPhiI2Y3F2PhiI2Y3F2)]], dtype=complex),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=f'Fills the param_card of the model {MODEL}.')
    parser.add_argument('card', nargs='?', type=Path,
                        default=Path(__file__).resolve().parent / f'{MODEL}_UFO' / 'param_card.dat')
    parser.add_argument('-o', '--output', type=Path, help='default: over the card')
    args = parser.parse_args(argv)
    warnings.formatwarning = lambda message, *_, **__: f'fill_param_card: warning: {message}\n'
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
