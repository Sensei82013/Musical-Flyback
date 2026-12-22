"""Steady-state 3D thermal model of a heatsink STEP under the Musical Flyback board.

    python thermal_model.py results/slices/HS-C-radial.json [more slice files] [--pitch-check] [--validate]

Input: slice files from step_slices.py (any STEP in this project's heatsink frame).
Output: results/<variant>.json and results/<variant>-<scenario>.png, and a table on stdout.

Method
  * The solid is voxelised (cube cells, the slice pitch, normally 0.5 mm).  Conduction between
    neighbouring cells, 6061-T6 aluminium k = 167 W/m K.
  * Every cell face that touches air gets a film conductance h*A to ambient:
      - top face (under the PCB, 5-6 mm air gap): h_top = 3 W/m2K (conduction across the gap into
        the PCB, which itself convects; Ra of the gap < 1708, so no convection cells)
      - natural convection, per face orientation relative to gravity:
          vertical faces: Bar-Cohen & Rohsenow parallel-plate channel correlation,
            Nu_S = [576/El^2 + 2.873/El^0.5]^-0.5, El = Ra_S * S / L, h = Nu_S k / S,
            S = distance to the next solid along the face normal (channel gap, capped 100 mm:
            the formula then becomes the isolated vertical plate, 0.59 Ra_L^1/4),
            L = flow length along gravity.
          upward-facing horizontal: 0.54 Ra^1/4, downward-facing: 0.27 Ra^1/4, L = A/P.
          "fins down" (board horizontal, heatsink underneath): the channels are closed at the top
            by the base, so heated air must leave sideways; channel faces and channel floors get
            F_DOWN = 0.5 of the vertical-channel value.  [UNVERIFIED: literature on downward-facing
            arrays reports roughly 0.4-0.7; the biggest single uncertainty in this model]
      - forced (fan): h = H_FAN on every wetted face except the top.
      - radiation, black anodised eps = 0.85: linearised, applied to faces that see out along their
        normal, scaled so the radiating area equals the heatsink's envelope (bottom disk + rim),
        the usual approximation for fin arrays (inner fin faces mostly see each other).
    h depends on the surface temperature, so it is iterated to self-consistency.
  * Heat enters through the FET die areas on the top face.  Tj = T(sink under die, mean)
    + P * (RthJC + RthCS).  Q1/Q2 losses are re-evaluated at their own Tj (Rds(on) rises).
  * Linear in the sources for a fixed h field, so each h field needs three solves (unit power in
    Q1, Q2, Q3) and every load case is a superposition.
"""
import json, math, os, sys, time
import numpy as np
import scipy.sparse as sp
import pyamg
from matplotlib.path import Path

import fet_losses as FL

HERE = os.path.dirname(os.path.abspath(__file__))
K_AL = float(os.environ.get("HS_K", 167.0))   # W/m K: 6061-T6 167; 5052-H32 138 (sheet metal) (HS_K)
RHO_CP = 2700 * 896     # J/m3 K
T_AMB = 30.0            # degC, warm room / inside a case
H_TOP = 3.0             # W/m2K, under the PCB
H_FAN = 25.0            # W/m2K, 60 mm fan into the fins [REASONED, see README]
F_DOWN = 0.5            # fins-down penalty on channel faces [UNVERIFIED]
EPS = float(os.environ.get("HS_EPS", 0.85))   # black anodise 0.85; bare machined 6061 ~0.05-0.1 (HS_EPS, results tagged by HS_TAG)
SIGMA = 5.670e-8
G = 9.81

# Die areas (heat input) in the heatsink frame, x0 y0 x1 y1 [mm] and the top-surface z [mm]
DIES = {
    "Q1": dict(rect=(16.33, 8.75, 28.0, 24.65), z=0.0, pkg="TO-247", rth_jc=FL.IRFP260N["rth_jc"]),
    "Q2": dict(rect=(16.33, -24.65, 28.0, -8.75), z=0.0, pkg="TO-247", rth_jc=FL.IRFP260N["rth_jc"]),
    "Q3": dict(rect=(-9.56, 16.96, -0.31, 27.04), z=0.0, pkg="TO-220", rth_jc=FL.IRF9540N["rth_jc"]),
}
SCENARIOS = {
    "fins-down": "board horizontal, heatsink underneath, still air (natural convection)",
    "vertical": "assembly standing on edge, north side up, still air (natural convection)",
    "fan": "60 mm fan blowing into the fins, h = %.0f W/m2K" % H_FAN,
}


