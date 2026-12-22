"""FET power losses for the Musical Flyback round board (Q1/Q2 half-bridge, Q3 linear modulator).

Run:  python fet_losses.py            -> prints the tables, writes results/losses.json
The thermal model (thermal_model.py) imports this file, so Q1/Q2 conduction loss is
re-evaluated at the junction temperature it finds (Rds(on) rises with temperature).

Model (all assumptions are listed in README.md, "Loss model"):
  * 24Vbus = V_IDLE + A*sin(wt): the closed-loop modulator idles the bus at 12 V and swings it
    2..22 V (AGENTS.md 5.4).  A = audio amplitude on the bus, 0..10 V.
  * The half-bridge + transformer + arc is an equivalent resistor R_eq seen from 24Vbus:
    P_bridge = Vbus^2 / R_eq.  R_eq is unknown until the transformer is measured, so two values:
      - 13.4 ohm: the ngspice run with the assumed transformer and a 3 ohm arc (43 W at 24 V)
      - 4.4 ohm : the worst case the board allows, J6's 5 A rating reached at the 22 V bus peak
  * Primary current is near-sinusoidal (series C24 + leakage resonance): fundamental of the
    +-Vbus/2 square wave, rms = (sqrt2/pi)*Vbus = 0.450*Vbus, power factor 1.
    Check: 24 V, 13.4 ohm -> 3.98 A rms, ngspice gave 3.6 A rms.
  * Each bridge FET carries half the cycle: I_fet,rms = I_p / sqrt2 (dead time ignored, 1.6 %).
  * Switching, two bounds:
      soft : near-ZVS as in the ngspice run, only Coss loss
      hard : turn-off at the current peak every cycle + body-diode reverse recovery (Qrr) every
             cycle, i.e. operating off resonance.  Turn-on assumed ZVS in both.
  * Q3 is a series pass element: P_Q3 = (Vin - Vbus) * Vbus / R_eq, time-averaged.
  * Everything is averaged over the audio cycle; the heatsink's time constant is minutes, the
    junction's ~10 ms, so the average sets the temperatures.  Duty = 100 % (continuous play).
"""
import json, math, os

F_SW = 46e3            # bridge frequency [Hz] (VR3 mid-travel)
V_IDLE = 12.0          # 24Vbus idle [V]
K_PRI = math.sqrt(2) / math.pi   # primary rms volts per bus volt (fundamental of +-Vbus/2)

# Datasheet figures [DOC] (Infineon/IR IRFP260NPbF and IRF9540NPbF datasheets)
IRFP260N = dict(rds25=0.040,     # ohm, max, Vgs 10 V (gate drive is ~14 V)
                rds_tc=0.008,    # per degC: 2.0x at 150 degC, read off the normalised Rds(on) curve [REASONED]
                qrr=1.9e-6,      # C typ (2.8 uC max) at 28 A, 100 A/us
                coss=0.79e-9,    # F typ at 25 V [UNVERIFIED, small anyway]
                t_off=0.30e-6,   # s, drain voltage transition at turn-off: from the ngspice gate run
                rth_jc=0.50,     # degC/W max
                tj_max=175.0)
IRF9540N = dict(rth_jc=1.10, tj_max=175.0)

# Case-to-sink interfaces [degC/W]
INTERFACES = {
    # Bergquist Sil-Pad 900S (TSP 1600S), 0.23 mm: TO-220 2.9 degC/W at 50 psi [DOC];
    # TO-247 scaled by tab area (3.31 / 1.57 cm^2) [REASONED]
    "silpad900s": {"TO-220": 2.9, "TO-247": 1.4, "thick": 0.23},
    # 0.635 mm alumina (Al2O3) washer + thermal grease both faces [REASONED: 0.15 bulk + 2 grease films]
    "alumina":    {"TO-220": 0.9, "TO-247": 0.45, "thick": 0.635},
    # bare tab + grease, no insulator: datasheet RthCS "flat, greased" [DOC]
    "bare":       {"TO-220": 0.5, "TO-247": 0.24, "thick": 0.05},
}

LOADS = {
    "sim":   dict(r_eq=13.4, label="ngspice load (assumed transformer, 3 ohm arc): 43 W at 24 V"),
    "max":   dict(r_eq=22.0 / 5.0, label="board limit: J6's 5 A at the 22 V bus peak"),
}


