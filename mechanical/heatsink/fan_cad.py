"""Simplified STEP of the Same Sky CFM-6015V-254-362 fan (24 V, 60 x 60 x 15 mm), drawn from the
CFM-60V datasheet's mechanical drawing (sameskydevices.com/product/resource/cfm-60v.pdf, p. 11).
Same Sky's own STEP sits behind their CAD Model Terms; download it yourself to replace this one
(same frame: centred on the axis, intake face at z = 0, exhaust face at z = 15).

    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" fan_cad.py   -> step/FAN-CFM-6015V-254-362.step

From the datasheet: frame 60 +-0.5 square, 15 +0.5/-0 deep, 8 x Ø4.3 +-0.3 holes on a 50 +-0.3
square (front and rear flange), M4 pan-head machine screws (3-4 kgf-cm) or M5 self-tapping,
leads 290 +-10 mm UL1007 26 AWG, red +Vin, black -Vin (this part number has no signal wires).
Drawn approximately, not from the drawing: flange thickness 3 mm, venturi bore Ø57, hub Ø30,
seven blades, four struts on the exhaust side (most axial fans blow toward their strut side;
check the arrows moulded on the frame).
"""
import math, os
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
V = App.Vector
S, D, HOLE, PITCH, FLANGE, BORE, HUB = 60.0, 15.0, 4.3, 50.0, 3.0, 57.0, 30.0


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(x, y, z0, z1, d):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def fan():
    frame = box(-S / 2, -S / 2, 0, S / 2, S / 2, D)
    vert = [e for e in frame.Edges if abs(e.BoundBox.ZLength - D) < 1e-6]
    frame = frame.makeFillet(3.0, vert)
    frame = frame.cut(cyl(0, 0, -1, D + 1, BORE))
    # corners: two flanges FLANGE thick with the screw holes, open between them
    c = PITCH / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            pocket = box(sx * c - 4.5, sy * c - 4.5, FLANGE, sx * c + 4.5, sy * c + 4.5, D - FLANGE)
            pocket = pocket.common(box(-S / 2 + 0.01, -S / 2 + 0.01, 0, S / 2 - 0.01, S / 2 - 0.01, D))
            frame = frame.cut(pocket)
            frame = frame.cut(cyl(sx * c, sy * c, -1, D + 1, HOLE))
    hub = cyl(0, 0, 1.0, D, HUB)
    parts = [frame, hub]
    for k in range(4):                                  # struts on the exhaust face
        st = box(HUB / 2 - 1, -1.0, D - 2.5, BORE / 2 + 1, 1.0, D)
        st.rotate(V(0, 0, 0), V(0, 0, 1), 45 + 90 * k)
        parts.append(st)
    for k in range(7):                                  # blades, 30 deg pitch
        bl = box(HUB / 2 - 1, -0.6, 2.0, BORE / 2 - 0.8, 0.6, D - 3.5)
        bl.rotate(V(0, 0, (D - 1.5) / 2), V(1, 0, 0), 30)
        bl = bl.common(cyl(0, 0, 1.5, D - 3.0, BORE - 1.6))
        bl.rotate(V(0, 0, 0), V(0, 0, 1), k * 360.0 / 7)
        parts.append(bl)
    out = parts[0]
    for p in parts[1:]:
        out = out.fuse(p)
    return out.removeSplitter()


if __name__ in ("__main__", "fan_cad"):
    import sys
    s = fan()
    path = os.path.join(HERE, "step", "FAN-CFM-6015V-254-362.step")
    s.exportStep(path)
    bb = s.BoundBox
    print("fan valid=%s solids=%d  %.1f x %.1f x %.1f mm  volume %.1f cm3 -> %s" % (
        s.isValid(), len(s.Solids), bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1e3, path))
    sys.stdout.flush()
    os._exit(0)
