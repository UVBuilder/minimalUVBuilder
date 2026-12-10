# sddm_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge | global charges |
| --- | --- | --- | --- | --- |
| Z1 | 1000022 | Majorana fermion | 0 | None |
| Z2 | 1000023 | Majorana fermion | 0 | None |
| W1 | 1000024 | Dirac fermion | 1 | None |
| Z3 | 1000025 | Majorana fermion | 0 | None |

## Flavor eigenstates

| multiplet | spin | global charges | color | SU(2) | Y |
| --- | --- | --- | --- | --- | --- |
| ChiI1Y0Lw | LH WeylSpinor | None | 1 | 1 | 0 |
| ChiI2Ym3Lw | LH WeylSpinor | None | 1 | 2 | -1/2 |
| ChiI2Y3Lw | LH WeylSpinor | None | 1 | 2 | 1/2 |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| MChiI1Y0 | BSMMASSPAR | 1 | mass | MASS, UMIXMZ1Z2Z3 | GeV |
| MChiI2Y3ChiI2Ym3 | BSMMASSPAR | 2 | mass | MASS, UMIXMZ1Z2Z3 | GeV |
| RyChiI1Y0ChiI2Y3 | BSMYUKAWA | 1 | Re yukawa | MASS, UMIXMZ1Z2Z3 | unitless |
| IyChiI1Y0ChiI2Y3 | IMBSMYUKAWA | 1 | Im yukawa | MASS, UMIXMZ1Z2Z3 | unitless |
| RyChiI1Y0ChiI2Ym3 | BSMYUKAWA | 2 | Re yukawa | MASS, UMIXMZ1Z2Z3 | unitless |
| IyChiI1Y0ChiI2Ym3 | IMBSMYUKAWA | 2 | Im yukawa | MASS, UMIXMZ1Z2Z3 | unitless |

## Mass matrices

### W1: Dirac fermion

```math
-\mathcal{L} \supset M_{\mathrm{ChiI2Y3ChiI2Ym3}}\,\mathrm{ChiI2Y3q3}\,\mathrm{ChiI2Ym3qm3} + \mathrm{h.c.}
```

### Z1, Z2, Z3: Majorana fermions

Mass matrix $M$, diagonalized by the rotation matrix $U$ = `UMixMZ1Z2Z3`: $U^T M U = \mathrm{diag}(m_{\mathrm{Z1}}, m_{\mathrm{Z2}}, m_{\mathrm{Z3}})$.

```math
\begin{array}{c|ccc}
 & \mathrm{ChiI1Y0q0} & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} \\ \hline
\mathrm{ChiI1Y0q0} & M_{\mathrm{ChiI1Y0}} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} \\
\mathrm{ChiI2Y3q0} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} \\
\mathrm{ChiI2Ym3q0} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 \\
\end{array}
```
