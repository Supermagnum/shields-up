# Measurement report

Measured from produced `.kicad_mod` / `.kicad_sym` / `.step` / `.wrl` files.
Expected values and quotes from `data/*.yaml` only. No `generator/` imports.

## Tool versions

| Tool | Version |
| --- | --- |
| kicad-cli | `10.0.8` |
| pcbnew | `10.0.8` |
| cadquery | `2.8.0` |
| kicad-library-utils | `90b0af9` |

## Summary: PASS

- Checks: 211
- Failures: 0

## Overhang table (pad extent − half can)

| part | half L×W | pad max X×Y | oh_x | oh_y | abs delta |
| --- | --- | --- | --- | --- | --- |
| S1721-46R | 2.625×0.535 | 2.795×0.510 | 0.170 | -0.025 | 0.195 |
| S1711-46R | 4.395×1.140 | 4.700×1.140 | 0.305 | 0.000 | 0.305 |
| S03-10100300 | 5.075×5.075 | 5.585×5.585 | 0.510 | 0.510 | 0.000 |
| S02-20150300 | 10.100×7.600 | 10.610×8.110 | 0.510 | 0.510 | 0.000 |
| S02-30200250 | 15.100×10.100 | 15.610×10.610 | 0.510 | 0.510 | 0.000 |
| S01-30300500 | 15.150×15.150 | 16.290×16.290 | 1.140 | 1.140 | 0.000 |
| BMI-S-101 | 6.830×6.350 | 7.230×6.750 | 0.400 | 0.400 | 0.000 |
| BMI-S-102 | 8.250×8.250 | 8.650×8.650 | 0.400 | 0.400 | 0.000 |
| BMI-S-103 | 13.105×13.105 | 13.505×13.505 | 0.400 | 0.400 | 0.000 |
| BMI-S-104 | 16.000×16.000 | 16.400×16.400 | 0.400 | 0.400 | 0.000 |
| BMI-S-107 | 22.185×22.185 | 22.585×22.585 | 0.400 | 0.400 | 0.000 |
| 36903205S | 10.200×10.200 | 10.600×10.600 | 0.400 | 0.400 | 0.000 |
| 36907406S | 22.185×22.185 | 22.580×22.580 | 0.395 | 0.395 | 0.000 |
| 36103205S | 10.200×10.200 | 10.750×10.750 | 0.550 | 0.550 | 0.000 |
| 36103166S | 8.250×8.250 | 8.650×8.650 | 0.400 | 0.400 | 0.000 |

## Footprint measurements

