"""Half-bridge: SG3525 OUTA timing -> IR2104 (behavioural: 680 ns on / 150 ns off delays, 520 ns dead time, ~130 mA source /
270 mA sink) -> R2/R3 10 ohm -> IRFP260N x2, snubbers R5C9/R6C10, bootstrap D1/C6, Q3 fully on (gate at idle 14.5 V).
Load: J1 primary -> C24 2.2u -> GND. The transformer is not designed yet: ASSUMED leakage 5 uH, magnetising 50 uH,
arc load reflected as a resistor Rarc across the magnetising inductance."""
import sys, numpy as np, ngs, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[0].endswith('sim_bridge.py') else 46e3   # carrier, Hz
T = 1 / F; TDIS = 0.6e-6                       # SG3525 discharge (output blanking) with CT 1n, RD 200
INH = T / 2 - TDIS                             # OUTA high time
def net(Rarc, ISRC=0.13, ISNK=0.27):
    return f"""bridge
.include models.lib
V24 a24 0 24
Rs24 a24 p24 0.05
C20 p24 c20e 2000u
Rc20 c20e 0 0.03
C1 p24 0 200n
Vq3g g3 0 14.5
M3 bus g3 p24 IRF9540N
C25 bus 0 100n
Vq1 bus d1 0
M1 d1 g1 hb IRFP260N
Vq2 hb d2 0
M2 d2 g2 0 IRFP260N
R5 bus sn1 100
C9 sn1 hb 10n
R6 hb sn2 100
C10 sn2 0 10n
V15 p15 0 14.76
D1 p15 vb US1M
C6 vb hb 100n
* IR2104 command timing (IN = SG3525 OUTA)
VH ch 0 PULSE(0 1 {0.68e-6} 10n 10n {INH+0.15e-6-0.68e-6} {T})
VL cl 0 PULSE(0 1 {INH+0.68e-6} 10n 10n {T-INH+0.15e-6-0.68e-6} {T})
BHs vb ho I = V(ch) > 0.5 ? {ISRC}*tanh(V(vb,ho)/({ISRC}*10)) : 0
BHk ho hb I = V(ch) > 0.5 ? 0 : {ISNK}*tanh(V(ho,hb)/({ISNK}*5))
BLs p15 lo I = V(cl) > 0.5 ? {ISRC}*tanh(V(p15,lo)/({ISRC}*10)) : 0
BLk lo 0 I = V(cl) > 0.5 ? 0 : {ISNK}*tanh(V(lo)/({ISNK}*5))
Rho ho hb 1Meg
Rlo lo 0 1Meg
Cho ho hb 20p
Clo lo 0 20p
R2 ho g1 10
R3 lo g2 10
Vpri hb p1 0
Lk p1 n1 5u
Lm n1 pr 50u
Rarc n1 pr {Rarc}
C24 pr 0 2.2u
.ic v(pr)=11.9 v(vb)=28 v(hb)=0 v(p24)=24 v(c20e)=24 v(bus)=23.9 v(sn1)=23.9 v(p15)=14.76
.options method=gear reltol=1e-3
.end
"""
def main():
  rep = []
  for Rarc in (3.0, 10.0):
      r = ngs.run(net(Rarc), ('tran 5n %g 0 10n uic' % (60 * T),))
      t = r['time']; m = t > t[-1] - 4 * T
      i1, i2, ip = -r['vq1#branch'], -r['vq2#branch'], -r['vpri#branch']
      # SPICE source current is + into the + node; Vq1 bus->d1 carries drain current of M1 as -branch? check sign by mean
      i1 = i1 if i1[m].mean() > 0 else -i1
      i2 = i2 if np.abs(i2[m]).max() == np.abs(i2[m]).max() else i2
      tm = t[m]; dt = np.gradient(tm)
      avg = lambda y: np.sum(y * dt) / (tm[-1] - tm[0])
      vds1 = r['bus'][m] - r['hb'][m]; vds2 = r['hb'][m]
      p1 = avg(vds1 * i1[m]); p2 = avg(vds2 * (-r['vq2#branch'][m]) * np.sign(avg(-r['vq2#branch'][m]) or 1))
      vgs1 = r['g1'][m] - r['hb'][m]; vgs2 = r['g2'][m]
      both = (vgs1 > 3.0) & (vgs2 > 3.0)
      pin = avg(24 * (-r['v24#branch'][m]))
      rep.append(f"Rarc={Rarc:4.1f} ohm, f={F/1e3:.1f} kHz:  input power {pin:.1f} W, primary current {np.sqrt(avg(ip[m]**2)):.2f} A rms / {np.abs(ip[m]).max():.1f} A pk")
      rep.append(f"   Q1 loss {p1:.2f} W, Q2 loss {abs(p2):.2f} W (conduction + switching, approx models)")
      def edge(v, up=True):
          hi = v.max(); a = np.where(np.diff((v > 0.1*hi).astype(int)) == (1 if up else -1))[0]; b = np.where(np.diff((v > 0.9*hi).astype(int)) == (1 if up else -1))[0]
          if not len(a) or not len(b): return float('nan')
          return 1e9 * abs(tm[b[0]] - tm[a[0]]) if up else 1e9 * abs(tm[a[0]] - tm[b[0]])
      rep.append(f"   gate Vgs: Q1 max {vgs1.max():.1f} V, Q2 max {vgs2.max():.1f} V;  Q2 gate rise 10-90% {edge(vgs2):.0f} ns, fall {edge(vgs2, False):.0f} ns")
      # dead time seen at the FETs: Q1 Vgs below 3 V -> Q2 Vgs above 3 V
      off1 = tm[np.where(np.diff((vgs1 > 3).astype(int)) == -1)[0]]; on2 = tm[np.where(np.diff((vgs2 > 3).astype(int)) == 1)[0]]
      if len(off1) and len(on2):
          d = [x - y for x in on2 for y in off1 if 0 < x - y < T/2]
          rep.append(f"   effective dead time (Q1 Vgs<3 V to Q2 Vgs>3 V): {1e9*min(d):.0f} ns" if d else "   dead time: n/a")
      rep.append(f"   both gates > 3 V at once: {1e9*np.sum(dt[both]):.0f} ns per 4 cycles;  peak Q1 drain current {i1[m].max():.1f} A")
      rep.append(f"   bootstrap VB-VS min {np.min(r['vb'][m]-r['hb'][m]):.1f} V;  C24 voltage {r['pr'][m].min():.2f}..{r['pr'][m].max():.2f} V;  24Vbus {r['bus'][m].min():.2f}..{r['bus'][m].max():.2f} V")
      rep.append(f"   switch node overshoot {r['hb'][m].max():.1f} V / undershoot {r['hb'][m].min():.1f} V")
      if Rarc == 3.0:
          fig, ax = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
          us = (tm - tm[0]) * 1e6
          ax[0].plot(us, vgs1, label='Q1 Vgs (high side)'); ax[0].plot(us, vgs2, label='Q2 Vgs (low side)'); ax[0].legend(); ax[0].set_ylabel('V')
          ax[1].plot(us, r['hb'][m], label='switch node HB_VS'); ax[1].plot(us, r['pr'][m], label='C24 (PRI_RET)'); ax[1].legend(); ax[1].set_ylabel('V')
          ax[2].plot(us, ip[m], label='primary current'); ax[2].plot(us, i1[m], label='Q1 drain', alpha=.7); ax[2].legend(); ax[2].set_ylabel('A'); ax[2].set_xlabel('us')
          for a in ax: a.grid(alpha=.3)
          ax[0].set_title('Half-bridge at %.0f kHz, assumed transformer (Lk 5 uH, Lm 50 uH, arc 3 ohm reflected)' % (F/1e3))
          plt.tight_layout(); plt.savefig(ngs.out('bridge.png'), dpi=110)
  print('\n'.join(rep))

if __name__ == '__main__':
    main()
