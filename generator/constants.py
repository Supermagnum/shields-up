"""Shared generator constants. Change EMI_SHIELDS_3D_VAR in one place for PCM path later."""

# KiCad environment variable name referenced in footprint 3D model paths.
# Future PCM: KICAD9_3RD_PARTY/3dmodels/<identifier>/
EMI_SHIELDS_3D_VAR = "EMI_SHIELDS_3D"

# Relative library path under that variable
EMI_SHIELDS_3D_SUBDIR = "emi-shields.3dshapes"

# Footprint/symbol library table nickname (install docs + symbol Footprint LIB_IDs).
# Format: LIBRARY_NICKNAME:ENTRY_NAME  (KLC S5.1)
KICAD_LIB_NICKNAME = "EMI_Shields"


def footprint_lib_id(entry_name: str) -> str:
    """Return a KiCad LIB_ID for a footprint entry in this library."""
    if not entry_name:
        return ""
    if ":" in entry_name:
        return entry_name
    return f"{KICAD_LIB_NICKNAME}:{entry_name}"

# Footprint file format: KiCad 8-compatible (opens in KiCad 8 and 9+)
# KiCad 10 footprint/symbol format versions (fp upgrade / sym load on 10.0.x)
KICAD_FP_VERSION = 20260206
KICAD_SYM_VERSION = 20251024

# Courtyard clearance (KLC)
COURTYARD_CLEARANCE = 0.25
COURTYARD_GRID = 0.01

# Line widths
FAB_LINE_WIDTH = 0.10
SILK_LINE_WIDTH = 0.12
CRTYD_LINE_WIDTH = 0.05
SILK_PAD_CLEARANCE = 0.20

# Paste segmentation default when datasheet has no stencil note
PASTE_GAP_DEFAULT = 0.75
PASTE_SEGMENT_MAX = 3.0

# 3D appearance (tin-plated nickel-silver look)
METAL_COLOR_RGBA = (0.72, 0.72, 0.70, 1.0)

# WRL scale for KiCad (mm -> inches)
WRL_SCALE = 1.0 / 2.54