def air(t_film):
    """Dry air at 1 atm, linear fits 20..100 degC."""
    T = t_film
    k = 0.0255 + 7.5e-5 * (T - 20)
    nu = 1.51e-5 + 1.05e-7 * (T - 20)
    alpha = 2.12e-5 + 1.5e-7 * (T - 20)
    return k, nu, alpha, 1.0 / (T + 273.15)


# ---------------------------------------------------------------- voxels
def voxelise(slices):
    p = slices["pitch"]
    lim = max(abs(slices[k]) for k in ("xmin", "xmax", "ymin", "ymax")) + p
    n = int(math.ceil(2 * lim / p))
    # a non-round offset keeps cell centres off feature edges drawn on round numbers (otherwise a
    # 2.5 mm fin whose edges fall on cell centres voxelises as 3.0 mm)
    xs = -n * p / 2 + (np.arange(n) + 0.5) * p + 0.137 * p
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    pts = np.column_stack([X.ravel(), Y.ravel()])
    layers = slices["layers"]
    solid = np.zeros((n, n, len(layers)), bool)
    for k, L in enumerate(layers):
        inside = np.zeros(len(pts), bool)
        for loop in L["loops"]:
            if len(loop) > 2:
                inside ^= Path(np.array(loop)).contains_points(pts)
        solid[:, :, k] = inside.reshape(n, n)
    zs = np.array([L["z"] for L in layers])
    return solid, xs, zs, p


def _scan_gap(solid, axis, sign):
    """For each cell: number of air cells to the next solid along +/-axis (inf if it exits)."""
    s = np.moveaxis(solid, axis, 0)
    if sign < 0:
        s = s[::-1]
    out = np.full(s.shape, np.inf)
    run = np.full(s.shape[1:], np.inf)
    for i in range(s.shape[0] - 1, -1, -1):     # walk backwards: run = air cells until next solid
        out[i] = run
        run = np.where(s[i], 0.0, run + 1.0)
    if sign < 0:
        out = out[::-1]
    return np.moveaxis(out, 0, axis)


