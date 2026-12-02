# stop_1

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | spin | charge | mass (input) |
| --- | --- | --- | --- | --- |
| T1 | 1000006 | Dirac fermion | 2/3 | 1.00E+03 [GeV] |
| X1 | 1000022 | real scalar | 0 | 2.00E+02 [GeV] |

## Input parameters

| parameter | block | key | type | appears on block |
| --- | --- | --- | --- | --- |
| MChiC3I1Y4B1ChiC3bI1Ym4Bm1 | BSMMASS | 1 | mass | MASS |
| MPhiI1Y0 | BSMMASS | 2 | mass² | MASS |
| RzChiC3I1Y4B1PhiI1Y0uRbar | BSMYUKAWA | 1 | Re yukawa | - |
| IzChiC3I1Y4B1PhiI1Y0uRbar | IMBSMYUKAWA | 1 | Im yukawa | - |
| RzChiC3I1Y4B1PhiI1Y0cRbar | BSMYUKAWA | 2 | Re yukawa | - |
| IzChiC3I1Y4B1PhiI1Y0cRbar | IMBSMYUKAWA | 2 | Im yukawa | - |
| RzChiC3I1Y4B1PhiI1Y0tRbar | BSMYUKAWA | 3 | Re yukawa | - |
| IzChiC3I1Y4B1PhiI1Y0tRbar | IMBSMYUKAWA | 3 | Im yukawa | - |
| lambdaPhiI1Y0PhiI1Y0 | BSMQUARTIC | 1 | quartic | MASS |

## Mass matrices

### UMixDT1: Dirac fermion, single state → T1

```math
\begin{array}{c|c}
 & \mathrm{ChiC3bI1Ym4Bm1qm2} \\ \hline
\mathrm{ChiC3I1Y4B1q2} & M_{\mathrm{ChiC3I1Y4B1ChiC3bI1Ym4Bm1}} \\
\end{array}
```

### UMixRX1: real scalar, single state → X1

```math
\begin{array}{c|c}
 & \mathrm{PhiI1Y0q0} \\ \hline
\mathrm{PhiI1Y0q0} & M_{\mathrm{PhiI1Y0}}^{2} + \lambda_{\mathrm{PhiI1Y0PhiI1Y0}} v^{2} \\
\end{array}
```

## Multiplets

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| PhiI1Y0 | Scalar | 1 | 0 | 1 | (B=0) |
| ChiC3bI1Ym4Bm1Lw | LH WeylSpinor | 1 | -2/3 | 3* | (B=-1/3) |
| ChiC3I1Y4B1Lw | LH WeylSpinor | 1 | 2/3 | 3 | (B=1/3) |
