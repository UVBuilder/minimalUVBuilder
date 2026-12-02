# stop_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | spin | charge | mass (input) |
| --- | --- | --- | --- | --- |
| T1 | 1000006 | complex scalar | 2/3 | 1.00E+03 [GeV] |
| X1 | 1000022 | Majorana fermion | 0 | 2.00E+02 [GeV] |

## Input parameters

| parameter | block | key | type | appears on block |
| --- | --- | --- | --- | --- |
| MChiI1Y0 | BSMMASS | 1 | mass | MASS |
| MPhiC3I1Y4B1 | BSMMASS | 2 | mass² | MASS |
| RzPhiC3I1Y4B1ChiI1Y0uRbar | BSMYUKAWA | 1 | Re yukawa | - |
| IzPhiC3I1Y4B1ChiI1Y0uRbar | IMBSMYUKAWA | 1 | Im yukawa | - |
| RzPhiC3I1Y4B1ChiI1Y0cRbar | BSMYUKAWA | 2 | Re yukawa | - |
| IzPhiC3I1Y4B1ChiI1Y0cRbar | IMBSMYUKAWA | 2 | Im yukawa | - |
| RzPhiC3I1Y4B1ChiI1Y0tRbar | BSMYUKAWA | 3 | Re yukawa | - |
| IzPhiC3I1Y4B1ChiI1Y0tRbar | IMBSMYUKAWA | 3 | Im yukawa | - |
| lambdaPhiC3I1Y4B1PhiC3I1Y4B1bar | BSMQUARTIC | 1 | quartic | MASS |

## Mass matrices

### UMixCT1: complex scalar, single state → T1

```math
\begin{array}{c|c}
 & \mathrm{PhiC3I1Y4B1q2} \\ \hline
\mathrm{PhiC3I1Y4B1q2bar} & M_{\mathrm{PhiC3I1Y4B1}}^{2} + \frac{\lambda_{\mathrm{PhiC3I1Y4B1PhiC3I1Y4B1bar}} v^{2}}{2} \\
\end{array}
```

### UMixMX1: Majorana fermion, single state → X1

```math
\begin{array}{c|c}
 & \mathrm{ChiI1Y0q0} \\ \hline
\mathrm{ChiI1Y0q0} & M_{\mathrm{ChiI1Y0}} \\
\end{array}
```

## Multiplets

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| PhiC3I1Y4B1 | Scalar | 1 | 2/3 | 3 | (B=1/3) |
| ChiI1Y0Lw | LH WeylSpinor | 1 | 0 | 1 | (B=0) |
