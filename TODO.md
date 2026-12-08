# EMI shield can library — backlog

Status: **Step 3 complete — first build done. Stopped before scale-up.**

Hard rule: every dimension from a manufacturer drawing. Missing values go here, never guessed.

---

## Environment (first build)

| Tool | Version |
| --- | --- |
| kicad-cli | 10.0.8 (footprints KiCad 8+ / open in 9; validated via `fp upgrade`) |
| CadQuery | 2.8.0 (pinned in `requirements.txt` with cadquery-ocp 7.9.3.1.1) |
| kicad-library-utils | commit `90b0af91eaffcd91552027c3bfd166896f78c7de` (upstream archived; KLC scripts) |

Python pins: see `requirements.txt`.

---

## Decisions (locked for this library)

1. **First batch vendors:** Würth, Harwin, Laird. **Masach = batch 2.** Leader Tech deferred.
2. **Covers:** no footprint. Frame footprint carries two 3D models (frame + cover at seated height; cover hideable). Frame has `Cover_MPN` field. Cover symbol `Shield_Cover_<Vendor>_<MPN>` with Exclude from board / Exclude from simulation, kept in BOM.
3. **Harwin clip_system:** no vendor pitch/corner rule found → `land_pattern: derived`, `clip_rule: derived_v1` (see `data/harwin.yaml`).
4. **3D path variable:** `${EMI_SHIELDS_3D}` — single constant in the generator.

---

## First build outputs

- Footprints: `emi-shields.pretty/` (16)
- Symbols: `emi-shields.kicad_sym`
- 3D: `3dmodels/emi-shields.3dshapes/` (18 entries)
- Validation: `tests/validation_report.md` (hard checks passed; two-piece BB = `height_assembled` ±0.05)
- Manual review sheet: `tests/review.md`
- Snapshots: `tests/snapshots/` (top + 3D; frames have cover on/off)

### Built (18)

Würth: 36903205S, 36907406S, 36103205S+36003200S, 36103166S+36003160S  
Harwin: S1721-46R, S1711-46R, S03-10100300, S02-20150300, S02-30200250, S01-30300500  
Laird: BMI-S-101, BMI-S-102, BMI-S-103, BMI-S-104, BMI-S-107

### Skipped

- **36903305S**: land-pattern 17,5 / 6,85 ambiguous until visual confirm (`tests/snapshots/36903305S_landpattern.png`).

---

## First batch (YAML in `data/`)

Exact outer L×W×H from datasheets (not catalog marketing sizes).

### Würth (`data/wurth.yaml`) — all Active on WE-SHC product page 2026-12-08

| MPN | Type | Outer L×W×H (mm) | land_pattern |
| --- | --- | --- | --- |
| 36903205S | one_piece | 20.4 × 20.4 × 3.2 | datasheet |
| 36903305S | one_piece | 30.4 × 30.4 × 3.2 | datasheet |
| 36907406S | one_piece | 44.37 × 44.37 × 9.75 | datasheet (pitch_ring, pitch 6.0) |
| 36103205S | frame | 20.4 × 20.4 × 3.0 (assembled 3.2) | datasheet |
| 36003200S | cover | 20.9 × 20.9 × 3.2 | none (no FP) |
| 36103166S | frame | 16.5 × 16.5 × 3.6 | datasheet |
| 36003160S | cover | 16.96 × 16.96 × 2.0 (assembled 3.6) | none (no FP) |

### Harwin (`data/harwin.yaml`)

| MPN | Type | Size | land_pattern |
| --- | --- | --- | --- |
| S1721-46R | clip | pad 5.59 × 1.02 | datasheet |
| S1711-46R | clip | pad 9.40 × 2.28 | datasheet |
| S03-10100300 | clip_system | outer 10.15 × 10.15 × 3.15 | derived_v1 |
| S02-20150300 | clip_system | outer 20.20 × 15.20 × 3.20 | derived_v1 |
| S02-30200250 | clip_system | outer 30.20 × 20.20 × 2.70 | derived_v1 |
| S01-30300500 | clip_system | outer 30.30 × 30.30 × 5.30 | derived_v1 |

### Laird (`data/laird.yaml`) — DigiKey/distributor Active 2026-12-08

