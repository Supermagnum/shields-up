#!/usr/bin/env python3
"""Build footprints, symbols, and 3D models from data/*.yaml."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generator.footprint import write_footprints
from generator.load_data import find_duplicate_envelopes, partition_parts
from generator.model_3d import generate_models
from generator.symbol import generate_symbol_library


def env_report() -> dict:
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "kicad_cli": None,
        "cadquery": None,
        "kicad_library_utils": None,
    }
    try:
        out = subprocess.check_output(["kicad-cli", "--version"], text=True).strip()
        report["kicad_cli"] = out
    except Exception as e:
        report["kicad_cli"] = f"error: {e}"
    try:
        import cadquery as cq

        report["cadquery"] = getattr(cq, "__version__", "unknown")
    except Exception as e:
        report["cadquery"] = f"error: {e}"

    klu = Path("/tmp/kicad-library-utils")
    if klu.exists():
        try:
            commit = subprocess.check_output(
                ["git", "-C", str(klu), "rev-parse", "HEAD"], text=True
            ).strip()
            report["kicad_library_utils"] = {
                "path": str(klu),
                "commit": commit,
                "note": "upstream archived; used for klc-check scripts",
            }
        except Exception as e:
            report["kicad_library_utils"] = f"error: {e}"
    else:
        report["kicad_library_utils"] = "not found at /tmp/kicad-library-utils"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="*", help="Build only these MPNs (must be buildable)")
    args = parser.parse_args()

    buildable, skipped = partition_parts()
    if args.only:
        want = set(args.only)
        buildable = [p for p in buildable if p["mpn"] in want]
        skipped = [p for p in skipped if p["mpn"] in want] + [
            p for p in skipped if p["mpn"] not in {x["mpn"] for x in skipped}
        ]

    print("=== EMI shields build ===")
    env = env_report()
    print(f"kicad-cli: {env['kicad_cli']}")
    print(f"CadQuery:  {env['cadquery']}")
    print(f"kicad-library-utils: {env['kicad_library_utils']}")
    print()

    print(f"Buildable: {len(buildable)}")
    for p in buildable:
        print(f"  BUILD  {p['mpn']:16} ({p.get('type')})")
    print(f"Skipped:   {len(skipped)}")
    for p in skipped:
        reason = p.get("incomplete_reason") or "buildable=false"
        print(f"  SKIP   {p['mpn']:16} — {reason}")
    print()

    dup_errs = find_duplicate_envelopes(buildable)
    if dup_errs:
        print("ERROR: duplicate outer L×W×H detected (possible copied YAML values):")
        for e in dup_errs:
            print(f"  - {e}")
        return 1

    pretty = ROOT / "emi-shields.pretty"
    sym = ROOT / "emi-shields.kicad_sym"
    models = ROOT / "3dmodels" / "emi-shields.3dshapes"
    out_meta = ROOT / "tests" / "build_meta.json"
    out_meta.parent.mkdir(parents=True, exist_ok=True)

    fp_meta = write_footprints(buildable, pretty)
    print(f"Wrote {len(fp_meta)} footprints -> {pretty}")
    # Normalize to current kicad-cli footprint format so `fp upgrade` is a no-op later
    try:
        subprocess.check_call(["kicad-cli", "fp", "upgrade", str(pretty)])
        print(f"kicad-cli fp upgrade -> {pretty}")
    except Exception as e:
        print(f"WARNING: kicad-cli fp upgrade failed: {e}")

    generate_symbol_library(buildable, sym)
    print(f"Wrote symbol library -> {sym}")
    try:
        subprocess.check_call(["kicad-cli", "sym", "upgrade", str(sym)])
        print(f"kicad-cli sym upgrade -> {sym}")
    except Exception as e:
        print(f"WARNING: kicad-cli sym upgrade failed: {e}")

    # Include covers that are buildable even without footprint
    model_parts = list(buildable)
    model_meta = generate_models(model_parts, models)
    print(f"Wrote 3D models -> {models} ({len(model_meta)} entries)")

    payload = {
        "env": env,
        "built": [p["mpn"] for p in buildable],
        "skipped": [
            {"mpn": p["mpn"], "reason": p.get("incomplete_reason") or "buildable=false"}
            for p in skipped
        ],
        "footprints": fp_meta,
        "models": model_meta,
    }
    out_meta.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {out_meta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
