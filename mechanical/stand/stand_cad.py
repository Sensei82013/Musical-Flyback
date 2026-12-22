"""3D-printed stand that holds the board + heatsink + fan upright (disk on edge, south edge down).

    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" stand_cad.py      -> stand.step, stand.stl

No change to the heatsink or the board.  The stand hangs the assembly from the two south mounting
holes, H3 and H4: the 6 mm nylon standoffs stay where they are (heatsink -> PCB), and the M4 screw
that normally holds the PCB onto each standoff is replaced by a longer one that goes through the
stand's clamp arm first.  So the heatsink's weight goes standoff -> screw -> arm, and the stand
touches only the PCB's H3/H4 copper rings (GND) and the screw heads, never the heatsink or fan.

Frame = the heatsink frame (../heatsink/README.md): origin at the board centre on the heatsink's top
face, +x east, +y NORTH, +z toward the PCB.  PCB top face at z = 5.0 + 0.635 + 1.6 = 7.235.
Standing up, -y is down: the table is the plane y = -FLOOR.

  * clamp arms: a slab in front of the PCB (z from PCB top + ARM_LIFT), 10 mm wide, running
    radially out from each hole past the rim, then straight down to the base.  Radial, so it
    misses the 0603 caps beside the holes and the trimmers; ARM_LIFT clears every SMD part
    under it.  A Ø7 boss under each hole sits on the hole's Ø7.5 copper ring.
  * ribs behind the columns, below the disk (clear of the heatsink and fan by > 3 mm), into
  * a base plate GAP below the rim, so the bottom slot ends of the fins can breathe.
"""
import math, os
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
V = App.Vector

R = 47.5                        # board / heatsink radius
PCB_TOP = 5.0 + 0.635 + 1.6     # z of the PCB's top face
HOLES = [(-26.0, -29.1), (26.0, -29.1)]   # H3, H4 (KiCad y +29.1 = CAD y -29.1)
ARM_W = 10.0                    # arm / column width
ARM_T = 6.0                     # arm / column thickness (z)
ARM_LIFT = 2.0                  # arm underside above the PCB (0603 caps reach 0.8 mm: 1.3 mm clear)
BOSS_D = 7.0                    # sits on the Ø7.5 copper ring of H3/H4
SCREW_D = 4.5                   # M4 clearance
RIM_OUT = 4.0                   # arm turns down this far outside the rim
GAP = 20.0                      # rim to base plate
PLATE_T = 5.0
PLATE_X = 50.0                  # half-width
PLATE_Z = (-70.0, 45.0)         # back (behind the fan, z -43) to front (past the jacks)
RIB_T = 6.0
FOOT_D, FOOT_DEPTH = 12.0, 1.0  # pockets for stick-on rubber feet

FLOOR = R + GAP + PLATE_T       # table plane at y = -FLOOR
Z0 = PCB_TOP + ARM_LIFT


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def slab_path(points, width, z0, z1):
    """A flat bar `width` wide following a polyline in the x-y plane, z0..z1, round joints."""
    out = None
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        L = math.hypot(xb - xa, yb - ya)
        seg = box(0, -width / 2, z0, L, width / 2, z1)
        seg.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(yb - ya, xb - xa)))
        seg.translate(V(xa, ya, 0))
        out = seg if out is None else out.fuse(seg)
    for (x, y) in points[1:-1]:
        out = out.fuse(Part.makeCylinder(width / 2, z1 - z0, V(x, y, z0)))
    return out


def leg(hx, hy):
    r = math.hypot(hx, hy)
    ux, uy = hx / r, hy / r
    tx, ty = ux * (R + RIM_OUT), uy * (R + RIM_OUT)     # arm leaves the disk radially
    y_plate = -(R + GAP)
    pts = [(hx, hy), (tx, ty), (tx, y_plate + 0.01)]
    body = slab_path(pts, ARM_W, Z0, Z0 + ARM_T)
    body = body.fuse(Part.makeCylinder(ARM_W / 2, ARM_T, V(hx, hy, Z0)))          # round end at the hole
    body = body.fuse(Part.makeCylinder(BOSS_D / 2, ARM_LIFT + 0.01, V(hx, hy, PCB_TOP)))
    # rib behind/in front of the column, below the disk: quad in the y-z plane, RIB_T thick
    y_top = -(R + RIM_OUT + 2.0)
    rib_pts = [V(0, y_plate, PLATE_Z[0] + 10), V(0, y_plate, PLATE_Z[1] - 8),
               V(0, y_top, Z0 + ARM_T), V(0, y_top, Z0), V(0, y_plate, PLATE_Z[0] + 10)]
    rib = Part.Face(Part.makePolygon(rib_pts)).extrude(V(RIB_T, 0, 0))
    rib.translate(V(tx - RIB_T / 2, 0, 0))
    body = body.fuse(rib)
    body = body.cut(Part.makeCylinder(SCREW_D / 2, ARM_T + ARM_LIFT + 2, V(hx, hy, PCB_TOP - 1)))
    return body


def stand():
    y_plate = -(R + GAP)
    plate = box(-PLATE_X, y_plate - PLATE_T, PLATE_Z[0], PLATE_X, y_plate, PLATE_Z[1])
    vert = [e for e in plate.Edges if abs(e.BoundBox.YLength - PLATE_T) < 1e-6]
    plate = plate.makeFillet(6.0, vert)
    body = plate
    for (hx, hy) in HOLES:
        body = body.fuse(leg(hx, hy))
    for sx in (-1, 1):
        for z in (PLATE_Z[0] + 12, PLATE_Z[1] - 12):
            body = body.cut(Part.makeCylinder(FOOT_D / 2, FOOT_DEPTH + 1,
                                              V(sx * (PLATE_X - 12), -FLOOR - 1, z), V(0, 1, 0)))
    return body.removeSplitter()


if __name__ in ("__main__", "stand_cad"):
    import sys
    s = stand()
    if not s.isValid():
        s.fix(1e-4, 1e-4, 1e-4)
    s.exportStep(os.path.join(HERE, "stand.step"))
    s.exportStl(os.path.join(HERE, "stand.stl"))
    bb = s.BoundBox
    print("stand valid=%s solids=%d  %.1f x %.1f x %.1f mm  volume %.1f cm3 (PA12 %.0f g, ASA %.0f g solid)" % (
        s.isValid(), len(s.Solids), bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1e3,
        s.Volume / 1e3 * 1.01, s.Volume / 1e3 * 1.07))
    print("table plane y = %.2f, PCB top z = %.3f" % (-FLOOR, PCB_TOP))
    sys.stdout.flush()
    os._exit(0)
