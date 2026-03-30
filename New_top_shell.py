# ================================
# STL DISPLAY (CORRECT FINAL APPROACH)
# ================================

from build123d import *
from ocp_vscode import show_object, set_port

set_port(3939)

# ================================
# FILE PATH
# ================================

STL_PATH = "/Users/softage/Desktop/RetroPad - Top Shell.stl"

# ================================
# IMPORT STL
# ================================

stl_part = import_stl(STL_PATH)

# ================================
# SHOW AS SHADED SOLID
# ================================

show_object(
    stl_part,
    name="RetroPad Top Shell",
    options={"alpha": 1.0}   # fully solid appearance
)