# idm_1

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge |
| --- | --- | --- | --- |
| H0 | 1000022 | real scalar | 0 |
| A0 | 1000023 | real scalar | 0 |
| Hp | 1000024 | complex scalar | 1 |

## Flavor eigenstates

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| PhiI2Y3 | Scalar | 2 | 1/2 | 1 | () |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| M2PhiI2Y3 | BSMMASS | 1 | mass² | MASS, UMIXRH0A0 | GeV² |
| RlambdaPhiI2Y3PhiI2Y3 | BSMQUARTIC | 1 | Re quartic | MASS, UMIXRH0A0 | unitless |
| IlambdaPhiI2Y3PhiI2Y3 | IMBSMQUARTIC | 1 | Im quartic | MASS, UMIXRH0A0 | unitless |
| lambdaPhiI2Y3PhiI2Y3barP1 | BSMQUARTIC | 2 | quartic | MASS, UMIXRH0A0 | unitless |
| lambdaPhiI2Y3PhiI2Y3barP2 | BSMQUARTIC | 3 | quartic | MASS, UMIXRH0A0 | unitless |

## Mass matrices

### Hp: complex scalar, alone in its block

```math
-\mathcal{L} \supset \left(M^{2}_{\mathrm{PhiI2Y3}} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} + \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12}\right)\,\mathrm{PhiI2Y3q3bar}\,\mathrm{PhiI2Y3q3}
```

### UMixRH0A0: real scalar, orthogonal → H0, A0

```math
\begin{array}{c|cc}
 & \mathrm{PhiI2Y3q0\_R} & \mathrm{PhiI2Y3q0\_I} \\ \hline
\mathrm{PhiI2Y3q0\_R} & M^{2}_{\mathrm{PhiI2Y3}} + \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} \\
\mathrm{PhiI2Y3q0\_I} & - \frac{\sqrt{3} \mathrm{Im}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} & M^{2}_{\mathrm{PhiI2Y3}} - \frac{\sqrt{3} \mathrm{Re}\,\lambda_{\mathrm{PhiI2Y3PhiI2Y3}} v^{2}}{3} + \frac{\lambda_{\mathrm{PhiI2Y3PhiI2Y3barP1}} v^{2}}{4} - \frac{\sqrt{3} \lambda_{\mathrm{PhiI2Y3PhiI2Y3barP2}} v^{2}}{12} \\
\end{array}
```
