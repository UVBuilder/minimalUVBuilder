# ew_ymi2l51r_5

Inputs for `fill_param_card.py`. Conventions: `docs/conventions.md` (uvbuilder repository).

## Mass eigenstates

| particle | PDG | class | charge |
| --- | --- | --- | --- |
| N1 | 1000022 | Majorana fermion | 0 |
| N2 | 1000023 | Majorana fermion | 0 |
| C1 | 1000024 | Dirac fermion | 1 |
| N3 | 1000025 | Majorana fermion | 0 |
| N4 | 1000035 | Majorana fermion | 0 |
| C2 | 1000037 | Dirac fermion | 1 |

## Flavor eigenstates

| multiplet | spin | SU(2) | Y | color | global charges |
| --- | --- | --- | --- | --- | --- |
| ChiI1Y0Lw | LH WeylSpinor | 1 | 0 | 1 | () |
| ChiI2Ym3Lw | LH WeylSpinor | 2 | -1/2 | 1 | () |
| ChiI2Y3Lw | LH WeylSpinor | 2 | 1/2 | 1 | () |
| ChiI3Y0Lw | LH WeylSpinor | 3 | 0 | 1 | () |

## Input parameters

| parameter | block | key | type | affects block(s) | unit |
| --- | --- | --- | --- | --- | --- |
| MChiI1Y0 | BSMMASS | 1 | mass | MASS, UMIXMN1N2N3N4 | GeV |
| MChiI2Y3ChiI2Ym3 | BSMMASS | 2 | mass | MASS, UMIXDC1C2, UMIXMN1N2N3N4, VMIXDC1C2 | GeV |
| MChiI3Y0 | BSMMASS | 3 | mass | MASS, UMIXDC1C2, UMIXMN1N2N3N4, VMIXDC1C2 | GeV |
| RyChiI1Y0ChiI2Y3 | BSMYUKAWA | 1 | Re yukawa | MASS, UMIXMN1N2N3N4 | unitless |
| IyChiI1Y0ChiI2Y3 | IMBSMYUKAWA | 1 | Im yukawa | MASS, UMIXMN1N2N3N4 | unitless |
| RyChiI1Y0ChiI2Ym3 | BSMYUKAWA | 2 | Re yukawa | MASS, UMIXMN1N2N3N4 | unitless |
| IyChiI1Y0ChiI2Ym3 | IMBSMYUKAWA | 2 | Im yukawa | MASS, UMIXMN1N2N3N4 | unitless |
| RyChiI2Y3ChiI3Y0 | BSMYUKAWA | 3 | Re yukawa | MASS, UMIXDC1C2, UMIXMN1N2N3N4, VMIXDC1C2 | unitless |
| IyChiI2Y3ChiI3Y0 | IMBSMYUKAWA | 3 | Im yukawa | MASS, UMIXDC1C2, UMIXMN1N2N3N4, VMIXDC1C2 | unitless |
| RyChiI2Ym3ChiI3Y0 | BSMYUKAWA | 4 | Re yukawa | MASS, UMIXDC1C2, UMIXMN1N2N3N4, VMIXDC1C2 | unitless |
| IyChiI2Ym3ChiI3Y0 | IMBSMYUKAWA | 4 | Im yukawa | MASS, UMIXDC1C2, UMIXMN1N2N3N4, VMIXDC1C2 | unitless |

## Mass matrices

### UMixDC1C2: Dirac fermion, SVD → C1, C2

```math
\begin{array}{c|cc}
 & \mathrm{ChiI2Ym3qm3} & \mathrm{ChiI3Y0qm3} \\ \hline
\mathrm{ChiI2Y3q3} & M_{\mathrm{ChiI2Y3ChiI2Ym3}} & \frac{\sqrt{6} v y_{\mathrm{ChiI2Y3ChiI3Y0}}}{6} \\
\mathrm{ChiI3Y0q3} & \frac{\sqrt{6} v y_{\mathrm{ChiI2Ym3ChiI3Y0}}}{6} & - M_{\mathrm{ChiI3Y0}} \\
\end{array}
```

### UMixMN1N2N3N4: Majorana fermion, Takagi → N1, N2, N3, N4

```math
\begin{array}{c|cccc}
 & \mathrm{ChiI1Y0q0} & \mathrm{ChiI2Y3q0} & \mathrm{ChiI2Ym3q0} & \mathrm{ChiI3Y0q0} \\ \hline
\mathrm{ChiI1Y0q0} & M_{\mathrm{ChiI1Y0}} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} & 0 \\
\mathrm{ChiI2Y3q0} & - \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Y3}}}{2} & 0 & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & - \frac{\sqrt{3} v y_{\mathrm{ChiI2Y3ChiI3Y0}}}{6} \\
\mathrm{ChiI2Ym3q0} & \frac{\sqrt{2} v y_{\mathrm{ChiI1Y0ChiI2Ym3}}}{2} & - M_{\mathrm{ChiI2Y3ChiI2Ym3}} & 0 & - \frac{\sqrt{3} v y_{\mathrm{ChiI2Ym3ChiI3Y0}}}{6} \\
\mathrm{ChiI3Y0q0} & 0 & - \frac{\sqrt{3} v y_{\mathrm{ChiI2Y3ChiI3Y0}}}{6} & - \frac{\sqrt{3} v y_{\mathrm{ChiI2Ym3ChiI3Y0}}}{6} & M_{\mathrm{ChiI3Y0}} \\
\end{array}
```
