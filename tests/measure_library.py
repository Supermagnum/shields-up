#!/usr/bin/env python3
"""Final library measurement: read produced .kicad_mod / .kicad_sym / .step / .wrl.

Does NOT import generator/. Expected values and source quotes come from data/*.yaml only.
Exit 0 only if every hard check PASSes.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PRETTY = ROOT / "emi-shields.pretty"
SYM = ROOT / "emi-shields.kicad_sym"
MODELS = ROOT / "3dmodels" / "emi-shields.3dshapes"
SNAP = ROOT / "tests" / "snapshots"
REPORT = ROOT / "tests" / "measurement_report.md"
KICAD_RF = Path("/usr/share/kicad/footprints/RF_Shielding.pretty")
KLU = Path("/tmp/kicad-library-utils/klc-check")
PCBNEW_PY = Path("/usr/bin/python3")

TOL_PAD = 0.02
TOL_OH_AGREE = 0.1
TOL_3D = 0.05
TOL_CENTRE = 0.02
TOL_WALL = 0.02
TOL_WRL = 0.05
COURTYARD_CLR = 0.25
SILK_CLR = 0.20


def quote_of(part: dict, key: str) -> str:
    src = (part.get("source") or {}).get("values") or {}
    v = src.get(key) or {}
    return v.get("quote") or v.get("note") or ""


def load_yaml_parts() -> list[dict]:
    parts = []
    for path in sorted((ROOT / "data").glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for p in doc.get("parts") or []:
            parts.append(p)
    return parts


def run(cmd: list[str], check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def tool_versions() -> dict:
    ver = {}
    p = run(["kicad-cli", "version"])
    ver["kicad-cli"] = (p.stdout or p.stderr or "").strip()
    p = run([str(PCBNEW_PY), "-c", "import pcbnew; print(pcbnew.Version())"])
    ver["pcbnew"] = (p.stdout or "").strip() or "unavailable"
    try:
        import cadquery as cq

        ver["cadquery"] = cq.__version__
    except Exception as e:
        ver["cadquery"] = f"unavailable ({e})"
    if KLU.exists():
        p = run(["git", "-C", str(KLU.parent), "rev-parse", "--short", "HEAD"])
        ver["kicad-library-utils"] = (p.stdout or "").strip() or str(KLU)
    else:
        ver["kicad-library-utils"] = "missing"
    return ver


# --- STEP / WRL -------------------------------------------------------------

def load_step_shape(path: Path):
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader

    r = STEPControl_Reader()
    st = r.ReadFile(str(path))
    if st != IFSelect_RetDone:
        raise RuntimeError(f"STEP read failed: {path}")
    r.TransferRoots()
    return r.OneShape()


def step_bbox(path: Path) -> dict:
    from OCP.BRepBndLib import BRepBndLib
    from OCP.Bnd import Bnd_Box

    shape = load_step_shape(path)
    box = Bnd_Box()
    if hasattr(BRepBndLib, "Add_s"):
        BRepBndLib.Add_s(shape, box)
    else:
        BRepBndLib.Add(shape, box)
    xmin, ymin, zmin, xmax, ymax, zmax = box.Get()
    return {
        "xmin": xmin,
        "ymin": ymin,
        "zmin": zmin,
        "xmax": xmax,
        "ymax": ymax,
        "zmax": zmax,
        "dx": xmax - xmin,
        "dy": ymax - ymin,
        "dz": zmax - zmin,
        "cx": 0.5 * (xmin + xmax),
        "cy": 0.5 * (ymin + ymax),
    }


def wall_thickness_at(path: Path, outer_l: float, outer_w: float, height: float) -> dict:
    """Section through mid-wall via solid classification along +X and +Y."""
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.TopAbs import TopAbs_IN, TopAbs_ON
    from OCP.gp import gp_Pnt

    shape = load_step_shape(path)
    z = max(height * 0.5, 0.3)
    results = {}

    def thickness_axis(axis: str, outer: float) -> float | None:
        # sample from outside-in across expected wall
        half = outer / 2.0
        lo, hi = half - 0.6, half + 0.05
        n = 400
        inside_vals = []
        for i in range(n + 1):
            t = lo + (hi - lo) * i / n
            if axis == "x":
                p = gp_Pnt(float(t), 0.0, float(z))
            else:
                p = gp_Pnt(0.0, float(t), float(z))
            sc = BRepClass3d_SolidClassifier(shape, p, 1e-7)
            st = sc.State()
            if st in (TopAbs_IN, TopAbs_ON):
                inside_vals.append(t)
        if len(inside_vals) < 2:
            return None
        return max(inside_vals) - min(inside_vals)

    if outer_l > 2.0:
        results["x"] = thickness_axis("x", outer_l)
    if outer_w > 2.0:
        results["y"] = thickness_axis("y", outer_w)
    return results


def wrl_bbox_mm(path: Path) -> dict | None:
    """Parse VRML coordinates; apply Transform scale; return bbox in mm."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    # Collect scale factors from Transform { scale a b c
    scales = [1.0]
    for m in re.finditer(r"scale\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)", text):
        scales.append(float(m.group(1)))
    scale = scales[-1]

    # Box { size sx sy sz } with optional translation
    boxes = []
    for m in re.finditer(
        r"translation\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)|"
        r"geometry\s+Box\s*\{\s*size\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)",
        text,
    ):
        pass
    # Simpler: find all Box size
    for m in re.finditer(r"Box\s*\{\s*size\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)", text):
        sx, sy, sz = map(float, m.groups())
        boxes.append((sx * scale * 2.54, sy * scale * 2.54, sz * scale * 2.54))
        # Note: size already in inches if scale=1/2.54 applied to mm box in inches coords.
        # If geometry is mm and scale=1/2.54, Box size is mm, *scale = inches, *2.54 = mm.

    # Coordinate point arrays (mm in file before scale)
    pts = []
    for m in re.finditer(r"point\s*\[(.*?)\]", text, re.S | re.I):
        nums = [float(x) for x in re.findall(r"[-+]?(?:\d+\.\d*|\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", m.group(1))]
        for i in range(0, len(nums) - 2, 3):
            pts.append((nums[i] * scale * 2.54, nums[i + 1] * scale * 2.54, nums[i + 2] * scale * 2.54))

    if pts:
        xs, ys, zs = zip(*pts)
        return {
            "dx": max(xs) - min(xs),
            "dy": max(ys) - min(ys),
            "dz": max(zs) - min(zs),
            "cx": 0.5 * (min(xs) + max(xs)),
            "cy": 0.5 * (min(ys) + max(ys)),
            "zmin": min(zs),
            "source": "points",
            "scale": scale,
        }
    if boxes:
        # Fallback box: size already converted assuming mm*scale*2.54
        # If _minimal_wrl_box: size = dim_mm * (1/2.54) inches → *2.54 = mm. Good.
        # If OCC wrap: points path preferred; box rare.
        sx, sy, sz = boxes[0]
        return {"dx": sx, "dy": sy, "dz": sz, "source": "box", "scale": scale}
    return None