| part | expected (with source quote) | measured | difference | PASS/FAIL |
| --- | --- | --- | --- | --- |
| S1721-46R | pad extent: ±2.795×±0.510 — `Recommended pad layout 5.59 × 1.02; tolerance = ±0.05` | [-2.795,-0.510..2.795,0.510] | Δx=+0.000 Δy=+0.000 | **PASS** |
| S1721-46R | clip pad size: 5.59×1.02 — `Recommended pad layout 5.59 × 1.02; tolerance = ±0.05` | 5.590×1.020 | Δ=+0.000,+0.000 | **PASS** |
| S1721-46R | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| S1721-46R | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| S1721-46R | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.255 can_clr=0.255 w=0.049999999999999996 | +0.005 | **PASS** |
| S1721-46R | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Harwin_S1721-46R_clip']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Harwin_S1721-46R_clip.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| S1711-46R | pad extent: ±4.700×±1.140 — `Recommended pad layout 9.40 × 2.28` | [-4.700,-1.140..4.700,1.140] | Δx=+0.000 Δy=+0.000 | **PASS** |
| S1711-46R | clip pad size: 9.4×2.28 — `Recommended pad layout 9.40 × 2.28` | 9.400×2.280 | Δ=+0.000,+0.000 | **PASS** |
| S1711-46R | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| S1711-46R | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| S1711-46R | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.250 w=0.049999999999999996 | +0.000 | **PASS** |
| S1711-46R | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Harwin_S1711-46R_clip']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Harwin_S1711-46R_clip.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| S03-10100300 | pad extent: n/a (derived) — `derived_v1 (no datasheet land pattern)` | [-5.585,-5.585..5.585,5.585] | — | **PASS** |
| S03-10100300 | clip pads under wall: pad reach ≥ outer/2−1 | reach=7.870 outer/2=5.075 | 2.795 | **PASS** |
| S03-10100300 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| S03-10100300 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| S03-10100300 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.255 can_clr=0.765 w=0.049999999999999996 | +0.005 | **PASS** |
| S03-10100300 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | +0.000 | **PASS** |
| S03-10100300 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Harwin_S03-10100300_can']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Harwin_S03-10100300_can.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| S02-20150300 | pad extent: n/a (derived) — `derived_v1 (no datasheet land pattern)` | [-10.610,-8.110..10.610,8.110] | — | **PASS** |
| S02-20150300 | clip pads under wall: pad reach ≥ outer/2−1 | reach=12.895 outer/2=10.100 | 2.795 | **PASS** |
| S02-20150300 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| S02-20150300 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| S02-20150300 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.760 w=0.049999999999999996 | +0.000 | **PASS** |
| S02-20150300 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| S02-20150300 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Harwin_S02-20150300_can']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Harwin_S02-20150300_can.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| S02-30200250 | pad extent: n/a (derived) — `derived_v1 (no datasheet land pattern)` | [-15.610,-10.610..15.610,10.610] | — | **PASS** |
| S02-30200250 | clip pads under wall: pad reach ≥ outer/2−1 | reach=17.895 outer/2=15.100 | 2.795 | **PASS** |
| S02-30200250 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| S02-30200250 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| S02-30200250 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.760 w=0.049999999999999996 | +0.000 | **PASS** |
| S02-30200250 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| S02-30200250 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Harwin_S02-30200250_can']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Harwin_S02-30200250_can.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| S01-30300500 | pad extent: n/a (derived) — `derived_v1 (no datasheet land pattern)` | [-16.290,-16.290..16.290,16.290] | — | **PASS** |
| S01-30300500 | clip pads under wall: pad reach ≥ outer/2−1 | reach=19.850 outer/2=15.150 | 4.700 | **PASS** |
| S01-30300500 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| S01-30300500 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| S01-30300500 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=1.390 w=0.049999999999999996 | +0.000 | **PASS** |
| S01-30300500 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| S01-30300500 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Harwin_S01-30300500_can']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Harwin_S01-30300500_can.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| BMI-S-101 | pad extent: ±7.230×±6.750 — `FOOT PRINT SCALE 3.000; 3.80; 2X 2.20; 2X 2.66 (along L); 2X 3.13 (along W); 1.00 TYP` | [-7.230,-6.750..7.230,6.750] | Δx=-0.000 Δy=+0.000 | **PASS** |
| BMI-S-101 | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| BMI-S-101 | pad width (min side): 1.000 — `FOOT PRINT SCALE 3.000; 3.80; 2X 2.20; 2X 2.66 (along L); 2X 3.13 (along W); 1.00 TYP` | min=1.000 max_min=1.000 n=14 | outliers=0 | **PASS** |
| BMI-S-101 | wall mid-line in copper ring: wall_mid=(6.730,6.250) in [inner,outer] pad ring — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | pad_x=[6.230,7.230] pad_y=[5.750,6.750] | ok_x=True ok_y=True | **PASS** |
| BMI-S-101 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| BMI-S-101 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| BMI-S-101 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.650 w=0.049999999999999996 | +0.000 | **PASS** |
| BMI-S-101 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| BMI-S-101 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Laird_BMI-S-101']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Laird_BMI-S-101.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| BMI-S-102 | pad extent: ±8.650×±8.650 — `FOOTPRINT SCALE 2.000; 4.55 TYP; 3.80 TYP; 2.20 TYP` | [-8.650,-8.650..8.650,8.650] | Δx=+0.000 Δy=+0.000 | **PASS** |
| BMI-S-102 | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| BMI-S-102 | pad width (min side): 1.000 — `FOOTPRINT SCALE 2.000; 4.55 TYP; 3.80 TYP; 2.20 TYP; DERIVED: BMI-S-102.pdf FOOTPRINT labels 4.55 / 3.80 / 2.20 TYP only; no pad-width callout. Using 1.00 mm from BMI-S-101/103/104/107 FOOTPRINT 1.00 TYP.` | min=1.000 max_min=1.000 n=16 | outliers=0 | **PASS** |
| BMI-S-102 | wall mid-line in copper ring: wall_mid=(8.150,8.150) in [inner,outer] pad ring — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | pad_x=[7.650,8.650] pad_y=[7.650,8.650] | ok_x=True ok_y=True | **PASS** |
| BMI-S-102 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| BMI-S-102 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| BMI-S-102 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.650 w=0.049999999999999996 | +0.000 | **PASS** |
| BMI-S-102 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| BMI-S-102 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Laird_BMI-S-102']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Laird_BMI-S-102.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| BMI-S-103 | pad extent: ±13.505×±13.505 — `FOOTPRINT SCALE 2.000; 3.79 TYP; 2.21 TYP; 3.40 TYP; 1.00 TYP` | [-13.505,-13.505..13.505,13.505] | Δx=-0.000 Δy=-0.000 | **PASS** |
| BMI-S-103 | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| BMI-S-103 | pad width (min side): 1.000 — `FOOTPRINT SCALE 2.000; 3.79 TYP; 2.21 TYP; 3.40 TYP; 1.00 TYP` | min=1.000 max_min=1.000 n=24 | outliers=0 | **PASS** |
| BMI-S-103 | wall mid-line in copper ring: wall_mid=(13.005,13.005) in [inner,outer] pad ring — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | pad_x=[12.505,13.505] pad_y=[12.505,13.505] | ok_x=True ok_y=True | **PASS** |
| BMI-S-103 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| BMI-S-103 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| BMI-S-103 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.255 can_clr=0.655 w=0.049999999999999996 | +0.005 | **PASS** |
| BMI-S-103 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | +0.000 | **PASS** |
| BMI-S-103 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Laird_BMI-S-103']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Laird_BMI-S-103.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| BMI-S-104 | pad extent: ±16.400×±16.400 — `FOOTPRINT SCALE 1.000; 3.80 TYP; 2.20 TYP; 3.30 TYP; 1.00 TYP` | [-16.400,-16.400..16.400,16.400] | Δx=+0.000 Δy=+0.000 | **PASS** |
| BMI-S-104 | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| BMI-S-104 | pad width (min side): 1.000 — `FOOTPRINT SCALE 1.000; 3.80 TYP; 2.20 TYP; 3.30 TYP; 1.00 TYP` | min=1.000 max_min=1.000 n=28 | outliers=0 | **PASS** |
| BMI-S-104 | wall mid-line in copper ring: wall_mid=(15.900,15.900) in [inner,outer] pad ring — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | pad_x=[15.400,16.400] pad_y=[15.400,16.400] | ok_x=True ok_y=True | **PASS** |
| BMI-S-104 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| BMI-S-104 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| BMI-S-104 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.650 w=0.049999999999999996 | +0.000 | **PASS** |
| BMI-S-104 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| BMI-S-104 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Laird_BMI-S-104']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Laird_BMI-S-104.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| BMI-S-107 | pad extent: ±22.585×±22.585 — `FOOTPRINT SCALE 1.000; 4.00 TYP; 2.00 TYP; 3.59 TYP; 1.00 TYP` | [-22.585,-22.585..22.585,22.585] | Δx=+0.000 Δy=+0.000 | **PASS** |
| BMI-S-107 | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| BMI-S-107 | pad width (min side): 1.000 — `FOOTPRINT SCALE 1.000; 4.00 TYP; 2.00 TYP; 3.59 TYP; 1.00 TYP` | min=1.000 max_min=1.000 n=32 | outliers=0 | **PASS** |
| BMI-S-107 | wall mid-line in copper ring: wall_mid=(22.085,22.085) in [inner,outer] pad ring — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | pad_x=[21.585,22.585] pad_y=[21.585,22.585] | ok_x=True ok_y=True | **PASS** |
| BMI-S-107 | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| BMI-S-107 | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| BMI-S-107 | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.255 can_clr=0.655 w=0.049999999999999996 | +0.005 | **PASS** |
| BMI-S-107 | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | +0.000 | **PASS** |
| BMI-S-107 | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Laird_BMI-S-107']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Laird_BMI-S-107.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| 36903205S | pad extent: ±10.600×±10.600 — `Recommended Land Pattern` | [-10.600,-10.600..10.600,10.600] | Δx=+0.000 Δy=+0.000 | **PASS** |
| 36903205S | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| 36903205S | pad width (min side): 1.000 — `Recommended Land Pattern` | min=1.000 max_min=1.000 n=12 | outliers=0 | **PASS** |
| 36903205S | wall mid-line in copper ring: wall_mid=(10.100,10.100) in [inner,outer] pad ring — `Material Thickness t = 0.2 mm` | pad_x=[9.600,10.600] pad_y=[9.600,10.600] | ok_x=True ok_y=True | **PASS** |
| 36903205S | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| 36903205S | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| 36903205S | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.650 w=0.049999999999999996 | +0.000 | **PASS** |
| 36903205S | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| 36903205S | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Wurth_36903205S']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Wurth_36903205S.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| 36907406S | pad extent: ±22.580×±22.580 — `Recommended Land Pattern: 7,58 / 30,0 / 18,0 / 6,0 / 3,3 / 2,9 / 1,0` | [-22.580,-22.580..22.580,22.580] | Δx=+0.000 Δy=+0.000 | **PASS** |
| 36907406S | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.395 oh_y=0.395 Δ=0.000 | 0.000 | **PASS** |
| 36907406S | pad width (min side): 1.000 — `Recommended Land Pattern: 7,58 / 30,0 / 18,0 / 6,0 / 3,3 / 2,9 / 1,0` | min=1.000 max_min=1.000 n=24 | outliers=0 | **PASS** |
| 36907406S | wall mid-line in copper ring: wall_mid=(22.085,22.085) in [inner,outer] pad ring — `Material Thickness t = 0.2 mm` | pad_x=[21.580,22.580] pad_y=[21.580,22.580] | ok_x=True ok_y=True | **PASS** |
| 36907406S | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| 36907406S | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| 36907406S | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.645 w=0.049999999999999996 | +0.000 | **PASS** |
| 36907406S | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| 36907406S | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Wurth_36907406S']; 0/0/1 (cover Z ok) | n=1 path_ok=True exist=True tf=True files=['Wurth_36907406S.step'] off=[[0.0, 0.0, 0.0]] | — | **PASS** |
| 36103205S | pad extent: ±10.750×±10.750 — `Recommended Land Pattern; outer 21,5` | [-10.750,-10.750..10.750,10.750] | Δx=+0.000 Δy=+0.000 | **PASS** |
| 36103205S | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.550 oh_y=0.550 Δ=0.000 | 0.000 | **PASS** |
| 36103205S | pad width (min side): 1.000 — `Recommended Land Pattern; outer 21,5` | min=1.000 max_min=1.000 n=12 | outliers=0 | **PASS** |
| 36103205S | wall mid-line in copper ring: wall_mid=(10.100,10.100) in [inner,outer] pad ring — `Material Thickness t = 0.2 mm` | pad_x=[9.750,10.750] pad_y=[9.750,10.750] | ok_x=True ok_y=True | **PASS** |
| 36103205S | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| 36103205S | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| 36103205S | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.800 w=0.049999999999999996 | +0.000 | **PASS** |
| 36103205S | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| 36103205S | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Wurth_36103205S_frame', 'Wurth_36003200S_cover']; 0/0/1 (cover Z ok) | n=2 path_ok=True exist=True tf=True files=['Wurth_36103205S_frame.step', 'Wurth_36003200S_cover.step'] off=[[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]] | — | **PASS** |
| 36103166S | pad extent: ±8.650×±8.650 — `Recommended Land Pattern: 17,3 / 4,35 / 3,3 / 1,0` | [-8.650,-8.650..8.650,8.650] | Δx=+0.000 Δy=+0.000 | **PASS** |
| 36103166S | overhang X/Y agree: |oh_x−oh_y|≤0.1 | oh_x=0.400 oh_y=0.400 Δ=0.000 | 0.000 | **PASS** |
| 36103166S | pad width (min side): 1.000 — `Recommended Land Pattern: 17,3 / 4,35 / 3,3 / 1,0` | min=1.000 max_min=1.000 n=12 | outliers=0 | **PASS** |
| 36103166S | wall mid-line in copper ring: wall_mid=(8.150,8.150) in [inner,outer] pad ring — `Material Thickness t = 0.2 mm` | pad_x=[7.650,8.650] pad_y=[7.650,8.650] | ok_x=True ok_y=True | **PASS** |
| 36103166S | pads numbered 1 + F.Cu/Paste/Mask: all pads | bad_num=0 bad_layers=0 | — | **PASS** |
| 36103166S | paste mirrors copper: datasheet has no separate stencil split | pad layers include F.Paste (= copper geometry) | — | **PASS** |
| 36103166S | courtyard ≥0.25 from pads: ≥0.25 | pad_clr=0.250 can_clr=0.650 w=0.049999999999999996 | +0.000 | **PASS** |
| 36103166S | silk ≥0.2 from copper: ≥0.2 | gap=0.200 w=0.12 | -0.000 | **PASS** |
| 36103166S | 3D model path/files/transform: EMI_SHIELDS_3D; stems ['Wurth_36103166S_frame', 'Wurth_36003160S_cover']; 0/0/1 (cover Z ok) | n=2 path_ok=True exist=True tf=True files=['Wurth_36103166S_frame.step', 'Wurth_36003160S_cover.step'] off=[[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]] | — | **PASS** |

