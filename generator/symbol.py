"""KiCad symbol library (.kicad_sym) generator."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from . import constants as C
from .footprint import footprint_name


def _escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def _prop(name: str, value: str, x: float, y: float, *, hide: bool = False) -> str:
    """KiCad 10 property block: (hide yes) is a sibling of (effects ...)."""
    hide_line = "\n      (hide yes)" if hide else ""
    return (
        f'    (property "{_escape(name)}" "{_escape(value)}"\n'
        f"      (at {x} {y} 0)\n"
        f"{hide_line}"
        f"      (effects\n"
        f"        (font\n"
        f"          (size 1.27 1.27)\n"
        f"        )\n"
        f"      )\n"
        f"    )"
    ).replace("\n\n", "\n")


def _generic_shield_can_graphic(unit_prefix: str = "Shield_Can") -> str:
    """Simple EMI-can box graphic, pin 1 = GND at bottom."""
    return f"""    (symbol "{unit_prefix}_0_1"
      (rectangle (start -3.81 3.81) (end 3.81 -2.54)
        (stroke (width 0.254) (type solid)) (fill (type background)))
      (rectangle (start -2.54 2.54) (end 2.54 -1.27)
        (stroke (width 0.1) (type solid)) (fill (type none)))
      (polyline
        (pts (xy -1.27 1.27) (xy 1.27 1.27))
        (stroke (width 0.1) (type solid)) (fill (type none)))
      (polyline
        (pts (xy 0 1.27) (xy 0 -0.635))
        (stroke (width 0.1) (type solid)) (fill (type none)))
    )
    (symbol "{unit_prefix}_1_1"
      (pin passive line (at 0 -5.08 90) (length 2.54)
        (name "GND" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27)))))
    )"""


def _cover_graphic(unit_prefix: str) -> str:
    # KiCad 10 rejects (stroke (type dashed)) on symbol rectangles — use solid.
    return f"""    (symbol "{unit_prefix}_0_1"
      (rectangle (start -3.81 2.54) (end 3.81 -2.54)
        (stroke (width 0.254) (type solid)) (fill (type background)))
      (text "COVER" (at 0 0 0)
        (effects (font (size 1.0 1.0))))
    )"""


def generate_symbol_library(parts: list[dict[str, Any]], path: Path) -> None:
    """Write emi-shields.kicad_sym with generic + per-part symbols."""
    chunks: list[str] = []
    chunks.append(f'(kicad_symbol_lib (version {C.KICAD_SYM_VERSION}) (generator "emi_shields_generator")')
    chunks.append('  (generator_version "0.1")')

    chunks.append('  (symbol "Shield_Can"')
    chunks.append("    (exclude_from_sim no)")
    chunks.append("    (in_bom yes)")
    chunks.append("    (on_board yes)")
    chunks.append(_prop("Reference", "SH", 0, 5.08))
    chunks.append(_prop("Value", "Shield_Can", 0, -6.35))
    chunks.append(_prop("Footprint", "", 0, 0, hide=True))
    chunks.append(_prop("Datasheet", "", 0, 0, hide=True))
    chunks.append(_prop("Description", "EMI/RF shield can (generic)", 0, 0, hide=True))
    chunks.append(_prop("ki_keywords", "shield can EMI RF", 0, 0, hide=True))
    chunks.append(_prop("ki_fp_filters", "Shield_*", 0, 0, hide=True))
    chunks.append(_generic_shield_can_graphic("Shield_Can"))
    chunks.append("  )")

    for part in parts:
        ptype = part.get("type")
        vendor = part.get("vendor", "")
        mpn = part["mpn"]
        src = part.get("source") or {}
        ds = str(src.get("url", ""))

        if ptype == "cover":
            sym = part.get("symbol") or f"Shield_Cover_{vendor}_{mpn}"
            chunks.append(f'  (symbol "{sym}"')
            chunks.append("    (exclude_from_sim yes)")
            chunks.append("    (in_bom yes)")
            chunks.append("    (on_board no)")
            chunks.append(_prop("Reference", "SHC", 0, 3.81))
            chunks.append(_prop("Value", sym, 0, -3.81))
            chunks.append(_prop("Footprint", "", 0, 0, hide=True))
            chunks.append(_prop("Datasheet", ds, 0, 0, hide=True))
            chunks.append(_prop("Manufacturer", vendor, 0, 0, hide=True))
            chunks.append(_prop("MPN", mpn, 0, 0, hide=True))
            chunks.append(_prop("Description", "EMI shield cover (BOM only)", 0, 0, hide=True))
            chunks.append(_cover_graphic(sym))
            chunks.append("  )")
            continue

        fp = footprint_name(part) or ""
        sym = f"Shield_{vendor}_{mpn}"
        chunks.append(f'  (symbol "{sym}"')
        chunks.append("    (exclude_from_sim no)")
        chunks.append("    (in_bom yes)")
        chunks.append("    (on_board yes)")
        chunks.append(_prop("Reference", "SH", 0, 5.08))
        chunks.append(_prop("Value", sym, 0, -6.35))
        # Entry name only (valid LIB_ID item name). Viewer resolves via fp-lib-table.
        chunks.append(_prop("Footprint", fp, 0, 0, hide=True))
        chunks.append(_prop("Datasheet", ds, 0, 0, hide=True))
        chunks.append(_prop("Manufacturer", vendor, 0, 0, hide=True))
        chunks.append(_prop("MPN", mpn, 0, 0, hide=True))
        if part.get("cover_mpn"):
            chunks.append(_prop("Cover_MPN", str(part["cover_mpn"]), 0, 0, hide=True))
        chunks.append(_prop("Description", f"{vendor} {mpn} EMI shield", 0, 0, hide=True))
        chunks.append(_prop("Height", f"{part.get('height')}mm", 0, 0, hide=True))
        chunks.append(_prop("ki_keywords", "shield can EMI RF", 0, 0, hide=True))
        chunks.append(_prop("ki_fp_filters", "Shield_*", 0, 0, hide=True))
        chunks.append(_generic_shield_can_graphic(sym))
        chunks.append("  )")

    chunks.append(")")
    path.write_text("\n".join(chunks) + "\n", encoding="utf-8")