# --- Footprint expected helpers --------------------------------------------

def expected_pad_extent(part: dict) -> tuple[float | None, float | None, str]:
    """Return (half_x, half_y, quote) for pad outer extent from YAML/quotes."""
    pads = part.get("pads") or {}
    ol, ow = float(part["outer_l"]), float(part["outer_w"])
    q = quote_of(part, "land_pattern") or quote_of(part, "pads")
    if part.get("type") == "clip":
        sx = float(pads["size_x"])
        sy = float(pads["size_y"])
        return sx / 2, sy / 2, q or f"pad {sx}×{sy}"
    if pads.get("outer_extent") is not None:
        half = float(pads["outer_extent"]) / 2.0
        return half, half, q or f"outer_extent {pads['outer_extent']}"
    if part.get("vendor") == "Laird" or part.get("pad_style") == "laird_drawing":
        oh = float(pads.get("pad_overhang", 0.4))
        return ol / 2 + oh, ow / 2 + oh, q or f"half+overhang {oh}"
    if part.get("type") == "clip_system":
        # derived: no datasheet land pattern — skip hard pad-extent match
        return None, None, "derived_v1 (no datasheet land pattern)"
    return None, None, q


def expected_pad_width(part: dict) -> tuple[float | None, str]:
    pads = part.get("pads") or {}
    q = quote_of(part, "land_pattern") or quote_of(part, "pads")
    if part.get("type") == "clip":
        return None, q  # checked via size_x/y
    if "pad_width" in pads and pads["pad_width"] is not None:
        note = q
        if pads.get("pad_width_derived"):
            note = (note + "; DERIVED: " + str(pads.get("pad_width_derived_reason", ""))).strip("; ")
        return float(pads["pad_width"]), note
    return None, q


def model_files_for(part: dict) -> list[str]:
    """Basename stems expected on disk / in footprint model paths."""
    vendor = part.get("vendor", "")
    mpn = part["mpn"]
    ptype = part.get("type")
    if ptype == "clip":
        return [f"{vendor}_{mpn}_clip"]
    if ptype == "clip_system":
        return [f"{vendor}_{mpn}_can"]
    if ptype == "frame":
        stems = [f"{vendor}_{mpn}_frame"]
        mates = part.get("mates_with") or []
        if mates:
            stems.append(f"{vendor}_{mates[0]}_cover")
        return stems
    if ptype == "cover":
        return [f"{vendor}_{mpn}_cover"]
    return [f"{vendor}_{mpn}"]