class Model:
    def __init__(self, slice_file):
        self.name = os.path.basename(slice_file).replace(".json", "")
        sl = json.load(open(slice_file))
        self.solid, self.xs, self.zs, self.p = voxelise(sl)
        self.volume_cm3 = self.solid.sum() * self.p ** 3 / 1e3
        self.step_volume_cm3 = sl["volume_mm3"] / 1e3
        err = self.volume_cm3 / self.step_volume_cm3 - 1
        if abs(err) > 0.03:
            print("WARNING %s: voxel volume differs from the STEP by %+.1f %%: use a finer pitch" % (self.name, 100 * err))
        self.idx = -np.ones(self.solid.shape, np.int64)
        self.idx[self.solid] = np.arange(self.solid.sum())
        self.N = int(self.solid.sum())
        self._conduction()
        self._faces()

    def _conduction(self):
        pm = self.p * 1e-3
        g = K_AL * pm                    # W/K between two cube cells
        rows, cols = [], []
        for ax in range(3):
            a = [slice(None)] * 3; b = [slice(None)] * 3
            a[ax] = slice(0, -1); b[ax] = slice(1, None)
            both = self.solid[tuple(a)] & self.solid[tuple(b)]
            rows.append(self.idx[tuple(a)][both]); cols.append(self.idx[tuple(b)][both])
        r = np.concatenate(rows); c = np.concatenate(cols)
        w = np.full(len(r), g)
        L = sp.coo_matrix((np.concatenate([-w, -w]), (np.concatenate([r, c]), np.concatenate([c, r]))), shape=(self.N, self.N)).tocsr()
        L = L + sp.diags(np.asarray(-L.sum(axis=1)).ravel())
        self.Kc = L

    def _faces(self):
        """Boundary faces: cell id, normal (axis, sign), gap S [mm], exposure, centre coords."""
        s = self.solid
        n0, n1, n2 = s.shape
        I, J, Kk = np.nonzero(s)
        faces = []
        for ax in range(3):
            for sign in (+1, -1):
                nb = np.zeros_like(s)
                src = [slice(None)] * 3; dst = [slice(None)] * 3
                if sign > 0:
                    src[ax] = slice(1, None); dst[ax] = slice(0, -1)
                else:
                    src[ax] = slice(0, -1); dst[ax] = slice(1, None)
                nb[tuple(dst)] = s[tuple(src)]
                bnd = s & ~nb
                gap = _scan_gap(s, ax, sign)[bnd] * self.p
                ii, jj, kk = np.nonzero(bnd)
                faces.append(dict(cell=self.idx[bnd], ax=ax, sign=sign, gap=gap,
                                  x=self.xs[ii], y=self.xs[jj], z=self.zs[kk], i=ii, j=jj, k=kk))
        self.faces = faces
        self.face_area = (self.p * 1e-3) ** 2
        # top face of each column: +z faces at the top of the part (z of face >= -0.01 mm)
        top = faces[4]                      # ax 2, sign +1
        self.top_mask = top["z"] + self.p / 2 >= -0.01
        # heat input cells per FET
        self.die_faces = {}
        for q, d in DIES.items():
            x0, y0, x1, y1 = d["rect"]
            m = self.top_mask & (top["x"] >= x0) & (top["x"] <= x1) & (top["y"] >= y0) & (top["y"] <= y1)
            self.die_faces[q] = np.nonzero(m)[0]
            if len(self.die_faces[q]) == 0:
                raise RuntimeError("%s: no top-surface cells under %s" % (self.name, q))
        zmin = self.zs.min() - self.p / 2
        self.z_bottom = zmin
        R = max(abs(self.xs).max(), 47.5)
        H = self.zs.max() + self.p / 2 - zmin
        self.envelope_m2 = (math.pi * (47.5e-3) ** 2 + 2 * math.pi * 47.5e-3 * (H - 0.5) * 1e-3)

    # ------------------------------------------------------------ films
    def film(self, scenario, dT):
        """Per-face h [W/m2K] for a mean surface rise dT."""
        k, nu, alpha, beta = air(T_AMB + dT / 2)
        gb = G * beta * max(dT, 0.5) / (nu * alpha)          # Ra = gb * L^3
        Lh = 47.5e-3 / 2                                     # A/P of the disk
        h_up = 0.54 * k / Lh * (gb * Lh ** 3) ** 0.25
        h_dn = 0.27 * k / Lh * (gb * Lh ** 3) ** 0.25
        t_s = T_AMB + dT
        h_rad = EPS * SIGMA * ((t_s + 273.15) ** 2 + (T_AMB + 273.15) ** 2) * ((t_s + 273.15) + (T_AMB + 273.15))
        grav_ax = {"fins-down": 2, "vertical": 1, "fan": None}[scenario]
        out = []
        exposed_area = 0.0
        for fi, f in enumerate(self.faces):
            nF = len(f["cell"])
            h = np.zeros(nF)
            is_top = (fi == 4) & np.ones(nF, bool)
            if fi == 4:
                is_top = self.top_mask.copy()
            if scenario == "fan":
                h[:] = H_FAN
            elif f["ax"] == grav_ax:                         # horizontal face
                h[:] = h_up if f["sign"] > 0 else h_dn
                if scenario == "fins-down" and f["sign"] < 0:
                    floor = f["z"] - self.p / 2 > self.z_bottom + 0.6
                    h[floor] *= F_DOWN                       # channel floors: trapped air
            else:                                            # vertical face: channel correlation
                S = np.minimum(f["gap"], 100.0) * 1e-3
                if scenario == "fins-down":
                    # flow length = fin depth below the base (air runs up the fin)
                    L = np.full(nF, max(-6.0 - self.z_bottom, 5.0) * 1e-3)
                else:                                        # vertical: chord of the disk along y
                    u = f["x"] * 1e-3
                    L = np.maximum(2 * np.sqrt(np.maximum((47.5e-3) ** 2 - u ** 2, 0)), 5e-3)
                El = gb * S ** 3 * S / L
                Nu = (576.0 / El ** 2 + 2.873 / np.sqrt(El)) ** -0.5
                h = Nu * k / S
                if scenario == "fins-down":
                    h[np.isfinite(f["gap"])] *= F_DOWN
            h[is_top] = H_TOP
            expo = ~np.isfinite(f["gap"]) & ~is_top
            exposed_area += expo.sum() * self.face_area
            out.append((h, expo))
        phi = min(1.0, self.envelope_m2 / max(exposed_area, 1e-9))
        hs = []
        for (h, expo) in out:
            hs.append(h + expo * h_rad * phi)
        return hs

    def solve_unit(self, hs):
        """Three unit-power solutions (1 W into Q1, Q2, Q3). Returns T-rise fields [K/W]."""
        A = self.face_area
        diag = np.zeros(self.N)
        for f, h in zip(self.faces, hs):
            np.add.at(diag, f["cell"], h * A)
        M = (self.Kc + sp.diags(diag)).tocsr()
        ml = pyamg.smoothed_aggregation_solver(M, symmetry="symmetric", max_coarse=500)
        top = self.faces[4]
        sols = {}
        for q, fidx in self.die_faces.items():
            b = np.zeros(self.N)
            np.add.at(b, top["cell"][fidx], 1.0 / len(fidx))
            x = ml.solve(b, tol=1e-9, accel="cg", maxiter=200)
            sols[q] = x
        self._last = (M, diag)
        return sols

    def die_mean(self, x, q):
        return x[self.faces[4]["cell"][self.die_faces[q]]].mean()

    def surface_mean(self, x, hs):
        num = den = 0.0
        for f, h in zip(self.faces, hs):
            w = h.copy()
            num += (x[f["cell"]] * w).sum(); den += w.sum()
        return num / den


