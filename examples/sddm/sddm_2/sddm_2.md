# sddm_2

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge |
| --- | --- | --- | --- |
| Z1 | 1000022 | Majorana fermion | 0 |
| Z2 | 1000023 | Majorana fermion | 0 |
| W1 | 1000024 | Dirac fermion | 1 |
| Z3 | 1000025 | Majorana fermion | 0 |

## Flavor eigenstates

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| ChiI1Y0Lw | LH WeylSpinor | 1 | 0 | 1 | () |
| ChiI2Ym3Lw | LH WeylSpinor | 2 | -1/2 | 1 | () |
| ChiI2Y3Lw | LH WeylSpinor | 2 | 1/2 | 1 | () |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| MChiI1Y0 | BSMMASS | 1 | mass | MASS, UMIXMZ1Z2Z3 | GeV |
| MChiI2Y3ChiI2Ym3 | BSMMASS | 2 | mass | MASS, UMIXMZ1Z2Z3 | GeV |
| RyChiI1Y0ChiI2Y3 | BSMYUKAWA | 1 | Re yukawa | MASS, UMIXMZ1Z2Z3 | unitless |
| IyChiI1Y0ChiI2Y3 | IMBSMYUKAWA | 1 | Im yukawa | MASS, UMIXMZ1Z2Z3 | unitless |
| RyChiI1Y0ChiI2Ym3 | BSMYUKAWA | 2 | Re yukawa | MASS, UMIXMZ1Z2Z3 | unitless |
| IyChiI1Y0ChiI2Ym3 | IMBSMYUKAWA | 2 | Im yukawa | MASS, UMIXMZ1Z2Z3 | unitless |

## Mass matrices

### W1: Dirac fermion, alone in its block

```math
-\mathcal{L} \supset M_{\mathrm{ChiI2Y3ChiI2Ym3}}\,\mathrm{ChiI2Y3q3}\,\mathrm{ChiI2Ym3qm3} + \mathrm{h.c.}
```

### UMixMZ1Z2Z3: Majorana fermion, Takagi → Z1, Z2, Z3

```math
\begin{array}{c|ccc}
 & \mathrm{ChiI1Y0q0} & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} \\ \hline
\mathrm{ChiI1Y0q0} & M_{\mathrm{ChiI1Y0}} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} \\
\mathrm{ChiI2Y3q0} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} \\
\mathrm{ChiI2Ym3q0} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 \\
\end{array}
```
