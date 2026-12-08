#!/usr/bin/env python3
"""Export top-view SVGs/PNGs and 3D renders; write tests/review.md."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generator.footprint import footprint_name
from generator.load_data import find_part, load_all_parts


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def write_board(path: Path, placements: list[tuple[str, float, float]], pretty: Path, models_dir: Path) -> None:
    """Minimal KiCad 8/9/10 PCB with footprint placements."""
    # Embed footprints by path using (lib_footprints) and uuid-less modern format
    lines = [
        '(kicad_pcb (version 20240108) (generator "emi_shields_snapshots")',
        '  (general (thickness 1.6) (legacy_teardrops no))',
        '  (paper "A3")',
        '  (layers',
        '    (0 "F.Cu" signal)',
        '    (31 "B.Cu" signal)',
        '    (34 "B.Paste" user)',
        '    (35 "F.Paste" user)',
        '    (36 "B.SilkS" user "B.Silkscreen")',
        '    (37 "F.SilkS" user "F.Silkscreen")',
        '    (38 "B.Mask" user)',
        '    (39 "F.Mask" user)',
        '    (41 "Cmts.User" user)',
        '    (44 "Edge.Cuts" user)',
        '    (46 "B.CrtYd" user "B.Courtyard")',
        '    (47 "F.CrtYd" user "F.Courtyard")',
        '    (48 "B.Fab" user)',
        '    (49 "F.Fab" user)',
        "  )",
        '  (net 0 "")',
        f'  (embedded_fonts no)',
    ]

    # Board outline
    lines.append(
        '  (gr_rect (start -20 -20) (end 220 160)\n'
        '    (stroke (width 0.1) (type solid)) (fill no) (layer "Edge.Cuts"))'
    )

    # Place footprints as (footprint ...) by reading each .kicad_mod and rewriting at
    for i, (fp_name, x, y) in enumerate(placements):
        mod_path = pretty / f"{fp_name}.kicad_mod"
        text = mod_path.read_text(encoding="utf-8")
        # Inject at / path / uuid after footprint header line
        text = text.replace(
            f'(footprint "{fp_name}"',
            f'(footprint "{fp_name}"\n  (at {x:.3f} {y:.3f})\n  (uuid "{i:08x}-0000-4000-8000-000000000001")',
            1,
        )
        # Fix 3D model paths to absolute for render
        text = text.replace(
            "${EMI_SHIELDS_3D}/emi-shields.3dshapes/",
            str(models_dir).replace("\\", "/") + "/",
        )
        # Indent footprint as board child
        indented = "\n".join("  " + ln if ln else ln for ln in text.splitlines())
        lines.append(indented)

    lines.append(")")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def hide_cover_models(src: Path, dst: Path) -> None:
    """Copy footprint and hide the second 3D model (cover)."""
    text = src.read_text(encoding="utf-8")
    # Append hide yes to the last model block if two models
    parts = text.split("(model ")
    if len(parts) >= 3:
        # parts[0] header, parts[1] first model, parts[2] second...
        rebuilt = [parts[0]]
        for i, chunk in enumerate(parts[1:], start=1):
            if i >= 2 and "(hide" not in chunk.split(")", 3)[0]:
                # insert hide after model path line
                lines = chunk.split("\n", 1)
                chunk = lines[0] + "\n    (hide yes)\n" + (lines[1] if len(lines) > 1 else "")
            rebuilt.append(chunk)
        text = "(model ".join(rebuilt)
    dst.write_text(text, encoding="utf-8")


def svg_to_png(svg: Path, png: Path) -> bool:
    for cmd in (
        ["rsvg-convert", "-o", str(png), str(svg)],
        ["convert", str(svg), str(png)],
        ["inkscape", str(svg), "-o", str(png)],
    ):
        try:
            subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return png.exists()
        except Exception:
            continue
    # Fallback: keep SVG only
    return False


def main() -> int:
    meta = json.loads((ROOT / "tests" / "build_meta.json").read_text(encoding="utf-8"))
    pretty = ROOT / "emi-shields.pretty"
    models = ROOT / "3dmodels" / "emi-shields.3dshapes"
    snap = ROOT / "tests" / "snapshots"
    snap.mkdir(parents=True, exist_ok=True)

    # Datasheet land-pattern crops next to footprint snapshots
    import importlib.util

    _crop_spec = importlib.util.spec_from_file_location(
        "crop_landpatterns", ROOT / "tests" / "crop_landpatterns.py"
    )
    _crop_mod = importlib.util.module_from_spec(_crop_spec)
    assert _crop_spec.loader is not None
    _crop_spec.loader.exec_module(_crop_mod)
    _crop_mod.main()

    # Top-view SVG/PNG per footprint
    svg_dir = snap / "top_svg"
    svg_dir.mkdir(exist_ok=True)
    run(
        [
            "kicad-cli",
            "fp",
            "export",
            "svg",
            str(pretty),
            "-o",
            str(svg_dir),
            "-l",
            "F.Cu,F.Paste,F.Mask,F.SilkS,F.Fab,F.CrtYd",
        ]
    )

    def source_quote(part: dict) -> str:
        src = part.get("source") or {}
        vals = src.get("values") or {}
        bits = []
        local = src.get("local") or src.get("url") or ""
        page = src.get("page")
        for key in ("outer_l", "outer_w", "height", "height_assembled", "land_pattern", "clip_mpn"):
            v = vals.get(key)
            if not v:
                continue
            q = v.get("quote") or v.get("note")
            p = v.get("page", page)
            if q:
                bits.append(f"{key}@p{p}: {q}")
        if not bits:
            return f"{local} p{page}" if local else "—"
        prefix = f"{local} " if local else ""
        return prefix + " | ".join(bits)

    rows = []
    parts_by_mpn = {p["mpn"]: p for p in load_all_parts()}

    fp_mpns = set()
    for fp in meta.get("footprints", []):
        mpn = fp["mpn"]
        fp_mpns.add(mpn)
        part = parts_by_mpn[mpn]
        name = fp["footprint"]
        svg = svg_dir / f"{name}.svg"
        png = snap / f"{mpn}_top.png"
        if svg.exists():
            if not svg_to_png(svg, png):
                # copy svg as fallback link target
                shutil.copy(svg, snap / f"{mpn}_top.svg")
                png = snap / f"{mpn}_top.svg"
        page = fp.get("source_page")
        ex = fp.get("pad_extents")
        if ex:
            pad_s = f"{ex[0]:.2f},{ex[1]:.2f} .. {ex[2]:.2f},{ex[3]:.2f}"
        else:
            pad_s = "—"
        rows.append(
            {
                "mpn": mpn,
                "outer": f"{fp['outer_l']}×{fp['outer_w']}×{fp['height']}",
                "pads": pad_s,
                "page": page,
                "top": png.name,
                "type": part.get("type"),
                "quote": source_quote(part),
            }
        )

    # Covers (and any other built parts without footprints)
    for mpn in meta.get("built", []):
        if mpn in fp_mpns:
            continue
        part = parts_by_mpn.get(mpn)
        if not part:
            continue
        page = (part.get("source") or {}).get("page")
        rows.append(
            {
                "mpn": mpn,
                "outer": f"{part['outer_l']}×{part['outer_w']}×{part['height']}",
                "pads": "— (no footprint)",
                "page": page,
                "top": None,
                "type": part.get("type"),
                "quote": source_quote(part),
            }
        )

    # Board with all footprints for overview 3D
    placements = []
    x = y = 0.0
    row_h = 0.0
    for fp in meta.get("footprints", []):
        ol = float(fp["outer_l"]) + 15
        ow = float(fp["outer_w"]) + 15
        placements.append((fp["footprint"], x + ol / 2, y + ow / 2))
        x += ol
        row_h = max(row_h, ow)
        if x > 180:
            x = 0
            y += row_h
            row_h = 0

    board = ROOT / "tests" / "snapshot_board.kicad_pcb"
    write_board(board, placements, pretty, models)

    # 3D overview
    run(
        [
            "kicad-cli",
            "pcb",
            "render",
            str(board),
            "-o",
            str(snap / "board_3d_iso.png"),
            "--width",
            "1600",
            "--height",
            "900",
            "--side",
            "top",
            "--rotate",
            "-45,0,45",
            "--background",
            "opaque",
            "--quality",
            "basic",
            "-D",
            f"EMI_SHIELDS_3D={models.parent}",
        ]
    )
    run(
        [
            "kicad-cli",
            "pcb",
            "render",
            str(board),
            "-o",
            str(snap / "board_3d_top.png"),
            "--width",
            "1600",
            "--height",
            "900",
            "--side",
            "top",
            "--background",
            "opaque",
            "--quality",
            "basic",
            "-D",
            f"EMI_SHIELDS_3D={models.parent}",
        ]
    )

    # Per-frame cover shown / hidden
    for fp in meta.get("footprints", []):
        if fp.get("type") != "frame":
            continue
        mpn = fp["mpn"]
        name = fp["footprint"]
        # cover shown (default)
        b1 = ROOT / "tests" / f"_tmp_{mpn}_cover_on.kicad_pcb"
        write_board(b1, [(name, 30, 30)], pretty, models)
        run(
            [
                "kicad-cli",
                "pcb",
                "render",
                str(b1),
                "-o",
                str(snap / f"{mpn}_3d_cover_on.png"),
                "--width",
                "800",
                "--height",
                "600",
                "--rotate",
                "-45,0,45",
                "--background",
                "opaque",
                "-D",
                f"EMI_SHIELDS_3D={models.parent}",
            ]
        )
        # cover hidden footprint variant
        tmp_pretty = ROOT / "tests" / "_tmp_pretty"
        tmp_pretty.mkdir(exist_ok=True)
        hide_cover_models(pretty / f"{name}.kicad_mod", tmp_pretty / f"{name}.kicad_mod")
        b2 = ROOT / "tests" / f"_tmp_{mpn}_cover_off.kicad_pcb"
        write_board(b2, [(name, 30, 30)], tmp_pretty, models)
        run(
            [
                "kicad-cli",
                "pcb",
                "render",
                str(b2),
                "-o",
                str(snap / f"{mpn}_3d_cover_off.png"),
                "--width",
                "800",
                "--height",
                "600",
                "--rotate",
                "-45,0,45",
                "--background",
                "opaque",
                "-D",
                f"EMI_SHIELDS_3D={models.parent}",
            ]
        )

    # Individual 3D for non-frame parts (quick)
    for fp in meta.get("footprints", []):
        if fp.get("type") == "frame":
            continue
        mpn = fp["mpn"]
        name = fp["footprint"]
        b = ROOT / "tests" / f"_tmp_{mpn}.kicad_pcb"
        write_board(b, [(name, 40, 40)], pretty, models)
        out = snap / f"{mpn}_3d.png"
        run(
            [
                "kicad-cli",
                "pcb",
                "render",
                str(b),
                "-o",
                str(out),
                "--width",
                "800",
                "--height",
                "600",
                "--rotate",
                "-45,0,45",
                "--background",
                "opaque",
                "-D",
                f"EMI_SHIELDS_3D={models.parent}",
            ]
        )

    def pad_source_label(part: dict) -> str:
        pads = part.get("pads") or {}
        src = pads.get("source")
        if src == "laird_pdf":
            label = "Laird PDF"
        elif src:
            label = str(src)
        elif part.get("vendor") == "Laird":
            label = "Laird PDF (expected)"
        elif part.get("land_pattern") == "derived":
            label = "derived"
        elif part.get("land_pattern") == "datasheet":
            label = "manufacturer PDF"
        else:
            label = "—"
        if pads.get("pad_width_derived"):
            label += "; pad_width derived (TODO.md)"
        return label

    def landpattern_link(mpn: str) -> str:
        p = snap / f"{mpn}_landpattern.png"
        if p.exists():
            return f"[drawing](snapshots/{mpn}_landpattern.png)"
        return "— (no crop)"

    # review.md
    lines = [
        "# Manual datasheet review sheet",
        "",
        "Compare each row to the manufacturer PDF. Validation only checks YAML consistency.",
        "Land-pattern crops are from `source.local` page 1 at 300 dpi (`tests/crop_landpatterns.py`).",
        "",
        "| MPN | outer L×W×H (mm) | pad source | pad/clip extents (min..max) | datasheet page | source quote | drawing | snapshot |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        part = parts_by_mpn.get(r["mpn"]) or {}
        if r["top"]:
            snap_links = f"[top](snapshots/{r['top']})"
        else:
            snap_links = "—"
        if r["type"] == "frame":
            snap_links += (
                f" / [3D cover on](snapshots/{r['mpn']}_3d_cover_on.png)"
                f" / [3D cover off](snapshots/{r['mpn']}_3d_cover_off.png)"
            )
        elif r["type"] == "cover":
            snap_links += " / cover 3D via mate frame"
        else:
            snap_links += f" / [3D](snapshots/{r['mpn']}_3d.png)"
        quote = (r.get("quote") or "—").replace("|", "\\|")
        lines.append(
            f"| {r['mpn']} | {r['outer']} | {pad_source_label(part)} | `{r['pads']}` | "
            f"{r['page']} | {quote} | {landpattern_link(r['mpn'])} | {snap_links} |"
        )
    lines.append("")
    lines.append("## Overview")
    lines.append("- [Board 3D iso](snapshots/board_3d_iso.png)")
    lines.append("- [Board 3D top](snapshots/board_3d_top.png)")
    lines.append("")
    lines.append("## Skipped (not built)")
    for s in meta.get("skipped", []):
        mpn = s["mpn"]
        lp = landpattern_link(mpn)
        lines.append(f"- **{mpn}**: {s['reason'].rstrip()} Land pattern crop: {lp}")
    cross = ROOT / "tests" / "laird_kicad_crosscheck.md"
    if cross.exists():
        lines.append("")
        lines.append("## Laird vs KiCad RF_Shielding")
        lines.append(
            "Pad coordinates are from Laird PDFs only. "
            f"See [laird_kicad_crosscheck.md](laird_kicad_crosscheck.md) for differences vs KiCad."
        )
    (ROOT / "tests" / "review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote tests/review.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
