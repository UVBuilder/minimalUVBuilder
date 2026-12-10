"""
.. module:: config
   :synopsis: The config.ini of uvbuilder build: model information, DM candidate, build options.

.. moduleauthor:: Lucas Heck <lucasdealexandri.heck@gmail.com>
"""

import configparser
import re
from pathlib import Path

DEFAULT = Path(__file__).parent / 'data' / 'config.ini'
SPINS = {'scalar': 'SCALAR', 'fermion': 'DIRAC_SPINOR'}


def read_config(input_name: str, path=None) -> configparser.ConfigParser:
    '''The default config.ini, with the options of the file at path (if given) overriding it.
    input_name is the default model name, %(input)s in the files.'''
    if path is not None and not Path(path).is_file():
        raise FileNotFoundError(f'{path}: no such config file')

    def parser():
        return configparser.ConfigParser(defaults={'input': input_name}, delimiters=(':',),
                                         inline_comment_prefixes=('#',))
    defaults, config = parser(), parser()
    defaults.read(DEFAULT, encoding='utf-8')
    config.read([DEFAULT] + ([path] if path else []), encoding='utf-8')
    # an option the default config.ini lacks is a typo, e.g. "spin:" for "spins:"
    for section in config.sections():
        if not defaults.has_section(section):
            raise ValueError(f'{path}: unknown section [{section}]')
        unknown = set(config[section]) - set(defaults[section])
        if unknown:
            raise ValueError(f'{path}: unknown option(s) {", ".join(sorted(unknown))} in [{section}]')
    return config


def dm_charges(text: str):
    '''GlobalU1s of the DM from 'none' (no charge tracked) or e.g. 'B=0,D=1'.'''
    from uvbuilder.tools.reps import GlobalU1s
    if text.strip().lower() == 'none':
        return GlobalU1s()
    try:
        return GlobalU1s(**dict(item.split('=') for item in text.replace(' ', '').split(',')))
    except (ValueError, TypeError):
        raise ValueError(f'dm charges {text!r}: none, or charges of B, L, D as in B=0,D=1') from None


def model_numbers(text: str) -> set:
    '''Model numbers of a list such as 1-3, 5 (commas or spaces; a-b is a range).'''
    numbers = set()
    for item in text.replace(',', ' ').split():
        if not (match := re.fullmatch(r'(\d+)(?:-(\d+))?', item)):
            raise ValueError(f'{text!r}: a list of model numbers, e.g. 1-3, 5')
        first, last = match.groups()
        numbers.update(range(int(first), int(last or first) + 1))
    if not numbers:
        raise ValueError(f'{text!r}: a list of model numbers, e.g. 1-3, 5')
    return numbers


def build_options(config: configparser.ConfigParser) -> dict:
    '''ModelBuilder and FeynRulesModel arguments of the config: name, author (list),
    version, possible_dm_reps, n_max (None for all), ufo (the wolframscript and
    FeynRules paths), write and fill (yes, no, ask, or a set of model numbers).'''
    from uvbuilder.tools import reps
    model, dm = config['model'], config['dm']
    spins = [s.strip() for s in dm['spins'].split(',')]
    if not spins or any(s not in SPINS for s in spins):
        raise ValueError(f"dm spins {dm['spins']!r}: scalar, fermion, or both comma separated")
    n_max = config['build']['n_max']
    if not n_max.lstrip('-').isdigit() or int(n_max) == 0 or int(n_max) < -1:
        raise ValueError(f'n_max {n_max!r}: a positive number, or -1 for all models')
    n_max = int(n_max)
    ufo = config['ufo']
    choice = {}
    for key in ('write', 'fill'):
        try:
            choice[key] = ufo[key] if ufo[key] in ('yes', 'no', 'ask') else model_numbers(ufo[key])
        except ValueError:
            raise ValueError(f"ufo {key} {ufo[key]!r}: yes, no, ask, or a list of model numbers, e.g. 1-3, 5") from None
    return {'name': model['name'],
            'author': [a.strip() for a in model['author'].split(',')],
            'version': model['version'],
            'possible_dm_reps': {'spin': [getattr(reps, SPINS[s]) for s in spins],
                                 'globalU1s': [dm_charges(c) for c in dm['charges'].split('|')]},
            'n_max': None if n_max == -1 else n_max,
            'ufo': {'wolframscript': ufo['wolframscript'], 'feynrules': ufo['feynrules']},
            'write': choice['write'], 'fill': choice['fill']}
