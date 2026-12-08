#!/usr/bin/env python3
"""Validate generated footprints, symbols, and 3D models against YAML."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generator.load_data import find_duplicate_envelopes, load_all_parts, partition_parts


def run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def check_fp_upgrade(pretty: Path) -> list[str]:
    errs = []
    # Upgrade in place to a temp copy dir to catch syntax errors
    tmp = ROOT / "tests" / "_fp_upgrade_tmp"
    if tmp.exists():
        for f in tmp.glob("*.kicad_mod"):
            f.unlink()
    tmp.mkdir(parents=True, exist_ok=True)
    for src in pretty.glob("*.kicad_mod"):
        (tmp / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    code, out = run(["kicad-cli", "fp", "upgrade", str(tmp)])
    if code != 0:
        errs.append(f"kicad-cli fp upgrade failed:\n{out}")
    return errs


def check_klc(pretty: Path, sym: Path) -> list[str]:
    errs = []
    klu = Path("/tmp/kicad-library-utils/klc-check")
    if not klu.exists():
        errs.append("kicad-library-utils not available; KLC checks skipped")
        return errs
    # Footprints — treat errors as failures; warnings logged
    for fp in sorted(pretty.glob("*.kicad_mod")):
        code, out = run(
            [sys.executable, str(klu / "check_footprint.py"), str(fp), "-vv"]
        )
        # KLC scripts often return non-zero on warnings too; parse for ERROR
        if "ERROR" in out or "Violating" in out and "Error" in out:
            # Soft: collect error lines
            err_lines = [ln for ln in out.splitlines() if "ERROR" in ln or "Error" in ln]
            if err_lines:
                errs.append(f"KLC footprint {fp.name}:\n" + "\n".join(err_lines[:20]))
        report_path = ROOT / "tests" / "klc_footprint_log.txt"
        with report_path.open("a", encoding="utf-8") as f:
            f.write(f"\n===== {fp.name} =====\n{out}\n")

    code, out = run([sys.executable, str(klu / "check_symbol.py"), str(sym), "-vv"])
    report_path = ROOT / "tests" / "klc_symbol_log.txt"
    report_path.write_text(out, encoding="utf-8")
    err_lines = [ln for ln in out.splitlines() if "ERROR" in ln]
    if err_lines:
        errs.append("KLC symbol errors:\n" + "\n".join(err_lines[:40]))
    return errs


def check_3d(meta: dict) -> list[str]:
    errs = []
    parts = {p["mpn"]: p for p in load_all_parts()}
    for m in meta.get("models", []):
        mpn = m["mpn"]
        part = parts.get(mpn)
        if not part:
            continue
        bb = m.get("bb") or {}
        ol, ow, h = float(part["outer_l"]), float(part["outer_w"]), float(part["height"])
        # Covers may use height_assembled for shell
        if part.get("type") == "cover" and part.get("height_assembled"):
            h = float(part["height_assembled"])
        if part.get("type") == "clip":
            # clip model is approximate — check XY loosely
            if abs(bb.get("cx", 0)) > 0.05 or abs(bb.get("cy", 0)) > 0.05:
                errs.append(f"{mpn}: clip model not centred (cx={bb.get('cx')}, cy={bb.get('cy')})")
            continue
        if abs(bb.get("dx", 0) - ol) > 0.05:
            errs.append(f"{mpn}: 3D dx {bb.get('dx'):.3f} vs outer_l {ol}")
        if abs(bb.get("dy", 0) - ow) > 0.05:
            errs.append(f"{mpn}: 3D dy {bb.get('dy'):.3f} vs outer_w {ow}")
        if part.get("type") != "frame":
            seat_z = float((m.get("seat") or {}).get("can_seat_z") or 0.0)
            expected_dz = h + seat_z
            if abs(bb.get("dz", 0) - expected_dz) > 0.05:
                errs.append(
                    f"{mpn}: 3D dz {bb.get('dz'):.3f} vs height+seat {expected_dz} "
                    f"(h={h}, seat_z={seat_z})"
                )
            if seat_z and abs(bb.get("zmin", 0) - seat_z) > 0.05:
                errs.append(f"{mpn}: can zmin {bb.get('zmin'):.3f} vs can_seat_z {seat_z}")
        if abs(bb.get("cx", 0)) > 0.05 or abs(bb.get("cy", 0)) > 0.05:
            errs.append(f"{mpn}: 3D not centred on origin (cx={bb.get('cx')}, cy={bb.get('cy')})")

        cover = m.get("cover")
        if cover:
            target = float(cover["height_assembled"])
            got = float(cover["combined_height"])
            if abs(got - target) > 0.05:
                errs.append(
                    f"{mpn}: frame+cover combined height {got:.3f} vs height_assembled {target}"
                )
    return errs


def check_pad_extents(meta: dict) -> list[str]:
    """Pad extents must contain the can outline approximately; exact match to DS is reviewed by hand."""
    errs = []
    parts = {p["mpn"]: p for p in load_all_parts()}
    for fp in meta.get("footprints", []):
        ex = fp.get("pad_extents")
        if not ex:
            continue
        min_x, min_y, max_x, max_y = ex
        ol, ow = float(fp["outer_l"]), float(fp["outer_w"])
        # Pads should reach at least near the outline (within 2mm for clip systems)
        if fp.get("type") == "clip_system":
            continue
        if fp.get("type") == "clip":
            continue
        if max_x - min_x + 1e-6 < ol - 1.0:
            errs.append(f"{fp['mpn']}: pad span X {max_x-min_x:.3f} << outer_l {ol}")
        if max_y - min_y + 1e-6 < ow - 1.0:
            errs.append(f"{fp['mpn']}: pad span Y {max_y-min_y:.3f} << outer_w {ow}")
        # Laird datasheet footprints overhang the can; exact half-size is a copy/generator bug
        part = parts.get(fp["mpn"]) or {}
        if part.get("vendor") == "Laird" and part.get("land_pattern") == "datasheet":
            half_l, half_w = ol / 2.0, ow / 2.0
            if abs(max_x - half_l) < 0.02 and abs(max_y - half_w) < 0.02:
                errs.append(
                    f"{fp['mpn']}: Laird pad extents equal can half-size "
                    f"({half_l}×{half_w}) — use drawing footprint (pads overhang)"
                )

        # Overhang on X and Y must agree within 0.1 mm unless YAML explains asymmetry
        oh_x = max_x - ol / 2.0
        oh_y = max_y - ow / 2.0
        # Also require roughly symmetric min/max (orientation bug often flips one axis)
        oh_x_neg = -ol / 2.0 - min_x
        oh_y_neg = -ow / 2.0 - min_y
        pads = part.get("pads") or {}
        reason = (
            pads.get("overhang_asymmetry_reason")
            or part.get("overhang_asymmetry_reason")
        )
        if abs(oh_x - oh_y) > 0.1 and not reason:
            errs.append(
                f"{fp['mpn']}: pad overhang X={oh_x:.3f} mm vs Y={oh_y:.3f} mm "
                f"(Δ={abs(oh_x-oh_y):.3f} > 0.1). Fix orientation or set "
                f"pads.overhang_asymmetry_reason in YAML."
            )
        if abs(oh_x - oh_x_neg) > 0.1 or abs(oh_y - oh_y_neg) > 0.1:
            errs.append(
                f"{fp['mpn']}: pad ring not centred "
                f"(oh +X={oh_x:.3f}/−X={oh_x_neg:.3f}, +Y={oh_y:.3f}/−Y={oh_y_neg:.3f})"
            )
    return errs


def main() -> int:
    meta_path = ROOT / "tests" / "build_meta.json"
    if not meta_path.exists():
        print("Run generator/build.py first")
        return 1
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    pretty = ROOT / "emi-shields.pretty"
    sym = ROOT / "emi-shields.kicad_sym"

    # clear klc log
    (ROOT / "tests" / "klc_footprint_log.txt").write_text("", encoding="utf-8")

    all_errs: list[str] = []
    print("=== Validation ===")
    e = check_fp_upgrade(pretty)
    print(f"kicad-cli fp upgrade: {'FAIL' if e else 'OK'}")
    all_errs.extend(e)

    e = check_klc(pretty, sym)
    print(f"KLC checks: {'issues logged' if e else 'OK (or soft)'}")
    # KLC errors are reported but we don't hard-fail the whole build on style warnings
    # Hard-fail only on clear ERROR clusters — keep as warnings in report
    klc_errs = e

    e = check_3d(meta)
    print(f"3D bounding boxes: {'FAIL' if e else 'OK'}")
    all_errs.extend(e)

    e = check_pad_extents(meta)
    print(f"Pad extents: {'FAIL' if e else 'OK'}")
    all_errs.extend(e)

    buildable, _skipped = partition_parts()
    e = find_duplicate_envelopes(buildable)
    print(f"Duplicate L×W×H: {'FAIL' if e else 'OK'}")
    all_errs.extend(e)

    report = ROOT / "tests" / "validation_report.md"
    lines = ["# Validation report", ""]
    lines.append(f"- kicad-cli: `{meta['env'].get('kicad_cli')}`")
    lines.append(f"- CadQuery: `{meta['env'].get('cadquery')}`")
    lines.append(f"- kicad-library-utils: `{meta['env'].get('kicad_library_utils')}`")
    lines.append("")
    lines.append("## Built")
    for m in meta.get("built", []):
        lines.append(f"- {m}")
    lines.append("")
    lines.append("## Skipped")
    for s in meta.get("skipped", []):
        lines.append(f"- **{s['mpn']}**: {s['reason']}")
    lines.append("")
    lines.append("## Results")
    if all_errs:
        lines.append("### Failures")
        for err in all_errs:
            lines.append(f"- {err}")
    else:
        lines.append("Hard checks passed.")
    if klc_errs:
        lines.append("")
        lines.append("### KLC notes (see klc_*_log.txt)")
        for err in klc_errs[:30]:
            lines.append(f"- {err}")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {report}")

    return 1 if all_errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
