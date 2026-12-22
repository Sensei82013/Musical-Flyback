"""Two follow-ups on one heatsink (default G-straight-fan):

  1. sensitivity of the fins-down result to F_DOWN, the downward-facing-array penalty, the least
     certain input of the model (0.35 / 0.5 / 0.7)
  2. the largest bridge load each cooling case supports before a junction reaches 125 degC
     (alumina insulators, gate open on quiet music = Q3's worst), expressed as R_eq, supply current
     and heat into the heatsink

    python sensitivity.py [results/slices/HS-G-straight-fan.json]  -> results/sensitivity.json
"""
import json, os, sys
import numpy as np
import thermal_model as TM
import fet_losses as FL

HERE = os.path.dirname(os.path.abspath(__file__))
src = next((a for a in sys.argv[1:] if a.endswith(".json")), os.path.join(HERE, "results", "slices", "HS-G-straight-fan.json"))
m = TM.Model(src)
out = dict(name=m.name, f_down={}, load_limit={})

for f in (0.35, 0.5, 0.7):
    TM.F_DOWN = f
    tab = TM.evaluate(m, "fins-down")
    o = TM.operating_point(m, tab, "max_quiet", "alumina")
    t = TM.operating_point(m, tab, "typical", "alumina")
    out["f_down"][f] = dict(typical_sink=t["T_sink_max"], typical_q3=t["Tj"]["Q3"], max_sink=o["T_sink_max"], max_q3=o["Tj"]["Q3"])
    print("F_DOWN %.2f: typical sink %.1f Q3 %.1f | board limit sink %.1f Q3 %.1f degC" % (f, t["T_sink_max"], t["Tj"]["Q3"], o["T_sink_max"], o["Tj"]["Q3"]))
TM.F_DOWN = 0.5

for sc in TM.SCENARIOS:
    tab = TM.evaluate(m, sc)
    lim = None
    for r in np.arange(40.0, 4.0, -0.25):
        FL.CASES["_scan"] = dict(load=float(r), amp=0.0, vin=24.0, switching="hard")
        o = TM.operating_point(m, tab, "_scan", "alumina")
        if max(o["Tj"].values()) > 125.0:
            break
        L = FL.losses(load=float(r), amp=0.0, vin=24.0, switching="hard")
        lim = dict(r_eq=float(r), i_supply=L["i_supply_avg"], p_bridge=L["p_bridge"], p_heatsink=o["P_total"],
                   q3=o["P"]["Q3"], tj=o["Tj"], sink_max=o["T_sink_max"])
    out["load_limit"][sc] = lim
    if lim:
        print("%-9s: Tj <= 125 degC down to R_eq %.2f ohm: %.2f A from 24 V, bridge %.0f W, heatsink %.1f W (Q3 %.1f W), sink max %.0f degC" % (
            sc, lim["r_eq"], lim["i_supply"], lim["p_bridge"], lim["p_heatsink"], lim["q3"], lim["sink_max"]))
FL.CASES.pop("_scan", None)
json.dump(out, open(os.path.join(HERE, "results", "sensitivity.json"), "w"), indent=1)
