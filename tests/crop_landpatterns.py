#!/usr/bin/env python3
"""Crop Recommended Land Pattern / FOOTPRINT regions from datasheet PDFs at 300 dpi.

Writes tests/snapshots/<MPN>_landpattern.png for each part that has a local PDF
and a known crop box. Also crops skipped parts listed in EXTRA_MPNS (e.g. 36903305S).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generator.load_data import load_all_parts, partition_parts

DPI = 300
SNAP = ROOT / "tests" / "snapshots"

# Crop boxes at 300 dpi: (left, top, width, height) in pixels.
# Calibrated against datasheets/* page 1 renders.
PDF_CROPS: dict[str, tuple[int, int, int, int]] = {
    # Würth WE-SHC — centre-column "Recommended Land Pattern"
    "datasheets/wurth/36903305S.pdf": (1480, 200, 1050, 1120),
    "datasheets/wurth/36907406S.pdf": (1480, 200, 1050, 1120),
    "datasheets/wurth/36103166S.pdf": (1480, 200, 1050, 1050),
    "datasheets/wurth/36003160S.pdf": (1480, 200, 1050, 1050),
    "datasheets/wurth/36903205S.pdf": (1480, 200, 1050, 1120),
    "datasheets/wurth/36103205S.pdf": (1480, 200, 1050, 1050),
    "datasheets/wurth/36003200S.pdf": (1480, 200, 1050, 1050),
    # Laird BMI-S — bottom-right FOOTPRINT
    "datasheets/laird/BMI-S-101.pdf": (3000, 1750, 2000, 1400),
    "datasheets/laird/BMI-S-102.pdf": (3000, 1750, 2000, 1400),
    "datasheets/laird/BMI-S-103.pdf": (3000, 1750, 2000, 1400),
    "datasheets/laird/BMI-S-104.pdf": (3000, 1750, 2000, 1400),
    "datasheets/laird/BMI-S-107.pdf": (3000, 1750, 2000, 1400),
    # Harwin clips — recommended pad layout
    "datasheets/harwin/S1721-46R.pdf": (3400, 900, 1500, 900),
    "datasheets/harwin/S1711-46R.pdf": (80, 1600, 1720, 1100),
    # Harwin cans — main dimensional view (no copper land pattern on drawing)
    "datasheets/harwin/S03-XXXXXXX0.pdf": (200, 200, 2800, 2200),
    "datasheets/harwin/S02-XXXXXXX0.pdf": (200, 200, 2800, 2200),
    "datasheets/harwin/S01-XXXXXXX0.pdf": (200, 200, 2800, 2200),
}

# Always include even when not built
EXTRA_MPNS = ["36903305S"]


def render_page(pdf: Path, out_prefix: Path) -> Path:
    subprocess.check_call(
        ["pdftoppm", "-png", "-r", str(DPI), "-f", "1", "-l", "1", str(pdf), str(out_prefix)]
    )
    # pdftoppm appends -1.png
    page = Path(str(out_prefix) + "-1.png")
    if not page.exists():
        raise FileNotFoundError(page)
    return page


def crop_png(src: Path, box: tuple[int, int, int, int], dst: Path) -> None:
    left, top, width, height = box
    subprocess.check_call(
        [
            "convert",
            str(src),
            "-crop",
            f"{width}x{height}+{left}+{top}",
            "+repage",
            str(dst),
        ]
    )


def parts_to_crop() -> list[dict]:
    buildable, skipped = partition_parts()
    by_mpn = {p["mpn"]: p for p in load_all_parts()}
    out = list(buildable)
    for mpn in EXTRA_MPNS:
        if mpn in by_mpn and all(p["mpn"] != mpn for p in out):
            out.append(by_mpn[mpn])
    # Also include skipped that have local PDF + crop (already handled via EXTRA)
    _ = skipped
    return out


def main() -> int:
    SNAP.mkdir(parents=True, exist_ok=True)
    results: list[tuple[str, str]] = []
    with tempfile.TemporaryDirectory(prefix="lp_crop_") as tmp:
        tmp_path = Path(tmp)
        for part in parts_to_crop():
            mpn = part["mpn"]
            src = (part.get("source") or {})
            local = src.get("local")
            if not local:
                results.append((mpn, "skip: no source.local PDF"))
                continue
            pdf = ROOT / local
            if not pdf.exists():
                results.append((mpn, f"skip: missing {local}"))
                continue
            box = PDF_CROPS.get(local)
            if not box:
                results.append((mpn, f"skip: no crop box for {local}"))
                continue
            prefix = tmp_path / mpn.replace("/", "_")
            page = render_page(pdf, prefix)
            dst = SNAP / f"{mpn}_landpattern.png"
            crop_png(page, box, dst)
            results.append((mpn, f"ok → {dst.relative_to(ROOT)}"))

    for mpn, msg in results:
        print(f"{mpn}: {msg}")
    ok = sum(1 for _, m in results if m.startswith("ok"))
    print(f"Cropped {ok}/{len(results)} land-pattern images")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
