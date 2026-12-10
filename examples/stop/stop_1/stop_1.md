# stop_1

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge |
| --- | --- | --- | --- |
| T1 | 1000006 | Dirac fermion | 2/3 |
| X1 | 1000022 | real scalar | 0 |

## Flavor eigenstates

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| PhiI1Y0 | Scalar | 1 | 0 | 1 | (B=0) |
| ChiC3bI1Ym4Bm1Lw | LH WeylSpinor | 1 | -2/3 | 3* | (B=-1/3) |
| ChiC3I1Y4B1Lw | LH WeylSpinor | 1 | 2/3 | 3 | (B=1/3) |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| M2PhiI1Y0 | BSMMASS | 1 | mass² | MASS | GeV² |
| MChiC3I1Y4B1ChiC3bI1Ym4Bm1 | BSMMASS | 2 | mass | MASS | GeV |
| RzChiC3I1Y4B1PhiI1Y0uRbar | BSMYUKAWA | 1 | Re yukawa | - | unitless |
| IzChiC3I1Y4B1PhiI1Y0uRbar | IMBSMYUKAWA | 1 | Im yukawa | - | unitless |
| RzChiC3I1Y4B1PhiI1Y0cRbar | BSMYUKAWA | 2 | Re yukawa | - | unitless |
| IzChiC3I1Y4B1PhiI1Y0cRbar | IMBSMYUKAWA | 2 | Im yukawa | - | unitless |
| RzChiC3I1Y4B1PhiI1Y0tRbar | BSMYUKAWA | 3 | Re yukawa | - | unitless |
| IzChiC3I1Y4B1PhiI1Y0tRbar | IMBSMYUKAWA | 3 | Im yukawa | - | unitless |
| lambdaPhiI1Y0PhiI1Y0 | BSMQUARTIC | 1 | quartic | MASS | unitless |

## Mass matrices

### T1: Dirac fermion, alone in its block

```math
-\mathcal{L} \supset M_{\mathrm{ChiC3I1Y4B1ChiC3bI1Ym4Bm1}}\,\mathrm{ChiC3I1Y4B1q2}\,\mathrm{ChiC3bI1Ym4Bm1qm2} + \mathrm{h.c.}
```

### X1: real scalar, alone in its block

```math
-\mathcal{L} \supset \frac{1}{2}\,\left(M^{2}_{\mathrm{PhiI1Y0}} + \lambda_{\mathrm{PhiI1Y0PhiI1Y0}} v^{2}\right)\,\mathrm{PhiI1Y0q0}\,\mathrm{PhiI1Y0q0}
```
