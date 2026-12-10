# stop_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge | global charges |
| --- | --- | --- | --- | --- |
| T1 | 1000006 | complex scalar | 2/3 | (B=1/3) |
| X1 | 1000022 | Majorana fermion | 0 | (B=0) |

## Flavor eigenstates

| multiplet | spin | global charges | color | SU(2) | Y |
| --- | --- | --- | --- | --- | --- |
| PhiC3I1Y4B1 | Scalar | (B=1/3) | 3 | 1 | 2/3 |
| ChiI1Y0Lw | LH WeylSpinor | (B=0) | 1 | 1 | 0 |

## Input parameters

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

## Mass matrices

### T1: complex scalar

```math
-\mathcal{L} \supset \left(M^{2}_{\mathrm{PhiC3I1Y4B1}} + \frac{\lambda_{\mathrm{PhiC3I1Y4B1PhiC3I1Y4B1bar}} v^{2}}{2}\right)\,\mathrm{PhiC3I1Y4B1q2bar}\,\mathrm{PhiC3I1Y4B1q2}
```

### X1: Majorana fermion

```math
-\mathcal{L} \supset \frac{1}{2}\,M_{\mathrm{ChiI1Y0}}\,\mathrm{ChiI1Y0q0}\,\mathrm{ChiI1Y0q0} + \mathrm{h.c.}
```
