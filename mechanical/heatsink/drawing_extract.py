"""Cuts a heatsink STEP into the outlines a 2D drawing needs -> drawing/<variant>-views.json.

    set HS_VARIANT=J-mid-fan          (default)
    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" drawing_extract.py

Views (CAD frame of heatsink_cad.py: x east, y north, top face z = 0):
  top     slice at z = -1          (base plate: the 7 holes from the top)
  bottom  slice 1 mm above the fin tips (fins, bosses, fan holes from below)
  A-A     section at y = 0         (fan holes)
  B-B     section at x = Q1/Q2 x   (FET holes)
  C-C     section at y = M4 north row (standoff holes)
make_drawing.py turns the JSON into the PDF.
"""
import json, os
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
variant = os.environ.get("HS_VARIANT", "J-mid-fan")
shape = Part.read(os.path.join(HERE, "step", "HS-%s.step" % variant))
bb = shape.BoundBox
V = App.Vector


def loops(wires, axes):
    """Each wire as one ordered polygon: re-sort its edges into a chain, then let the wire itself
    discretize (per-edge points come out in each edge's own direction, which scrambles the loop)."""
    out = []
    for w in wires:
        w = Part.Wire(Part.__sortEdges__(w.Edges))
        pts = []
        for p in w.discretize(Deflection=0.02):
            q = [round(getattr(p, a), 4) for a in axes]
            if not pts or q != pts[-1]:
                pts.append(q)
        out.append(pts)
    return out


x_fet = 31.11
y_m4 = 29.05                # 0.05 mm off the hole axis: OCC fails a slice on or within 1e-3 of it
views = {
    "variant": variant,
    "bbox": [bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax],
    "volume_mm3": shape.Volume,
    "top": loops(shape.slice(V(0, 0, 1), -1.0), "xy"),
    "bottom": loops(shape.slice(V(0, 0, 1), bb.ZMin + 1.0), "xy"),
    "A-A": loops(shape.slice(V(0, 1, 0), 0.0), "xz"),
    "B-B": loops(shape.slice(V(1, 0, 0), x_fet), "yz"),
    "C-C": loops(shape.slice(V(0, 1, 0), y_m4), "xz"),
    "cuts": {"A-A": ["y", 0.0], "B-B": ["x", x_fet], "C-C": ["y", y_m4]},
}
os.makedirs(os.path.join(HERE, "drawing"), exist_ok=True)
out = os.path.join(HERE, "drawing", "%s-views.json" % variant)
json.dump(views, open(out, "w"))
print("wrote", out, {k: len(v) for k, v in views.items() if isinstance(v, list) and k != "bbox"})
