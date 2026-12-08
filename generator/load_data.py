"""Load and filter part YAML."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def load_all_parts() -> list[dict[str, Any]]:
    parts: list[dict[str, Any]] = []
    for path in sorted(DATA_DIR.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        for part in doc.get("parts", []):
            part = dict(part)
            part["_yaml_file"] = str(path.relative_to(ROOT))
            part.setdefault("vendor", doc.get("vendor"))
            part.setdefault("series", doc.get("series_default"))
            parts.append(part)
    return parts


def is_buildable(part: dict[str, Any]) -> bool:
    if part.get("buildable") is False:
        return False
    if part.get("incomplete_reason"):
        return False
    return True


def envelope_key(part: dict[str, Any]) -> tuple[float, float, float] | None:
    """Outer L×W×H key for duplicate detection. Covers excluded (no independent envelope check vs frame)."""
    if part.get("type") == "cover":
        return None
    try:
        return (
            round(float(part["outer_l"]), 3),
            round(float(part["outer_w"]), 3),
            round(float(part["height"]), 3),
        )
    except (KeyError, TypeError, ValueError):
        return None


def find_duplicate_envelopes(
    parts: list[dict[str, Any]],
) -> list[str]:
    """Return error strings for identical L×W×H without mutual envelope_peers acknowledgment."""
    by_key: dict[tuple[float, float, float], list[dict[str, Any]]] = {}
    for p in parts:
        key = envelope_key(p)
        if key is None:
            continue
        by_key.setdefault(key, []).append(p)
    errs: list[str] = []
    for key, group in sorted(by_key.items()):
        if len(group) < 2:
            continue
        mpns = {p["mpn"] for p in group}
        for p in group:
            peers = set(p.get("envelope_peers") or [])
            others = mpns - {p["mpn"]}
            if not others.issubset(peers):
                missing = others - peers
                errs.append(
                    f"Identical L×W×H {key[0]}×{key[1]}×{key[2]} mm: "
                    f"{p['mpn']} vs {sorted(missing)} — set envelope_peers on both "
                    f"after verifying each from its own datasheet (copy-paste guard)"
                )
    return errs


def partition_parts(
    parts: list[dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if parts is None:
        parts = load_all_parts()
    buildable = [p for p in parts if is_buildable(p)]
    skipped = [p for p in parts if not is_buildable(p)]
    return buildable, skipped


def find_part(mpn: str, parts: list[dict[str, Any]] | None = None) -> dict[str, Any] | None:
    if parts is None:
        parts = load_all_parts()
    for p in parts:
        if p.get("mpn") == mpn:
            return p
    return None


def fmt_dim(v: float) -> str:
    """Format mm for footprint names: strip trailing zeros."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s
