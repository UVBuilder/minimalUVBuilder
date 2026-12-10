# ew_ymi2l51r_3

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
| PhiI2Y3F1 | Scalar | None | 1 | 2 | 1/2 |
| PhiI2Y3F2 | Scalar | None | 1 | 2 | 1/2 |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| M2PhiI2Y3F1 | BSMMASSPAR | 1 | mass² | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | GeV² |
| M2PhiI2Y3F2 | BSMMASSPAR | 2 | mass² | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | GeV² |
| RlambdaPhiI2Y3F1PhiI2Y3F1 | BSMQUARTIC | 1 | Re quartic | MASS, UMIXRN1N2N3N4 | unitless |
| IlambdaPhiI2Y3F1PhiI2Y3F1 | IMBSMQUARTIC | 1 | Im quartic | MASS, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI2Y3F1PhiI2Y3F1barP1 | BSMQUARTIC | 2 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI2Y3F1PhiI2Y3F1barP2 | BSMQUARTIC | 3 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| RlambdaPhiI2Y3F1PhiI2Y3F2 | BSMQUARTIC | 4 | Re quartic | MASS, UMIXRN1N2N3N4 | unitless |
| IlambdaPhiI2Y3F1PhiI2Y3F2 | IMBSMQUARTIC | 4 | Im quartic | MASS, UMIXRN1N2N3N4 | unitless |
| RlambdaPhiI2Y3F1PhiI2Y3F2barP1 | BSMQUARTIC | 5 | Re quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| IlambdaPhiI2Y3F1PhiI2Y3F2barP1 | IMBSMQUARTIC | 5 | Im quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| RlambdaPhiI2Y3F1PhiI2Y3F2barP2 | BSMQUARTIC | 6 | Re quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| IlambdaPhiI2Y3F1PhiI2Y3F2barP2 | IMBSMQUARTIC | 6 | Im quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| RlambdaPhiI2Y3F2PhiI2Y3F2 | BSMQUARTIC | 7 | Re quartic | MASS, UMIXRN1N2N3N4 | unitless |
| IlambdaPhiI2Y3F2PhiI2Y3F2 | IMBSMQUARTIC | 7 | Im quartic | MASS, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI2Y3F2PhiI2Y3F2barP1 | BSMQUARTIC | 8 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |
| lambdaPhiI2Y3F2PhiI2Y3F2barP2 | BSMQUARTIC | 9 | quartic | MASS, UMIXCC1C2, UMIXRN1N2N3N4 | unitless |

## Mass matrices

### C1, C2: complex scalars

Mass matrix $M^2$, diagonalized by the rotation matrix $U$ = `UMixCC1C2`: $U^\dagger M^2 U = \mathrm{diag}(m^2_{\mathrm{C1}}, m^2_{\mathrm{C2}})$.

```math
\begin{array}{c|cc}
 & \mathrm{PhiI2Y3q3F1} & \mathrm{PhiI2Y3q3F2} \\ \hline
\mathrm{PhiI2Y3q3F1bar} & M^{2}_{\mathrm{PhiI2Y3F1}} + \frac{\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1barP1}} v^{2}}{4} + \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1barP2}} v^{2}}{12} & \frac{v^{2} \left(- 3 i \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} + 3 \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \left(i \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}} - \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)\right)}{12} \\
\mathrm{PhiI2Y3q3F2bar} & \frac{v^{2} \left(3 i \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} + 3 \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} + \sqrt{3} \left(i \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}} + \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)\right)}{12} & M^{2}_{\mathrm{PhiI2Y3F2}} + \frac{\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2barP1}} v^{2}}{4} + \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2barP2}} v^{2}}{12} \\
\end{array}
```

### N1, N2, N3, N4: real scalars

Mass matrix $M^2$, diagonalized by the rotation matrix $U$ = `UMixRN1N2N3N4`: $U^T M^2 U = \mathrm{diag}(m^2_{\mathrm{N1}}, m^2_{\mathrm{N2}}, m^2_{\mathrm{N3}}, m^2_{\mathrm{N4}})$.

```math
\begin{array}{c|cccc}
 & \mathrm{PhiI2Y3q0F1\_R} & \mathrm{PhiI2Y3q0F1\_I} & \mathrm{PhiI2Y3q0F2\_R} & \mathrm{PhiI2Y3q0F2\_I} \\ \hline
\mathrm{PhiI2Y3q0F1\_R} & M^{2}_{\mathrm{PhiI2Y3F1}} + \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1barP2}} v^{2}}{12} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1}} v^{2}}{3} & \frac{v^{2} \left(2 \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} + 3 \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} & \frac{v^{2} \left(- 2 \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} + 3 \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} \\
\mathrm{PhiI2Y3q0F1\_I} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1}} v^{2}}{3} & M^{2}_{\mathrm{PhiI2Y3F1}} - \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F1barP2}} v^{2}}{12} & \frac{v^{2} \left(- 2 \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} - 3 \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} + \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} & \frac{v^{2} \left(- 2 \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} + 3 \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} \\
\mathrm{PhiI2Y3q0F2\_R} & \frac{v^{2} \left(2 \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} + 3 \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} & \frac{v^{2} \left(- 2 \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} - 3 \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} + \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} & M^{2}_{\mathrm{PhiI2Y3F2}} + \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2barP2}} v^{2}}{12} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2}} v^{2}}{3} \\
\mathrm{PhiI2Y3q0F2\_I} & \frac{v^{2} \left(- 2 \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} + 3 \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} & \frac{v^{2} \left(- 2 \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2}} + 3 \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP1}} - \sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F1PhiI2Y3F2barP2}}\right)}{12} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2}} v^{2}}{3} & M^{2}_{\mathrm{PhiI2Y3F2}} - \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3F2PhiI2Y3F2barP2}} v^{2}}{12} \\
\end{array}
```