## 3D model measurements

| part | expected (with source quote) | measured | difference | PASS/FAIL |
| --- | --- | --- | --- | --- |
| S1721-46R | STEP size Harwin_S1721-46R_clip: 5.25×1.07×2.23 — ` |  | 2.23` | 5.250×1.070×2.230 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| S1721-46R | STEP centre/base Harwin_S1721-46R_clip: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| S1721-46R | WRL↔STEP Harwin_S1721-46R_clip: STEP 5.250×1.070×2.230 | WRL→mm 5.250×1.070×2.230 (points) | Δ=-0.000,-0.000 | **PASS** |
| S1711-46R | STEP size Harwin_S1711-46R_clip: 8.79×2.28×3.55 — ` |  | 3.55 MAX` | 8.790×2.280×3.550 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| S1711-46R | STEP centre/base Harwin_S1711-46R_clip: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| S1711-46R | WRL↔STEP Harwin_S1711-46R_clip: STEP 8.790×2.280×3.550 | WRL→mm 8.790×2.280×3.550 (points) | Δ=-0.000,-0.000 | **PASS** |
| S03-10100300 | STEP size Harwin_S03-10100300_can: 10.15×10.15×3.15 — ` |  | ` | 10.150×10.150×3.150 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| S03-10100300 | STEP centre/base Harwin_S03-10100300_can: cx=cy=0±0.02, zmin=0.05 | cx=0.0000 cy=0.0000 zmin=0.0500 | — | **PASS** |
| S03-10100300 | wall_t Harwin_S03-10100300_can: 0.15 — `0.15mm THICK NICKEL SILVER` | {'x': 0.14949999999999974, 'y': 0.14949999999999974} | maxΔ=0.001 | **PASS** |
| S03-10100300 | WRL↔STEP Harwin_S03-10100300_can: STEP 10.150×10.150×3.150 | WRL→mm 10.150×10.150×3.150 (points) | Δ=-0.000,-0.000 | **PASS** |
| S02-20150300 | STEP size Harwin_S02-20150300_can: 20.2×15.2×3.2 — ` |  | ` | 20.200×15.200×3.200 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| S02-20150300 | STEP centre/base Harwin_S02-20150300_can: cx=cy=0±0.02, zmin=0.05 | cx=0.0000 cy=0.0000 zmin=0.0500 | — | **PASS** |
| S02-20150300 | wall_t Harwin_S02-20150300_can: 0.2 — `0.20 mm thick` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| S02-20150300 | WRL↔STEP Harwin_S02-20150300_can: STEP 20.200×15.200×3.200 | WRL→mm 20.200×15.200×3.200 (points) | Δ=-0.000,-0.000 | **PASS** |
| S02-30200250 | STEP size Harwin_S02-30200250_can: 30.2×20.2×2.7 — ` |  | ` | 30.200×20.200×2.700 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| S02-30200250 | STEP centre/base Harwin_S02-30200250_can: cx=cy=0±0.02, zmin=0.05 | cx=0.0000 cy=0.0000 zmin=0.0500 | — | **PASS** |
| S02-30200250 | wall_t Harwin_S02-30200250_can: 0.2 — `0.20 mm thick` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| S02-30200250 | WRL↔STEP Harwin_S02-30200250_can: STEP 30.200×20.200×2.700 | WRL→mm 30.200×20.200×2.700 (points) | Δ=-0.000,-0.000 | **PASS** |
| S01-30300500 | STEP size Harwin_S01-30300500_can: 30.3×30.3×5.3 — ` |  | ` | 30.300×30.300×5.300 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| S01-30300500 | STEP centre/base Harwin_S01-30300500_can: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| S01-30300500 | wall_t Harwin_S01-30300500_can: 0.3 — `0.30 mm thick Nickel Silver` | {'x': 0.2989999999999995, 'y': 0.2989999999999995} | maxΔ=0.001 | **PASS** |
| S01-30300500 | WRL↔STEP Harwin_S01-30300500_can: STEP 30.300×30.300×5.300 | WRL→mm 30.300×30.300×5.300 (points) | Δ=-0.000,-0.000 | **PASS** |
| BMI-S-101 | STEP size Laird_BMI-S-101: 13.66×12.7×2.54 — `13.66 ±.10 | 12.70 ±.10 | 2.54 ±.10` | 13.660×12.700×2.540 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| BMI-S-101 | STEP centre/base Laird_BMI-S-101: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| BMI-S-101 | wall_t Laird_BMI-S-101: 0.2 — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| BMI-S-101 | WRL↔STEP Laird_BMI-S-101: STEP 13.660×12.700×2.540 | WRL→mm 13.660×12.700×2.540 (points) | Δ=-0.000,-0.000 | **PASS** |
| BMI-S-102 | STEP size Laird_BMI-S-102: 16.5×16.5×3.6 — `16.50±.10 | 16.50±.10 | 3.60±.10` | 16.500×16.500×3.600 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| BMI-S-102 | STEP centre/base Laird_BMI-S-102: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| BMI-S-102 | wall_t Laird_BMI-S-102: 0.2 — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| BMI-S-102 | WRL↔STEP Laird_BMI-S-102: STEP 16.500×16.500×3.600 | WRL→mm 16.500×16.500×3.600 (points) | Δ=-0.000,-0.000 | **PASS** |
| BMI-S-103 | STEP size Laird_BMI-S-103: 26.21×26.21×5.08 — `26.21±.10 | 26.21±.10 | 5.08±.10` | 26.210×26.210×5.080 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| BMI-S-103 | STEP centre/base Laird_BMI-S-103: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| BMI-S-103 | wall_t Laird_BMI-S-103: 0.2 — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| BMI-S-103 | WRL↔STEP Laird_BMI-S-103: STEP 26.210×26.210×5.080 | WRL→mm 26.210×26.210×5.080 (points) | Δ=-0.000,-0.000 | **PASS** |
| BMI-S-104 | STEP size Laird_BMI-S-104: 32.0×32.0×6.0 — `32.00±.10 | 32.00±.10 | 6.00±.10` | 32.000×32.000×6.000 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| BMI-S-104 | STEP centre/base Laird_BMI-S-104: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| BMI-S-104 | wall_t Laird_BMI-S-104: 0.2 — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| BMI-S-104 | WRL↔STEP Laird_BMI-S-104: STEP 32.000×32.000×6.000 | WRL→mm 32.000×32.000×6.000 (points) | Δ=+0.000,+0.000 | **PASS** |
| BMI-S-107 | STEP size Laird_BMI-S-107: 44.37×44.37×9.75 — `44.37±.10 | 44.37±.10 | 9.75±.10` | 44.370×44.370×9.750 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| BMI-S-107 | STEP centre/base Laird_BMI-S-107: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| BMI-S-107 | wall_t Laird_BMI-S-107: 0.2 — `.20MM 1008/1010 PRE-PLATED COLD ROLLED STEEL` | {'x': 0.1982500000000016, 'y': 0.1982500000000016} | maxΔ=0.002 | **PASS** |
| BMI-S-107 | WRL↔STEP Laird_BMI-S-107: STEP 44.370×44.370×9.750 | WRL→mm 44.370×44.370×9.750 (points) | Δ=+0.000,+0.000 | **PASS** |
| 36903205S | STEP size Wurth_36903205S: 20.4×20.4×3.2 — `Outer 20,4 ±0,1 | Outer 20,4 ±0,1 | 3,2 ±0,05 sectional` | 20.400×20.400×3.200 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| 36903205S | STEP centre/base Wurth_36903205S: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| 36903205S | wall_t Wurth_36903205S: 0.2 — `Material Thickness t = 0.2 mm` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| 36903205S | WRL↔STEP Wurth_36903205S: STEP 20.400×20.400×3.200 | WRL→mm 20.400×20.400×3.200 (points) | Δ=-0.000,-0.000 | **PASS** |
| 36907406S | STEP size Wurth_36907406S: 44.37×44.37×9.75 — `Outer 44,37 ±0,1 | Outer 44,37 ±0,1 | 9,75 ±0,1` | 44.370×44.370×9.750 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| 36907406S | STEP centre/base Wurth_36907406S: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| 36907406S | wall_t Wurth_36907406S: 0.2 — `Material Thickness t = 0.2 mm` | {'x': 0.1982500000000016, 'y': 0.1982500000000016} | maxΔ=0.002 | **PASS** |
| 36907406S | WRL↔STEP Wurth_36907406S: STEP 44.370×44.370×9.750 | WRL→mm 44.370×44.370×9.750 (points) | Δ=+0.000,+0.000 | **PASS** |
| 36103205S | STEP size Wurth_36103205S_frame: 20.4×20.4×3.0 — `Outer 20,4 ±0,1 | Outer 20,4 ±0,1 | Frame 3,0 ±0,1` | 20.400×20.400×3.000 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| 36103205S | STEP centre/base Wurth_36103205S_frame: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| 36103205S | wall_t Wurth_36103205S_frame: 0.2 — `Material Thickness t = 0.2 mm` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| 36103205S | WRL↔STEP Wurth_36103205S_frame: STEP 20.400×20.400×3.000 | WRL→mm 20.400×20.400×3.000 (points) | Δ=-0.000,-0.000 | **PASS** |
| 36103205S | assembled height (cover shell): 3.2 — `Assembly with SMD Frame 3,2 ±0,1` | 3.200 | +0.000 | **PASS** |
| 36103205S | cover outer > frame outer: cover 20.9 > frame 20.4 | ΔL=0.500 | — | **PASS** |
| 36003200S | STEP size Wurth_36003200S_cover: 20.9×20.9×3.2 — `Outer 20,9 ±0,1 | Outer 20,9 ±0,1 | Assembly height 3,2 ±0,1 with SMD frame` | 20.900×20.900×3.200 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| 36003200S | STEP centre/base Wurth_36003200S_cover: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| 36003200S | wall_t Wurth_36003200S_cover: 0.2 — `Material Thickness t = 0.2 mm` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| 36003200S | WRL↔STEP Wurth_36003200S_cover: STEP 20.900×20.900×3.200 | WRL→mm 20.900×20.900×3.200 (points) | Δ=-0.000,-0.000 | **PASS** |
| 36103166S | STEP size Wurth_36103166S_frame: 16.5×16.5×3.6 — `Outer 16,5 ±0,1 | Outer 16,5 ±0,1 | 3,6 ±0,05` | 16.500×16.500×3.600 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| 36103166S | STEP centre/base Wurth_36103166S_frame: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| 36103166S | wall_t Wurth_36103166S_frame: 0.2 — `Material Thickness t = 0.2 mm` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| 36103166S | WRL↔STEP Wurth_36103166S_frame: STEP 16.500×16.500×3.600 | WRL→mm 16.500×16.500×3.600 (points) | Δ=-0.000,-0.000 | **PASS** |
| 36103166S | assembled height (cover shell): 3.6 | 3.600 | +0.000 | **PASS** |
| 36103166S | cover outer > frame outer: cover 16.96 > frame 16.5 | ΔL=0.460 | — | **PASS** |
| 36003160S | STEP size Wurth_36003160S_cover: 16.96×16.96×3.6 — `Outer 16,96 ±0,1 | Outer 16,96 ±0,1 | 2,0 ±0,05` | 16.960×16.960×3.600 | Δ=+0.000,+0.000,+0.000 | **PASS** |
| 36003160S | STEP centre/base Wurth_36003160S_cover: cx=cy=0±0.02, zmin=0.0 | cx=0.0000 cy=0.0000 zmin=-0.0000 | — | **PASS** |
| 36003160S | wall_t Wurth_36003160S_cover: 0.2 — `Material Thickness t = 0.2 mm` | {'x': 0.19824999999999982, 'y': 0.19824999999999982} | maxΔ=0.002 | **PASS** |
| 36003160S | WRL↔STEP Wurth_36003160S_cover: STEP 16.960×16.960×3.600 | WRL→mm 16.960×16.960×3.600 (points) | Δ=-0.000,-0.000 | **PASS** |

