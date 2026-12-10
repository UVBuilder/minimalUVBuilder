# idm_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge | global charges |
| --- | --- | --- | --- | --- |
| H0 | 1000022 | Majorana fermion | 0 | None |
| A0 | 1000023 | Majorana fermion | 0 | None |
| Hp | 1000024 | Dirac fermion | 1 | None |

## Flavor eigenstates

| multiplet | spin | global charges | color | SU(2) | Y |
| --- | --- | --- | --- | --- | --- |
| ChiI2Ym3Lw | LH WeylSpinor | None | 1 | 2 | -1/2 |
| ChiI2Y3Lw | LH WeylSpinor | None | 1 | 2 | 1/2 |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| MChiI2Y3ChiI2Ym3 | BSMMASSPAR | 1 | mass | MASS, UMIXMH0A0 | GeV |

## Mass matrices

### Hp: Dirac fermion

```math
-\mathcal{L} \supset M_{\mathrm{ChiI2Y3ChiI2Ym3}}\,\mathrm{ChiI2Y3q3}\,\mathrm{ChiI2Ym3qm3} + \mathrm{h.c.}
```

### H0, A0: Majorana fermions

Mass matrix $M$, diagonalized by the rotation matrix $U$ = `UMixMH0A0`: $U^T M U = \mathrm{diag}(m_{\mathrm{H0}}, m_{\mathrm{A0}})$.

```math
\begin{array}{c|cc}
 & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} \\ \hline
\mathrm{ChiI2Y3q0} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} \\
\mathrm{ChiI2Ym3q0} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 \\
\end{array}
```
