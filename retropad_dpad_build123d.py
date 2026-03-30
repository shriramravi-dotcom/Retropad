# ================================
# RetroPad D-Pad — FINAL STABLE VERSION
# ================================

import os
import numpy as np
import trimesh

from build123d import *
from build123d import export_stl
from ocp_vscode import set_port, show_object

set_port(3939)

# ── FILE PATHS ─────────────────────────────────────────
ORIGINAL_STL = "/Users/softage/Desktop/RetroPad - D-Pad.stl"
GENERATED_STL = "/Users/softage/Documents/New project/retropad_dpad_build123d.stl"

# ── Dimensions ─────────────────────────────────────────
# Reverse-engineered from the source STL.
#
# Normalized source extents:
# - overall width  = 32.0575 mm
# - overall depth  = 28.4150 mm
# - overall height = 15.4738 mm
#
# Rebuilt as four analytic stages:
# 1. lower cross stem
# 2. elliptical collar
# 3. upper cross body
# 4. top inset loft

VERTICAL_ARM_W = 10.0
VERTICAL_ARM_L = 26.4
HORIZONTAL_ARM_W = 29.3988
HORIZONTAL_ARM_T = 9.4212

ELLIPSE_RX = 16.02877
ELLIPSE_RY = 14.20748

LOWER_H = 2.0
MIDDLE_H = 4.4738
UPPER_H = 8.0
CHAMFER_H = 1.0
TOP_INSET = 1.0

TOTAL_H = LOWER_H + MIDDLE_H + UPPER_H + CHAMFER_H


def add_cross(
    vertical_w: float = VERTICAL_ARM_W,
    vertical_l: float = VERTICAL_ARM_L,
    horizontal_w: float = HORIZONTAL_ARM_W,
    horizontal_t: float = HORIZONTAL_ARM_T,
) -> None:
    Rectangle(vertical_w, vertical_l)
    Rectangle(horizontal_w, horizontal_t, mode=Mode.ADD)


# ── Build ──────────────────────────────────────────────
with BuildPart() as dpad_part:
    with BuildSketch(Plane.XY):
        add_cross()
    extrude(amount=LOWER_H)

    with BuildSketch(Plane.XY.offset(LOWER_H)):
        Ellipse(ELLIPSE_RX, ELLIPSE_RY)
    extrude(amount=MIDDLE_H, mode=Mode.ADD)

    with BuildSketch(Plane.XY.offset(LOWER_H + MIDDLE_H)):
        add_cross()
    extrude(amount=UPPER_H, mode=Mode.ADD)

    with BuildSketch(Plane.XY.offset(LOWER_H + MIDDLE_H + UPPER_H)):
        add_cross()
    with BuildSketch(Plane.XY.offset(TOTAL_H)):
        add_cross(
            vertical_w=VERTICAL_ARM_W - 2 * TOP_INSET,
            vertical_l=VERTICAL_ARM_L - 2 * TOP_INSET,
            horizontal_w=HORIZONTAL_ARM_W - 2 * TOP_INSET,
            horizontal_t=HORIZONTAL_ARM_T - 2 * TOP_INSET,
        )
    loft(mode=Mode.ADD)

dpad = dpad_part.part

# ── VIEW ───────────────────────────────────────────────
show_object(dpad, name="RetroPad_DPad")

# ── EXPORT ─────────────────────────────────────────────
export_stl(dpad, GENERATED_STL)

if not os.path.exists(GENERATED_STL):
    raise RuntimeError("STL export failed!")

print(f"\nExported: {GENERATED_STL}")

# ── VALIDATION ─────────────────────────────────────────
print("\nRunning validation...")

mesh_orig = trimesh.load(ORIGINAL_STL, process=True)
mesh_gen = trimesh.load(GENERATED_STL, process=True)

# Volume
vol_orig = mesh_orig.volume
vol_gen = mesh_gen.volume

vol_diff = abs(vol_orig - vol_gen)
rel_diff = (vol_diff / vol_orig) * 100 if vol_orig else 0.0

print("\nVolume:")
print(f"  Original : {vol_orig:.6f}")
print(f"  Generated: {vol_gen:.6f}")
print(f"  Diff     : {vol_diff:.6f} ({rel_diff:.6f} %)")

# Symmetric difference
print("\nSymmetric Difference:")

points = np.vstack((mesh_orig.sample(50000), mesh_gen.sample(50000)))

inside_orig = mesh_orig.contains(points)
inside_gen = mesh_gen.contains(points)

mismatch = np.logical_xor(inside_orig, inside_gen)
sym_diff = np.sum(mismatch) / len(points) * 100

print(f"  Difference: {sym_diff:.6f} %")

# ── FINAL RESULT ───────────────────────────────────────
print("\nRESULT:")

if rel_diff < 0.05 and sym_diff < 1:
    print("HIGH ACCURACY MATCH")
else:
    print("Needs refinement")