## KiCad RF_Shielding cross-check

| part | expected (with source quote) | measured | difference | PASS/FAIL |
| --- | --- | --- | --- | --- |
| BMI-S-101 | vs KiCad RF_Shielding extents: ours [7.230,6.750] (PDF wins) | KiCad [6.750,7.230] (Laird_Technologies_BMI-S-101_13.66x12.70mm.kicad_mod) | Δ=+0.480,-0.480; KiCad X/Y swapped vs drawing L-along-X; PDF: FOOT PRINT SCALE 3.000; 3.80; 2X 2.20; 2X 2.66 (along L); 2X 3.13 (along W); 1.00 TYP | **PASS** |
| BMI-S-102 | vs KiCad RF_Shielding extents: ours [8.650,8.650] (PDF wins) | KiCad [8.650,8.650] (Laird_Technologies_BMI-S-102_16.50x16.50mm.kicad_mod) | Δ=+0.000,+0.000;  | **PASS** |
| BMI-S-103 | vs KiCad RF_Shielding extents: ours [13.505,13.505] (PDF wins) | KiCad [13.505,13.505] (Laird_Technologies_BMI-S-103_26.21x26.21mm.kicad_mod) | Δ=+0.000,+0.000;  | **PASS** |
| BMI-S-104 | vs KiCad RF_Shielding extents: ours [16.400,16.400] (PDF wins) | KiCad [16.400,16.400] (Laird_Technologies_BMI-S-104_32.00x32.00mm.kicad_mod) | Δ=+0.000,+0.000;  | **PASS** |
| BMI-S-107 | vs KiCad RF_Shielding extents: ours [22.585,22.585] (PDF wins) | KiCad [22.590,22.590] (Laird_Technologies_BMI-S-107_44.37x44.37mm.kicad_mod) | Δ=-0.005,-0.005;  | **PASS** |

