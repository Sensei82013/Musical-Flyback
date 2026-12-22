"""Fit check of the stand against the board's own 3D models, the heatsink and the fan.

    set HS_BOARD=<board.step from kicad-cli pcb export step --user-origin 150x100mm>
    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" stand_check.py

Everything goes into the heatsink frame (see stand_cad.py).  Prints the stand's clearance to the
heatsink, the fan and every board part (the PCB itself must be touched only at the bosses), and
writes assembly-stand.step plus a coarse mesh assembly-stand.stl for render.py.
"""
import os, sys
import FreeCAD as App
import Part, Import, MeshPart, Mesh

HERE = os.path.dirname(os.path.abspath(__file__))
HS = os.path.join(HERE, "..", "heatsink", "step")
T_INS = 0.635
V = App.Vector

doc = App.newDocument("stand")
Import.insert(os.environ["HS_BOARD"], doc.Name)
board = [o for o in doc.Objects if o.TypeId == "Part::Feature" and getattr(o, "Shape", None) is not None
         and not o.Shape.isNull() and o.Shape.Solids]
for o in board:
    o.Placement = App.Placement(V(0, 0, 5.0 + T_INS), App.Rotation()).multiply(o.Placement)

hs = Part.read(os.path.join(HS, "HS-%s.step" % os.environ.get("HS_VARIANT", "J-mid-fan")))
fan = Part.read(os.path.join(HS, "FAN-CFM-6015V-254-362.step"))
fan.rotate(V(0, 0, 0), V(0, 0, 1), 45)
fan.translate(V(0, 0, hs.BoundBox.ZMin - fan.BoundBox.ZMax))
st = Part.read(os.path.join(HERE, "stand.step"))

print("stand to heatsink: %.2f mm (overlap %.3f mm3)" % (st.distToShape(hs)[0], st.common(hs).Volume))
print("stand to fan:      %.2f mm (overlap %.3f mm3)" % (st.distToShape(fan)[0], st.common(fan).Volume))
rows = []
for o in board:
    s = o.Shape
    d = st.distToShape(s)[0]
    ov = st.common(s).Volume
    rows.append((d, o.Label, ov, s.BoundBox.XLength > 90))
for d, lab, ov, is_pcb in sorted(rows)[:12]:
    print("  %-38s %s clearance %6.3f mm  overlap %.4f mm3" % (lab[:38], "(PCB)" if is_pcb else "     ", d, ov))
print("table plane y = %.2f, heatsink lowest point y = %.2f, fan lowest y = %.2f" % (
    st.BoundBox.YMin, hs.BoundBox.YMin, fan.BoundBox.YMin))

for name, shp in (("Heatsink", hs), ("Fan", fan), ("Stand", st)):
    f = doc.addObject("Part::Feature", name)
    f.Shape = shp
Import.export([o for o in doc.Objects if o.TypeId == "Part::Feature"], os.path.join(HERE, "assembly-stand.step"))
mesh = Mesh.Mesh()
for o in doc.Objects:
    if o.TypeId == "Part::Feature" and o.Shape.Solids:
        shp = o.Shape.copy()
        mesh.addMesh(MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.3, AngularDeflection=0.6))
mesh.write(os.path.join(HERE, "assembly-stand.stl"))
print("wrote assembly-stand.step / .stl, %d triangles" % mesh.CountFacets)
sys.stdout.flush()
os._exit(0)
