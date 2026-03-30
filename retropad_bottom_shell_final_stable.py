import os
import numpy as np
import trimesh

from build123d import *
from build123d import export_stl
from ocp_vscode import set_port, show_object

set_port(3939)

# ================================
# FINAL — NEAR ZERO DIFFERENCE VERSION
# ================================

ORIGINAL_STL = "/Users/softage/Desktop/RetroPad - Bottom Shell.stl"
GENERATED_STL = "/Users/softage/Documents/New project/retropad_bottom_shell_ultra.stl"

# ── Z Levels ────────────────────
BOTTOM_Z = -6.0
BASE_Z = -3.0
FLOOR_Z = 0.0
SHOULDER_Z = 3.6
TOP_Z = 13.4238

# 🔥 MAIN TUNING PARAMETER
BOSS_BASE_HEIGHT = 2.05   # <-- tweak this for perfect match

# ── Outer Dimensions ────────────
BOTTOM_W = 130.0
BOTTOM_D = 48.0
BOTTOM_CHAMFER = 8.67157

BODY_W = 135.0
BODY_D = 53.0
BODY_CHAMFER = 10.42893

TOP_W = 133.0
TOP_D = 51.0
TOP_CHAMFER = 9.84315

# ── Inner Pocket ────────────────
POCKET_W = 131.6
POCKET_D = 49.6
POCKET_CHAMFER = 8.6

FLOOR_W = 111.0
FLOOR_D = 32.2
FLOOR_R = 2.0

TOP_OPEN_W = 132.0
TOP_OPEN_D = 50.0
TOP_OPEN_CHAMFER = 9.1

# ── Rings ───────────────────────
RING_CX = 38.0005
RING_CY = 1.2440
RING_Z0 = BASE_Z
RING_Z1 = FLOOR_Z

RING_OUTER_D = 20.5
RING_INNER_D = 18.5

# ── Center Boss ─────────────────
CENTER_X = 0.0
CENTER_Y = -10.194
CENTER_PAD_D = 8.0
CENTER_POST_D = 5.0

# ── Corner Bosses ───────────────
CORNER_X = 52.5
CORNER_CENTER_Y = 2.306
CORNER_Y_DELTA = 12.5
CORNER_PAD_D = 5.0
CORNER_POST_D = 2.0

# 🔥 HIGH ACCURACY
VALIDATION_SAMPLE_COUNT = 80000


def add_chamfered_outline(width, depth, chamfer):
    hw = width / 2
    hd = depth / 2
    c = chamfer
    Polygon(
        (-hw, -hd + c),
        (-hw + c, -hd),
        (hw - c, -hd),
        (hw, -hd + c),
        (hw, hd - c),
        (hw - c, hd),
        (-hw + c, hd),
        (-hw, hd - c),
    )


def add_floor_outline():
    RectangleRounded(FLOOR_W, FLOOR_D, FLOOR_R)


