# ew_ymi2l51r_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge | global charges |
| --- | --- | --- | --- | --- |
| N1 | 1000022 | real scalar | 0 | None |
| N2 | 1000023 | real scalar | 0 | None |
| C1 | 1000024 | complex scalar | 1 | None |
| N3 | 1000025 | real scalar | 0 | None |
| N4 | 1000035 | real scalar | 0 | None |
| C2 | 1000037 | complex scalar | 1 | None |

## Flavor eigenstates

| multiplet | spin | global charges | color | SU(2) | Y |
| --- | --- | --- | --- | --- | --- |
| PhiI1Y0 | Scalar | None | 1 | 1 | 0 |
| PhiI2Y3 | Scalar | None | 1 | 2 | 1/2 |
| PhiI3Y0 | Scalar | None | 1 | 3 | 0 |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| M2PhiI1Y0 | BSMMASSPAR | 1 | mass² | MASS, UMIXRN1N2N3N4 | GeV² |
| M2PhiI2Y3 | BSMMASSPAR | 2 | mass² | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | GeV² |
| M2PhiI3Y0 | BSMMASSPAR | 3 | mass² | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | GeV² |
| RmuPhiI1Y0PhiI2Y3 | BSMTRILINEAR | 1 | Re trilinear | MASS, UMIXRN1N2N3N4 | GeV |
| ImuPhiI1Y0PhiI2Y3 | IMBSMTRILINEAR | 1 | Im trilinear | MASS, UMIXRN1N2N3N4 | GeV |
| RmuPhiI2Y3PhiI3Y0 | BSMTRILINEAR | 2 | Re trilinear | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | GeV |
| ImuPhiI2Y3PhiI3Y0 | IMBSMTRILINEAR | 2 | Im trilinear | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | GeV |
| lambdaPhiI1Y0PhiI1Y0 | BSMQUARTIC | 1 | quartic | MASS, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI1Y0PhiI3Y0 | BSMQUARTIC | 2 | quartic | MASS, UMIXRN1N2N3N4 | unitless |
| RlambdaPhiI2Y3PhiI2Y3 | BSMQUARTIC | 3 | Re quartic | MASS, UMIXRN1N2N3N4 | unitless |
| IlambdaPhiI2Y3PhiI2Y3 | IMBSMQUARTIC | 3 | Im quartic | MASS, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI2Y3PhiI2Y3barP1 | BSMQUARTIC | 4 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI2Y3PhiI2Y3barP2 | BSMQUARTIC | 5 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI3Y0PhiI3Y0 | BSMQUARTIC | 6 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |

## Mass matrices

### C1, C2: complex scalars

Mass matrix $M^2$, diagonalized by the rotation matrix $U$ = `UMixCC1C2`: $U^\dagger M^2 U = \mathrm{diag}(m^2_{\mathrm{C1}}, m^2_{\mathrm{C2}})$.

```math
\begin{array}{c|cc}
 & \mathrm{PhiI2Y3q3} & \mathrm{PhiI3Y0q3} \\ \hline
\mathrm{PhiI2Y3q3bar} & M^{2}_{\mathrm{PhiI2Y3}} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} + \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} & \frac{\sqrt{6} v \left(i \mathrm{Im}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}} - \mathrm{Re}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}}\right)}{6} \\
\mathrm{PhiI3Y0q3bar} & - \frac{\sqrt{6} v \left(i \mathrm{Im}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}} + \mathrm{Re}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}}\right)}{6} & M^{2}_{\mathrm{PhiI3Y0}} - \frac{\sqrt{6} \lambda_{\mathrm{PhiI3Y0PhiI3Y0}} v^{2}}{6} \\
\end{array}
```

### N1, N2, N3, N4: real scalars

Mass matrix $M^2$, diagonalized by the rotation matrix $U$ = `UMixRN1N2N3N4`: $U^T M^2 U = \mathrm{diag}(m^2_{\mathrm{N1}}, m^2_{\mathrm{N2}}, m^2_{\mathrm{N3}}, m^2_{\mathrm{N4}})$.

```math
\begin{array}{c|cccc}
 & \mathrm{PhiI1Y0q0} & \mathrm{PhiI2Y3q0\_R} & \mathrm{PhiI2Y3q0\_I} & \mathrm{PhiI3Y0q0} \\ \hline
\mathrm{PhiI1Y0q0} & M^{2}_{\mathrm{PhiI1Y0}} + \lambda_{\mathrm{PhiI1Y0PhiI1Y0}} v^{2} & - \mathrm{Re}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & \mathrm{Im}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & - \frac{\sqrt{6} \lambda_{\mathrm{PhiI1Y0PhiI3Y0}} v^{2}}{12} \\
\mathrm{PhiI2Y3q0\_R} & - \mathrm{Re}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & M^{2}_{\mathrm{PhiI2Y3}} + \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} & - \frac{\sqrt{6} \mathrm{Re}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}} v}{6} \\
\mathrm{PhiI2Y3q0\_I} & \mathrm{Im}\,\mu_{\mathrm{PhiI1Y0PhiI2Y3}} v & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} & M^{2}_{\mathrm{PhiI2Y3}} - \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} & \frac{\sqrt{6} \mathrm{Im}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}} v}{6} \\
\mathrm{PhiI3Y0q0} & - \frac{\sqrt{6} \lambda_{\mathrm{PhiI1Y0PhiI3Y0}} v^{2}}{12} & - \frac{\sqrt{6} \mathrm{Re}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}} v}{6} & \frac{\sqrt{6} \mathrm{Im}\,\mu_{\mathrm{PhiI2Y3PhiI3Y0}} v}{6} & M^{2}_{\mathrm{PhiI3Y0}} - \frac{\sqrt{6} \lambda_{\mathrm{PhiI3Y0PhiI3Y0}} v^{2}}{6} \\
\end{array}
```
