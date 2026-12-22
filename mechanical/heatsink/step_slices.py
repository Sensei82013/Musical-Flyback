"""Slice any heatsink STEP into horizontal outlines for the voxel thermal model.

    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" step_slices.py <in.step> <out.json> [pitch_mm]

The STEP must use this project's heatsink frame (heatsink_cad.py): origin at the board centre
on the top face, +x east, +y north, +z toward the PCB.  A heatsink drawn in another CAD tool works
too, as long as it is placed in that frame.

Output: {"pitch": p, "zmin":..., "layers": [{"z": zc, "loops": [[[x, y], ...], ...]}, ...]}
one layer per voxel row, sliced at the row's mid-height; loops are filled with the even-odd rule.
FreeCADCmd passes its own arguments first, so the script takes the last 2-3 arguments.
"""
import sys, json, math, os
import FreeCAD as App
import Part

args = [a for a in sys.argv if a.lower().endswith((".step", ".stp", ".json")) or a.replace(".", "", 1).isdigit()]
src, dst = [a for a in args if a.lower().endswith((".step", ".stp"))][0], [a for a in args if a.lower().endswith(".json")][0]
nums = [a for a in args if a.replace(".", "", 1).isdigit()]
pitch = float(nums[-1]) if nums else 0.5

shape = Part.read(src)
bb = shape.BoundBox
nz = int(math.ceil((bb.ZMax - bb.ZMin) / pitch - 1e-6))
layers = []
for k in range(nz):
    zc = bb.ZMin + (k + 0.5) * pitch
    loops = []
    for w in shape.slice(App.Vector(0, 0, 1), zc):
        pts = w.discretize(Deflection=0.01)
        loops.append([[round(p.x, 4), round(p.y, 4)] for p in pts])
    layers.append({"z": round(zc, 4), "loops": loops})
with open(dst, "w") as fh:     # closed before os._exit below
    json.dump({"source": src, "pitch": pitch, "zmin": bb.ZMin, "zmax": bb.ZMax,
               "xmin": bb.XMin, "xmax": bb.XMax, "ymin": bb.YMin, "ymax": bb.YMax,
               "volume_mm3": shape.Volume, "area_mm2": shape.Area, "layers": layers}, fh)
print("sliced %s: %d layers at %.2f mm, volume %.1f cm3" % (src, nz, pitch, shape.Volume / 1e3))
sys.stdout.flush()
os._exit(0)      # stop FreeCADCmd from trying to open the remaining arguments as documents