| MPN | Type | Outer L×W×H (mm) | land_pattern |
| --- | --- | --- | --- |
| BMI-S-101 | one_piece | 13.66 × 12.70 × 2.54 | datasheet |
| BMI-S-102 | one_piece | 16.50 × 16.50 × 3.60 | datasheet |
| BMI-S-103 | one_piece | 26.21 × 26.21 × 5.08 | datasheet |
| BMI-S-104 | one_piece | 32.00 × 32.00 × 6.00 | datasheet |
| BMI-S-107 | one_piece | 44.37 × 44.37 × 9.75 | datasheet |

---

## Derived values (must not be silent)

| MPN | Field | Value used | Why derived | Action |
| --- | --- | --- | --- | --- |
| BMI-S-102 | `pads.pad_width` | 1.00 mm | `BMI-S-102.pdf` FOOTPRINT labels 4.55 / 3.80 / 2.20 TYP only — no pad-width callout. Taken from BMI-S-101/103/104/107 FOOTPRINT `1.00 TYP`. | Confirm against a better drawing or measure; keep `pad_width_derived: true` until then. |

## Follow-ups (not blocking first build)

1. **Hand review:** walk `tests/review.md` against vendor PDFs (validation only checks YAML consistency). Land-pattern crops: `tests/snapshots/*_landpattern.png`.
2. **Harwin S01 drawing CDN URL:** YAML may still cite a ChipDip-hosted copy; replace with Harwin CDN when saved under `datasheets/harwin/`.
3. **Würth PDF “Expired” footer** on some older renders: product table still Active. Prefer current PDF in `datasheets/` if title block changes.
4. **Paste / stencil:** no stencil-aperture recommendation found beyond land copper. Generator default: configurable segment gaps when paste is not specified.
5. **36903305S pad ring:** skipped until 17,5 / 6,85 on `datasheets/wurth/36903305S.pdf` p.1 is confirmed visually (`tests/snapshots/36903305S_landpattern.png`).
6. **Missing local Würth PDFs:** `36903205S`, `36103205S`, `36003200S` — download into `datasheets/wurth/` so land-pattern crops can be generated (WE CDN currently 403).
7. **Laird vs KiCad:** `tests/test_laird_kicad_crosscheck.py` reports pad differences; PDF wins.

### Harwin clip placement survey (for the record)

| Source | Clip count / pitch / corner guidance? |
| --- | --- |
| S1721-46R datasheet | Pad geometry only |
| S1711-46R datasheet | Pad geometry only |
| S01 / S02 / S03 can drawings | Can dims + compatible clip list; no layout |
| HT026 test report | Four clips used on a ~20×25 mm can for a vibration test — not a design rule |
| HT066 (other clips) | “6 or more” for harsh env. on S0911 — not pitch |
| IS-39 kit sheet / CP002 PTM | No spacing rule |

→ **derived_v1** applied as approved.

---

## Batch 2 candidates (not in YAML yet)

### Masach Tech (approved for batch 2)

Public PRINT-FOOT drawings. Example set:

| MPN | Type | L×W×H (mm) | Drawing |
| --- | --- | --- | --- |
| MS110-10S | one_piece | 11 × 11 × 2.8 | product page |
| MS209-30S / F / C | one_piece / frame / cover | 20.9 × 14 × 2.2 | https://www.masach.com/media/catalog/product/file/MS209-30.pdf |
| MS300-10S | one_piece | 30 × 24.4 × 3.5 | https://api.masach.com/media/catalog/product/file/MS300-10.pdf |
| MS501-10S | one_piece | 50.1 × 33.9 × 5.3 | product page |

### Würth scale-up
- `36105266S`+`36005260S`, `36103305S`+`36003300S`, `3610213126S`+`3600213120S`
- Seamless `367…` series

### Harwin scale-up
- `S03-15100300`, `S02-25200300`, `S01-30200500`, `S01-40400500`, `S01-50250500`
- More clips: `S0911-46R`, `S0971-46R`, …

### Laird scale-up
- One-piece: `BMI-S-105`, `BMI-S-106`, `BMI-S-109`, `BMI-S-111`
- Two-piece: `BMI-S-201-F/C`, `BMI-S-203-F/C`, `BMI-S-204-F/C`, …

### Leader Tech
- Configurable CBS family after fixed-MPN pipeline works.

---

## Process checklist

- [x] Step 1: Survey vendors; list candidates; stop for review
- [x] Step 2: YAML for approved first batch (dims + source URL/rev/page + lifecycle)
- [x] Step 3: Generators + validation; run on first batch
- [x] Step 4: Show snapshot PNGs + validation report + `tests/review.md`
- [ ] Step 5: Scale up only after approval
