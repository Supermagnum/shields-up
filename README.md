# EMI / RF shield can library (KiCad 8 / 9 / 10)

Footprints, symbols, and 3D models for board-level EMI/RF shields from Würth Elektronik (WE-SHC), Harwin (clips + cans), Laird (BMI-S), and Masach Tech (drawn-seamless). Dimensions come from manufacturer drawings in `data/*.yaml`. Generated outputs live in this repo so you can install without running the generator.

Measurement report (pcbnew + STEP/WRL, no generator imports): [`tests/measurement_report.md`](tests/measurement_report.md).

## Parts

| Vendor | MPN | Outer L×W×H (mm) | Type | Datasheet |
| --- | --- | --- | --- | --- |
| Harwin | S1721-46R | 5.25×1.07×2.23 | clip | [PDF](https://content.harwin.com/m/f9f98907d2413479/original/DRG-02196-Technical-Drawing-Datasheet-S1721R-pdf.pdf) |
| Harwin | S1711-46R | 8.79×2.28×3.55 | clip | [PDF](https://content.harwin.com/m/bfd10d4459b50ec8/original/DRG-02194-Technical-Drawing-Datasheet-S1711-46R-pdf.pdf) |
| Harwin | S03-10100300 | 10.15×10.15×3.15 | clip_system | [PDF](https://content.harwin.com/asset/9d2105d8-3f3b-4215-9142-f06c96f06c62/DRG-03105-Technical-Drawing-Datasheet-S03-XXXXXXX0-pdf.pdf) |
| Harwin | S02-20150300 | 20.2×15.2×3.2 | clip_system | [PDF](https://content.harwin.com/asset/ca46d615-8350-44f2-8498-a35286f94f67/DRG-02145-Technical-Drawing-Datasheet-S02-XXXXXXX0-pdf.pdf) |
| Harwin | S02-30200250 | 30.2×20.2×2.7 | clip_system | [PDF](https://content.harwin.com/asset/ca46d615-8350-44f2-8498-a35286f94f67/DRG-02145-Technical-Drawing-Datasheet-S02-XXXXXXX0-pdf.pdf) |
| Harwin | S01-30300500 | 30.3×30.3×5.3 | clip_system | [PDF](https://static.chipdip.ru/lib/490/DOC035490657.pdf) |
| Laird | BMI-S-101 | 13.66×12.70×2.54 | one_piece | [PDF](https://www.laird.com/sites/default/files/bmi-s-101-sales.pdf) |
| Laird | BMI-S-102 | 16.50×16.50×3.60 | one_piece | [PDF](https://www.laird.com/sites/default/files/bmi-s-102-sales.pdf) |
| Laird | BMI-S-103 | 26.21×26.21×5.08 | one_piece | [PDF](https://www.laird.com/sites/default/files/bmi-s-103-sales.pdf) |
| Laird | BMI-S-104 | 32.00×32.00×6.00 | one_piece | [PDF](https://www.laird.com/sites/default/files/bmi-s-104-sales.pdf) |
| Laird | BMI-S-107 | 44.37×44.37×9.75 | one_piece | [PDF](https://www.laird.com/sites/default/files/bmi-s-107-sales.pdf) |
| Würth | 36903205S | 20.4×20.4×3.2 | one_piece | [PDF](https://www.we-online.com/components/products/datasheet/36903205S.pdf) |
| Würth | 36907406S | 44.37×44.37×9.75 | one_piece | [PDF](https://www.we-online.com/components/products/datasheet/36907406S.pdf) |
| Würth | 36103205S | 20.4×20.4×3.0 | frame | [PDF](https://www.we-online.com/components/products/datasheet/36103205S.pdf) |
| Würth | 36003200S | 20.9×20.9×3.2 | cover | [PDF](https://www.we-online.com/components/products/datasheet/36003200S.pdf) |
| Würth | 36103166S | 16.5×16.5×3.6 | frame | [PDF](https://www.we-online.com/components/products/datasheet/36103166S.pdf) |
| Würth | 36003160S | 16.96×16.96×2.0 | cover | [PDF](https://www.we-online.com/components/products/datasheet/36003160S.pdf) |
| Masach | MS110-10S | 11.0×11.0×2.8 | one_piece | [PDF](https://www.masach.com/media/catalog/product/file/MS110-10.pdf) |
| Masach | MS209-30S | 20.9×14.0×2.2 | one_piece | [PDF](https://www.masach.com/media/catalog/product/file/MS209-30.pdf) |
| Masach | MS209-30F | 20.9×14.0×2.2 | frame | [PDF](https://www.masach.com/media/catalog/product/file/MS209-30.pdf) |
| Masach | MS209-30C | 21.3×14.4×2.2 | cover | [PDF](https://www.masach.com/media/catalog/product/file/MS209-30.pdf) |
| Masach | MS300-10S | 30.0×24.4×3.5 | one_piece | [PDF](https://api.masach.com/media/catalog/product/file/MS300-10.pdf) |
| Masach | MS501-10S | 50.1×33.9×5.3 | one_piece | [PDF](https://www.masach.com/media/catalog/product/file/MS501-10.pdf) |

### Skipped

| MPN | Reason |
| --- | --- |
| Würth 36903305S | Land-pattern callouts 17,5 / 6,85 on the datasheet are ambiguous for pad-ring extent. Outer/height are clear; copper is not generated until the land pattern is confirmed. Crop: `tests/snapshots/36903305S_landpattern.png`. |

## Requirements

- KiCad **8 or 9** (also verified with KiCad **10.0.8** / `kicad-cli` + `pcbnew`)
- For regenerating 3D models: Python 3.12+, see `requirements.txt` (CadQuery 2.8.0)

## Install

1. Clone or download the release zip:

```bash
git clone https://github.com/Supermagnum/shields-up.git
```

2. **KiCad → Preferences → Configure Paths** — add path variable:

| Name | Path |
| --- | --- |
| `EMI_SHIELDS_3D` | `<clone>/3dmodels` |

Footprints reference `${EMI_SHIELDS_3D}/emi-shields.3dshapes/...`.

3. **Preferences → Manage Footprint Libraries** — add:

| Nickname | Library path |
| --- | --- |
| `EMI_Shields` | `<clone>/emi-shields.pretty` |

Nickname **`EMI_Shields`** is recommended. Symbol Footprint fields store the footprint entry name (a valid LIB_ID item name); pin as `EMI_Shields:<FootprintName>` in the schematic if you want a fully qualified LIB_ID.

Global or project-local is fine.

4. **Preferences → Manage Symbol Libraries** — add:

| Nickname | Library path |
| --- | --- |
| `EMI_Shields` | `<clone>/emi-shields.kicad_sym` |

5. **Check:** place symbol `Shield_Can` (or a vendor MPN symbol), assign a footprint from `EMI_Shields`, open the 3D viewer. The can should appear if `EMI_SHIELDS_3D` points at `3dmodels`.

## Two-piece shields (frame + cover)

- Place the **frame** footprint (e.g. `Shield_Wurth_WE-SHC_36103166S_..._Frame`). It carries two 3D models: frame and cover. Property `Cover_MPN` names the mating cover.
- Add the **cover** symbol (`Shield_Cover_Wurth_…`) to the schematic for the BOM. It is **excluded from the board** (`on_board no`) and **included in the BOM**.
- To hide the cover in the 3D view: edit the footprint’s second 3D model and set **Hide**, or use the footprint’s model visibility controls.

## Harwin clip layouts (derived_v1)

Harwin can drawings list compatible clips but do not give a PCB land-pattern pitch. This library uses **`clip_rule: derived_v1`**:

- Place clip pads on each side of the can outline.
- Corner clearance default: `2 ×` clip pad length.
- Along a side, use enough clips so spacing stays ≤ `max_pitch` (default 20 mm).

Treat this as a starting point. Check spacing against your mechanical and EMC requirements before production.

## Regenerating

Datasheet PDFs are **not** in the repo. Put them under `datasheets/<vendor>/` to match `source.local` in `data/*.yaml` if you need land-pattern crops.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 generator/build.py
python3 tests/validate.py
python3 tests/crop_landpatterns.py
python3 tests/make_snapshots.py
python3 tests/measure_library.py   # needs system /usr/bin/python3 with pcbnew + this venv for CadQuery
```

System KiCad Python (`/usr/bin/python3`) provides `pcbnew` for footprint measurement. CadQuery runs in the venv.

## Licence

Library files (footprints, symbols, generated 3D models in this repository) are licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA 4.0)** with the [KiCad library exception](https://www.kicad.org/libraries/license/).

Vendor STEP files from manufacturers are **not** included. The `.step` / `.wrl` files here are generated approximations for preview, not official vendor models.

## Disclaimer

Always verify every part against the **current** vendor datasheet (dimensions, land pattern, plating, lifecycle) before ordering PCBs or parts. Catalog marketing sizes often differ from drawing Outer dimensions.
