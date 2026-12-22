"""2D drawing of a heatsink with its tapped holes, for a CNC quote with threads (JLC wants a PDF that
marks every thread next to the STEP).  Reads drawing/<variant>-views.json from drawing_extract.py,
writes drawing/HS-<variant>-threads.pdf (+ .png preview).  A3 landscape, every view at 1:1.

    python make_drawing.py [variant]        (default J-mid-fan)
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Circle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
variant = sys.argv[1] if len(sys.argv) > 1 else "J-mid-fan"
V = json.load(open(os.path.join(HERE, "drawing", "%s-views.json" % variant)))
ZMIN = V["bbox"][4]
HEIGHT = -ZMIN
BASE = 6.0
DATE = "2026-12-22"

# Hole schedule, CAD frame (top view: x east/right, y north/up, origin = disk centre, top face z = 0).
# Thread depth = full thread; drill depth = full-diameter depth of the tap drill (heatsink_cad.py).
FET = [("T1", 31.11, 16.70), ("T2", 31.11, -16.70), ("T3", -13.16, 22.04)]
M4S = [("S1", -26.0, 29.1), ("S2", 26.0, 29.1), ("S3", -26.0, -29.1), ("S4", 26.0, -29.1)]
FAN = [("F1", 35.36, 0.0), ("F2", 0.0, 35.36), ("F3", -35.36, 0.0), ("F4", 0.0, -35.36)]
SPEC = {
    "T": dict(thread="M3x0.5-6H", major=3.0, tdepth=10.0, drill=2.5, ddepth=14.0, face="TOP", use="FET screws"),
    "S": dict(thread="M4x0.7-6H", major=4.0, tdepth=10.0, drill=3.3, ddepth=14.0, face="TOP", use="standoffs"),
    "F": dict(thread="M4x0.7-6H", major=4.0, tdepth=8.0, drill=3.3, ddepth=10.0, face="FIN SIDE", use="fan screws"),
}

W, H = 420.0, 297.0
fig = plt.figure(figsize=(W / 25.4, H / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
LW, THIN = 0.5, 0.25
FS = 7.0


def T(x, y, s, size=FS, **kw):
    ax.text(x, y, s, fontsize=size, family="DejaVu Sans", **kw)


def path_of(loops, f):
    """Compound path with even-odd nesting made explicit: outer loops CCW, holes CW."""
    polys = [np.array([f(p) for p in lp]) for lp in loops if len(lp) > 2]
    paths = [Path(p) for p in polys]
    verts, codes = [], []
    for i, p in enumerate(polys):
        depth = sum(1 for j, q in enumerate(paths) if j != i and q.contains_point(p[len(p) // 2]))
        area = 0.5 * np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])
        if (depth % 2 == 0) != (area > 0):
            p = p[::-1]
        verts += list(p) + [p[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes)


def outline(loops, f, fill="#e9e9e9", hatch=None):
    p = path_of(loops, f)
    ax.add_patch(PathPatch(p, facecolor=fill if not hatch else "white", edgecolor="black", lw=LW, hatch=hatch))


def centre_mark(x, y, r):
    for dx, dy in ((1, 0), (0, 1)):
        ax.plot([x - dx * (r + 1.5), x + dx * (r + 1.5)], [y - dy * (r + 1.5), y + dy * (r + 1.5)],
                color="black", lw=THIN, ls=(0, (6, 1.5, 1, 1.5)))


def dim(x0, y0, x1, y1, text, off=0.0, horiz=True, tsize=FS - 0.5):
    """Linear dimension between two points, drawn `off` mm away (perpendicular)."""
    if horiz:
        yd = y0 + off
        ax.plot([x0, x0], [y0, yd + np.sign(off or 1) * 1], color="black", lw=THIN)
        ax.plot([x1, x1], [y1, yd + np.sign(off or 1) * 1], color="black", lw=THIN)
        ax.add_patch(FancyArrowPatch((x0, yd), (x1, yd), arrowstyle="<|-|>", mutation_scale=5, lw=THIN, color="black", shrinkA=0, shrinkB=0))
        T((x0 + x1) / 2, yd + 0.8, text, tsize, ha="center", va="bottom")
    else:
        xd = x0 + off
        ax.plot([x0, xd + np.sign(off or 1) * 1], [y0, y0], color="black", lw=THIN)
        ax.plot([x1, xd + np.sign(off or 1) * 1], [y1, y1], color="black", lw=THIN)
        ax.add_patch(FancyArrowPatch((xd, y0), (xd, y1), arrowstyle="<|-|>", mutation_scale=5, lw=THIN, color="black", shrinkA=0, shrinkB=0))
        T(xd + (0.8 if off > 0 else -0.8), (y0 + y1) / 2, text, tsize, ha="left" if off > 0 else "right", va="center", rotation=90)


def leader(x0, y0, x1, y1, lines, ha="left"):
    ax.annotate("\n".join(lines), xy=(x0, y0), xytext=(x1, y1), fontsize=FS - 0.5, ha=ha, va="center",
                arrowprops=dict(arrowstyle="-|>", lw=THIN, color="black", mutation_scale=5, shrinkA=1, shrinkB=0),
                bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="black", lw=THIN))


# ---- sheet frame ---------------------------------------------------------------------------------
ax.add_patch(plt.Rectangle((10, 10), W - 20, H - 20, fill=False, lw=0.8))

# ---- top view (FET side) -------------------------------------------------------------------------
TX, TY = 100.0, 200.0
tv = lambda p: (TX + p[0], TY + p[1])
outline(V["top"], tv)
ax.add_patch(Circle((TX, TY), 47.5 - 0.8, fill=False, lw=THIN))           # inner edge of the 0.8 rim chamfer
centre_mark(TX, TY, 47.5)
for ids, k in ((FET, "T"), (M4S, "S")):
    for (n, x, y) in ids:
        s = SPEC[k]
        ax.add_patch(Circle((TX + x, TY + y), s["major"] / 2, fill=False, lw=THIN, ls=(0, (2, 1))))   # thread major, 3/4 circle style
        centre_mark(TX + x, TY + y, s["drill"] / 2)
        T(TX + x + 2.6, TY + y + 2.0, n, FS - 0.5, weight="bold")
T(TX, TY + 56, "TOP VIEW  (FET side, faces the PCB)  1:1", FS + 1, ha="center", weight="bold")
leader(TX + 31.11 + 1.2, TY + 16.7 + 1.0, TX + 60, TY + 42,
       ["3x M3x0.5-6H  (T1-T3)", "THREAD DEPTH 10", "TAP DRILL Ø2.5 DEPTH 14"])
leader(TX - 26 - 1.4, TY + 29.1 + 1.0, 16, TY + 40,
       ["4x M4x0.7-6H  (S1-S4)", "THREAD DEPTH 10", "TAP DRILL Ø3.3 DEPTH 14"])
leader(TX - 33.6, TY - 33.6, 16, TY - 44, ["Ø95", "0.8x45° chamfer, top rim"])
# cutting-plane lines
def cutline(x0, y0, x1, y1, name, arrow):
    ax.plot([x0, x1], [y0, y1], color="black", lw=THIN, ls=(0, (8, 2, 1, 2)))
    for (x, y) in ((x0, y0), (x1, y1)):
        ax.add_patch(FancyArrowPatch((x, y), (x + arrow[0], y + arrow[1]), arrowstyle="-|>", mutation_scale=6, lw=LW, color="black"))
        T(x + arrow[0] * 1.6, y + arrow[1] * 1.6, name, FS + 1, ha="center", va="center", weight="bold")
cutline(TX - 52, TY, TX + 52, TY, "A", (0, 5))
cutline(TX - 52, TY + 29.05, TX + 52, TY + 29.05, "C", (0, 5))
cutline(TX + 31.11, TY - 52, TX + 31.11, TY + 52, "B", (-5, 0))

# ---- bottom view (fin side), seen from below: mirrored left-right ---------------------------------
BX, BY = 228.0, 200.0
bv = lambda p: (BX - p[0], BY + p[1])
ax.add_patch(Circle((BX, BY), 47.5, facecolor="white", edgecolor="black", lw=LW))
outline(V["bottom"], bv, fill="#c8c8c8")
centre_mark(BX, BY, 47.5)
for (n, x, y) in FAN:
    ax.add_patch(Circle((BX - x, BY + y), 2.0, fill=False, lw=THIN, ls=(0, (2, 1))))
    centre_mark(BX - x, BY + y, 1.65)
    T(BX - x + 2.6, BY + y + 2.0, n, FS - 0.5, weight="bold")
T(BX, BY + 56, "BOTTOM VIEW  (fin side, seen from below: mirrored)  1:1", FS + 1, ha="center", weight="bold")
leader(BX + 35.36 - 1.4, BY - 1.2, 286, BY - 28,
       ["4x M4x0.7-6H  (F1-F4), FROM FIN SIDE", "THREAD DEPTH 8", "TAP DRILL Ø3.3 DEPTH 10"])
# slot / fin dimensions along the bottom edge (mirrored x)
dim(BX - 2.5, BY - 47.5, BX - 12.5, BY - 47.5, "10 pitch", off=-5)
dim(BX - 1.5, BY - 47.5, BX + 1.5, BY - 47.5, "3", off=-10)
dim(BX + 1.5, BY - 47.5, BX + 8.5, BY - 47.5, "7 slot", off=-10)
T(BX, BY - 63, "9 fins 3 thick on a 10 pitch, one on the centreline; 10 straight slots 7 wide, through N-S.\n"
               "Bosses Ø9 (T, S holes) and Ø8 (F holes) run the full fin depth.", FS - 0.5, ha="center", va="top")

# ---- sections ------------------------------------------------------------------------------------
def section(name, loops, ox, oy, holes, title, horiz_label):
    f = lambda p: (ox + p[0], oy + p[1])
    outline(loops, f, hatch="////")
    for (c, k) in holes:
        s = SPEC[k]
        if s["face"] == "TOP":
            z0, z1 = 0.0, -s["tdepth"]
        else:
            z0, z1 = ZMIN, ZMIN + s["tdepth"]
        for side in (-1, 1):
            ax.plot([ox + c + side * s["major"] / 2] * 2, [oy + z0, oy + z1], color="black", lw=THIN)
        ax.plot([ox + c - s["major"] / 2, ox + c + s["major"] / 2], [oy + z1] * 2, color="black", lw=THIN)
        ax.plot([ox + c] * 2, [oy + 1.5, oy + ZMIN - 1.5], color="black", lw=THIN, ls=(0, (6, 1.5, 1, 1.5)))
    T(ox, oy + 9, "SECTION %s-%s  1:1   %s" % (name, name, title), FS + 1, ha="center", weight="bold")
    T(ox + 49, oy - HEIGHT / 2, horiz_label, FS - 1, ha="left", va="center", color="#444")


# A-A at y = 0, looking north: x right
AX, AY = 100.0, 112.0
section("A", V["A-A"], AX, AY, [(35.36, "F"), (-35.36, "F")], "(y = 0, fan holes F1, F3)", "")
dim(AX - 47.5, AY, AX - 47.5, AY + ZMIN, "%.0f" % HEIGHT, off=-6, horiz=False)
dim(AX - 47.5, AY, AX - 47.5, AY - BASE, "6 base", off=-13, horiz=False)
c = AX + 35.36
dim(c + 1.65, AY + ZMIN, c + 1.65, AY + ZMIN + 10, "10 drill", off=14, horiz=False)
dim(c + 2.0, AY + ZMIN, c + 2.0, AY + ZMIN + 8, "8 thread", off=8, horiz=False)

# C-C at y = 29.05 (M4 row), looking north
CX, CY = 100.0, 62.0
section("C", V["C-C"], CX, CY, [(-26.0, "S"), (26.0, "S")], "(through S1, S2)", "")
c = CX + 26.0
dim(c + 1.65, CY, c + 1.65, CY - 14, "14 drill", off=37.6 + 11 - 27.65, horiz=False)
dim(c + 2.0, CY, c + 2.0, CY - 10, "10 thread", off=37.6 + 4 - 28.0, horiz=False)

# B-B at x = 31.11, looking west: y (north) right
BBX, BBY = 214.0, 112.0
section("B", V["B-B"], BBX, BBY, [(16.70, "T"), (-16.70, "T")], "(x = 31.11, through T1, T2)", "")
c = BBX + 16.70
dim(c + 1.25, BBY, c + 1.25, BBY - 14, "14 drill", off=47.5 + 11 - 17.95, horiz=False)
dim(c + 1.5, BBY, c + 1.5, BBY - 10, "10 thread", off=47.5 + 4 - 18.2, horiz=False)
T(BBX, BBY - HEIGHT - 6, "T3 (Q3) is the same as T1/T2.  Section planes: see top view.", FS - 0.5, ha="center", va="top")

# ---- hole table ----------------------------------------------------------------------------------
HX, HY = 282.0, 272.0
cols = [("ID", 0), ("X", 9), ("Y", 21), ("THREAD", 33), ("THREAD\nDEPTH", 54), ("TAP\nDRILL", 70), ("DRILL\nDEPTH", 83), ("FROM", 98), ("FOR", 112)]
T(HX, HY + 6, "HOLE TABLE  (origin: disk centre, X right / Y up in the TOP VIEW, mm)", FS + 0.5, weight="bold")
for n, x in cols:
    T(HX + x, HY, n, FS - 1, weight="bold", va="top")
ax.plot([HX, HX + 128], [HY - 6.5] * 2, color="black", lw=THIN)
row = HY - 8
for ids, k in ((FET, "T"), (M4S, "S"), (FAN, "F")):
    s = SPEC[k]
    for (n, x, y) in ids:
        vals = [n, "%.2f" % x, "%.2f" % y, s["thread"], "%.0f" % s["tdepth"], "Ø%.1f" % s["drill"], "%.0f" % s["ddepth"], s["face"], s["use"]]
        for (h, cx), v in zip(cols, vals):
            T(HX + cx, row, v, FS - 1, va="top")
        row -= 4.6
ax.plot([HX, HX + 128], [row + 1.5] * 2, color="black", lw=THIN)
T(HX, row - 1, "11 tapped holes: 3x M3, 8x M4.  All blind.  Depths from the face named in FROM.", FS - 0.5, va="top")

# ---- notes ---------------------------------------------------------------------------------------
notes = [
    "NOTES",
    "1. Material: aluminium 6061-T6.  Units: mm.  The 3D model %s is the master geometry." % ("HS-%s.step" % variant),
    "2. General tolerances ISO 2768-m (no tighter tolerance anywhere).",
    "3. Threads: ISO metric coarse, 6H, full thread to THREAD DEPTH; tap drill to DRILL DEPTH",
    "    (full diameter).  Blind holes: leave the drill point below DRILL DEPTH.",
    "4. Finish: black anodise (Type II), all over.  Threads must take a 6H gauge after anodising.",
    "5. TOP face (FET side): no burrs, dents or raised tool marks around T1-T3:",
    "    the FET tabs clamp onto it through 0.635 mm alumina insulators.",
    "6. Break all other sharp edges 0.2-0.5.  Fins and slots as machined (Ø7 end mill).",
]
ny = 150
for i, n in enumerate(notes):
    T(282, ny - i * 5.2, n, FS + (0.5 if i == 0 else -0.3), weight="bold" if i == 0 else "normal", va="top")

# ---- title block ---------------------------------------------------------------------------------
tb = [(282, 10, 128, 50)]
ax.add_patch(plt.Rectangle((282, 10), 128, 50, fill=False, lw=0.8))
for y in (22, 34, 46):
    ax.plot([282, 410], [y, y], color="black", lw=THIN)
ax.plot([346, 346], [10, 46], color="black", lw=THIN)
T(285, 56, "Heatsink HS-%s  (tapped)" % variant, FS + 3, weight="bold", va="top")
T(285, 49.5, "Musical Flyback, round RevB board  -  Ø95 heatsink under Q1/Q2/Q3", FS - 0.5, va="top")
for (x, y, a, b) in [(285, 44, "PART / FILE", "HS-%s.step" % variant), (349, 44, "MATERIAL", "Al 6061-T6, black anodised"),
                     (285, 32, "SIZE", "Ø95 x %.0f mm, %.0f g" % (HEIGHT, V["volume_mm3"] * 2.70e-3)), (349, 32, "SCALE / SHEET", "1:1 on A3, sheet 1 of 1"),
                     (285, 20, "DATE", DATE), (349, 20, "PROJECTION", "views labelled; bottom view mirrored")]:
    T(x, y, a, FS - 2, va="top", color="#555")
    T(x, y - 4.2, b, FS, va="top")

out = os.path.join(HERE, "drawing", "HS-%s-threads" % variant)
fig.savefig(out + ".pdf")
fig.savefig(out + ".png", dpi=150)
print("wrote", out + ".pdf / .png")
