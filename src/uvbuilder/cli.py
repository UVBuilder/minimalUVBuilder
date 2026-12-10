"""
.. module:: cli
   :synopsis: Command line interface: uvbuilder build.

.. moduleauthor:: Lucas Heck <lucasdealexandri.heck@gmail.com>
"""

import argparse
import ast
import configparser
import logging
import re
import subprocess
import sys
import time
import warnings
from pathlib import Path

USAGE = '''
  uvbuilder build -i INPUT.dict [-o FOLDER] [-c config.ini]
                                  UV models of the input spectrum (written with -o)
'''


OPTIONS = ('name', 'author', 'version', 'dm_spin', 'dm_charges')


def _protomodel(path: Path) -> dict:
    '''The dictionary of masses, decays and labels of a .dict protomodel file (see
    FinalStateModel.fromDict), as written by the SModelS protomodel builder. Read as a
    literal, never executed.'''
    if path.suffix != '.dict':
        raise ValueError(f'{path}: the input is a .dict file (particle spectrum and decays)')
    try:
        data = ast.literal_eval(path.read_text(encoding='utf-8'))
    except (SyntaxError, ValueError) as error:
        raise ValueError(f'{path} is not a dictionary literal: {error}') from None
    if not isinstance(data, dict):
        raise ValueError(f'{path} is not a dictionary literal')
    for key in OPTIONS:
        if key in data:
            raise ValueError(f'{path.name}: {key!r} is a build option, set in config.ini (-c), not in the input')
    return data


def _columns(rows, indent='    ') -> list:
    '''rows as lines of left-aligned columns.'''
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    return [indent + '  '.join(c.ljust(w) for c, w in zip(r, widths)).rstrip() for r in rows]


def _describe(fr_model) -> str:
    '''The model's flavor eigenstates (the multiplets: spin, SU(3), SU(2), Y, global charges,
    label) and its mass eigenstates (the input particles: kind, and the linear combination
    of gauge components they are made of; the two sides of a Dirac block are separated
    by |).'''
    from uvbuilder.models.slhaBuilder import _declared
    from uvbuilder.report import KIND
    multiplets = [['spin', 'SU(3)', 'SU(2)', 'Y', 'charges', 'multiplet label']]
    for m in sorted(fr_model.multiplet_model.non_conjugated_multiplets, key=lambda m: m.fr_symbol()):
        r = m.rep
        multiplets.append([str(r.spin), str(r.colordim), str(r.isospin.dim),
                           str(r.hypercharge), str(r.globalU1s).strip('()'), m.fr_symbol()])
    label = lambda q: fr_model.renames['particle'].get(q.label, q.label)
    declared = _declared(fr_model)
    matrices = fr_model.mixings.get_mixing_matrices()
    rights = {m.particles: m for m in matrices if m.is_right_block}
    states = [['Particle', 'spin', 'Linear combination of']]
    for m in sorted((m for m in matrices if not m.is_right_block), key=lambda m: m.standard_symbol):
        if m.type == 'ComplexScalar':
            components = [f.label for f in m.f_components]
        else:
            components = [str(f) for f in m.real_basis(declared)[0]]
        components = ', '.join(components)
        if m.type == 'DiracSpinor':
            components += ' | ' + ', '.join(f.label for f in rights[m.particles].f_components)
        states.append([' '.join(label(q) for q in m.particles), KIND[m.type], components])
    return '\n'.join([fr_model.name, '  Flavor eigenstates'] + _columns(multiplets)
                     + ['', '  Mass eigenstates'] + _columns(states))


def build(args):
    '''`uvbuilder build`: lists the UV models of the input spectrum, at most n_max of them;
    with -o, writes each to <out>/<model>/ as .fr, .md and fill_param_card.py, and their
    descriptions to <out>/summary.txt; then, as [ufo] write and fill say (yes, no, ask or a
    list of model numbers), each model's UFO with its param_card, and the card filled. Exit
    code 1 if no model is found.'''
    from uvbuilder.config import DEFAULT, build_options, read_config
    from uvbuilder.modelBuilder.modelBuilder import ModelBuilder
    from uvbuilder.report import model_report
    from uvbuilder.fill_script import write_fill_script
    data = _protomodel(args.input)
    # the default name is the file name made a valid model name: pmodel-2 -> pmodel_2
    stem = re.sub(r'\W', '_', args.input.stem)
    options = build_options(read_config(stem if stem[:1].isalpha() else f'M{stem}', args.config))
    name, info = options['name'], {key: options[key] for key in ('author', 'version')}
    out = Path(args.out or '.')
    builder = ModelBuilder(modelData=data, possible_dm_reps=options['possible_dm_reps'])
    models = builder.generateFeynRulesModels(outputFile=str(out / f'{name}.fr'), name=name, **info)
    count, descriptions, folders = 0, [], {}
    for fr_model in models:
        descriptions.append(_describe(fr_model))
        if args.out is None:
            print(descriptions[-1] + '\n')
        else:
            # each model in its own folder: <out>/<model>/<model>.fr, .md, fill_param_card.py
            folder = out / fr_model.name
            fr_model.output_file = str(folder / Path(fr_model.output_file).name)
            fr_model.save2file()
            Path(fr_model.output_file).with_suffix('.md').write_text(model_report(fr_model), encoding='utf-8')
            write_fill_script(fr_model, folder / 'fill_param_card.py')
            folders[fr_model.name] = folder
        count += 1
        if count == options['n_max']:
            break
    # the cap is mentioned only if it left models out
    capped = count == options['n_max'] and next(models, None) is not None
    note = f' (n_max = {count}: more models exist)' if capped else ''
    if not count:
        print('no UV model found for this input (run with -v to see why the candidates were rejected)')
        return 1
    if args.out is None:
        print(f'Found {count} model{"s" if count > 1 else ""}{note}. No files generated: '
              'use -o FOLDER to write each model (.fr, .md, fill_param_card.py, UFO) and summary.txt')
    else:
        summary = '\n\n'.join([f'Generated {count} model{"s" if count > 1 else ""} at {out}{note}']
                              + descriptions) + '\n'
        (out / 'summary.txt').write_text(summary, encoding='utf-8')
        print(summary)
        print(f"Summary in {out / 'summary.txt'}; each model's .fr, .md and fill_param_card.py "
              f'in {out}/<model>/')
    if args.config is None:
        print(f'To customize the build, copy {DEFAULT}, edit it and pass it with -c config.ini')
    if folders:
        _ufos_and_cards(folders, options)
    return 0