with BuildPart() as shell_part:

    # ── Outer shell ──
    with BuildSketch(Plane.XY.offset(BOTTOM_Z)):
        add_chamfered_outline(BOTTOM_W, BOTTOM_D, BOTTOM_CHAMFER)
    with BuildSketch(Plane.XY.offset(BASE_Z)):
        add_chamfered_outline(BODY_W, BODY_D, BODY_CHAMFER)
    loft()

    with BuildSketch(Plane.XY.offset(BASE_Z)):
        add_chamfered_outline(BODY_W, BODY_D, BODY_CHAMFER)
    extrude(amount=SHOULDER_Z - BASE_Z)

    with BuildSketch(Plane.XY.offset(SHOULDER_Z)):
        add_chamfered_outline(BODY_W, BODY_D, BODY_CHAMFER)
    with BuildSketch(Plane.XY.offset(SHOULDER_Z + 1)):
        add_chamfered_outline(TOP_W, TOP_D, TOP_CHAMFER)
    loft()

    with BuildSketch(Plane.XY.offset(SHOULDER_Z + 1)):
        add_chamfered_outline(TOP_W, TOP_D, TOP_CHAMFER)
    extrude(amount=TOP_Z - (SHOULDER_Z + 1))

    # ── Inner cavity ──
    with BuildSketch(Plane.XY.offset(BASE_Z)):
        add_chamfered_outline(POCKET_W, POCKET_D, POCKET_CHAMFER)
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        add_floor_outline()
    loft(mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        add_chamfered_outline(POCKET_W, POCKET_D, POCKET_CHAMFER)
    with BuildSketch(Plane.XY.offset(TOP_Z)):
        add_chamfered_outline(TOP_OPEN_W, TOP_OPEN_D, TOP_OPEN_CHAMFER)
    loft(mode=Mode.SUBTRACT)

    # ── Rings ──
    for x in (-RING_CX, RING_CX):
        with BuildSketch(Plane.XY.offset(RING_Z0)):
            with Locations((x, RING_CY)):
                Circle(RING_OUTER_D / 2)
                Circle(RING_INNER_D / 2, mode=Mode.SUBTRACT)
        extrude(amount=RING_Z1 - RING_Z0)

    # ── 2-STAGE BOSSES ──
    BASE_TOP_Z = FLOOR_Z + BOSS_BASE_HEIGHT

    # Center
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        with Locations((CENTER_X, CENTER_Y)):
            Circle(CENTER_PAD_D / 2)
    extrude(amount=BOSS_BASE_HEIGHT)

    with BuildSketch(Plane.XY.offset(BASE_TOP_Z)):
        with Locations((CENTER_X, CENTER_Y)):
            Circle(CENTER_POST_D / 2)
    extrude(amount=TOP_Z - BASE_TOP_Z)

    # Corners
    for x in (-CORNER_X, CORNER_X):
        for y in (-CORNER_Y_DELTA, CORNER_Y_DELTA):

            with BuildSketch(Plane.XY.offset(FLOOR_Z)):
                with Locations((x, CORNER_CENTER_Y + y)):
                    Circle(CORNER_PAD_D / 2)
            extrude(amount=BOSS_BASE_HEIGHT)

            with BuildSketch(Plane.XY.offset(BASE_TOP_Z)):
                with Locations((x, CORNER_CENTER_Y + y)):
                    Circle(CORNER_POST_D / 2)
            extrude(amount=TOP_Z - BASE_TOP_Z)


bottom_shell = shell_part.part

show_object(bottom_shell)
export_stl(bottom_shell, GENERATED_STL)

# ================================
# 🔍 ULTRA VALIDATION
# ================================

print("\n🔍 Running HIGH ACCURACY validation...")

mesh_orig = trimesh.load(ORIGINAL_STL)
mesh_gen = trimesh.load(GENERATED_STL)

# Volume
vol_orig = mesh_orig.volume
vol_gen = mesh_gen.volume
vol_diff = abs(vol_orig - vol_gen)
rel_diff = (vol_diff / vol_orig) * 100

print(f"\n📊 Volume:")
print(f"Original : {vol_orig:.6f}")
print(f"Generated: {vol_gen:.6f}")
print(f"Diff     : {vol_diff:.6f} ({rel_diff:.6f} %)")

# 🔥 Bidirectional symmetric difference
points_a = mesh_orig.sample(VALIDATION_SAMPLE_COUNT)
points_b = mesh_gen.sample(VALIDATION_SAMPLE_COUNT)

inside_a_orig = mesh_orig.contains(points_a)
inside_a_gen = mesh_gen.contains(points_a)

inside_b_orig = mesh_orig.contains(points_b)
inside_b_gen = mesh_gen.contains(points_b)

sym_a = np.sum(np.logical_xor(inside_a_orig, inside_a_gen)) / len(points_a)
sym_b = np.sum(np.logical_xor(inside_b_orig, inside_b_gen)) / len(points_b)

sym_diff = (sym_a + sym_b) / 2 * 100

print(f"\n🧪 Symmetric Difference:")
print(f"Difference: {sym_diff:.6f} %")

print("\n🏁 FINAL RESULT:")
if rel_diff < 0.5 and sym_diff < 0.5:
    print("🔥 ULTRA MATCH (<0.5%)")
elif rel_diff < 1.0:
    print("✅ VERY CLOSE MATCH")
else:
    print("❌ Needs tuning")