<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/design/logo/UVBuilderLogo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/design/logo/UVBuilderLogo-light.svg">
    <img src="docs/design/logo/UVBuilderLogo-light.svg" alt="UV Builder logo" width="200" align="middle">
  </picture>
  Minimal UV Builder
</h1>

Minimal UV Lagrangians from LHC signatures. Input: particle spectra and decays. Output: UV models of the input spectrum. Given the masses of new states and their decays, `uvbuilder` finds the minimal sets of SU(3) x SU(2) x U(1) multiplets whose renormalizable couplings produce every decay at tree level, and writes each as a FeynRules (`.fr`) file, along with a model report (`.md`), a script that fills its param_card (`fill_param_card.py`) and, with FeynRules, its UFO and param_card.

## Installation

Python >= 3.12:

```
git clone https://github.com/UVBuilder/minimalUVBuilder.git
cd minimalUVBuilder
pip install -e .            # pip install -e '.[test]' for the tests
```

FeynRules (with Mathematica 14 and its `wolframscript`) is needed for the UFOs and their
param_cards, which `uvbuilder build` writes when it finds them (see
[Configuration](#configuration)); MadGraph5_aMC@NLO computes the widths and generates the
events.

## Workflow

```
input spectrum and decays (.dict)
   |  uvbuilder build -i INPUT.dict -o FOLDER [-c config.ini]
   v
FOLDER/<model>/<model>.fr .md fill_param_card.py   one set per model; FOLDER/summary.txt
FOLDER/<model>/<model>_UFO/param_card.dat          with FeynRules; set the input parameters
   |  python FOLDER/<model>/fill_param_card.py
   v
param_card with masses, mixing matrices, DECAY Auto  ->  MadGraph5
```

1. **Build.** `uvbuilder build -i INPUT.dict` lists the models: for each, its flavor
   eigenstates (the multiplets) and its mass eigenstates (the input particles, as linear
   combinations of gauge components). `uvbuilder build -i INPUT.dict -o FOLDER` writes, for
   each model, a folder `FOLDER/<model>` with the FeynRules file `.fr`, the model report
   `.md` and the script `fill_param_card.py`, and the list of models to
   `FOLDER/summary.txt`.
2. **UFO.** With FeynRules, the build then writes each model's UFO, `<model>_UFO`, with
   its `param_card.dat` (default inputs): it asks for each model, or follows `write` in
   `[ufo]` (`yes`, `no` or `ask`, the default). FeynRules loads the `.fr` with `SMMod.fr` and runs
   `WriteUFO[LSM + LBSM]`, in a `wolframscript` process of its own for each model. The UFO
   then gets MadGraph5's Python 3 edits (`convert model`), and its `write_param_card.py`
   the number of spin states of the QNUMBERS blocks, 2S+1 (FeynRules' template writes
   2(2S+1)+1). The card can then be filled with its default inputs, so that it is
   consistent (asked for each model, or `fill` in `[ufo]`). Without `wolframscript` or
   FeynRules the build warns and writes the rest; without a terminal, `ask` is no.
3. **Choose the inputs.** The model report lists the input parameters (param_card block
   and key, type, the blocks they appear on) and the symbolic mass matrices. Set the
   inputs in the param_card.
4. **Fill.** `python fill_param_card.py [CARD] [-o OUTPUT]`, in the model's folder,
   computes the masses and mixing matrices from the inputs and writes them into the card
   (by default `<model>_UFO/param_card.dat`, over it), with the widths set to `DECAY Auto`;
   the branching ratios are computed by MadGraph5. It prints the masses and the number of
   changed entries of each mixing block, and logs every changed entry to
   `fill_param_card.log`. The script needs only numpy: it can be copied anywhere with the
   card.

## The SM model file (SMMod.fr)

The generated `.fr` files are written for `SMMod.fr`, not for FeynRules' `SM.fr`: they use
its classes and indices, and are loaded together with it.

- **Where:** `src/uvbuilder/data/SMMod.fr` in the repository, installed with the package
  (`python -c "import uvbuilder, pathlib; print(pathlib.Path(uvbuilder.__file__).parent / 'data' / 'SMMod.fr')"`).
- **Differences from `SM.fr` (v1.4.7):**
  - all fermions are Weyl spinors, like the new fields: left-handed doublets `LLw`, `QLw`,
    right-handed singlets `eRw`, `uRw`, `dRw` and a right-handed neutrino `vRw` (for the
    Dirac neutrino class); the left-handed conjugate of a right-handed field is `...Rwbar`
    (e.g. `uRwbar`). The SM Lagrangian is `LSM := LGauge + WeylToDirac[LSMWeyl] + LHiggs + LGhost`;
  - baryon and lepton numbers on the fermions, and the conjugate Higgs doublet `Phitilde`;
  - the SU(2) representations of dimension 3 to 10 (indices `SU2d3`, ..., `SU2d10`, with
    their generators) and the color sextet, so the generated files declare no gauge
    representations;
  - the interaction order `NP` of the new couplings, in the hierarchy
    `{QCD, 1}, {QED, 2}, {NP, 2}` (see [`docs/conventions.md`](docs/conventions.md#coupling-orders));
  - particle names, PDG codes, masses and SM parameters are those of `SM.fr`.
- **Where it is used:** in FeynRules, `LoadModel["SMMod.fr", "<model>.fr"]` and
  `WriteUFO[LSM + LBSM, ...]`; by `uvbuilder build`, which reads it to map the
  SM fields to its classes and to rename new labels or parameters that would clash with
  its names (with a warning).

## Input

The input is a `.dict` file holding a dictionary of masses, decays and labels. The stop
example of the tutorial (`examples/stop/stop.dict`):

```
{
    "masses": {1000022: 200.0, 1000006: 1000.0},          # GeV
    "decays": {1000022: {}, 1000006: {(1000022, 6): 1.0}}, # {mother: {(daughters): BR}}
    "labels": {1000022: 'X1', 1000006: 'T1'},              # default X<pdg>
}
```

- PDG 1000022 is always the dark matter candidate.
- Decays are two-body; an off-shell decay is written with its virtual boson, e.g.
  `(1000022, 23)` instead of `(1000022, 12, -12)`. Decays to SM states only are skipped.

## Command line

```
uvbuilder build -i INPUT.dict [-o FOLDER] [-c config.ini]
uvbuilder -v ...             debug messages, e.g. why candidate models were rejected
```

- `-i`, `--input`: the `.dict` file.
- `-o`, `--out`: folder of the models, one subfolder per model, and `summary.txt`.
  Nothing is written without it.
- `-c`, `--config`: the build options to change (see [Configuration](#configuration)).

## Configuration

The build options and their defaults are in `src/uvbuilder/data/config.ini`. To change
some, copy it, keep the options you change and pass the copy with `-c`; the options left
out keep their defaults. The stop example (`examples/stop/config.ini`):

```ini
[model]
author: Andre Lessa, Lucas Heck

[dm]
charges: B=0
```

The models are named after the input file (`model-1.dict` -> `model_1_1`, `model_1_2`,
...) unless `name` is set. The UFOs need the paths of `wolframscript` and FeynRules, if
they are not the defaults (`wolframscript` on the PATH, FeynRules in `~/FeynRules`):

```ini
[ufo]
wolframscript: /Applications/Wolfram.app/Contents/MacOS/wolframscript
feynrules: ~/path/to/feynrules-current
```

## Conventions

The conventions are listed in `docs/conventions.md`. They comprise the convention of the
mass terms, under which positive mass parameters give positive masses; the
diagonalization of each type of mass matrix (Majorana and Dirac fermions, real and
complex scalars) and the ordering and phases of its mixing matrix, with the gauge
eigenstates given by U times the mass eigenstates and the columns in ascending mass; the
param_card blocks of the mixing matrices; the real basis of neutral complex scalars; the
treatment of complex couplings; and the notation of the model reports.

A model is kept when every decay of the input comes from a tree-level coupling: a decay
of one new state into another and an SM particle needs a coupling between their fields
that emits that particle. The masses are not checked: a model may be unable to reproduce
the input spectrum.

## Examples

`examples/` holds the input spectra and their models (`.fr`, `.md`, `fill_param_card.py`, UFOs); the
tutorial (`docs/tutorial.md`) goes through them.

| folder | input |
|---|---|
| `stop` | stop -> top + DM |
| `sddm` | singlet-doublet dark matter |
| `idm` | inert doublet |
| `ewinos` | electroweakinos from an MSSM SLHA point (the EW-MSSM among the models) |

## Tests

```
pytest              # fast suite
pytest -m slow      # long-running tests
```

## Layout

```
src/uvbuilder/
  cli.py              command line interface
  modelBuilder/       input spectrum -> candidate multiplet models (ModelBuilder)
  models/             final states, particles, multiplets, FeynRules output; param_card
                      builder
  partition/          partitions of states into multiplets, mixing blocks
  states/             SM and BSM fields, particles, multiplets
  vertices/           decay and particle vertices
  tools/              representations, operators, Clebsch-Gordan tensors, FeynRules names,
                      spectrum (diagonalization)
  fill_script.py      fill_param_card.py of a model
  ufo.py              UFO and param_card (FeynRules through wolframscript)
  report.py           model report (.md)
  data/SMMod.fr       SM model file for FeynRules
docs/conventions.md   conventions
docs/tutorial.md      tutorial
examples/             input spectra and their models
scripts/dump_reserved_symbols.wl
                      dumps the Mathematica and FeynRules symbol lists into
                      src/uvbuilder/tools/reserved/ (names a model must not use)
```

## Authors

Andre Lessa and Lucas Heck.
