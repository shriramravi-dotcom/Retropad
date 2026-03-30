# ================================
# RetroPad Top Shell — FINAL WORKING VERSION
# ================================

import os
import numpy as np
import trimesh

from build123d import *
from build123d import export_stl
from ocp_vscode import show_object, set_port

set_port(3939)

ORIGINAL_STL = "/Users/softage/Desktop/RetroPad - Top Shell.stl"
GENERATED_STL = "/Users/softage/Documents/New project/retropad_top_shell_fixed.stl"

# ── Z Levels ─────────────────────
LIP_Z = 1.6
FLOOR_Z = 3.0
BUTTON_SUPPORT_Z = 5.95
INNER_SHELF_Z = 13.4238
TOP_Z = 16.4238

# ── Outer ────────────────────────
OUTER_LIP_W, OUTER_LIP_D, OUTER_LIP_C = 135, 53, 10.42893
OUTER_SHELF_W, OUTER_SHELF_D, OUTER_SHELF_C = 133, 51, 9.42893
TOP_W, TOP_D, TOP_C = 129, 47, 8.67157

# ── Display ──────────────────────
DISPLAY_CX, DISPLAY_CY = -38.0005, 0
DISPLAY_W, DISPLAY_H, DISPLAY_R = 30, 27, 5

# ── Buttons ──────────────────────
BUTTON_R = 5.0
BUTTON_SUPPORT_R = 5.8
BUTTONS = [(28,0),(38,8.5),(48,0),(38,-8.5)]

# ── Center Guide ─────────────────
CENTER = (0, -12.5)
CENTER_OUT = 4.0
CENTER_IN = 2.6

# ── Screws ───────────────────────
SCREW_R = 2.5
HOLE_R = 1.1
SCREWS = [(52.5,12.5),(-52.5,12.5),(52.5,-12.5),(-52.5,-12.5)]

# ── Helper ───────────────────────
def chamfer_rect(w, d, c):
    hw, hd = w/2, d/2
    Polygon(
        (-hw,-hd+c),(-hw+c,-hd),(hw-c,-hd),(hw,-hd+c),
        (hw,hd-c),(hw-c,hd),(-hw+c,hd),(-hw,hd-c)
    )

# ── BUILD ────────────────────────
with BuildPart() as part:

    # OUTER
    with BuildSketch(Plane.XY.offset(LIP_Z)):
        chamfer_rect(OUTER_LIP_W, OUTER_LIP_D, OUTER_LIP_C)
    with BuildSketch(Plane.XY.offset(INNER_SHELF_Z)):
        chamfer_rect(OUTER_SHELF_W, OUTER_SHELF_D, OUTER_SHELF_C)
    loft()

    with BuildSketch(Plane.XY.offset(INNER_SHELF_Z)):
        chamfer_rect(OUTER_SHELF_W, OUTER_SHELF_D, OUTER_SHELF_C)
    with BuildSketch(Plane.XY.offset(TOP_Z)):
        chamfer_rect(TOP_W, TOP_D, TOP_C)
    loft()

    # INNER FLOOR CUT
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        chamfer_rect(128, 46, 7.5)
    extrude(amount=TOP_Z - FLOOR_Z, mode=Mode.SUBTRACT)

    # BATTERY BLOCK
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        with Locations((0, 10)):
            Rectangle(45, 22)
    extrude(amount=6)

    # CENTER WALL
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        Rectangle(3, 40)
    extrude(amount=8)

    # TOP CUTS
    with BuildSketch(Plane.XY.offset(TOP_Z)):
        with Locations((DISPLAY_CX, DISPLAY_CY)):
            RectangleRounded(DISPLAY_W, DISPLAY_H, DISPLAY_R)

        for pt in BUTTONS:
            with Locations(pt):
                Circle(BUTTON_R)

        with Locations(CENTER):
            Circle(CENTER_IN)

    extrude(amount=-4.5, mode=Mode.SUBTRACT)

    # BUTTON SUPPORTS (FIXED ROTATION)
    with BuildSketch(Plane.XY.offset(BUTTON_SUPPORT_Z)):
        for pt in BUTTONS:
            with Locations(pt):
                Circle(BUTTON_SUPPORT_R)
                Circle(BUTTON_R, mode=Mode.SUBTRACT)

                # notch cuts (fixed)
                Rectangle(3,8, mode=Mode.SUBTRACT)
                Rectangle(3,8, rotation=90, mode=Mode.SUBTRACT)

    extrude(amount=5)

    # CENTER GUIDE
    with BuildSketch(Plane.XY.offset(LIP_Z)):
        with Locations(CENTER):
            Circle(CENTER_OUT)
            Circle(CENTER_IN, mode=Mode.SUBTRACT)
    extrude(amount=INNER_SHELF_Z - LIP_Z)

    # SCREW BOSSES
    with BuildSketch(Plane.XY.offset(LIP_Z)):
        for pt in SCREWS:
            with Locations(pt):
                Circle(SCREW_R)
                Circle(HOLE_R, mode=Mode.SUBTRACT)
    extrude(amount=INNER_SHELF_Z - LIP_Z)

# ── EXPORT
model = part.part
export_stl(model, GENERATED_STL)
show_object(model)

# ── VALIDATION
def sym_diff(a, b, n=15000):
    pts = np.vstack([a.sample(n), b.sample(n)])
    return np.mean(np.logical_xor(a.contains(pts), b.contains(pts))) * 100

mesh_orig = trimesh.load(ORIGINAL_STL)
mesh_gen = trimesh.load(GENERATED_STL)

vol_orig = mesh_orig.volume
vol_gen = mesh_gen.volume

print("\nVolume:")
print(f"Original: {vol_orig:.3f}")
print(f"Generated: {vol_gen:.3f}")
print(f"Diff %: {abs(vol_orig - vol_gen)/vol_orig*100:.4f}")

print("\nSymmetric Difference:")
print(f"{sym_diff(mesh_orig, mesh_gen):.4f} %")