def _choices(setting, what: str, explanation: str):
    '''ask(model, number) -> bool for a [ufo] setting: yes, no, a set of model numbers, or
    ask (a question per model: y/n, Y/N for the remaining models, or a list of model
    numbers for all of them). Without a terminal, ask is no.'''
    from uvbuilder.config import model_numbers
    answer = {'yes': True, 'no': False}.get(setting) if isinstance(setting, str) else setting
    if answer is None and not sys.stdin.isatty():
        print(f'{what}: skipped, no terminal to ask (set it to yes, no or a list in config.ini)')
        answer = False
    told = False

    def ask(model: str, number: int) -> bool:
        nonlocal answer, told
        while answer is None:
            if not told:
                print(explanation)
                told = True
            try:
                reply = input(f'{what} of {model}? [y/n, Y/N: all models, or a list, e.g. 1-3,5] ').strip()
            except EOFError:
                reply = 'N'
            if reply in ('y', 'n'):
                return reply == 'y'
            if reply in ('Y', 'N'):
                answer = reply == 'Y'
            else:
                try:
                    answer = model_numbers(reply)
                except ValueError:
                    pass
        return number in answer if isinstance(answer, set) else answer
    return ask


def _ufos_and_cards(folders: dict, options: dict) -> None:
    '''The UFO of each model ([ufo] write), then its param_card filled ([ufo] fill).'''
    from uvbuilder import ufo
    if options['write'] == 'no':
        return
    if reason := ufo.missing(**options['ufo']):
        warnings.warn(f'UFOs not written: {reason}; set the [ufo] paths in config.ini (-c), or write: no')
        return
    write = _choices(options['write'], 'Write the UFO',
                     'A UFO is written by FeynRules (through wolframscript): this can take up to a few minutes depending on the model.')
    chosen = [name for i, name in enumerate(folders, 1) if write(name, i)]
    ufos = {}
    for i, name in enumerate(chosen, 1):
        print(f'writing the UFO of {name} ({i}/{len(chosen)})...', flush=True)
        start = time.monotonic()
        ufos[name] = ufo.write_ufo(folders[name] / f'{name}.fr', **options['ufo'])
        print(f'{ufos[name]} written ({time.monotonic() - start:.0f} s)')
    fill = _choices(options['fill'], 'Fill the param_card',
                    'A new param_card has the default inputs (masses 1000 GeV, couplings 1) but the '
                    'masses of the input dictionary,\nwhich do not follow from them. Filling it recomputes its '
                    'masses, mixing matrices and widths (DECAY Auto)\nfrom the default inputs, so the card '
                    'is consistent.')
    numbers = {name: i for i, name in enumerate(folders, 1)}
    for name in [name for name in ufos if fill(name, numbers[name])]:
        run = subprocess.run([sys.executable, str(folders[name] / 'fill_param_card.py')],
                             capture_output=True, text=True)
        if run.returncode:
            warnings.warn(f'{name}: card left unfilled: {run.stderr.strip()}')
        else:
            print(run.stdout, end='')


def main(argv=None) -> int:
    '''Entry point of the `uvbuilder` command. Returns the exit code; errors in the input
    are printed, not raised.'''
    parser = argparse.ArgumentParser(prog='uvbuilder', epilog='commands:' + USAGE,
                                     description='Input: particle spectra and decays. '
                                                 'Output: UV models of the input spectrum.',
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-v', '--verbose', action='store_true', help='debug messages')
    # -v also after the command (uvbuilder build x.dict -v); SUPPRESS keeps the value given before it
    verbose = argparse.ArgumentParser(add_help=False)
    verbose.add_argument('-v', '--verbose', action='store_true', default=argparse.SUPPRESS,
                         help='debug messages, e.g. why candidate models were rejected')
    commands = parser.add_subparsers(dest='command', required=True)

    p = commands.add_parser('build', help='UV models of an input spectrum', parents=[verbose])
    p.add_argument('-i', '--input', type=Path, required=True, metavar='INPUT.dict',
                   help='.dict file with the particle spectrum and decays')
    p.add_argument('-o', '--out', metavar='FOLDER', help='folder for the models, one subfolder each with its .fr, '
                   '.md, fill_param_card.py and UFO, and summary.txt (default: nothing written)')
    p.add_argument('-c', '--config', type=Path, metavar='config.ini',
                   help='options overriding the default config.ini (default: none)')
    p.set_defaults(run=build)

    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING,
                        format='%(levelname)s %(name)s: %(message)s')
    # warnings on one line, like the errors
    warnings.formatwarning = lambda message, *_, **__: f'uvbuilder {args.command}: warning: {message}\n'
    try:
        return args.run(args)
    except (FileNotFoundError, ValueError, TypeError, RuntimeError, configparser.Error) as error:
        print(f'uvbuilder {args.command}: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
