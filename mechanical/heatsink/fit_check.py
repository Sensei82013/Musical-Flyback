"""Fit check: heatsink STEP against the board's own 3D models, and an assembly STEP.

    set HS_BOARD=<board.step from kicad-cli, --user-origin 150x100mm>
    set HS_VARIANT=C-radial            (default)
    set HS_INSULATOR=0.635             (mm, alumina; 0.23 for Sil-Pad 900S)
    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" fit_check.py

kicad-cli's STEP has KiCad's x east and y NORTH (it flips KiCad's y), the PCB's bottom face at
z = 0 and the top at z = 1.6, so the heatsink frame lines up after one move: top face at
z = -(5.0 + insulator).  Prints, for every board solid that reaches below the PCB, its overlap
with the heatsink (must be 0) and its clearance.  Writes step/assembly-<variant>.step.
"""
import os
import FreeCAD as App
import Part, Import

HERE = os.path.dirname(os.path.abspath(__file__))
board = os.environ["HS_BOARD"]
variant = os.environ.get("HS_VARIANT", "C-radial")
t_ins = float(os.environ.get("HS_INSULATOR", "0.635"))
z_top = -(5.0 + t_ins)

doc = App.newDocument("fit")
Import.insert(board, doc.Name)
hs = Part.read(os.path.join(HERE, "step", "HS-%s.step" % variant))
hs.translate(App.Vector(0, 0, z_top))

print("heatsink %s, top face at z = %.3f (insulator %.3f mm)" % (variant, z_top, t_ins))
worst = []
for o in doc.Objects:
    s = getattr(o, "Shape", None)
    if s is None or s.isNull() or not s.Solids or o.TypeId != "Part::Feature":
        continue
    bb = s.BoundBox
    if bb.ZMin > -0.5 or bb.XLength > 90:      # parts above the PCB, and the PCB itself
        continue
    d = hs.distToShape(s)[0]
    ov = hs.common(s).Volume
    worst.append((d, o.Label, ov, bb.ZMin))
for d, lab, ov, zmin in sorted(worst)[:25]:
    print("  %-40s lowest z %7.2f  clearance %6.3f mm  overlap %.4f mm3" % (lab[:40], zmin, d, ov))
pcb = [o for o in doc.Objects if getattr(o, "Shape", None) is not None and o.TypeId == "Part::Feature"
       and o.Shape.Solids and o.Shape.BoundBox.XLength > 90]
if pcb:
    print("  PCB bottom to heatsink: %.3f mm" % hs.distToShape(pcb[0].Shape)[0])

f = doc.addObject("Part::Feature", "Heatsink_%s" % variant.replace("-", "_"))
f.Shape = hs
out = os.path.join(HERE, "step", "assembly-%s.step" % variant)
Import.export([o for o in doc.Objects if o.TypeId == "Part::Feature" or o.TypeId == "App::Part"], out)
print("wrote", out)

# mesh of the whole assembly for make_report.py's render (git-ignored)
import MeshPart, Mesh
mesh = Mesh.Mesh()
for o in doc.Objects:
    if o.TypeId == "Part::Feature" and o.Shape.Solids:
        mesh.addMesh(MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=0.25, AngularDeflection=0.6))
mesh.write(os.path.join(HERE, "step", "assembly-%s.stl" % variant))
print("mesh: %d triangles" % mesh.CountFacets)
import sys
sys.stdout.flush()
os._exit(0)
