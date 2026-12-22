"""Preview renders of every heatsink STL and the comparison tables/chart from results/*.json.

    python make_report.py            -> results/preview-<variant>.png, results/compare.png,
                                        results/summary.md (tables pasted into README.md)
"""
import glob, json, os, struct
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
VARIANTS = ["A-plate", "B-straight", "C-radial", "D-pins", "E-radial-fan", "F-radial-deep", "G-straight-fan", "H-skirt-fan",
            "I-short-fan", "J-mid-fan", "L-wide-fan", "K-plate6"]
CASES = ["typical", "sim_worst", "max_loud", "max_quiet", "max_quiet_26V"]
SCEN = ["fins-down", "vertical", "fan"]


def read_stl(path):
    data = open(path, "rb").read()
    if data[:5] == b"solid" and b"facet" in data[:400]:
        v = [list(map(float, l.split()[1:4])) for l in data.decode().splitlines() if l.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack("<I", data[80:84])[0]
    a = np.frombuffer(data[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def render(tri, elev, azim, size=520):
    """Orthographic z-buffer render of a triangle soup, Lambert shading. Returns an RGB array."""
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])   # toward the viewer
    right = np.cross([0, 0, 1], view); right /= np.linalg.norm(right)
    up = np.cross(view, right)
    P = tri.reshape(-1, 3)
    u, v, d = P @ right, P @ up, P @ view
    sc = (size - 20) / 110.0
    U = (u * sc + size / 2).reshape(-1, 3); Vv = (size / 2 - v * sc).reshape(-1, 3); D = d.reshape(-1, 3)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    light = 0.6 * view + 0.5 * up + 0.3 * right; light /= np.linalg.norm(light)
    shade = 0.25 + 0.75 * np.abs(nrm @ light)
    zbuf = np.full((size, size), -np.inf); img = np.ones((size, size))
    for t in range(len(tri)):
        x0, x1 = int(max(np.floor(U[t].min()), 0)), int(min(np.ceil(U[t].max()), size - 1))
        y0, y1 = int(max(np.floor(Vv[t].min()), 0)), int(min(np.ceil(Vv[t].max()), size - 1))
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax_, bx, cx), (ay, by, cy) = U[t], Vv[t]
        den = (by - cy) * (ax_ - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax_ - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any():
            continue
        z = w0 * D[t, 0] + w1 * D[t, 1] + w2 * D[t, 2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        hit = m & (z > sub)
        sub[hit] = z[hit]
        img[y0:y1 + 1, x0:x1 + 1][hit] = shade[t]
    rgb = np.stack([img * 0.78, img * 0.80, img * 0.86], -1)
    rgb[np.isinf(zbuf)] = 1.0
    return np.clip(rgb, 0, 1)


def preview(name):
    tri = read_stl(os.path.join(HERE, "step", "HS-%s.stl" % name))
    fig, axs = plt.subplots(1, 2, figsize=(10, 5))
    for ax, (elev, azim, title) in zip(axs, ((-32, -55, "from below (fins)"), (38, -55, "top (FET side, faces the PCB)"))):
        ax.imshow(render(tri, elev, azim)); ax.set_axis_off(); ax.set_title(title, fontsize=9)
    fig.suptitle("HS-%s" % name, fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "preview-%s.png" % name), dpi=100); plt.close(fig)


def tables():
    res = {}
    for v in VARIANTS + ["C-radial-1mm"]:
        p = os.path.join(RES, "HS-%s.json" % v)
        if os.path.exists(p):
            res[v] = json.load(open(p))
    out = []
    out.append("| Variant | Mass | Cooling | R_sa at 39 W | Sink max, typical (10 W) | Q3 Tj, typical | Sink max, board limit (39 W) | Q1/Q2/Q3 Tj, board limit |")
    out.append("|---|---|---|---|---|---|---|---|")
    for v, r in res.items():
        if v.endswith("1mm"):
            continue
        for sc in SCEN:
            if sc == "fan" and v in ("A-plate",):
                continue
            ops = r["scenarios"][sc]["ops"]
            t, m = ops["typical|alumina"], ops["max_quiet|alumina"]
            out.append("| %s | %.0f g | %s | %.2f K/W | %.0f °C | %.0f °C | %.0f °C | %.0f / %.0f / %.0f °C |" % (
                v, r["mass_g"], sc, m["R_sa"], t["T_sink_max"], t["Tj"]["Q3"], m["T_sink_max"],
                m["Tj"]["Q1"], m["Tj"]["Q2"], m["Tj"]["Q3"]))
    out.append("")
    out.append("Q3 junction at the board limit (max_quiet, 39 W, Ta 30 °C) by Q3 insulator:")
    out.append("")
    out.append("| Variant | Cooling | Sil-Pad 900S | alumina + grease | bare tab + grease (live heatsink) |")
    out.append("|---|---|---|---|---|")
    for v, r in res.items():
        if v.endswith("1mm"):
            continue
        for sc in SCEN:
            ops = r["scenarios"][sc]["ops"]
            out.append("| %s | %s | %.0f °C | %.0f °C | %.0f °C |" % (v, sc, ops["max_quiet|silpad900s"]["Tj"]["Q3"],
                                                              ops["max_quiet|alumina"]["Tj"]["Q3"], ops["max_quiet|bare"]["Tj"]["Q3"]))
    if "C-radial-1mm" in res and "C-radial" in res:
        a = res["C-radial"]["scenarios"]["fins-down"]["ops"]["max_quiet|alumina"]
        b = res["C-radial-1mm"]["scenarios"]["fins-down"]["ops"]["max_quiet|alumina"]
        out.append("")
        out.append("Grid check, C-radial fins-down board limit: 0.5 mm cells sink max %.1f °C / Q3 Tj %.1f °C; 1.0 mm cells %.1f °C / %.1f °C." % (
            a["T_sink_max"], a["Tj"]["Q3"], b["T_sink_max"], b["Tj"]["Q3"]))
    open(os.path.join(RES, "summary.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("\n".join(out))
    return res


def chart(res):
    names = [v for v in VARIANTS if v in res]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    w = 0.26
    colors = {"fins-down": "#4C78A8", "vertical": "#72B7B2", "fan": "#E45756"}
    for ax, case, title in ((axs[0], "typical", "Typical load (ngspice transformer, ~10 W)"),
                            (axs[1], "max_quiet", "Board limit (J6 5 A, ~39 W)")):
        for i, sc in enumerate(SCEN):
            vals = [res[n]["scenarios"][sc]["ops"][case + "|alumina"]["Tj"]["Q3"] for n in names]
            ax.bar(np.arange(len(names)) + (i - 1) * w, vals, w, label=sc, color=colors[sc])
        tr = ax.get_yaxis_transform()
        ax.axhline(125, color="k", lw=0.8, ls="--"); ax.text(1.01, 125, "125 °C\ndesign limit", fontsize=8, va="center", transform=tr)
        ax.axhline(175, color="#888", lw=0.8, ls=":"); ax.text(1.01, 175, "175 °C\nabs. max", fontsize=8, va="center", color="#666", transform=tr)
        ax.set_xticks(np.arange(len(names))); ax.set_xticklabels(names, rotation=20, fontsize=8)
        ax.set_ylabel("Q3 junction [°C], alumina insulator, Ta 30 °C"); ax.set_title(title, fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "compare.png"), dpi=110); plt.close(fig)


def assembly(name="J-mid-fan"):
    path = os.path.join(HERE, "step", "assembly-%s.stl" % name)
    if not os.path.exists(path):
        return
    tri = read_stl(path)
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.5))
    for ax, (elev, azim, title) in zip(axs, ((-25, -60, "from below"), (8, -90, "side, looking north"))):
        ax.imshow(render(tri, elev, azim, size=640)); ax.set_axis_off(); ax.set_title(title, fontsize=9)
    fig.suptitle("Board + HS-%s (FETs screwed through the PCB into the heatsink)" % name, fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "assembly-%s.png" % name), dpi=100); plt.close(fig)


if __name__ == "__main__":
    assembly()
    for v in VARIANTS:
        if os.path.exists(os.path.join(HERE, "step", "HS-%s.stl" % v)):
            preview(v)
    r = tables()
    if r:
        chart(r)
