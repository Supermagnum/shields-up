#!/usr/bin/env python3
"""Cross-check our Laird footprints against KiCad RF_Shielding (report only).

Pad coordinates for this library come from Laird PDFs (data/laird.yaml pads.source).
KiCad's RF_Shielding footprints are a cross-check, not a source.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generator.footprint import _laird_pads, footprint_name, pad_extents
from generator.load_data import load_all_parts

KICAD_RF = Path("/usr/share/kicad/footprints/RF_Shielding.pretty")
PAD_RE = re.compile(
    r'\(pad\s+"[^"]*"\s+smd\s+(?:roundrect|rect)\s+'
    r"\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+[-\d.]+)?\)\s+"
    r"\(size\s+([-\d.]+)\s+([-\d.]+)\)",
    re.MULTILINE,
)


def parse_pads(path: Path) -> list[tuple[float, float, float, float]]:
    text = path.read_text(encoding="utf-8")
    pads = []
    for m in PAD_RE.finditer(text):
        x, y, sx, sy = (float(m.group(i)) for i in range(1, 5))
        pads.append((x, y, sx, sy))
    return pads


def find_kicad_mod(mpn: str) -> Path | None:
    if not KICAD_RF.exists():
        return None
    matches = sorted(KICAD_RF.glob(f"*{mpn}*.kicad_mod"))
    # Prefer one-piece (no -F / -C frame/cover)
    ones = [p for p in matches if "-F_" not in p.name and "-C_" not in p.name]
    if ones:
        return ones[0]
    return matches[0] if matches else None


def main() -> int:
    lines = [
        "# Laird vs KiCad RF_Shielding cross-check",
        "",
        "Source of truth: Laird PDF (`pads.source: laird_pdf`).",
        "KiCad RF_Shielding is comparison only — differences are expected when KiCad is wrong.",
        "",
        "| MPN | our pads | KiCad pads | our extents | KiCad extents | Δ extents (our−KiCad) | notes |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    pretty = ROOT / "emi-shields.pretty"
    any_missing = False
    for part in load_all_parts():
        if part.get("vendor") != "Laird":
            continue
        if part.get("type") not in ("one_piece", "frame"):
            continue
        mpn = part["mpn"]
        our_name = footprint_name(part)
        our_path = pretty / f"{our_name}.kicad_mod" if our_name else None
        if not our_path or not our_path.exists():
            # fall back to generator pads if not built yet
            our_pads = _laird_pads(part)
            our_src = "generator"
        else:
            our_pads = parse_pads(our_path)
            our_src = our_path.name

        kpath = find_kicad_mod(mpn)
        if not kpath:
            lines.append(
                f"| {mpn} | {len(our_pads)} ({our_src}) | — | "
                f"`{pad_extents(our_pads)}` | — | — | KiCad footprint not found |"
            )
            any_missing = True
            continue

        k_pads = parse_pads(kpath)
        oe = pad_extents(our_pads)
        ke = pad_extents(k_pads)
        d_ext = tuple(round(a - b, 3) for a, b in zip(oe, ke))
        notes = []
        pads_meta = part.get("pads") or {}
        notes.append(f"pad source: {pads_meta.get('source', '?')}")
        if pads_meta.get("pad_width_derived"):
            notes.append("pad_width derived (see TODO.md)")
        if abs(d_ext[0]) > 0.05 or abs(d_ext[1]) > 0.05 or abs(d_ext[2]) > 0.05 or abs(d_ext[3]) > 0.05:
            notes.append("extent mismatch")
        if len(our_pads) != len(k_pads):
            notes.append(f"pad count {len(our_pads)} vs {len(k_pads)}")
        # Detect axis swap: our |max_x|≈KiCad |max_y| and vice versa
        if (
            abs(abs(oe[2]) - abs(ke[3])) < 0.05
            and abs(abs(oe[3]) - abs(ke[2])) < 0.05
            and abs(abs(oe[2]) - abs(ke[2])) > 0.05
        ):
            notes.append("KiCad extents look X/Y swapped vs our L-along-X")

        lines.append(
            f"| {mpn} | {len(our_pads)} | {len(k_pads)} ({kpath.name}) | "
            f"`{[round(v,3) for v in oe]}` | `{[round(v,3) for v in ke]}` | "
            f"`{list(d_ext)}` | {'; '.join(notes)} |"
        )

    out = ROOT / "tests" / "laird_kicad_crosscheck.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out}")
    # Soft report: exit 0 even when KiCad differs; fail only if KiCad lib absent entirely
    if not KICAD_RF.exists():
        print("FAIL: KiCad RF_Shielding.pretty not found", file=sys.stderr)
        return 1
    if any_missing:
        print("WARN: some KiCad footprints missing (see report)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
