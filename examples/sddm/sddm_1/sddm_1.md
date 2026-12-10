# sddm_1

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge | global charges |
| --- | --- | --- | --- | --- |
| Z1 | 1000022 | real scalar | 0 | None |
| Z2 | 1000023 | real scalar | 0 | None |
| W1 | 1000024 | complex scalar | 1 | None |
| Z3 | 1000025 | real scalar | 0 | None |

## Flavor eigenstates

| multiplet | spin | global charges | color | SU(2) | Y |
| --- | --- | --- | --- | --- | --- |
| PhiI1Y0 | Scalar | None | 1 | 1 | 0 |
| PhiI2Y3 | Scalar | None | 1 | 2 | 1/2 |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| M2PhiI1Y0 | BSMMASSPAR | 1 | mass² | MASS, UMIXRZ1Z2Z3 | GeV² |
| M2PhiI2Y3 | BSMMASSPAR | 2 | mass² | MASS, UMIXRZ1Z2Z3 | GeV² |
| RmuPhiI1Y0PhiI2Y3 | BSMTRILINEAR | 1 | Re trilinear | MASS, UMIXRZ1Z2Z3 | GeV |
| ImuPhiI1Y0PhiI2Y3 | IMBSMTRILINEAR | 1 | Im trilinear | MASS, UMIXRZ1Z2Z3 | GeV |
| lambdaPhiI1Y0PhiI1Y0 | BSMQUARTIC | 1 | quartic | MASS, UMIXRZ1Z2Z3 | unitless |
| RlambdaPhiI2Y3PhiI2Y3 | BSMQUARTIC | 2 | Re quartic | MASS, UMIXRZ1Z2Z3 | unitless |
| IlambdaPhiI2Y3PhiI2Y3 | IMBSMQUARTIC | 2 | Im quartic | MASS, UMIXRZ1Z2Z3 | unitless |
| lambdaPhiI2Y3PhiI2Y3barP1 | BSMQUARTIC | 3 | quartic | MASS, UMIXRZ1Z2Z3 | unitless |
| lambdaPhiI2Y3PhiI2Y3barP2 | BSMQUARTIC | 4 | quartic | MASS, UMIXRZ1Z2Z3 | unitless |

## Mass matrices

### W1: complex scalar

```math
-\mathcal{L} \supset \left(M^{2}_{\mathrm{PhiI2Y3}} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} + \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12}\right)\,\mathrm{PhiI2Y3q3bar}\,\mathrm{PhiI2Y3q3}
```

### Z1, Z2, Z3: real scalars

Mass matrix $M^2$, diagonalized by the rotation matrix $U$ = `UMixRZ1Z2Z3`: $U^T M^2 U = \mathrm{diag}(m^2_{\mathrm{Z1}}, m^2_{\mathrm{Z2}}, m^2_{\mathrm{Z3}})$.

```math
\begin{array}{c|ccc}
 & \mathrm{PhiI1Y0q0} & \mathrm{PhiI2Y3q0\_R} & \mathrm{PhiI2Y3q0\_I} \\ \hline
\mathrm{PhiI1Y0q0} & M^{2}_{\mathrm{PhiI1Y0}} + \lambda_{\mathrm{PhiI1Y0PhiI1Y0}} v^{2} & - \mathrm{Re}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & \mathrm{Im}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v \\
\mathrm{PhiI2Y3q0\_R} & - \mathrm{Re}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & M^{2}_{\mathrm{PhiI2Y3}} + \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} \\
\mathrm{PhiI2Y3q0\_I} & \mathrm{Im}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} & M^{2}_{\mathrm{PhiI2Y3}} - \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} \\
\end{array}
```
