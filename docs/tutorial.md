# Tutorial

## Goal

Starting from a dictionary of new particles, with their masses and decay channels, UV
Builder finds the minimal UV Lagrangians that produce every decay at tree level and
writes each as a FeynRules model file. For each model it then fills param_cards
self-consistently: from the Lagrangian parameters you choose, it computes the masses and
mixing matrices. Choosing parameters that reproduce the masses, branching ratios and
cross sections of the dictionary is up to you; the report written for each model lists
the parameters and the mass matrices to help with it.

The examples, from [`examples/`](../examples/):

1. a stop decaying to a top and the dark matter: the full workflow, from the dictionary
   to a filled param_card;
2. singlet-doublet dark matter: a mass matrix with mixing;
3. an input spectrum that a model can only reproduce with degenerate masses.

They assume `uvbuilder` is installed (see the [README](../README.md)), FeynRules (with Mathematica) for
the UFOs and MadGraph5 for the events. The conventions are in [`docs/conventions.md`](conventions.md).

## 1. Stop -> top + DM

### Writing the input

[`examples/stop/stop.dict`](../examples/stop/stop.dict):

```
{
    "masses": {1000022: 200.0, 1000006: 1000.0},          # GeV
    "decays": {1000022: {}, 1000006: {(1000022, 6): 1.0}}, # {mother: {(daughters): BR}}
    "labels": {1000022: 'X1', 1000006: 'T1'},              # default X<pdg>
}
```

A state T1 of 1000 GeV decays to a top quark and the dark matter (DM) candidate X1 of
200 GeV; PDG 1000022 is always the DM candidate.

The build options are set in [`examples/stop/config.ini`](../examples/stop/config.ini),
which changes two of the defaults of `src/uvbuilder/data/config.ini`:

```ini
[model]
author: Andre Lessa, Lucas Heck

[dm]
charges: B=0
```

- `author`: the authors written in the `.fr` files (default `UVBuilder`);
- `charges: B=0`: the DM has baryon number 0 and baryon number is tracked: every new
  multiplet is assigned the baryon number its couplings require, and only couplings that
  conserve it are written. The default, `none`, tracks no global charge.

