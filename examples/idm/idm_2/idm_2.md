# idm_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge |
| --- | --- | --- | --- |
| H0 | 1000022 | Majorana fermion | 0 |
| A0 | 1000023 | Majorana fermion | 0 |
| Hp | 1000024 | Dirac fermion | 1 |

## Flavor eigenstates

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| ChiI2Ym3Lw | LH WeylSpinor | 2 | -1/2 | 1 | () |
| ChiI2Y3Lw | LH WeylSpinor | 2 | 1/2 | 1 | () |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| MChiI2Y3ChiI2Ym3 | BSMMASS | 1 | mass | MASS, UMIXMH0A0 | GeV |

## Mass matrices

### Hp: Dirac fermion, alone in its block

```math
-\mathcal{L} \supset M_{\mathrm{ChiI2Y3ChiI2Ym3}}\,\mathrm{ChiI2Y3q3}\,\mathrm{ChiI2Ym3qm3} + \mathrm{h.c.}
```

### UMixMH0A0: Majorana fermion, Takagi → H0, A0

```math
\begin{array}{c|cc}
 & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} \\ \hline
\mathrm{ChiI2Y3q0} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} \\
\mathrm{ChiI2Ym3q0} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 \\
\end{array}
```