def _avg(fn, a, n=360):
    return sum(fn(V_IDLE + a * math.sin(2 * math.pi * i / n)) for i in range(n)) / n


def losses(load="max", amp=0.0, vin=24.0, switching="hard", tj_bridge=100.0):
    """Average losses [W] for one operating point. amp = audio amplitude on the bus [V]."""
    r = LOADS[load]["r_eq"] if isinstance(load, str) else float(load)
    f = IRFP260N
    rds = f["rds25"] * (1 + f["rds_tc"] * (tj_bridge - 25.0))

    def ip2(v):                     # primary current squared [A^2]
        return (v / (K_PRI * r)) ** 2

    cond = _avg(lambda v: ip2(v) / 2 * rds, amp)                     # per FET
    coss = _avg(lambda v: 0.5 * f["coss"] * v * v * F_SW, amp)
    if switching == "hard":
        sw = _avg(lambda v: 0.5 * v * math.sqrt(2 * ip2(v)) * f["t_off"] * F_SW, amp)
        rr = _avg(lambda v: f["qrr"] * v * F_SW, amp)
    else:
        sw = rr = 0.0
    p_fet = cond + coss + sw + rr
    p_q3 = _avg(lambda v: (vin - v) * v / r, amp)
    p_bridge = _avg(lambda v: v * v / r, amp)
    i_in = _avg(lambda v: v / r, amp)
    return dict(load=load, r_eq=r, amp=amp, vin=vin, switching=switching, tj_bridge=tj_bridge,
                rds=rds, i_pri_rms=math.sqrt(_avg(ip2, amp)),
                q12_cond=cond, q12_sw=sw, q12_rr=rr, q12_coss=coss, q1=p_fet, q2=p_fet,
                q3=p_q3, p_bridge=p_bridge, i_supply_avg=i_in, i_supply_peak=(V_IDLE + amp) / r,
                total_heatsink=2 * p_fet + p_q3)


# Operating points used by the thermal model.  "amp 0" = gate open on quiet music: the bus
# sits at 12 V, where Q3 drops the most.  That is the worst sustained case for Q3.
CASES = {
    "typical":  dict(load="sim", amp=4.0, vin=24.0, switching="soft"),
    "sim_worst": dict(load="sim", amp=0.0, vin=24.0, switching="hard"),
    "max_loud": dict(load="max", amp=10.0, vin=24.0, switching="hard"),
    "max_quiet": dict(load="max", amp=0.0, vin=24.0, switching="hard"),
    "max_quiet_26V": dict(load="max", amp=0.0, vin=26.4, switching="hard"),
}


def case(name, tj_bridge=100.0):
    return losses(tj_bridge=tj_bridge, **CASES[name])


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rows = {k: case(k) for k in CASES}
    hdr = f"{'case':15s} {'R_eq':>5s} {'A':>4s} {'Vin':>5s} {'sw':>4s} {'Ipri':>5s} {'cond':>5s} {'swit':>5s} {'Qrr':>5s} {'Q1/Q2':>6s} {'Q3':>6s} {'total':>6s} {'Iin':>5s}"
    print("Losses at Tj(Q1/Q2) = 100 degC (Rds = %.0f mOhm)" % (rows["typical"]["rds"] * 1e3))
    print(hdr)
    for k, d in rows.items():
        print(f"{k:15s} {d['r_eq']:5.1f} {d['amp']:4.0f} {d['vin']:5.1f} {d['switching'][:4]:>4s} {d['i_pri_rms']:5.2f} "
              f"{d['q12_cond']:5.2f} {d['q12_sw']:5.2f} {d['q12_rr']:5.2f} {d['q1']:6.2f} {d['q3']:6.2f} {d['total_heatsink']:6.1f} {d['i_supply_avg']:5.2f}")
    print("\nQ3 vs audio amplitude (max load, 24 V):", ", ".join(f"A={a}: {losses('max', a)['q3']:.1f} W" for a in (0, 2.5, 5, 7.5, 10)))
    os.makedirs(os.path.join(here, "results"), exist_ok=True)
    json.dump(dict(cases=CASES, at_tj100=rows, interfaces=INTERFACES, irfp260n=IRFP260N, irf9540n=IRF9540N),
              open(os.path.join(here, "results", "losses.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