def evaluate(model, scenario, dTs=(10.0, 30.0, 60.0, 100.0)):
    """Unit responses at several film temperatures, interpolated later per load case."""
    tables = []
    for dT in dTs:
        hs = model.film(scenario, dT)
        sols = model.solve_unit(hs)
        R = {q: {r: model.die_mean(sols[q], r) for r in DIES} for q in DIES}      # R[src][die]
        smean = {q: model.surface_mean(sols[q], hs) for q in DIES}
        tmax = {q: sols[q].max() for q in DIES}
        G_film = sum((h * model.face_area).sum() for h in hs)
        tables.append(dict(dT=dT, R=R, smean=smean, tmax=tmax, G=G_film, sols=sols))
    return tables


def operating_point(model, tables, case, iface="alumina"):
    """Self-consistent temperatures for one load case."""
    tj = {"Q1": 100.0, "Q2": 100.0, "Q3": 100.0}
    dT = 30.0
    for _ in range(30):
        L = FL.case(case, tj_bridge=0.5 * (tj["Q1"] + tj["Q2"]))
        P = {"Q1": L["q1"], "Q2": L["q2"], "Q3": L["q3"]}
        # interpolate unit responses in dT
        ds = np.array([t["dT"] for t in tables])
        w = np.interp(dT, ds, np.arange(len(ds)))
        i0 = int(min(math.floor(w), len(ds) - 2)); a = w - i0
        lerp = lambda f: (1 - a) * f(tables[i0]) + a * f(tables[i0 + 1])
        sink = {r: lerp(lambda t: sum(P[q] * t["R"][q][r] for q in DIES)) for r in DIES}
        smean = lerp(lambda t: sum(P[q] * t["smean"][q] for q in DIES))
        tmax = lerp(lambda t: sum(P[q] * t["tmax"][q] for q in DIES))
        new_tj = {r: T_AMB + sink[r] + P[r] * (DIES[r]["rth_jc"] + FL.INTERFACES[iface][DIES[r]["pkg"]]) for r in DIES}
        if max(abs(new_tj[r] - tj[r]) for r in DIES) < 0.05 and abs(smean - dT) < 0.05:
            break
        tj = new_tj; dT = max(smean, 1.0)
    return dict(case=case, iface=iface, P=P, P_total=sum(P.values()),
                T_sink={r: T_AMB + sink[r] for r in DIES}, T_sink_max=T_AMB + tmax,
                T_surface_mean=T_AMB + smean, Tj=new_tj,
                R_sa=smean / sum(P.values()))


