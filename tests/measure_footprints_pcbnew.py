#!/usr/bin/env python3
"""Dump measured footprint geometry via pcbnew.FootprintLoad (system KiCad Python).

No imports from generator/. Writes JSON to stdout or --out path.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pcbnew

NM = 1e-6  # KiCad internal nm -> mm


def layers_of_pad(pad) -> list[str]:
    try:
        return [pcbnew.LayerName(l) for l in pad.GetLayerSet().Seq()]
    except Exception:
        return []


def shape_name(pad) -> str:
    try:
        return pcbnew.PAD_SHAPE_T_names.get(pad.GetShape(), str(pad.GetShape()))
    except Exception:
        mapping = {
            pcbnew.PAD_SHAPE_CIRCLE: "circle",
            pcbnew.PAD_SHAPE_RECT: "rect",
            pcbnew.PAD_SHAPE_OVAL: "oval",
            pcbnew.PAD_SHAPE_ROUNDRECT: "roundrect",
            pcbnew.PAD_SHAPE_TRAPEZOID: "trapezoid",
            pcbnew.PAD_SHAPE_CUSTOM: "custom",
        }
        return mapping.get(pad.GetShape(), str(pad.GetShape()))


def line_bbox_and_width(fp, layer_substr: str):
    xs, ys, widths = [], [], []
    for g in fp.GraphicalItems():
        ln = pcbnew.LayerName(g.GetLayer())
        # KiCad 10: F.Courtyard / F.Silkscreen; older: F.CrtYd / F.SilkS
        if layer_substr not in ln:
            continue
        if hasattr(g, "GetStart") and hasattr(g, "GetEnd"):
            s, e = g.GetStart(), g.GetEnd()
            xs += [s.x * NM, e.x * NM]
            ys += [s.y * NM, e.y * NM]
            if hasattr(g, "GetWidth"):
                widths.append(g.GetWidth() * NM)
    if not xs:
        return None
    return {
        "min_x": min(xs),
        "min_y": min(ys),
        "max_x": max(xs),
        "max_y": max(ys),
        "width_mm": max(widths) if widths else None,
        "width_mm_min": min(widths) if widths else None,
    }


def measure_one(pretty: Path, name: str) -> dict:
    fp = pcbnew.FootprintLoad(str(pretty), name)
    if fp is None:
        raise RuntimeError(f"FootprintLoad failed for {name}")

    pads_out = []
    pad_xs, pad_ys = [], []
    for pad in fp.Pads():
        pos = pad.GetPosition()
        size = pad.GetSize()
        px, py = pos.x * NM, pos.y * NM
        sx, sy = size.x * NM, size.y * NM
        orient = pad.GetOrientation()
        deg = orient.AsDegrees() if hasattr(orient, "AsDegrees") else float(orient)
        # World-axis bbox: 90° swaps size axes
        ang = abs(deg) % 180.0
        if 45.0 < ang < 135.0:
            bx, by = sy, sx
        else:
            bx, by = sx, sy
        pads_out.append(
            {
                "number": pad.GetNumber(),
                "x": px,
                "y": py,
                "sx": sx,
                "sy": sy,
                "bbox_sx": bx,
                "bbox_sy": by,
                "orientation_deg": deg,
                "shape": shape_name(pad),
                "layers": layers_of_pad(pad),
            }
        )
        pad_xs += [px - bx / 2, px + bx / 2]
        pad_ys += [py - by / 2, py + by / 2]

    models = []
    for m in fp.Models():
        models.append(
            {
                "filename": m.m_Filename,
                "offset": [m.m_Offset.x, m.m_Offset.y, m.m_Offset.z],
                "rotation": [m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z],
                "scale": [m.m_Scale.x, m.m_Scale.y, m.m_Scale.z],
                "show": bool(getattr(m, "m_Show", True)),
            }
        )

    props = {}
    # KiCad 8/9/10 property API
    try:
        for p in fp.GetProperties().items() if hasattr(fp, "GetProperties") else []:
            props[p[0]] = p[1]
    except Exception:
        pass
    for key in ("Cover_MPN", "MPN", "Manufacturer", "Datasheet"):
        try:
            props[key] = fp.GetFieldText(key) if hasattr(fp, "GetFieldText") else props.get(key)
        except Exception:
            try:
                props[key] = fp.GetProperty(key)
            except Exception:
                pass

    return {
        "name": name,
        "pad_count": len(pads_out),
        "pads": pads_out,
        "pad_extents": {
            "min_x": min(pad_xs) if pad_xs else None,
            "min_y": min(pad_ys) if pad_ys else None,
            "max_x": max(pad_xs) if pad_xs else None,
            "max_y": max(pad_ys) if pad_ys else None,
        },
        "courtyard": line_bbox_and_width(fp, "Court"),
        "silkscreen": line_bbox_and_width(fp, "Silk"),
        "fab": line_bbox_and_width(fp, "Fab"),
        "models": models,
        "properties": props,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pretty", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("names", nargs="+")
    args = ap.parse_args()
    pretty = Path(args.pretty)
    results = {}
    for name in args.names:
        try:
            results[name] = measure_one(pretty, name)
        except Exception as e:
            results[name] = {"error": str(e)}
    Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} ({len(results)} footprints)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