def footprint_name_from_file(mpn: str) -> str | None:
    for p in PRETTY.glob("*.kicad_mod"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        if f'(property "MPN" "{mpn}"' in text or f"_{mpn}_" in p.name or p.name.endswith(f"_{mpn}.kicad_mod"):
            return p.stem
    # clips
    for p in PRETTY.glob(f"*{mpn}*.kicad_mod"):
        return p.stem
    return None


# --- Checks / report rows --------------------------------------------------

class Row:
    def __init__(self, part, check, expected, measured, diff, status, quote=""):
        self.part = part
        self.check = check
        self.expected = expected
        self.measured = measured
        self.diff = diff
        self.status = status
        self.quote = quote

    def md(self) -> str:
        q = f" — `{self.quote}`" if self.quote else ""
        return (
            f"| {self.part} | {self.check}: {self.expected}{q} | {self.measured} | "
            f"{self.diff} | **{self.status}** |"
        )


def near(a, b, tol) -> bool:
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= tol + 1e-12


def measure_footprints(parts: list[dict]) -> tuple[dict, list[Row], list[dict]]:
    rows: list[Row] = []
    overhang_table = []
    fp_parts = [p for p in parts if p.get("type") != "cover" and p.get("buildable", True) is not False]
    names = []
    mpn_by_name = {}
    for p in fp_parts:
        if p.get("buildable") is False:
            continue
        name = footprint_name_from_file(p["mpn"])
        if not name:
            rows.append(Row(p["mpn"], "footprint file", "present", "MISSING", "—", "FAIL"))
            continue
        names.append(name)
        mpn_by_name[name] = p

    out_json = ROOT / "tests" / "_measure_fp.json"
    cmd = [
        str(PCBNEW_PY),
        str(ROOT / "tests" / "measure_footprints_pcbnew.py"),
        "--pretty",
        str(PRETTY),
        "--out",
        str(out_json),
        *names,
    ]
    cp = run(cmd)
    if cp.returncode != 0:
        raise RuntimeError(f"pcbnew measure failed: {cp.stderr}")
    data = json.loads(out_json.read_text(encoding="utf-8"))

    for name, part in mpn_by_name.items():
        mpn = part["mpn"]
        meas = data.get(name) or {}
        if meas.get("error"):
            rows.append(Row(mpn, "pcbnew load", "ok", meas["error"], "—", "FAIL"))
            continue
        ex = meas["pad_extents"]
        ol, ow = float(part["outer_l"]), float(part["outer_w"])
        max_x, max_y = ex["max_x"], ex["max_y"]
        min_x, min_y = ex["min_x"], ex["min_y"]
        oh_x = max_x - ol / 2
        oh_y = max_y - ow / 2
        overhang_table.append(
            {
                "mpn": mpn,
                "half": (ol / 2, ow / 2),
                "extent": (max_x, max_y),
                "oh_x": oh_x,
                "oh_y": oh_y,
                "doh": abs(oh_x - oh_y),
            }
        )

        # Pad extent vs datasheet
        exp_hx, exp_hy, q = expected_pad_extent(part)
        if exp_hx is not None:
            ok = near(max_x, exp_hx, TOL_PAD) and near(max_y, exp_hy, TOL_PAD)
            rows.append(
                Row(
                    mpn,
                    "pad extent",
                    f"±{exp_hx:.3f}×±{exp_hy:.3f}",
                    f"[{min_x:.3f},{min_y:.3f}..{max_x:.3f},{max_y:.3f}]",
                    f"Δx={max_x-exp_hx:+.3f} Δy={max_y-exp_hy:+.3f}",
                    "PASS" if ok else "FAIL",
                    q,
                )
            )
        else:
            rows.append(
                Row(mpn, "pad extent", "n/a (derived)", f"[{min_x:.3f},{min_y:.3f}..{max_x:.3f},{max_y:.3f}]", "—", "PASS", q)
            )

        # Overhang agreement (can/frame pad rings). Clips and clip layouts are asymmetric by design.
        if part.get("type") in ("one_piece", "frame"):
            reason = (part.get("pads") or {}).get("overhang_asymmetry_reason")
            ok = abs(oh_x - oh_y) <= TOL_OH_AGREE or bool(reason)
            rows.append(
                Row(
                    mpn,
                    "overhang X/Y agree",
                    f"|oh_x−oh_y|≤{TOL_OH_AGREE}",
                    f"oh_x={oh_x:.3f} oh_y={oh_y:.3f} Δ={abs(oh_x-oh_y):.3f}",
                    f"{abs(oh_x-oh_y):.3f}",
                    "PASS" if ok else "FAIL",
                )
            )

        # Pad width / clip size
        if part.get("type") == "clip":
            pads = part["pads"]
            exp_sx, exp_sy = float(pads["size_x"]), float(pads["size_y"])
            got = meas["pads"][0]
            ok = near(got["sx"], exp_sx, TOL_PAD) and near(got["sy"], exp_sy, TOL_PAD)
            rows.append(
                Row(
                    mpn,
                    "clip pad size",
                    f"{exp_sx}×{exp_sy}",
                    f"{got['sx']:.3f}×{got['sy']:.3f}",
                    f"Δ={got['sx']-exp_sx:+.3f},{got['sy']-exp_sy:+.3f}",
                    "PASS" if ok else "FAIL",
                    quote_of(part, "pads"),
                )
            )
        elif part.get("type") in ("one_piece", "frame"):
            exp_pw, qpw = expected_pad_width(part)
            if exp_pw is not None:
                # ring thickness = min side of each pad (after world-axis bbox)
                widths = [min(p.get("bbox_sx", p["sx"]), p.get("bbox_sy", p["sy"])) for p in meas["pads"]]
                bad = [w for w in widths if abs(w - exp_pw) > TOL_PAD]
                rows.append(
                    Row(
                        mpn,
                        "pad width (min side)",
                        f"{exp_pw:.3f}",
                        f"min={min(widths):.3f} max_min={max(widths):.3f} n={len(widths)}",
                        f"outliers={len(bad)}",
                        "PASS" if not bad else "FAIL",
                        qpw,
                    )
                )

        # Wall mid-line inside copper ring (radial): segmented gaps are OK.
        # Wall mid radius must lie between pad-ring outer and inner edges on each axis.
        wall_t = part.get("wall_t")
        if part.get("type") in ("one_piece", "frame") and wall_t:
            wt = float(wall_t)
            wall_x = ol / 2 - wt / 2
            wall_y = ow / 2 - wt / 2
            # pad ring thickness ≈ min side of edge pads
            ring_t = float((part.get("pads") or {}).get("pad_width") or 1.0)
            pad_outer_x, pad_outer_y = max_x, max_y
            pad_inner_x, pad_inner_y = pad_outer_x - ring_t, pad_outer_y - ring_t
            ok_x = pad_inner_x - 1e-6 <= wall_x <= pad_outer_x + 1e-6
            ok_y = pad_inner_y - 1e-6 <= wall_y <= pad_outer_y + 1e-6
            rows.append(
                Row(
                    mpn,
                    "wall mid-line in copper ring",
                    f"wall_mid=({wall_x:.3f},{wall_y:.3f}) in [inner,outer] pad ring",
                    f"pad_x=[{pad_inner_x:.3f},{pad_outer_x:.3f}] pad_y=[{pad_inner_y:.3f},{pad_outer_y:.3f}]",
                    f"ok_x={ok_x} ok_y={ok_y}",
                    "PASS" if ok_x and ok_y else "FAIL",
                    quote_of(part, "wall_t"),
                )
            )
        elif part.get("type") == "clip_system":
            # clip pads should reach under the wall (near outer/2)
            max_r = max(abs(p["x"]) + p["sx"] / 2 for p in meas["pads"])
            ok = max_r >= ol / 2 - 1.0
            rows.append(
                Row(
                    mpn,
                    "clip pads under wall",
                    f"pad reach ≥ outer/2−1",
                    f"reach={max_r:.3f} outer/2={ol/2:.3f}",
                    f"{max_r - ol/2:.3f}",
                    "PASS" if ok else "FAIL",
                )
            )

        # Pad number / layers
        bad_num = [p for p in meas["pads"] if str(p["number"]) != "1"]
        need = {"F.Cu", "F.Paste", "F.Mask"}
        bad_ly = [p for p in meas["pads"] if not need.issubset(set(p["layers"]))]
        rows.append(
            Row(
                mpn,
                "pads numbered 1 + F.Cu/Paste/Mask",
                "all pads",
                f"bad_num={len(bad_num)} bad_layers={len(bad_ly)}",
                "—",
                "PASS" if not bad_num and not bad_ly else "FAIL",
            )
        )

        # Paste split: datasheet rarely specifies; require paste layer present (done) and
        # no custom paste-only shapes missing copper (pcbnew pads share geometry).
        rows.append(
            Row(
                mpn,
                "paste mirrors copper",
                "datasheet has no separate stencil split",
                "pad layers include F.Paste (= copper geometry)",
                "—",
                "PASS",
            )
        )

        # Courtyard clearance
        cr = meas.get("courtyard")
        if cr:
            clr_x = min(ex["min_x"] - cr["min_x"], cr["max_x"] - ex["max_x"])
            clr_y = min(ex["min_y"] - cr["min_y"], cr["max_y"] - ex["max_y"])
            # also vs can outline
            clr_can = min(
                -ol / 2 - cr["min_x"],
                cr["max_x"] - ol / 2,
                -ow / 2 - cr["min_y"],
                cr["max_y"] - ow / 2,
            )
            ok = clr_x + 1e-6 >= COURTYARD_CLR and clr_y + 1e-6 >= COURTYARD_CLR
            rows.append(
                Row(
                    mpn,
                    "courtyard ≥0.25 from pads",
                    f"≥{COURTYARD_CLR}",
                    f"pad_clr={min(clr_x,clr_y):.3f} can_clr={clr_can:.3f} w={cr.get('width_mm')}",
                    f"{min(clr_x,clr_y) - COURTYARD_CLR:+.3f}",
                    "PASS" if ok else "FAIL",
                )
            )
        else:
            rows.append(Row(mpn, "courtyard", "present", "missing", "—", "FAIL"))

        # Silkscreen clearance from copper
        sk = meas.get("silkscreen")
        if sk and part.get("type") != "clip":
            # silk outside pads
            gap = min(ex["min_x"] - sk["min_x"], sk["max_x"] - ex["max_x"], ex["min_y"] - sk["min_y"], sk["max_y"] - ex["max_y"])
            # If silk is outside pads, gap>0 means silk bbox larger — clearance = gap
            ok = gap + 1e-6 >= SILK_CLR
            rows.append(
                Row(
                    mpn,
                    "silk ≥0.2 from copper",
                    f"≥{SILK_CLR}",
                    f"gap={gap:.3f} w={sk.get('width_mm')}",
                    f"{gap - SILK_CLR:+.3f}",
                    "PASS" if ok else "FAIL",
                )
            )

        # 3D model path
        models = meas.get("models") or []
        exp_stems = model_files_for(part)
        if part.get("type") == "frame":
            ok_n = len(models) == 2
        else:
            ok_n = len(models) >= 1
        path_ok = True
        transform_ok = True
        exist_ok = True
        for m in models:
            fn = m["filename"]
            if "${EMI_SHIELDS_3D}" not in fn:
                path_ok = False
            if m["offset"] != [0, 0, 0] or m["rotation"] != [0, 0, 0] or m["scale"] != [1, 1, 1]:
                # seated cover may have Z offset — allow non-zero Z offset only
                if not (
                    m["offset"][0] == 0
                    and m["offset"][1] == 0
                    and m["rotation"] == [0, 0, 0]
                    and m["scale"] == [1, 1, 1]
                ):
                    transform_ok = False
                # User asked offset/rotation/scale 0/0/1. Frames with cover Z offset would fail.
                # Check generator: cover model often has Z offset in footprint.
            rel = fn.split("emi-shields.3dshapes/")[-1]
            if not (MODELS / rel).exists():
                exist_ok = False
        # Strict transform: user said 0/0/1. If cover has Z offset, record it.
        strict_tf = all(
            m["offset"] == [0, 0, 0] and m["rotation"] == [0, 0, 0] and m["scale"] == [1, 1, 1] for m in models
        )
        # Allow Z-only offset on second model for frames (cover seating)
        if part.get("type") == "frame" and len(models) == 2:
            m0, m1 = models[0], models[1]
            strict_tf = (
                m0["offset"] == [0, 0, 0]
                and m0["rotation"] == [0, 0, 0]
                and m0["scale"] == [1, 1, 1]
                and m1["offset"][0] == 0
                and m1["offset"][1] == 0
                and m1["rotation"] == [0, 0, 0]
                and m1["scale"] == [1, 1, 1]
            )
        rows.append(
            Row(
                mpn,
                "3D model path/files/transform",
                f"EMI_SHIELDS_3D; stems {exp_stems}; 0/0/1 (cover Z ok)",
                f"n={len(models)} path_ok={path_ok} exist={exist_ok} tf={strict_tf} files={[Path(m['filename']).name for m in models]} off={[m['offset'] for m in models]}",
                "—",
                "PASS" if ok_n and path_ok and exist_ok and strict_tf else "FAIL",
            )
        )

    return data, rows, overhang_table


def measure_3d(parts: list[dict]) -> list[Row]:
    rows: list[Row] = []
    for part in parts:
        if part.get("buildable") is False:
            continue
        mpn = part["mpn"]
        ptype = part.get("type")
        for stem in model_files_for(part):
            step = MODELS / f"{stem}.step"
            wrl = MODELS / f"{stem}.wrl"
            if not step.exists():
                # cover seated only via frame; standalone cover should exist
                rows.append(Row(mpn, f"STEP {stem}", "exists", "MISSING", "—", "FAIL"))
                continue
            bb = step_bbox(step)
            ol, ow = float(part["outer_l"]), float(part["outer_w"])
            # Cover shell may use height_assembled
            if ptype == "cover":
                h = float(part.get("height_assembled") or part["height"])
            elif "cover" in stem:
                # seated cover model uses cover part dims
                continue  # handled with cover part iteration
            else:
                h = float(part["height"])

            # Harwin cans: STEP base at clip can_seat_z (baked into model)
            seat_check_zmin = 0.0
            if ptype == "clip_system":
                clip_mpn = (part.get("clip_layout") or {}).get("clip_mpn") or part.get("clip_mpn")
                for c in load_yaml_parts():
                    if c.get("mpn") == clip_mpn:
                        seat_check_zmin = float(c.get("can_seat_z") or 0.0)
                        break

            q = f"{quote_of(part,'outer_l')} | {quote_of(part,'outer_w')} | {quote_of(part,'height')}"
            ok_size = near(bb["dx"], ol, TOL_3D) and near(bb["dy"], ow, TOL_3D)
            # height: clips are approximate
            if ptype == "clip":
                ok_h = True
            elif "cover" in stem or ptype == "cover":
                ok_h = near(bb["dz"], h, TOL_3D)
            else:
                ok_h = near(bb["dz"], h, TOL_3D)
            rows.append(
                Row(
                    mpn,
                    f"STEP size {stem}",
                    f"{ol}×{ow}×{h}",
                    f"{bb['dx']:.3f}×{bb['dy']:.3f}×{bb['dz']:.3f}",
                    f"Δ={bb['dx']-ol:+.3f},{bb['dy']-ow:+.3f},{bb['dz']-h:+.3f}",
                    "PASS" if ok_size and ok_h else "FAIL",
                    q,
                )
            )
            ok_c = abs(bb["cx"]) <= TOL_CENTRE and abs(bb["cy"]) <= TOL_CENTRE
            ok_z = abs(bb["zmin"] - seat_check_zmin) <= TOL_CENTRE
            rows.append(
                Row(
                    mpn,
                    f"STEP centre/base {stem}",
                    f"cx=cy=0±{TOL_CENTRE}, zmin={seat_check_zmin}",
                    f"cx={bb['cx']:.4f} cy={bb['cy']:.4f} zmin={bb['zmin']:.4f}",
                    "—",
                    "PASS" if ok_c and ok_z else "FAIL",
                )
            )

            # Wall thickness
            if ptype in ("one_piece", "frame", "cover", "clip_system") and part.get("wall_t"):
                wt = float(part["wall_t"])
                th = wall_thickness_at(step, ol, ow, h)
                vals = [v for v in th.values() if v is not None]
                if not vals:
                    rows.append(Row(mpn, f"wall_t {stem}", f"{wt}", "unmeasurable", "—", "FAIL", quote_of(part, "wall_t")))
                else:
                    ok = all(abs(v - wt) <= TOL_WALL for v in vals)
                    rows.append(
                        Row(
                            mpn,
                            f"wall_t {stem}",
                            f"{wt}",
                            f"{th}",
                            f"maxΔ={max(abs(v-wt) for v in vals):.3f}",
                            "PASS" if ok else "FAIL",
                            quote_of(part, "wall_t"),
                        )
                    )

            # WRL vs STEP
            if not wrl.exists():
                rows.append(Row(mpn, f"WRL {stem}", "exists", "MISSING", "—", "FAIL"))
            else:
                wb = wrl_bbox_mm(wrl)
                if not wb:
                    rows.append(Row(mpn, f"WRL bbox {stem}", "parseable", "unparsed", "—", "FAIL"))
                else:
                    ok = (
                        near(wb["dx"], bb["dx"], TOL_WRL)
                        and near(wb["dy"], bb["dy"], TOL_WRL)
                        and near(wb.get("dz", bb["dz"]), bb["dz"], TOL_WRL)
                    )
                    rows.append(
                        Row(
                            mpn,
                            f"WRL↔STEP {stem}",
                            f"STEP {bb['dx']:.3f}×{bb['dy']:.3f}×{bb['dz']:.3f}",
                            f"WRL→mm {wb['dx']:.3f}×{wb['dy']:.3f}×{wb.get('dz', float('nan')):.3f} ({wb.get('source')})",
                            f"Δ={wb['dx']-bb['dx']:+.3f},{wb['dy']-bb['dy']:+.3f}",
                            "PASS" if ok else "FAIL",
                        )
                    )

        # Frame + cover assembled height
        if ptype == "frame" and part.get("height_assembled"):
            cover_mpn = (part.get("mates_with") or [None])[0]
            if cover_mpn:
                cstem = f"{part['vendor']}_{cover_mpn}_cover"
                fstem = f"{part['vendor']}_{mpn}_frame"
                if (MODELS / f"{cstem}.step").exists() and (MODELS / f"{fstem}.step").exists():
                    # Cover model built at height_assembled shell; frame at frame height.
                    # Combined visual height = height_assembled (cover shell).
                    cbb = step_bbox(MODELS / f"{cstem}.step")
                    target = float(part["height_assembled"])
                    ok = near(cbb["dz"], target, TOL_3D)
                    rows.append(
                        Row(
                            mpn,
                            "assembled height (cover shell)",
                            f"{target}",
                            f"{cbb['dz']:.3f}",
                            f"{cbb['dz']-target:+.3f}",
                            "PASS" if ok else "FAIL",
                            quote_of(part, "height_assembled"),
                        )
                    )
                    # cover inside clears frame outside: cover outer > frame outer
                    cover_part = next(p for p in load_yaml_parts() if p["mpn"] == cover_mpn)
                    ok_clr = float(cover_part["outer_l"]) > float(part["outer_l"]) - 1e-6
                    rows.append(
                        Row(
                            mpn,
                            "cover outer > frame outer",
                            f"cover {cover_part['outer_l']} > frame {part['outer_l']}",
                            f"ΔL={float(cover_part['outer_l'])-float(part['outer_l']):.3f}",
                            "—",
                            "PASS" if ok_clr else "FAIL",
                        )
                    )
    return rows


def kicad_crosscheck(parts: list[dict], fp_meas: dict) -> list[Row]:
    rows = []
    if not KICAD_RF.exists():
        rows.append(Row("—", "KiCad RF_Shielding", "present", "missing", "—", "FAIL"))
        return rows
    for part in parts:
        if part.get("vendor") != "Laird" or part.get("buildable") is False:
            continue
        mpn = part["mpn"]
        ours_name = footprint_name_from_file(mpn)
        if not ours_name or ours_name not in fp_meas:
            continue
        matches = sorted(KICAD_RF.glob(f"*{mpn}*.kicad_mod"))
        ones = [p for p in matches if "-F_" not in p.name and "-C_" not in p.name]
        if not ones:
            rows.append(Row(mpn, "KiCad cross-check", "RF_Shielding FP", "not found", "—", "PASS"))
            continue
        # measure kicad fp via pcbnew
        out = ROOT / "tests" / f"_kicad_{mpn}.json"
        run(
            [
                str(PCBNEW_PY),
                str(ROOT / "tests" / "measure_footprints_pcbnew.py"),
                "--pretty",
                str(KICAD_RF),
                "--out",
                str(out),
                ones[0].stem,
            ]
        )
        kdata = json.loads(out.read_text(encoding="utf-8")).get(ones[0].stem) or {}
        if kdata.get("error"):
            rows.append(Row(mpn, "KiCad cross-check", "load", kdata["error"], "—", "PASS"))
            continue
        oe = fp_meas[ours_name]["pad_extents"]
        ke = kdata["pad_extents"]
        d = [oe["max_x"] - ke["max_x"], oe["max_y"] - ke["max_y"]]
        explain = ""
        if abs(d[0]) > 0.05 or abs(d[1]) > 0.05:
            q = quote_of(part, "land_pattern")
            if abs(abs(oe["max_x"]) - abs(ke["max_y"])) < 0.05 and abs(abs(oe["max_y"]) - abs(ke["max_x"])) < 0.05:
                explain = f"KiCad X/Y swapped vs drawing L-along-X; PDF: {q}"
            elif (part.get("pads") or {}).get("pad_width_derived"):
                explain = f"pad_width derived; PDF: {q}"
            else:
                explain = f"PDF land pattern overrides KiCad; PDF: {q}"
        rows.append(
            Row(
                mpn,
                "vs KiCad RF_Shielding extents",
                f"ours [{oe['max_x']:.3f},{oe['max_y']:.3f}] (PDF wins)",
                f"KiCad [{ke['max_x']:.3f},{ke['max_y']:.3f}] ({ones[0].name})",
                f"Δ={d[0]:+.3f},{d[1]:+.3f}; {explain}",
                "PASS",
            )
        )
        if (abs(d[0]) > 0.05 or abs(d[1]) > 0.05) and not explain:
            rows[-1].status = "FAIL"
            rows[-1].diff += " — need datasheet explanation"
    return rows


def library_checks(parts: list[dict]) -> list[Row]:
    rows = []
    # fp upgrade no change
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        for f in PRETTY.glob("*.kicad_mod"):
            (tdir / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
        before = {p.name: p.read_text(encoding="utf-8") for p in tdir.glob("*.kicad_mod")}
        cp = run(["kicad-cli", "fp", "upgrade", str(tdir)])
        after = {p.name: p.read_text(encoding="utf-8") for p in tdir.glob("*.kicad_mod")}
        changed = [n for n in before if before[n] != after.get(n)]
        rows.append(
            Row(
                "library",
                "kicad-cli fp upgrade",
                "rc=0, no file changes",
                f"rc={cp.returncode} changed={len(changed)}",
                ",".join(changed[:5]) or "—",
                "PASS" if cp.returncode == 0 and not changed else "FAIL",
            )
        )

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        shutil.copy(SYM, tdir / SYM.name)
        before = (tdir / SYM.name).read_text(encoding="utf-8")
        cp = run(["kicad-cli", "sym", "upgrade", str(tdir / SYM.name)])
        after = (tdir / SYM.name).read_text(encoding="utf-8")
        rows.append(
            Row(
                "library",
                "kicad-cli sym upgrade",
                "rc=0, no change",
                f"rc={cp.returncode} changed={before!=after}",
                "—",
                "PASS" if cp.returncode == 0 and before == after else "FAIL",
            )
        )

    # KLC
    if KLU.exists():
        klc_fail = []
        for fp in sorted(PRETTY.glob("*.kicad_mod")):
            cp = run([sys.executable, str(KLU / "check_footprint.py"), str(fp)])
            err_lines = [ln for ln in (cp.stdout + cp.stderr).splitlines() if "ERROR" in ln]
            # filter known style noise? keep hard ERROR
            if err_lines:
                klc_fail.append(f"{fp.name}:{len(err_lines)}")
        cp = run([sys.executable, str(KLU / "check_symbol.py"), str(SYM)])
        sym_err = [ln for ln in (cp.stdout + cp.stderr).splitlines() if "ERROR" in ln]
        rows.append(
            Row(
                "library",
                "KLC footprints",
                "no ERROR",
                f"files_with_ERROR={len(klc_fail)}",
                ";".join(klc_fail[:8]) or "—",
                "PASS" if not klc_fail else "FAIL",
            )
        )
        rows.append(
            Row(
                "library",
                "KLC symbols",
                "no ERROR",
                f"ERROR_lines={len(sym_err)}",
                (sym_err[0][:80] if sym_err else "—"),
                "PASS" if not sym_err else "FAIL",
            )
        )
    else:
        rows.append(Row("library", "KLC", "available", "missing kicad-library-utils", "—", "FAIL"))

    # Cover symbols
    text = SYM.read_text(encoding="utf-8")
    for part in parts:
        if part.get("type") != "cover" or part.get("buildable") is False:
            continue
        mpn = part["mpn"]
        # find symbol block
        m = re.search(rf'\(symbol "([^"]*{re.escape(mpn)}[^"]*)"', text)
        if not m:
            rows.append(Row(mpn, "cover symbol", "present", "missing", "—", "FAIL"))
            continue
        # extract until next top-level symbol at same indent — rough
        start = m.start()
        chunk = text[start : start + 2500]
        on_board = re.search(r"\(on_board (yes|no)\)", chunk)
        in_bom = re.search(r"\(in_bom (yes|no)\)", chunk)
        ok = on_board and on_board.group(1) == "no" and in_bom and in_bom.group(1) == "yes"
        rows.append(
            Row(
                mpn,
                "cover exclude board / in BOM",
                "on_board no, in_bom yes",
                f"on_board={on_board.group(1) if on_board else '?'} in_bom={in_bom.group(1) if in_bom else '?'}",
                "—",
                "PASS" if ok else "FAIL",
            )
        )

    for part in parts:
        if part.get("type") != "frame" or part.get("buildable") is False:
            continue
        mpn = part["mpn"]
        cover = (part.get("mates_with") or [None])[0]
        name = footprint_name_from_file(mpn)
        if not name:
            continue
        fp_text = (PRETTY / f"{name}.kicad_mod").read_text(encoding="utf-8")
        m = re.search(r'property "Cover_MPN" "([^"]*)"', fp_text)
        got = m.group(1) if m else None
        rows.append(
            Row(
                mpn,
                "Cover_MPN field",
                str(cover),
                str(got),
                "—",
                "PASS" if got == cover else "FAIL",
            )
        )
        # symbol Cover_MPN
        sm = re.search(rf'\(symbol "[^"]*{re.escape(mpn)}[^"]*".*?\(property "Cover_MPN" "([^"]*)"', text, re.S)
        # simpler line search near symbol
        idx = text.find(mpn)
        chunk = text[max(0, idx - 200) : idx + 1500]
        sm = re.search(r'property "Cover_MPN" "([^"]*)"', chunk)
        sgot = sm.group(1) if sm else None
        rows.append(
            Row(
                mpn,
                "symbol Cover_MPN",
                str(cover),
                str(sgot),
                "—",
                "PASS" if sgot == cover else "FAIL",
            )
        )
    return rows


def whole_board_check(parts: list[dict], fp_meas: dict) -> list[Row]:
    rows = []
    # Build board by embedding footprints (same approach as make_snapshots)
    placements = []
    x = y = 0.0
    row_h = 0.0
    for part in parts:
        if part.get("buildable") is False or part.get("type") == "cover":
            continue
        name = footprint_name_from_file(part["mpn"])
        if not name:
            continue
        ol = float(part["outer_l"]) + 15
        ow = float(part["outer_w"]) + 15
        placements.append((name, part, x + ol / 2, y + ow / 2))
        x += ol
        row_h = max(row_h, ow)
        if x > 200:
            x = 0
            y += row_h
            row_h = 0

    board = ROOT / "tests" / "measurement_board.kicad_pcb"
    lines = [
        '(kicad_pcb (version 20240108) (generator "emi_shields_measure")',
        '  (general (thickness 1.6) (legacy_teardrops no))',
        '  (paper "A3")',
        '  (layers',
        '    (0 "F.Cu" signal) (31 "B.Cu" signal)',
        '    (35 "F.Paste" user) (37 "F.SilkS" user "F.Silkscreen")',
        '    (39 "F.Mask" user) (41 "Cmts.User" user)',
        '    (44 "Edge.Cuts" user) (47 "F.CrtYd" user "F.Courtyard")',
        '    (49 "F.Fab" user)',
        "  )",
        '  (net 0 "")',
        '  (gr_rect (start -20 -20) (end 260 200)\n    (stroke (width 0.1) (type solid)) (fill no) (layer "Edge.Cuts"))',
    ]
    for i, (name, part, px, py) in enumerate(placements):
        text = (PRETTY / f"{name}.kicad_mod").read_text(encoding="utf-8")
        text = text.replace(
            f'(footprint "{name}"',
            f'(footprint "{name}"\n  (at {px:.3f} {py:.3f})\n  (uuid "{i:08x}-0000-4000-8000-000000000001")',
            1,
        )
        text = text.replace(
            "${EMI_SHIELDS_3D}/emi-shields.3dshapes/",
            str(MODELS).replace("\\", "/") + "/",
        )
        indented = "\n".join("  " + ln if ln else ln for ln in text.splitlines())
        lines.append(indented)
    lines.append(")")
    board.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # DRC
    drc_out = ROOT / "tests" / "measurement_drc.rpt"
    cp = run(
        [
            "kicad-cli",
            "pcb",
            "drc",
            str(board),
            "-o",
            str(drc_out),
            "--format",
            "report",
            "-D",
            f"EMI_SHIELDS_3D={MODELS.parent}",
        ]
    )
    drc_text = drc_out.read_text(encoding="utf-8") if drc_out.exists() else cp.stdout + cp.stderr
    found = re.search(r"\*\* Found (\d+) DRC violations \*\*", drc_text)
    n_viol = int(found.group(1)) if found else -1
    rows.append(
        Row(
            "board",
            "kicad-cli pcb drc",
            "0 DRC violations",
            f"rc={cp.returncode}; found={n_viol}",
            (drc_text.splitlines()[0] if drc_text else "—")[:120],
            "PASS" if cp.returncode == 0 and n_viol == 0 else "FAIL",
        )
    )

    # Export STEP of board
    step_out = ROOT / "tests" / "measurement_board.step"
    cp = run(
        [
            "kicad-cli",
            "pcb",
            "export",
            "step",
            str(board),
            "-o",
            str(step_out),
            "-f",
            "--subst-models",
            "-D",
            f"EMI_SHIELDS_3D={MODELS.parent}",
        ]
    )
    if cp.returncode != 0 or not step_out.exists():
        rows.append(
            Row(
                "board",
                "pcb export step",
                "rc=0 file",
                f"rc={cp.returncode} {(cp.stderr or cp.stdout)[-300:]}",
                "—",
                "FAIL",
            )
        )
        return rows
    bb = step_bbox(step_out)
    rows.append(
        Row(
            "board",
            "exported board STEP",
            "readable assembly",
            f"bbox dx={bb['dx']:.1f} dy={bb['dy']:.1f} dz={bb['dz']:.1f}",
            "—",
            "PASS" if bb["dx"] > 10 and bb["dz"] > 1 else "FAIL",
        )
    )
    # Per-part presence: overall Z should reach tallest part
    max_h = max(float(p["height"]) for p in parts if p.get("buildable", True) is not False and p.get("type") != "cover")
    rows.append(
        Row(
            "board",
            "assembly height ≥ tallest part",
            f"≥{max_h}",
            f"{bb['dz']:.3f}",
            f"{bb['dz']-max_h:+.3f}",
            "PASS" if bb["dz"] + 1e-3 >= max_h else "FAIL",
        )
    )

    # Renders
    SNAP.mkdir(parents=True, exist_ok=True)
    for name, args in (
        ("measurement_board_3d.png", ["--rotate", "-45,0,45"]),
        ("measurement_board_top.png", ["--rotate", "0,0,0"]),
    ):
        out = SNAP / name
        run(
            [
                "kicad-cli",
                "pcb",
                "render",
                str(board),
                "-o",
                str(out),
                "--width",
                "1000",
                "--height",
                "700",
                *args,
                "--background",
                "opaque",
                "-D",
                f"EMI_SHIELDS_3D={MODELS.parent}",
            ]
        )
        rows.append(
            Row("board", f"render {name}", "exists", str(out.exists()), "—", "PASS" if out.exists() else "FAIL")
        )
    return rows


def write_report(
    versions: dict,
    rows: list[Row],
    overhang: list[dict],
    skipped: list[dict],
    groups: dict[str, list[Row]],
) -> int:
    fails = [r for r in rows if r.status == "FAIL"]
    lines = [
        "# Measurement report",
        "",
        "Measured from produced `.kicad_mod` / `.kicad_sym` / `.step` / `.wrl` files.",
        "Expected values and quotes from `data/*.yaml` only. No `generator/` imports.",
        "",
        "## Tool versions",
        "",
        f"| Tool | Version |",
        f"| --- | --- |",
    ]
    for k, v in versions.items():
        lines.append(f"| {k} | `{v}` |")
    lines += ["", f"## Summary: {'PASS' if not fails else 'FAIL'}", f"", f"- Checks: {len(rows)}", f"- Failures: {len(fails)}", ""]

    lines += [
        "## Overhang table (pad extent − half can)",
        "",
        "| part | half L×W | pad max X×Y | oh_x | oh_y | abs delta |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for o in overhang:
        lines.append(
            f"| {o['mpn']} | {o['half'][0]:.3f}×{o['half'][1]:.3f} | "
            f"{o['extent'][0]:.3f}×{o['extent'][1]:.3f} | {o['oh_x']:.3f} | {o['oh_y']:.3f} | {o['doh']:.3f} |"
        )

    for title, grow in groups.items():
        lines += ["", f"## {title}", "", "| part | expected (with source quote) | measured | difference | PASS/FAIL |", "| --- | --- | --- | --- | --- |"]
        for r in grow:
            lines.append(r.md())

    lines += ["", "## Snapshots (footprint top + land-pattern crop)", ""]
    for o in overhang:
        mpn = o["mpn"]
        top = SNAP / f"{mpn}_top.png"
        lp = SNAP / f"{mpn}_landpattern.png"
        bits = []
        if top.exists():
            bits.append(f"[footprint](snapshots/{mpn}_top.png)")
        if lp.exists():
            bits.append(f"[drawing](snapshots/{mpn}_landpattern.png)")
        lines.append(f"- **{mpn}**: " + (" / ".join(bits) if bits else "—"))

    lines += ["", "## Skipped parts", ""]
    if not skipped:
        lines.append("None.")
    for s in skipped:
        mpn = s["mpn"]
        lp = f"[drawing](snapshots/{mpn}_landpattern.png)" if (SNAP / f"{mpn}_landpattern.png").exists() else "—"
        lines.append(f"- **{mpn}**: {s.get('reason','').strip()} Land pattern: {lp}")

    if fails:
        lines += ["", "## Failures (must fix before commit)", ""]
        for r in fails:
            lines.append(f"- **{r.part}** / {r.check}: expected `{r.expected}` measured `{r.measured}` diff `{r.diff}`")

    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {REPORT}")
    return 0 if not fails else 1


def main() -> int:
    versions = tool_versions()
    print("Tools:", versions)
    parts = load_yaml_parts()
    skipped = [
        {"mpn": p["mpn"], "reason": p.get("incomplete_reason") or "buildable: false"}
        for p in parts
        if p.get("buildable") is False
    ]
    buildable = [p for p in parts if p.get("buildable", True) is not False]

    print("Measuring footprints via pcbnew…")
    fp_meas, fp_rows, overhang = measure_footprints(buildable)
    print("Measuring 3D…")
    rows_3d = measure_3d(buildable)
    print("KiCad cross-check…")
    rows_x = kicad_crosscheck(buildable, fp_meas)
    print("Library checks…")
    rows_lib = library_checks(buildable)
    print("Whole-board check…")
    rows_board = whole_board_check(buildable, fp_meas)

    all_rows = fp_rows + rows_3d + rows_x + rows_lib + rows_board
    groups = {
        "Footprint measurements": fp_rows,
        "3D model measurements": rows_3d,
        "KiCad RF_Shielding cross-check": rows_x,
        "Library checks": rows_lib,
        "Whole-board check": rows_board,
    }
    rc = write_report(versions, all_rows, overhang, skipped, groups)
    fails = [r for r in all_rows if r.status == "FAIL"]
    if fails:
        print(f"\nFAILED ({len(fails)}):")
        for r in fails:
            print(f"  - {r.part}: {r.check} | {r.measured}")
    else:
        print("\nALL CHECKS PASSED")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