def plot(model, tables, op, scenario, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ds = np.array([t["dT"] for t in tables])
    i = int(np.argmin(abs(ds - (op["T_surface_mean"] - T_AMB))))
    x = sum(op["P"][q] * tables[i]["sols"][q] for q in DIES) + T_AMB
    T = np.full(model.solid.shape, np.nan)
    T[model.solid] = x
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.8), gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
    ext = [model.xs[0], model.xs[-1], model.xs[0], model.xs[-1]]
    vmin, vmax = np.nanmin(T), np.nanmax(T)
    ktop = np.argmin(abs(model.zs - (-0.25)))
    kf = np.argmin(abs(model.zs - (model.z_bottom + 3)))
    for ax, k, title in ((axs[0], ktop, "top face (under the PCB)"), (axs[1], kf, "3 mm above the fin tips")):
        im = ax.imshow(T[:, :, k].T, origin="lower", extent=ext, cmap="inferno", vmin=vmin, vmax=vmax)
        ax.set_title(title, fontsize=10); ax.set_xlabel("x east [mm]"); ax.set_ylabel("y north [mm]")
        for q, d in DIES.items():
            x0, y0, x1, y1 = d["rect"]
            ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="cyan", lw=1))
            ax.text(x0 + 0.5, y1 + 0.8, q, color="cyan", fontsize=8)
    jy = np.argmin(abs(model.xs - 16.7))
    sec = T[:, jy, :]
    im = axs[2].imshow(sec.T, origin="lower", aspect="auto", cmap="inferno", vmin=vmin, vmax=vmax,
                       extent=[model.xs[0], model.xs[-1], model.zs[0] - model.p / 2, model.zs[-1] + model.p / 2])
    axs[2].set_title("section y = +16.7 (through Q1 and Q3)", fontsize=10); axs[2].set_xlabel("x [mm]"); axs[2].set_ylabel("z [mm]")
    fig.colorbar(im, ax=axs[2], label="degC")
    fig.suptitle("%s, %s, case %s (%.1f W), Ta %.0f degC: sink max %.1f degC, Tj Q1 %.0f / Q2 %.0f / Q3 %.0f degC (%s)" % (
        model.name, scenario, op["case"], op["P_total"], T_AMB, op["T_sink_max"], op["Tj"]["Q1"], op["Tj"]["Q2"], op["Tj"]["Q3"], op["iface"]), fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


# ---------------------------------------------------------------- validation
def validate():
    """(1) a thin aluminium plate with uniform h must match the lumped result P/(h*A);
       (2) a single straight fin must match the analytic fin efficiency tanh(mL)/(mL)."""
    class Synth(Model):
        def __init__(self, solid, p, hfun):
            self.name = "synthetic"; self.solid = solid; self.p = p
            self.xs = (np.arange(solid.shape[0]) + 0.5) * p; self.zs = (np.arange(solid.shape[2]) + 0.5) * p
            self.idx = -np.ones(solid.shape, np.int64); self.idx[solid] = np.arange(solid.sum()); self.N = int(solid.sum())
            self._conduction()
            s = solid; faces = []
            for ax in range(3):
                for sign in (+1, -1):
                    nb = np.zeros_like(s); src = [slice(None)] * 3; dst = [slice(None)] * 3
                    if sign > 0: src[ax] = slice(1, None); dst[ax] = slice(0, -1)
                    else: src[ax] = slice(0, -1); dst[ax] = slice(1, None)
                    nb[tuple(dst)] = s[tuple(src)]; bnd = s & ~nb; ii, jj, kk = np.nonzero(bnd)
                    faces.append(dict(cell=self.idx[bnd], ax=ax, sign=sign, i=ii, j=jj, k=kk))
            self.faces = faces; self.face_area = (p * 1e-3) ** 2; self.hfun = hfun
    # (1) 40 x 40 x 2 mm plate, h = 10 everywhere, 1 W in the middle
    s = np.ones((80, 80, 4), bool); m = Synth(s, 0.5, None)
    hs = [np.full(len(f["cell"]), 10.0) for f in m.faces]
    A = m.face_area; diag = np.zeros(m.N)
    for f, h in zip(m.faces, hs): np.add.at(diag, f["cell"], h * A)
    M = (m.Kc + sp.diags(diag)).tocsr(); b = np.zeros(m.N); b[m.idx[40, 40, 3]] = 1.0
    x = sp.linalg.spsolve(M.tocsc(), b)
    area = 2 * (40 * 40 + 2 * 40 * 2) * 1e-6
    print("validate 1 (energy balance): film-weighted mean rise %.3f K, P/(h*A) %.3f K" % ((x * diag).sum() / diag.sum(), 1 / (10 * area)))
    # (2) fin 2 mm thick, 30 mm long, 10 mm wide, base held by a 1 W flux, h = 100 on the fin faces (efficiency ~0.84)
    t, Lf, wd, p = 2.0, 30.0, 10.0, 0.25
    s = np.ones((int(Lf / p), int(wd / p), int(t / p)), bool); m = Synth(s, p, None)
    hs = []
    for f in m.faces:
        h = np.full(len(f["cell"]), 100.0)
        if f["ax"] == 0 and f["sign"] < 0: h[:] = 0.0            # root face: heat input, no film
        if f["ax"] == 1: h[:] = 0.0                               # fin edges along the width: adiabatic (2D fin)
        hs.append(h)
    diag = np.zeros(m.N)
    for f, h in zip(m.faces, hs): np.add.at(diag, f["cell"], h * m.face_area)
    M = (m.Kc + sp.diags(diag)).tocsr(); b = np.zeros(m.N)
    root = m.idx[0, :, :].ravel(); b[root] = 1.0 / len(root)
    x = sp.linalg.spsolve(M.tocsc(), b)
    eta_num = 1.0 / (100.0 * (2 * Lf + t) * wd * 1e-6 * x[root].mean())
    mm = math.sqrt(2 * 100.0 / (K_AL * t * 1e-3)); Lc = (Lf + t / 2) * 1e-3
    eta = math.tanh(mm * Lc) / (mm * Lc)
    print("validate 2: fin efficiency, voxel model %.4f, analytic (corrected length) %.4f" % (eta_num, eta))


def main(argv):
    if "--validate" in argv:
        validate(); return
    files = [a for a in argv if a.endswith(".json")]
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    summary = []
    for fpath in files:
        t0 = time.time()
        m = Model(fpath)
        if os.environ.get("HS_TAG"):
            m.name += "-" + os.environ["HS_TAG"]
        print("\n%s: %d cells, voxel volume %.1f cm3 (STEP %.1f), envelope %.0f cm2" % (
            m.name, m.N, m.volume_cm3, m.step_volume_cm3, m.envelope_m2 * 1e4))
        res = dict(name=m.name, mass_g=m.step_volume_cm3 * 2.70, scenarios={})
        for sc in SCENARIOS:
            tables = evaluate(m, sc)
            ops = {}
            for case in FL.CASES:
                for iface in ("alumina", "silpad900s", "bare"):
                    ops["%s|%s" % (case, iface)] = operating_point(m, tables, case, iface)
            res["scenarios"][sc] = dict(ops=ops, R_sa_by_dT={t["dT"]: 1.0 / t["G"] for t in tables})
            op = ops["max_quiet|alumina"]
            plot(m, tables, op, sc, os.path.join(HERE, "results", "%s-%s.png" % (m.name, sc)))
            for case in FL.CASES:
                o = ops[case + "|alumina"]
                print("  %-9s %-14s %5.1f W  sink max %6.1f  mean %6.1f  Tj Q1 %6.1f Q2 %6.1f Q3 %6.1f   (Q3 w/ Sil-Pad %6.1f)  R_sa %.2f K/W" % (
                    sc, case, o["P_total"], o["T_sink_max"], o["T_surface_mean"], o["Tj"]["Q1"], o["Tj"]["Q2"], o["Tj"]["Q3"],
                    ops[case + "|silpad900s"]["Tj"]["Q3"], o["R_sa"]))
        json.dump(res, open(os.path.join(HERE, "results", m.name + ".json"), "w"), indent=1)
        print("  (%.0f s)" % (time.time() - t0))
        summary.append(res)


if __name__ == "__main__":
    main(sys.argv[1:])