## Library checks

| part | expected (with source quote) | measured | difference | PASS/FAIL |
| --- | --- | --- | --- | --- |
| library | kicad-cli fp upgrade: rc=0, no file changes | rc=0 changed=0 | — | **PASS** |
| library | kicad-cli sym upgrade: rc=0, no change | rc=0 changed=False | — | **PASS** |
| library | KLC footprints: no ERROR | files_with_ERROR=0 | — | **PASS** |
| library | KLC symbols: no ERROR | ERROR_lines=0 | — | **PASS** |
| 36003200S | cover exclude board / in BOM: on_board no, in_bom yes | on_board=no in_bom=yes | — | **PASS** |
| 36003160S | cover exclude board / in BOM: on_board no, in_bom yes | on_board=no in_bom=yes | — | **PASS** |
| 36103205S | Cover_MPN field: 36003200S | 36003200S | — | **PASS** |
| 36103205S | symbol Cover_MPN: 36003200S | 36003200S | — | **PASS** |
| 36103166S | Cover_MPN field: 36003160S | 36003160S | — | **PASS** |
| 36103166S | symbol Cover_MPN: 36003160S | 36003160S | — | **PASS** |

## Whole-board check

| part | expected (with source quote) | measured | difference | PASS/FAIL |
| --- | --- | --- | --- | --- |
| board | kicad-cli pcb drc: 0 DRC violations | rc=0; found=0 | ** Drc report for measurement_board.kicad_pcb ** | **PASS** |
| board | exported board STEP: readable assembly | bbox dx=280.0 dy=220.0 dz=11.4 | — | **PASS** |
| board | assembly height ≥ tallest part: ≥9.75 | 11.355 | +1.605 | **PASS** |
| board | render measurement_board_3d.png: exists | True | — | **PASS** |
| board | render measurement_board_top.png: exists | True | — | **PASS** |

