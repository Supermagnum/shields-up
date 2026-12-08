# Laird vs KiCad RF_Shielding cross-check

Source of truth: Laird PDF (`pads.source: laird_pdf`).
KiCad RF_Shielding is comparison only — differences are expected when KiCad is wrong.

| MPN | our pads | KiCad pads | our extents | KiCad extents | Δ extents (our−KiCad) | notes |
| --- | --- | --- | --- | --- | --- | --- |
| BMI-S-101 | 14 | 16 (Laird_Technologies_BMI-S-101_13.66x12.70mm.kicad_mod) | `[-7.23, -6.75, 7.23, 6.75]` | `[-6.75, -7.23, 6.75, 7.23]` | `[-0.48, 0.48, 0.48, -0.48]` | pad source: laird_pdf; extent mismatch; pad count 14 vs 16; KiCad extents look X/Y swapped vs our L-along-X |
| BMI-S-102 | 16 | 16 (Laird_Technologies_BMI-S-102_16.50x16.50mm.kicad_mod) | `[-8.65, -8.65, 8.65, 8.65]` | `[-8.65, -8.65, 8.65, 8.65]` | `[0.0, 0.0, 0.0, 0.0]` | pad source: laird_pdf; pad_width derived (see TODO.md) |
| BMI-S-103 | 24 | 24 (Laird_Technologies_BMI-S-103_26.21x26.21mm.kicad_mod) | `[-13.505, -13.505, 13.505, 13.505]` | `[-13.505, -13.505, 13.505, 13.505]` | `[0.0, 0.0, 0.0, 0.0]` | pad source: laird_pdf |
| BMI-S-104 | 28 | 28 (Laird_Technologies_BMI-S-104_32.00x32.00mm.kicad_mod) | `[-16.4, -16.4, 16.4, 16.4]` | `[-16.4, -16.4, 16.4, 16.4]` | `[0.0, 0.0, 0.0, 0.0]` | pad source: laird_pdf |
| BMI-S-107 | 32 | 36 (Laird_Technologies_BMI-S-107_44.37x44.37mm.kicad_mod) | `[-22.585, -22.585, 22.585, 22.585]` | `[-22.59, -22.59, 22.59, 22.59]` | `[0.005, 0.005, -0.005, -0.005]` | pad source: laird_pdf; pad count 32 vs 36 |
