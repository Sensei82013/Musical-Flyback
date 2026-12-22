"""Parametric Ø95 heatsink variants for the Musical Flyback round board -> STEP + STL.

Run with FreeCAD's console (no GUI needed):
    "C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe" heatsink_cad.py
Writes step/HS-<variant>.step and step/HS-<variant>.stl next to this file.

Frame (all variants): origin = board centre, on the heatsink's top face.  +x east, +y NORTH
(KiCad's y points south, so KiCad y = -CAD y), +z up toward the PCB.  The top face sits
5.0 mm + insulator thickness below the PCB's bottom copper (TO-247 body 5.0 mm thick).

Every variant has:
  * Ø95 base disk, BASE mm thick, 0.8 mm chamfer on the top rim
  * M3 holes (Ø2.5 tap drill, blind 14 mm, tap by hand) at the three FET screw positions; the screws go in
    from the top of the PCB, through the FET tab (shoulder washer) into the heatsink
  * M4 holes (Ø3.3 tap drill, blind 14 mm, tap by hand) under H1-H4 for M4 nylon standoffs
  * solid bosses (Ø9) under all seven holes, full fin depth, so every thread has > 2xD engagement
  * a 2 mm deep relief slot under the VR1-VR3 trimmer pins (they reach 4.4 mm below the PCB)
  * a 0.5 mm land under Q3: the TO-220 is 4.45 mm thick, the TO-247s 5.0 mm, so all three tabs
    then seat on one insulator thickness
"""
import math, os
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "step")
V = App.Vector

R = 47.5          # board radius
BASE = 6.0        # base plate thickness
FIN = 22.0        # fin depth below the base
BOSS_D = 9.0
HOLE_DEPTH = 14.0  # FET and M4 holes: blind, 14 mm from the top face (tap the top ~10 mm); a 28 mm deep Ø2.5 hole is 11x D

# Board features in the CAD frame (from the .kicad_pcb, KiCad y negated)
FET_HOLES = {"Q1": (31.11, 16.70), "Q2": (31.11, -16.70), "Q3": (-13.16, 22.04)}
M4_HOLES = [(-26.0, 29.1), (26.0, 29.1), (-26.0, -29.1), (26.0, -29.1)]
Q3_METAL = (-15.96, 16.96, -0.31, 27.04)     # TO-220 metal back, x0 y0 x1 y1
# VR1-VR3 (Bourns 3296W) pins reach 4.4 mm below the PCB: 2 mm deep relief slot under the row
TRIM_SLOT = dict(x0=-19.1, x1=19.0, y=-29.5, w=4.0, depth=2.0)
FAN_HOLES = [(35.36, 0.0), (0.0, 35.36), (-35.36, 0.0), (0.0, -35.36)]  # 60 mm fan (50 mm square) turned 45 deg, clear of the M4 bosses
# Same Sky CFM-6015V-254-362: Ø4.3 frame holes for M4 machine screws -> M4 tap drill, blind from below
FAN_DRILL, FAN_DEPTH, FAN_BOSS_D = 3.3, 10.0, 8.0


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(x, y, z0, z1, d):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def base_plate(thick=BASE):
    disk = cyl(0, 0, -thick, 0, 2 * R)
    top_edge = [e for e in disk.Edges if abs(e.BoundBox.ZMin) < 1e-6 and e.Curve.__class__.__name__ == "Circle"]
    disk = disk.makeChamfer(0.8, top_edge)
    x0, y0, x1, y1 = Q3_METAL
    land = box(x0 - 0.25, y0 - 0.25, 0, x1 + 0.25, y1 + 0.25, 0.5)
    return disk.fuse(land)


def fin_block():
    return cyl(0, 0, -BASE - FIN, -BASE + 0.01, 2 * R)


def straight_fins(gap=5.0, pitch=7.5):
    """Parallel plate fins running north-south: slots `gap` wide, fins pitch-gap thick."""
    blk = fin_block()
    slots = []
    n = int(R / pitch) + 2
    for i in range(-n, n + 1):
        xc = (i + 0.5) * pitch          # symmetric about x = 0: a fin sits on the axis
        slots.append(box(xc - gap / 2, -R - 1, -BASE - FIN - 1, xc + gap / 2, R + 1, -BASE))
    return cut_each(blk, slots)


def skirted_fins(gap=5.0, pitch=7.5, x_open=30.0, wall=2.5):
    """Straight fins with a smooth curved wall on the east and west arcs.
    Slots whose centre is within +-x_open of the axis run through, so the air leaves at the
    north and south ends.  The outer slots stop short of the rim: each ends in a full round
    (the Ø`gap` end mill's own path), tangent to a circle `wall` inside the rim, so what is left
    outside them is a cylindrical skirt `wall` thick."""
    blk = fin_block()
    z0, z1 = -BASE - FIN - 1, -BASE
    slots = []
    n = int(R / pitch) + 2
    r_tool = gap / 2
    for i in range(-n, n + 1):
        xc = (i + 0.5) * pitch
        if abs(xc) < x_open:
            slots.append(box(xc - r_tool, -R - 1, z0, xc + r_tool, R + 1, z1))
            continue
        reach = (R - wall - r_tool) ** 2 - xc ** 2
        if reach <= 0:
            continue
        L = math.sqrt(reach)                      # tool centre stops here: tangent to the skirt
        slots.append(box(xc - r_tool, -L, z0, xc + r_tool, L, z1))
        slots.append(cyl(xc, L, z0, z1, gap))
        slots.append(cyl(xc, -L, z0, z1, gap))
    return cut_each(blk, slots)