## Snapshots (footprint top + land-pattern crop)

- **S1721-46R**: [footprint](snapshots/S1721-46R_top.png) / [drawing](snapshots/S1721-46R_landpattern.png)
- **S1711-46R**: [footprint](snapshots/S1711-46R_top.png) / [drawing](snapshots/S1711-46R_landpattern.png)
- **S03-10100300**: [footprint](snapshots/S03-10100300_top.png) / [drawing](snapshots/S03-10100300_landpattern.png)
- **S02-20150300**: [footprint](snapshots/S02-20150300_top.png) / [drawing](snapshots/S02-20150300_landpattern.png)
- **S02-30200250**: [footprint](snapshots/S02-30200250_top.png) / [drawing](snapshots/S02-30200250_landpattern.png)
- **S01-30300500**: [footprint](snapshots/S01-30300500_top.png) / [drawing](snapshots/S01-30300500_landpattern.png)
- **BMI-S-101**: [footprint](snapshots/BMI-S-101_top.png) / [drawing](snapshots/BMI-S-101_landpattern.png)
- **BMI-S-102**: [footprint](snapshots/BMI-S-102_top.png) / [drawing](snapshots/BMI-S-102_landpattern.png)
- **BMI-S-103**: [footprint](snapshots/BMI-S-103_top.png) / [drawing](snapshots/BMI-S-103_landpattern.png)
- **BMI-S-104**: [footprint](snapshots/BMI-S-104_top.png) / [drawing](snapshots/BMI-S-104_landpattern.png)
- **BMI-S-107**: [footprint](snapshots/BMI-S-107_top.png) / [drawing](snapshots/BMI-S-107_landpattern.png)
- **36903205S**: [footprint](snapshots/36903205S_top.png)
- **36907406S**: [footprint](snapshots/36907406S_top.png) / [drawing](snapshots/36907406S_landpattern.png)
- **36103205S**: [footprint](snapshots/36103205S_top.png)
- **36103166S**: [footprint](snapshots/36103166S_top.png) / [drawing](snapshots/36103166S_landpattern.png)

## Skipped parts

- **36903305S**: Land-pattern callout 17,5 on datasheets/wurth/36903305S.pdf page 1 is ambiguous: reading it as pad-ring half-extent gives outer_extent 35.0 mm (2.3 mm overhang on a 30.4 mm can). Other WE-SHC cans overhang 0.2–0.4 mm. Outer/height from the same PDF are clear (Outer 30,4 ±0,1; 3,2 ±0,05) but copper will not be generated until the 17,5 / 6,85 land-pattern geometry is confirmed visually against pad placement. Land pattern: [drawing](snapshots/36903305S_landpattern.png)