The DM spins keep their default, `spins: scalar, fermion`: the DM candidate may be a
scalar or a fermion. If `wolframscript` is not on the PATH or FeynRules not in
`~/FeynRules`, add their paths for the UFOs (see the [README](../README.md#configuration)):

```ini
[ufo]
wolframscript: /Applications/Wolfram.app/Contents/MacOS/wolframscript
feynrules: ~/path/to/feynrules-current
```

### Building the models

```
cd examples/stop
uvbuilder build -i stop.dict -c config.ini
```

```
stop_1
  Flavor eigenstates
    spin           SU(3)  SU(2)  Y     charges  multiplet label
    LH WeylSpinor  3      1      2/3   B=1/3    ChiC3I1Y4B1Lw
    LH WeylSpinor  3*     1      -2/3  B=-1/3   ChiC3bI1Ym4Bm1Lw
    Scalar         1      1      0     B=0      PhiI1Y0

  Mass eigenstates
    Particle  spin           Linear combination of
    T1        Dirac fermion  ChiC3I1Y4B1q2 | ChiC3bI1Ym4Bm1qm2
    X1        real scalar    PhiI1Y0q0

stop_2
  Flavor eigenstates
    spin           SU(3)  SU(2)  Y    charges  multiplet label
    LH WeylSpinor  1      1      0    B=0      ChiI1Y0Lw
    Scalar         3      1      2/3  B=1/3    PhiC3I1Y4B1

  Mass eigenstates
    Particle  spin              Linear combination of
    T1        complex scalar    PhiC3I1Y4B1q2
    X1        Majorana fermion  ChiI1Y0q0

Found 2 models. No files generated: use -o FOLDER to write each model (.fr, .md, fill_param_card.py, UFO) and summary.txt
```

Each model lists its flavor eigenstates, the multiplets with their quantum numbers and
labels, and its mass eigenstates: the particles of the input, each the linear combination
of gauge components it is made of (for a Dirac fermion, the two Weyl spinors separated by
`|`; particles that mix share a line). The builder finds two
models in which T1 -> t X1 comes from a renormalizable coupling:

- `stop_1`: T1 is a Dirac fermion, a color triplet with hypercharge 2/3 and baryon
  number 1/3 (the pair of Weyl spinors `ChiC3I1Y4B1Lw`, `ChiC3bI1Ym4Bm1Lw`), and X1 a
  real scalar singlet (`PhiI1Y0`);
- `stop_2`: T1 is a complex scalar with the quantum numbers of a right-handed stop
  (`PhiC3I1Y4B1`), and X1 a Majorana fermion singlet (`ChiI1Y0Lw`).

The names encode the representations (see [`docs/conventions.md`](conventions.md#field-names)): `Phi` a scalar, `Chi`
a fermion, `Lw` a left-handed Weyl spinor, `C3` (`C3b`) a color triplet (antitriplet),
`I<n>` the SU(2) dimension, `Y<k>` the hypercharge in units of 1/6, `B<k>` the baryon
number in units of 1/3, `m` a minus sign.

Without baryon number, the same models are found, without the `B` tags. Building with
the defaults, i.e. without `-c`, tracks no charge:

```
uvbuilder build -i stop.dict
```

```
...
stop_2
  Flavor eigenstates
    spin           SU(3)  SU(2)  Y    charges  multiplet label
    LH WeylSpinor  1      1      0             ChiI1Y0Lw
    Scalar         3      1      2/3           PhiC3I1Y4

  Mass eigenstates
    Particle  spin              Linear combination of
    T1        complex scalar    PhiC3I1Y4q2
    X1        Majorana fermion  ChiI1Y0q0

Found 2 models. No files generated: use -o FOLDER to write each model (.fr, .md, fill_param_card.py, UFO) and summary.txt
To customize the build, copy /path/to/uvbuilder/data/config.ini, edit it and pass it with -c config.ini
```

Here the Lagrangians are the same: no coupling of these fields violates baryon number.
The rest of this section uses `config.ini`. Write the models:

```
uvbuilder build -i stop.dict -c config.ini -o .
```

```
Generated 2 models at .

stop_1
  ...

stop_2
  ...

Summary in summary.txt; each model's .fr, .md and fill_param_card.py in ./<model>/
A UFO is written by FeynRules (through wolframscript): a few minutes per model.
Write the UFO of stop_1? [y/n, Y/N: all models, or a list, e.g. 1-3,5] Y
writing the UFO of stop_1 (1/2)...
.../stop_1/stop_1_UFO written (112 s)
writing the UFO of stop_2 (2/2)...
.../stop_2/stop_2_UFO written (105 s)
A new param_card has the default inputs (masses 1000 GeV, couplings 1) but the masses of the protomodel,
which do not follow from them. Filling it recomputes its masses, mixing matrices and widths (DECAY Auto)
from the default inputs, so the card is consistent.
Fill the param_card of stop_1? [y/n, Y/N: all models, or a list, e.g. 1-3,5] Y
...
```

The build prints the summary of the models (written to `summary.txt`), then asks, model
by model, whether to write its UFO and fill its param_card: `y` or `n` answers for one
model, `Y` or `N` for all the remaining ones, and a list of model numbers, such as `1-3,5`
or `2 4`, for all of them at once (`write` and `fill` in the `[ufo]` section of
`config.ini` set the answers: `yes`, `no` or a list). Each folder holds the FeynRules model
file (`.fr`), the model report (`.md`), the script that fills the param_card
(`fill_param_card.py`) and the UFO with its param_card (see
[The UFO and the param_card](#the-ufo-and-the-param_card)). Each UFO takes FeynRules about two minutes. The rest of this section follows `stop_2`.

### Reading the model report

[`stop_2/stop_2.md`](../examples/stop/stop_2/stop_2.md) lists the mass eigenstates with their class, the flavor
eigenstates (the multiplets), the input parameters with their param_card block and key,
and the mass matrices. The inputs:

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| M2PhiC3I1Y4B1 | BSMMASSPAR | 1 | mass² | MASS | GeV² |
| MChiI1Y0 | BSMMASSPAR | 2 | mass | MASS | GeV |
| RzPhiC3I1Y4B1ChiI1Y0uRbar | BSMYUKAWA | 1 | Re yukawa | - | unitless |
| IzPhiC3I1Y4B1ChiI1Y0uRbar | IMBSMYUKAWA | 1 | Im yukawa | - | unitless |
| RzPhiC3I1Y4B1ChiI1Y0cRbar | BSMYUKAWA | 2 | Re yukawa | - | unitless |
| IzPhiC3I1Y4B1ChiI1Y0cRbar | IMBSMYUKAWA | 2 | Im yukawa | - | unitless |
| RzPhiC3I1Y4B1ChiI1Y0tRbar | BSMYUKAWA | 3 | Re yukawa | - | unitless |
| IzPhiC3I1Y4B1ChiI1Y0tRbar | IMBSMYUKAWA | 3 | Im yukawa | - | unitless |
| lambdaPhiC3I1Y4B1PhiC3I1Y4B1bar | BSMQUARTIC | 1 | quartic | MASS | unitless |

- `M2PhiC3I1Y4B1`: the squared mass parameter of the stop.
- `MChiI1Y0`: the Majorana mass of X1.
- `z...uRbar`, `z...cRbar`, `z...tRbar`: the couplings of the stop to X1 and the
  right-handed up, charm and top quarks. They are complex, so their real (`R`) and
  imaginary (`I`) parts are separate entries, in the blocks `BSMYUKAWA` and
  `IMBSMYUKAWA`. The decay to a top needs only the last.
- `lambda...`: the coupling of the stop to the Higgs, which shifts its mass.
- The column `affects block(s)` gives the param_card blocks the parameter changes when
  the card is filled: here only the masses (`MASS`), since each state is alone in its
  block. The last column is the unit of the input.

The parameter names and blocks are described in [`docs/conventions.md`](conventions.md#parameter-names). Each state is
alone in its block, so the report writes its mass term instead of a mass matrix:

```math
-\mathcal{L} \supset \left(M^{2}_{\mathrm{PhiC3I1Y4B1}} + \frac{\lambda_{\mathrm{PhiC3I1Y4B1PhiC3I1Y4B1bar}} v^{2}}{2}\right)\,\mathrm{PhiC3I1Y4B1q2bar}\,\mathrm{PhiC3I1Y4B1q2}, \qquad
-\mathcal{L} \supset \frac{1}{2}\,M_{\mathrm{ChiI1Y0}}\,\mathrm{ChiI1Y0q0}\,\mathrm{ChiI1Y0q0} + \mathrm{h.c.},
```

and the masses are

```math
m_{X1} = |M_{\mathrm{ChiI1Y0}}|, \qquad
m_{T1}^2 = M^2_{\mathrm{PhiC3I1Y4B1}} + \frac{\lambda_{\mathrm{PhiC3I1Y4B1PhiC3I1Y4B1bar}}\, v^2}{2},
```

with the Higgs vev v = 246.22 GeV.

### The UFO and the param_card

[FeynRules](https://feynrules.irmp.ucl.ac.be/) writes the [UFO](https://arxiv.org/abs/1108.2040) of each model during the build: it loads the
`.fr` together with the SM model file of UV Builder
([`src/uvbuilder/data/SMMod.fr`](../src/uvbuilder/data/SMMod.fr)) and runs
`WriteUFO[LSM + LBSM, AddDecays -> False]`, through
[`src/uvbuilder/data/write_ufo.wl`](../src/uvbuilder/data/write_ufo.wl).

`LBSMWeyl` is the Lagrangian of the new fields, written with Weyl spinors, and
`LBSM = WeylToDirac[LBSMWeyl]` the same in Dirac and Majorana spinors; `LSM` is the SM
Lagrangian of `SMMod.fr`, converted the same way. Each mass and interaction term is
written once in the `.fr`, and `LBSMMass`, `LBSMInt` add the hermitian conjugate.

The UFO written by FeynRules uses Python 2 syntax in `object_library.py`; the build
applies the edits of MadGraph5's `convert model`
([MadGraph5 pull request #446](https://github.com/mg5amcnlo/mg5amcnlo/pull/446)). It then writes the param_card with the
UFO's `write_param_card.py`, whose QNUMBERS blocks it corrects first: FeynRules' template
writes `2 * spin + 1` states, but the spin of a UFO particle is already 2S+1. The card,
`stop_2/stop_2_UFO/param_card.dat`, holds the default inputs, masses of 1000 GeV (squared
masses of 1000² GeV²) and couplings of 1; answering yes to filling it recomputes the masses from them (see below).

### Choosing the inputs

To reproduce the input masses, take X1 at 200 GeV and the couplings of the stop to
the top and to the Higgs at 0.5; the squared mass parameter of the stop then follows from
the formula above:

```math
M^2_{\mathrm{PhiC3I1Y4B1}} = 1000^2 - 0.5\, v^2/2 = 984843.86 \ \mathrm{GeV}^2.
```

The couplings to the charm and up quarks are set to zero, so that T1 decays only to the
top. In [`stop_2_UFO/param_card.dat`](../examples/stop/stop_2/stop_2_UFO/param_card.dat):

```
Block BSMMASSPAR
    1 9.84843858e+05 # M2PhiC3I1Y4B1
    2 2.00000000e+02 # MChiI1Y0
Block BSMQUARTIC
    1 5.00000000e-01 # lambdaPhiC3I1Y4B1PhiC3I1Y4B1bar
Block BSMYUKAWA
    1 0.00000000e+00 # RzPhiC3I1Y4B1ChiI1Y0uRbar
    2 0.00000000e+00 # RzPhiC3I1Y4B1ChiI1Y0cRbar
    3 5.00000000e-01 # RzPhiC3I1Y4B1ChiI1Y0tRbar
Block IMBSMYUKAWA
    1 0.000000e+00 # IzPhiC3I1Y4B1ChiI1Y0uRbar
    2 0.000000e+00 # IzPhiC3I1Y4B1ChiI1Y0cRbar
    3 0.000000e+00 # IzPhiC3I1Y4B1ChiI1Y0tRbar
```

### Filling the param_card

```
cd stop_2
python fill_param_card.py
```

```
.../stop_2/stop_2_UFO/param_card.dat:
  MT1 = 1000 GeV
  MX1 = 200 GeV
  every change in .../stop_2/fill_param_card.log
```

computes the masses (and, for states that mix, the mixing matrices) from the inputs,
writes them into the card (`stop_2_UFO/param_card.dat` unless another card is given) and
sets the widths of the new states to `Auto`; every changed entry, with its old and new
value, is logged to `fill_param_card.log`. Below the header of the UFO, a filled card has
a warning: its masses follow from its inputs, and so need not be those of the protomodel.

```
######################################################################
## PARAM_CARD AUTOMATICALY GENERATED BY THE UFO  #####################
######################################################################
##################################################################################################################
## PARAM_CARD FILLED BY UVBUILDER fill_param_card
## !!!! WARNING: PLEASE NOTE THESE PARAMETERS ARE CONSISTENT, BUT PROBABLY WON'T MATCH YOUR PROTOMODEL VALUES !!!!
##################################################################################################################
...
Block MASS
  1000006 1.0000000003342869e+03 # MT1
  1000022 2.0000000000000000e+02 # MX1
...
DECAY 1000006 Auto
DECAY 1000022 Auto
```

T1 is at 1000 GeV up to the rounding of the input. The card is ready for
[MadGraph5_aMC@NLO](https://launchpad.net/mg5amcnlo), which computes the widths, branching ratios and cross sections.

For `stop_1` the steps are the same. There X1 is a real scalar with

```math
m_{X1}^2 = M^2_{\mathrm{PhiI1Y0}} + \lambda_{\mathrm{PhiI1Y0PhiI1Y0}}\, v^2,
```

so with λ = 0.1 the input `M2PhiI1Y0` = 33937.54 GeV² gives 200 GeV; the Dirac mass
`MChiC3I1Y4B1ChiC3bI1Ym4Bm1` = 1000 gives T1, and the coupling to the top
`RzChiC3I1Y4B1PhiI1Y0tRbar` is 0.5, the others zero
([`stop_1_UFO/param_card.dat`](../examples/stop/stop_1/stop_1_UFO/param_card.dat)).

## 2. Singlet-doublet dark matter: mixing

Singlet-doublet dark matter ([Mahbubani, Senatore](https://arxiv.org/abs/hep-ph/0510064);
[Cohen et al.](https://arxiv.org/abs/1109.2604)) is a simple model in which the DM candidate is a
mixture of states from different multiplets, mixed by their couplings to the Higgs. It
is used here to look at mixing and at the consistent filling of the mixing matrices in
the param_card.

[`examples/sddm/sddm.dict`](../examples/sddm/sddm.dict) has three neutral states Z1, Z2, Z3 and a charged one W1, with
Z2 -> Z1 Z, W1 -> Z1 W and Z3 -> Z2 h. The builder finds a scalar and a fermion model:

```
cd examples/sddm
uvbuilder build -i sddm.dict -c config.ini -o .
```

```
sddm_1
  Flavor eigenstates
    ...  PhiI1Y0, PhiI2Y3
...
sddm_2
  Flavor eigenstates
    ...  ChiI1Y0Lw, ChiI2Y3Lw, ChiI2Ym3Lw
```

`sddm_2` is a fermion singlet and a pair of fermion doublets with opposite hypercharge,
like a bino and two higgsinos. Its report ([`sddm_2/sddm_2.md`](../examples/sddm/sddm_2/sddm_2.md)) gives the mass matrix of
the neutral states, a complex symmetric matrix in the basis of the neutral components:

```math
\begin{array}{c|ccc}
 & \mathrm{ChiI1Y0q0} & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} \\ \hline
\mathrm{ChiI1Y0q0} & M_{\mathrm{ChiI1Y0}} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} \\
\mathrm{ChiI2Y3q0} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} \\
\mathrm{ChiI2Ym3q0} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 \\
\end{array}
```

It is diagonalized by a Takagi factorization, U^T M U = diag(m) with U unitary and m
non-negative ([Dreiner, Haber, Martin](https://arxiv.org/abs/0812.1594);
[Hahn](https://arxiv.org/abs/physics/0607103)). The charged state W1 has the Dirac mass `MChiI2Y3ChiI2Ym3` alone.
With the inputs

| name | value |
| --- | --- |
| MChiI1Y0 | 250 |
| MChiI2Y3ChiI2Ym3 | 200 |
| RyChiI1Y0ChiI2Y3 | 0.2 |
| RyChiI1Y0ChiI2Ym3 | -1.5 |
| IyChiI1Y0ChiI2Y3, IyChiI1Y0ChiI2Ym3 | 0 |

`fill_param_card.py` (after the UFO and param_card steps of section 1) gives the masses of
the input, Z1 = 109.281, Z2 = 289.840, W1 = 200 and Z3 = 430.559 GeV, and the mixing
matrix U, with the gauge eigenstates given by U times the mass eigenstates:

```
             Z1        Z2         Z3
ChiI1Y0q0  -0.4678   0.3912 i   0.7926
ChiI2Y3q0   0.8073   0.5541 i   0.2030
ChiI2Ym3q0 -0.3597   0.7348 i  -0.5750
```

As for the complex parameters, the mixing matrices are split into their real and
imaginary parts, written in two blocks of the param_card, here `UMIXMZ1Z2Z3` and
`IMUMIXMZ1Z2Z3`, following the [MSSM implementation of FeynRules](https://arxiv.org/abs/1102.4191) (e.g. its
neutralino mixing matrix in `NMIX` and `IMNMIX`). The column of Z2 is imaginary: the
real symmetric mass matrix has a negative eigenvalue there, and the factor i makes the
physical mass positive.

## 3. A model that cannot reproduce the masses

[`examples/idm/idm.dict`](../examples/idm/idm.dict) has the states of an inert doublet ([Deshpande, Ma](https://doi.org/10.1103/PhysRevD.18.2574);
[Barbieri, Hall, Rychkov](https://arxiv.org/abs/hep-ph/0603188)): H0 (100 GeV),
A0 (200 GeV) and Hp (250 GeV), with A0 -> H0 Z and Hp -> H0 W. Besides the inert doublet
itself (`idm_1`), the builder finds a pair of fermion doublets (`idm_2`,
`[ChiI2Y3Lw, ChiI2Ym3Lw]`). Its report ([`idm_2/idm_2.md`](../examples/idm/idm_2/idm_2.md)) shows that it cannot reproduce the input: a
single parameter fixes every mass,

```math
\begin{array}{c|cc}
 & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} \\ \hline
\mathrm{ChiI2Y3q0} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} \\
\mathrm{ChiI2Ym3q0} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 \\
\end{array}
```

so H0 and A0 are degenerate, and Hp has the same mass: two doublets with opposite
hypercharge have no renormalizable coupling to the Higgs that would split them. The
builder keeps the model, since it checks the couplings at tree level and not the masses,
but filling the card warns:

```
cd idm_2
python fill_param_card.py
fill_param_card: warning: UMixMH0A0: degenerate masses (100, 100 GeV): the mixing matrix is not unique
```

It still writes the card, with H0, A0 and Hp all at |M| = 100 GeV: the two neutral
Majorana states together form one Dirac fermion, and any rotation between them
diagonalizes the mass matrix equally well, so the mixing matrix written is one choice
among many. With these masses the decay A0 -> H0 Z is closed.