def cut_each(body, tools):
    """Cut one tool at a time.  A single cut with a compound of overlapping tools (the radial slots
    meet at the centre, the cross-cut slots cross) silently does nothing in FreeCAD 0.21."""
    for t in tools:
        body = body.cut(t)
    return body


def radial_fins(n=30, gap=5.0, plenum_r=30.0, depth=None):
    """n constant-width radial slots (one end-mill pass each) leave wedge fins that thicken
    outward; the centre is a Ø(2*plenum_r) open plenum, sized for a 60 mm fan."""
    depth = depth or FIN
    blk = cyl(0, 0, -BASE - depth, -BASE + 0.01, 2 * R)
    cuts = [cyl(0, 0, -BASE - depth - 1, -BASE, 2 * plenum_r)]
    for k in range(n):
        s = box(0, -gap / 2, -BASE - depth - 1, R + 2, gap / 2, -BASE)
        s.rotate(V(0, 0, 0), V(0, 0, 1), (k + 0.5) * 360.0 / n)
        cuts.append(s)
    return cut_each(blk, cuts)


def pin_fins(gap=5.0, pitch=9.0):
    """Cross-cut: two sets of straight slots at 90 deg leave square pins (pitch-gap) wide."""
    blk = fin_block()
    slots = []
    n = int(R / pitch) + 2
    for i in range(-n, n + 1):
        c = i * pitch + pitch / 2
        slots.append(box(c - gap / 2, -R - 1, -BASE - FIN - 1, c + gap / 2, R + 1, -BASE))
        slots.append(box(-R - 1, c - gap / 2, -BASE - FIN - 1, R + 1, c + gap / 2, -BASE))
    return cut_each(blk, slots)


def finish(body, depth, fan=False):
    """Add the bosses and drill the tapped holes."""
    z_bot = body.BoundBox.ZMin if depth == 0 else -BASE - depth
    bosses = [cyl(x, y, z_bot, -BASE + 0.01, BOSS_D) for (x, y) in list(FET_HOLES.values()) + M4_HOLES]
    if fan:
        bosses += [cyl(x, y, z_bot, -BASE + 0.01, FAN_BOSS_D) for (x, y) in FAN_HOLES]
    if depth > 0:
        for b in bosses:                  # one at a time: overlapping tools in one compound break the fuse
            body = body.fuse(b)
    z_hole = max(z_bot - 1, -HOLE_DEPTH)          # blind, or through on the 10 mm plate
    holes = [cyl(x, y, z_hole, 2, 2.5) for (x, y) in FET_HOLES.values()]      # M3 tap drill
    holes += [cyl(x, y, z_hole, 2, 3.3) for (x, y) in M4_HOLES]                 # M4 tap drill
    if fan:
        holes += [cyl(x, y, z_bot - 1, z_bot + FAN_DEPTH, FAN_DRILL) for (x, y) in FAN_HOLES]    # M4, 10 mm blind from below
    t = TRIM_SLOT
    r = t["w"] / 2
    slot = box(t["x0"] + r, t["y"] - r, -t["depth"], t["x1"] - r, t["y"] + r, 1.0)
    slot = slot.fuse([cyl(t["x0"] + r, t["y"], -t["depth"], 1.0, t["w"]), cyl(t["x1"] - r, t["y"], -t["depth"], 1.0, t["w"])])
    holes.append(slot)
    body = cut_each(body, holes)
    return body.removeSplitter()


def build(name):
    if name == "A-plate":
        return finish(base_plate(10.0), 0.0)
    plate = base_plate()
    if name == "B-straight":
        return finish(plate.fuse(straight_fins()), FIN)
    if name == "C-radial":
        return finish(plate.fuse(radial_fins()), FIN)
    if name == "D-pins":
        return finish(plate.fuse(pin_fins()), FIN)
    if name == "E-radial-fan":
        return finish(plate.fuse(radial_fins()), FIN, fan=True)
    if name == "G-straight-fan":
        return finish(plate.fuse(straight_fins()), FIN, fan=True)
    if name == "H-skirt-fan":
        return finish(plate.fuse(skirted_fins()), FIN, fan=True)
    if name == "F-radial-deep":
        return finish(plate.fuse(radial_fins(depth=34.0)), 34.0)
    raise ValueError(name)


VARIANTS = ["A-plate", "B-straight", "C-radial", "D-pins", "E-radial-fan", "F-radial-deep", "G-straight-fan", "H-skirt-fan"]

if __name__ in ("__main__", "heatsink_cad"):
    import sys
    os.makedirs(OUT, exist_ok=True)
    want = [a for a in sys.argv[1:] if a in VARIANTS] or VARIANTS
    for name in want:
        s = build(name)
        if not s.isValid():
            s.fix(1e-4, 1e-4, 1e-4)
        mass = s.Volume * 2.70e-3          # g, 6061-T6 2.70 g/cm^3
        area = s.Area
        s.exportStep(os.path.join(OUT, "HS-%s.step" % name))
        s.exportStl(os.path.join(OUT, "HS-%s.stl" % name))
        bb = s.BoundBox
        print("%-14s valid=%s solids=%d  volume %.1f cm3  mass %.0f g  area %.0f cm2  z %.1f..%.1f" % (
            name, s.isValid(), len(s.Solids), s.Volume / 1e3, mass, area / 100, bb.ZMin, bb.ZMax))
    sys.stdout.flush()
    os._exit(0)      # stop FreeCADCmd from trying to open variant names as documents
