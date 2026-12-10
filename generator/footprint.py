"""KiCad footprint (.kicad_mod) S-expression writer."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from . import constants as C
from .load_data import find_part, fmt_dim, load_all_parts


def footprint_name(part: dict[str, Any]) -> str | None:
    """Return footprint name, or None if this part has no footprint (covers)."""
    ptype = part.get("type")
    vendor = part.get("vendor", "Unknown")
    mpn = part["mpn"]
    series = part.get("series") or "Shield"

    if ptype == "cover" or part.get("footprint") is False:
        return None

    if ptype == "clip":
        return f"Shield_Clip_{vendor}_{mpn}"

    if ptype == "clip_system":
        l = fmt_dim(part["outer_l"])
        w = fmt_dim(part["outer_w"])
        return f"Shield_Clips_{vendor}_{mpn}_{l}x{w}mm"

    l = fmt_dim(part["outer_l"])
    w = fmt_dim(part["outer_w"])
    h = fmt_dim(part["height"])
    name = f"Shield_{vendor}_{series}_{mpn}_{l}x{w}x{h}mm"
    if ptype == "frame":
        name += "_Frame"
    return name


def _snap_crtyd(v: float) -> float:
    g = C.COURTYARD_GRID
    return math.ceil(v / g - 1e-12) * g if v >= 0 else math.floor(v / g + 1e-12) * g


def _rect_pts(cx: float, cy: float, sx: float, sy: float) -> list[tuple[float, float]]:
    hx, hy = sx / 2, sy / 2
    return [
        (cx - hx, cy - hy),
        (cx + hx, cy - hy),
        (cx + hx, cy + hy),
        (cx - hx, cy + hy),
    ]


def _polyline(layer: str, width: float, pts: list[tuple[float, float]], closed: bool = True) -> str:
    lines = []
    n = len(pts)
    count = n if closed else n - 1
    for i in range(count):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        lines.append(
            f'  (fp_line (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f})\n'
            f'    (stroke (width {width:.3f}) (type solid)) (layer "{layer}"))'
        )
    return "\n".join(lines)


def _pad_smd(
    num: str,
    x: float,
    y: float,
    sx: float,
    sy: float,
    layers: str | None = None,
    *,
    shape: str = "roundrect",
    rot: float | None = None,
) -> str:
    if layers is None:
        layers = '"F.Cu" "F.Paste" "F.Mask"'
    at = f"{x:.4f} {y:.4f}" if rot is None else f"{x:.4f} {y:.4f} {rot:.0f}"
    if shape == "rect":
        return (
            f'  (pad "{num}" smd rect (at {at}) (size {sx:.4f} {sy:.4f})\n'
            f"    (layers {layers}))"
        )
    return (
        f'  (pad "{num}" smd roundrect (at {at}) (size {sx:.4f} {sy:.4f})\n'
        f"    (layers {layers})\n"
        f"    (roundrect_rratio 0.25))"
    )


def _text(layer: str, text: str, x: float, y: float, size: float = 1.0, thickness: float = 0.15) -> str:
    return (
        f'  (fp_text {"reference" if text == "${REFERENCE}" else "value" if text.startswith("${") or True else "user"} '
        f'"{text}" (at {x:.4f} {y:.4f}) (layer "{layer}")\n'
        f"    (effects (font (size {size:.2f} {size:.2f}) (thickness {thickness:.2f}))))"
    )


def _property(name: str, value: str, hide: bool = True) -> str:
    """KiCad 10 footprint property: at/layer/hide as sibling atoms (not inline)."""
    hide_s = "\n    (hide yes)" if hide else ""
    return (
        f'  (property "{name}" "{value}"\n'
        f"    (at 0 0 0)\n"
        f'    (layer "F.Fab"){hide_s}\n'
        f"    (effects (font (size 1 1) (thickness 0.15))))"
    )


def _model_entries(part: dict[str, Any], names: list[str]) -> str:
    """Build 3D model path entries. Offset/rotation/scale all 0/0/1."""
    blocks = []
    for n in names:
        path = f"${{{C.EMI_SHIELDS_3D_VAR}}}/{C.EMI_SHIELDS_3D_SUBDIR}/{n}.step"
        blocks.append(
            f'  (model "{path}"\n'
            f"    (offset (xyz 0 0 0))\n"
            f"    (scale (xyz 1 1 1))\n"
            f"    (rotate (xyz 0 0 0)))"
        )
    return "\n".join(blocks)


def _continuous_ring_pads(part: dict[str, Any]) -> list[tuple[float, float, float, float]]:
    """Continuous picture-frame land (Masach PRINT-FOOT).

    Datasheet gives land *outer* L×W (often slightly inside the can outer) and
    a recommended radial pad width (typically 1.5 mm). Four overlapping side
    pads form a closed ring; all numbered 1.
    """
    pads = part.get("pads") or {}
    ol = float(part["outer_l"])
    ow = float(part["outer_w"])
    pw = float(pads["pad_width"])
    ext_l = float(pads.get("outer_extent_l") or pads.get("outer_extent") or ol)
    ext_w = float(pads.get("outer_extent_w") or pads.get("outer_extent") or ow)
    half_l = ext_l / 2.0
    half_w = ext_w / 2.0
    pad_c_y = half_w - pw / 2.0
    pad_c_x = half_l - pw / 2.0
    # Full-side pads (corners overlap — same net/number)
    return [
        (0.0, -pad_c_y, ext_l, pw),  # top
        (0.0, +pad_c_y, ext_l, pw),  # bottom
        (-pad_c_x, 0.0, pw, ext_w),  # left
        (+pad_c_x, 0.0, pw, ext_w),  # right
    ]


def _segmented_ring_pads(part: dict[str, Any]) -> list[tuple[float, float, float, float]]:
    """Return list of (x, y, size_x, size_y) for perimeter segmented pads."""
    pads = part.get("pads") or {}
    ol, ow = part["outer_l"], part["outer_w"]
    pw = float(pads.get("pad_width", 1.0))
    outer_extent = pads.get("outer_extent")
    if outer_extent is None:
        # pads sit under wall; outer of pad ring = outer + pad overhang estimate
        outer_extent = ol + pw  # square assumption when extent missing
        # For rectangular, use max; we'll place relative to each side

    # Prefer datasheet outer_extent for square cans
    half_out = float(outer_extent) / 2.0 if outer_extent else ol / 2 + pw / 2
    # Pad centreline is at half_out - pw/2 from origin along normal
    pad_c = half_out - pw / 2

    side_len = float(pads.get("side_pad_len", 7.5))
    corner_len = float(pads.get("corner_pad_len", 3.3))
    gap = float(pads.get("gap_side_to_corner", 2.9))

    # For square outline matching outer_extent
    half_body = ol / 2.0  # Fab outline uses outer_l

    # L-shaped corners as two rectangles meeting at corner
    # Side mid pads along each edge
    result: list[tuple[float, float, float, float]] = []

    # Coordinate: +X right, +Y down in KiCad (but we use Y up mathematically then KiCad Y is down —
    # KiCad footprint Y positive is down; we use standard math with Y+ down to match KiCad).
    # Place with Y+ down: top side is y = -pad_c

    def add_side_mid(axis: str, sign: float) -> None:
        if axis == "x":
            result.append((sign * pad_c, 0.0, pw, side_len))
        else:
            result.append((0.0, sign * pad_c, side_len, pw))

    def add_corner(sx: float, sy: float) -> None:
        # two pads forming L at corner (sx,sy are ±1)
        # horizontal leg along top/bottom near corner
        cx = sx * (half_out - corner_len / 2)
        cy = sy * pad_c
        result.append((cx, cy, corner_len, pw))
        # vertical leg
        cx2 = sx * pad_c
        cy2 = sy * (half_out - corner_len / 2)
        result.append((cx2, cy2, pw, corner_len))

    # Mid-side pads (4)
    add_side_mid("y", -1)  # top
    add_side_mid("y", +1)  # bottom
    add_side_mid("x", -1)  # left
    add_side_mid("x", +1)  # right

    # Corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_corner(sx, sy)

    # Validate gap roughly: from side pad end to corner pad
    # side pad extends side_len/2 from centre; corner starts at half_out - corner_len
    # unused gap var kept for documentation / future assert
    _ = gap
    _ = half_body
    return result


def _pitch_ring_pads(part: dict[str, Any]) -> list[tuple[float, float, float, float]]:
    """Pads at equal pitch along each side (Würth large one-piece style).

    When ``corner_pad_len`` is set (datasheet L-corners), each corner is two
    rectangles meeting at 90 degrees, same topology as ``_segmented_ring_pads``.
    """
    pads = part.get("pads") or {}
    pw = float(pads["pad_width"])
    plen = float(pads["pad_len"])
    n = int(pads["pads_per_side"])
    pitch = float(pads["pitch"])
    c2f = float(pads["corner_to_first_pad_centre"])
    outer = pads.get("outer_extent")
    if outer is None:
        # half = first_from_centre + corner_to_first; first = (n-1)*pitch/2
        first = (n - 1) * pitch / 2.0
        outer = 2.0 * (first + c2f)
    half_out = float(outer) / 2.0
    first = half_out - c2f
    # Symmetric positions along an edge
    if n == 1:
        xs = [0.0]
    else:
        xs = [-first + i * pitch for i in range(n)]
    pad_c = half_out - pw / 2.0
    result: list[tuple[float, float, float, float]] = []
    for x in xs:
        result.append((x, -pad_c, plen, pw))  # top
        result.append((x, +pad_c, plen, pw))  # bottom
    for y in xs:
        result.append((-pad_c, y, pw, plen))  # left
        result.append((+pad_c, y, pw, plen))  # right

    # L-shaped corners (e.g. 36907406S Recommended Land Pattern).
    # Use sharp rect pads so the outer 90° vertex is filled (roundrect notches it).
    corner_len = pads.get("corner_pad_len")
    if corner_len is not None:
        corner_len = float(corner_len)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                # horizontal leg along top/bottom
                result.append(
                    (sx * (half_out - corner_len / 2.0), sy * pad_c, corner_len, pw, "rect")
                )
                # vertical leg along left/right
                result.append(
                    (sx * pad_c, sy * (half_out - corner_len / 2.0), pw, corner_len, "rect")
                )
    return result


def _laird_pads(part: dict[str, Any]) -> list[tuple[float, float, float, float]]:
    """Build pads from Laird sales-drawing FOOTPRINT callouts.

    Convention: outer_l along X, outer_w along Y. Pad outer edge = body half + pad_overhang.
    Each corner is an L: pw×pw square + leg so total outer leg = corner_leg_*.
    Remaining edge is filled with mid_segment pads separated by gap.
    """
    pads = part.get("pads") or {}
    ol, ow = float(part["outer_l"]), float(part["outer_w"])
    pw = float(pads["pad_width"])
    oh = float(pads.get("pad_overhang", 0.40))
    gap = float(pads.get("gap", pads.get("gap_len_sides", 2.2)))
    mid = float(pads.get("mid_segment", pads.get("segment_len", 3.8)))
    corner_l = float(pads.get("corner_leg_l", pads.get("corner_leg", pads.get("corner_segment_outer", 3.3))))
    corner_w = float(pads.get("corner_leg_w", pads.get("corner_leg", pads.get("corner_segment_outer", corner_l))))

    out_l = ol / 2.0 + oh
    out_w = ow / 2.0 + oh
    pc_l = out_l - pw / 2.0  # |x| of left/right pad centres
    pc_w = out_w - pw / 2.0  # |y| of top/bottom pad centres

    result: list[tuple[float, float, float, float]] = []

    def edge_pads(axis_len_out: float, corner_leg: float) -> list[tuple[float, float]]:
        """Return (centre_along_edge, length) for non-corner-square pads on one edge half-span."""
        # Full edge from -axis_len_out to +axis_len_out
        # Corners occupy corner_leg at each end (includes pw corner square)
        leg = corner_leg - pw
        if leg < -1e-9:
            raise ValueError(f"corner_leg {corner_leg} < pad_width {pw}")
        items: list[tuple[float, float]] = []
        if leg > 1e-9:
            # leg pad immediately inward of corner square
            items.append((-axis_len_out + pw + leg / 2.0, leg))
            items.append((+axis_len_out - pw - leg / 2.0, leg))
        # Mid fill between inner ends of corner legs
        left_inner = -axis_len_out + corner_leg
        right_inner = +axis_len_out - corner_leg
        usable = right_inner - left_inner
        if usable < mid - 1e-6:
            return items
        # n mids with (n-1) gaps, plus leading/trailing gap after corner legs
        # Layout: corner | gap | mid | gap | mid | ... | gap | corner
        n = max(1, int(round((usable - gap) / (mid + gap))))
        while n > 0:
            total = n * mid + (n + 1) * gap
            if total <= usable + 1e-6:
                break
            n -= 1
        if n <= 0:
            return items
        total = n * mid + (n + 1) * gap
        start = left_inner + (usable - total) / 2.0 + gap + mid / 2.0
        for i in range(n):
            items.append((start + i * (mid + gap), mid))
        return items

    # Four corner squares
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            result.append((sx * pc_l, sy * pc_w, pw, pw))

    # Top / bottom (horizontal pads, long axis along X)
    for sy in (-1.0, 1.0):
        for pos, seglen in edge_pads(out_l, corner_l):
            result.append((pos, sy * pc_w, seglen, pw))

    # Left / right (vertical pads, long axis along Y)
    for sx in (-1.0, 1.0):
        for pos, seglen in edge_pads(out_w, corner_w):
            result.append((sx * pc_l, pos, pw, seglen))

    return result


def _clip_system_pads(part: dict[str, Any], all_parts: list[dict[str, Any]]) -> tuple[list[tuple[float, float, float, float, float]], str]:
    """Return (pads as x,y,sx,sy,rotation_deg), description note."""
    layout = part.get("clip_layout") or {}
    clip_mpn = layout.get("clip_mpn") or part.get("clip_mpn")
    clip = find_part(clip_mpn, all_parts)
    if not clip:
        raise ValueError(f"clip MPN {clip_mpn} not found for {part['mpn']}")

    cpad = clip.get("pads") or {}
    pad_sx = float(cpad["size_x"])
    pad_sy = float(cpad["size_y"])
    max_pitch = float(layout.get("max_pitch") or 20.0)
    corner_clear = layout.get("corner_clear")
    if corner_clear is None:
        corner_clear = 2.0 * pad_sx
    else:
        corner_clear = float(corner_clear)

    ol = float(part["outer_l"])
    ow = float(part["outer_w"])
    notes = []

    def centres_on_side(side_len: float) -> list[float]:
        n = max(1, math.ceil(side_len / max_pitch))
        cc = corner_clear
        # Clamp so at least one clip fits at centre
        if 2 * cc >= side_len:
            notes.append(f"corner_clear clamped for side {side_len:.2f} (requested {cc:.2f})")
            return [0.0]
        usable = side_len - 2 * cc
        if n == 1:
            return [0.0]
        # Ensure pads don't overlap corners badly
        span = usable
        if (n - 1) == 0:
            return [0.0]
        step = span / (n - 1)
        start = -side_len / 2 + cc
        return [start + i * step for i in range(n)]

    pads: list[tuple[float, float, float, float, float]] = []
    # Top (y=-ow/2): pad long axis along X, rotation 0
    for x in centres_on_side(ol):
        pads.append((x, -ow / 2, pad_sx, pad_sy, 0))
    # Bottom
    for x in centres_on_side(ol):
        pads.append((x, +ow / 2, pad_sx, pad_sy, 0))
    # Left (x=-ol/2): rotate 90 so long axis along Y
    for y in centres_on_side(ow):
        pads.append((-ol / 2, y, pad_sx, pad_sy, 90))
    # Right
    for y in centres_on_side(ow):
        pads.append((+ol / 2, y, pad_sx, pad_sy, 90))

    note = part.get("footprint_description_note") or "Clip layout derived_v1"
    if notes:
        note = note + " | " + "; ".join(notes)
    return pads, note


def pad_extents(pads: list[tuple]) -> tuple[float, float, float, float]:
    """Return (min_x, min_y, max_x, max_y) of pad rectangles."""
    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")
    for p in pads:
        if len(p) >= 5 and not isinstance(p[4], str):
            x, y, sx, sy, rot = p[0], p[1], p[2], p[3], p[4]
            if abs(float(rot)) == 90:
                sx, sy = sy, sx
        else:
            x, y, sx, sy = p[0], p[1], p[2], p[3]
        min_x = min(min_x, x - sx / 2)
        max_x = max(max_x, x + sx / 2)
        min_y = min(min_y, y - sy / 2)
        max_y = max(max_y, y + sy / 2)
    return min_x, min_y, max_x, max_y


def model_basenames(part: dict[str, Any]) -> list[str]:
    """3D model file basenames (without extension) attached to the footprint."""
    ptype = part.get("type")
    mpn = part["mpn"]
    vendor = part.get("vendor", "")
    if ptype == "cover":
        return [f"{vendor}_{mpn}_cover"]
    if ptype == "frame":
        names = [f"{vendor}_{mpn}_frame"]
        cover = part.get("cover_mpn")
        if cover:
            names.append(f"{vendor}_{cover}_cover")
        return names
    if ptype == "clip":
        return [f"{vendor}_{mpn}_clip"]
    if ptype == "clip_system":
        return [f"{vendor}_{mpn}_can"]
    return [f"{vendor}_{mpn}"]


def generate_footprint(part: dict[str, Any], all_parts: list[dict[str, Any]] | None = None) -> tuple[str, str] | None:
    """Return (filename, file_contents) or None if no footprint."""
    if all_parts is None:
        all_parts = load_all_parts()

    name = footprint_name(part)
    if name is None:
        return None

    ptype = part.get("type")
    vendor = part.get("vendor", "")
    mpn = part["mpn"]
    ol = float(part["outer_l"])
    ow = float(part["outer_w"])
    h = float(part["height"])

    pads_rect: list[tuple] = []
    desc_extra = ""

    if ptype == "clip":
        cpad = part.get("pads") or {}
        pads_rect = [(0.0, 0.0, float(cpad["size_x"]), float(cpad["size_y"]))]
        fab_l, fab_w = ol, ow
    elif ptype == "clip_system":
        pads_rot, desc_extra = _clip_system_pads(part, all_parts)
        pads_rect = pads_rot
        fab_l, fab_w = ol, ow
    elif ptype in ("one_piece", "frame"):
        pads_data = part.get("pads") or {}
        if part.get("pad_style") == "explicit" or pads_data.get("coords"):
            pads_rect = [tuple(c) for c in pads_data["coords"]]
        elif part.get("pad_style") == "laird_drawing" or part.get("vendor") == "Laird":
            # Pads from Laird PDF callouts only (not KiCad RF_Shielding)
            pads_rect = _laird_pads(part)
        elif part.get("pad_style") in ("continuous_ring", "masach_printfoot"):
            pads_rect = _continuous_ring_pads(part)
        elif part.get("pad_style") == "pitch_ring" or pads_data.get("pitch"):
            pads_rect = _pitch_ring_pads(part)
        else:
            pads_rect = _segmented_ring_pads(part)
        fab_l, fab_w = ol, ow
    else:
        raise ValueError(f"unsupported footprint type {ptype}")

    # Courtyard from pads + outline + clearance
    min_x, min_y, max_x, max_y = pad_extents(pads_rect)
    min_x = min(min_x, -fab_l / 2)
    max_x = max(max_x, fab_l / 2)
    min_y = min(min_y, -fab_w / 2)
    max_y = max(max_y, fab_w / 2)
    clr = C.COURTYARD_CLEARANCE
    c_min_x = _snap_crtyd(min_x - clr)
    c_max_x = _snap_crtyd(max_x + clr)
    c_min_y = _snap_crtyd(min_y - clr)
    c_max_y = _snap_crtyd(max_y + clr)

    # Silk outside pads
    silk_expand = C.SILK_PAD_CLEARANCE
    s_min_x = min_x - silk_expand
    s_max_x = max_x + silk_expand
    s_min_y = min_y - silk_expand
    s_max_y = max_y + silk_expand

    lines: list[str] = []
    lines.append(f'(footprint "{name}"')
    lines.append(f"  (version {C.KICAD_FP_VERSION})")
    lines.append('  (generator "emi_shields_generator")')
    lines.append('  (generator_version "0.1")')
    lines.append('  (layer "F.Cu")')
    keywords = f"shield can EMI RF {vendor}"
    if desc_extra:
        safe = " ".join(str(desc_extra).split())[:180].replace('"', "'")
        lines.append(f'  (descr "EMI/RF shield; {safe}")')
    else:
        lines.append('  (descr "EMI/RF shield can")')
    lines.append(f'  (tags "{keywords}")')

    # Reference / value first (KiCad 10 expects properties before attr)
    lines.append(
        f'  (property "Reference" "REF**"\n'
        f"    (at 0 {_fmt(c_min_y - 1.0)} 0)\n"
        f'    (layer "F.SilkS")\n'
        f"    (effects (font (size 1 1) (thickness 0.15))))"
    )
    lines.append(
        f'  (property "Value" "{name}"\n'
        f"    (at 0 {_fmt(c_max_y + 1.0)} 0)\n"
        f'    (layer "F.Fab")\n'
        f"    (effects (font (size 1 1) (thickness 0.15))))"
    )

    # Properties / fields
    src = part.get("source") or {}
    lines.append(_property("Manufacturer", vendor))
    lines.append(_property("MPN", mpn))
    lines.append(_property("Datasheet", str(src.get("url", ""))))
    lines.append(_property("Height", f"{h}mm"))
    lines.append(_property("Description", f"{vendor} {mpn} EMI shield"))
    lines.append(_property("Keywords", keywords))
    if part.get("cover_mpn"):
        lines.append(_property("Cover_MPN", str(part["cover_mpn"])))
    if part.get("land_pattern") == "derived" or part.get("clip_rule"):
        lines.append(_property("Land_Pattern", "derived"))
        lines.append(_property("Clip_Rule", str(part.get("clip_rule", "derived_v1"))))

    lines.append("  (attr smd)")
    lines.append("  (duplicate_pad_numbers_are_jumpers no)")

    # Pads (all number 1). Tuple forms:
    #   (x,y,sx,sy) | (x,y,sx,sy,rot_deg) | (x,y,sx,sy,"rect")
    for p in pads_rect:
        if len(p) == 5 and isinstance(p[4], str):
            x, y, sx, sy, shape = p
            lines.append(_pad_smd("1", x, y, sx, sy, shape=shape))
        elif len(p) == 5:
            x, y, sx, sy, rot = p
            lines.append(_pad_smd("1", x, y, sx, sy, rot=float(rot)))
        else:
            x, y, sx, sy = p
            lines.append(_pad_smd("1", x, y, sx, sy))

    # Fab outline (real can)
    fab_pts = _rect_pts(0, 0, fab_l, fab_w)
    lines.append(_polyline("F.Fab", C.FAB_LINE_WIDTH, fab_pts))

    # Silk
    silk_pts = [
        (s_min_x, s_min_y),
        (s_max_x, s_min_y),
        (s_max_x, s_max_y),
        (s_min_x, s_max_y),
    ]
    lines.append(_polyline("F.SilkS", C.SILK_LINE_WIDTH, silk_pts))

    # Courtyard
    crtyd_pts = [
        (c_min_x, c_min_y),
        (c_max_x, c_min_y),
        (c_max_x, c_max_y),
        (c_min_x, c_max_y),
    ]
    lines.append(_polyline("F.CrtYd", C.CRTYD_LINE_WIDTH, crtyd_pts))

    # Inner keepout (Cmts.User) — usable inner approx wall_t
    wall = float(part.get("wall_t") or 0.2)
    if ptype in ("one_piece", "frame", "clip_system") and wall > 0:
        inner_l = ol - 2 * wall
        inner_w = ow - 2 * wall
        if inner_l > 0 and inner_w > 0:
            lines.append(_polyline("Cmts.User", 0.05, _rect_pts(0, 0, inner_l, inner_w)))
            lines.append(
                f'  (fp_text user "inner H clear ~{h - wall:.2f}mm" (at 0 0 0) (layer "Cmts.User")\n'
                f"    (effects (font (size 0.6 0.6) (thickness 0.08))))"
            )

    # 3D models
    models = model_basenames(part)
    lines.append(_model_entries(part, models))

    lines.append("  (embedded_fonts no)")
    lines.append(")")
    return f"{name}.kicad_mod", "\n".join(lines) + "\n"


def _fmt(v: float) -> str:
    return f"{v:.4f}"


def _canonicalize_pretty_dir(pretty_dir: Path) -> None:
    """Rewrite .kicad_mod files via pcbnew so Footprint Editor displays them.

    Hand-written sexpr can load/plot via API but leave the GUI viewer blank
    on KiCad 10 unless saved in native form (uuids, property/attr order, etc.).
    """
    try:
        import pcbnew
    except ImportError:
        # Fallback: kicad-cli fp upgrade expands to the same native form
        import subprocess

        subprocess.run(
            ["kicad-cli", "fp", "upgrade", "--force", str(pretty_dir)],
            check=False,
            capture_output=True,
        )
        return

    io = pcbnew.PCB_IO_KICAD_SEXPR()
    for mod in sorted(pretty_dir.glob("*.kicad_mod")):
        fp = pcbnew.FootprintLoad(str(pretty_dir), mod.stem)
        if fp is None:
            continue
        io.FootprintSave(str(pretty_dir), fp)


def write_footprints(parts: list[dict[str, Any]], pretty_dir: Path) -> list[dict[str, Any]]:
    """Write footprints; return list of meta dicts for review/validation."""
    pretty_dir.mkdir(parents=True, exist_ok=True)
    all_parts = load_all_parts()
    metas = []
    for part in parts:
        result = generate_footprint(part, all_parts)
        if result is None:
            continue
        fname, content = result
        (pretty_dir / fname).write_text(content, encoding="utf-8")
        name = footprint_name(part)
        # recompute pads for extents
        if part.get("type") == "clip_system":
            pads, _ = _clip_system_pads(part, all_parts)
        elif part.get("type") == "clip":
            cpad = part["pads"]
            pads = [(0.0, 0.0, float(cpad["size_x"]), float(cpad["size_y"]))]
        elif part.get("pad_style") == "explicit" or (part.get("pads") or {}).get("coords"):
            pads = [tuple(c) for c in part["pads"]["coords"]]
        elif part.get("pad_style") == "laird_drawing" or part.get("vendor") == "Laird":
            pads = _laird_pads(part)
        elif part.get("pad_style") in ("continuous_ring", "masach_printfoot"):
            pads = _continuous_ring_pads(part)
        elif part.get("pad_style") == "pitch_ring" or (part.get("pads") or {}).get("pitch"):
            pads = _pitch_ring_pads(part)
        else:
            pads = _segmented_ring_pads(part)
        ex = pad_extents(pads)
        pads_meta = part.get("pads") or {}
        metas.append(
            {
                "mpn": part["mpn"],
                "footprint": name,
                "file": str(pretty_dir / fname),
                "outer_l": part["outer_l"],
                "outer_w": part["outer_w"],
                "height": part["height"],
                "pad_extents": ex,
                "pad_source": pads_meta.get("source"),
                "pad_width_derived": bool(pads_meta.get("pad_width_derived")),
                "source_page": (part.get("source") or {}).get("page"),
                "source_url": (part.get("source") or {}).get("url"),
                "models": model_basenames(part),
                "type": part.get("type"),
            }
        )
    if metas:
        _canonicalize_pretty_dir(pretty_dir)
    return metas
