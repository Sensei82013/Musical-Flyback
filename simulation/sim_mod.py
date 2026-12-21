"""Modulator: jack -> C21 -> R8 -> VR2 -> R10 -> bias node (R12/R13) -> TL072 follower -> R18 -> Q3 gate (D4 clamp).
Q3 (IRF9540N) source on +24V, drain = 24Vbus. The bridge is modelled as a resistor RL from 24Vbus to GND."""
import numpy as np, ngs, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
LIB = '.include models.lib\n'
def net(a, RL, amp, f=1000, extra=''):
    a = min(max(a, 1e-3), 0.999)
    return f"""mod
{LIB}
V24 p24 0 24
Vs s0 0 SIN(0 {amp} {f})
Rsrc s0 s 100
C21 s c21n 10u
R8 c21n r8 10k
Rvt r8 w {(1-a)*1e4}
Rvb w 0 {a*1e4}
R10 w vp 100k
R12 p24 vp 33k
R13 vp 0 100k
X1 vp out out p24 0 TL072BUF
R18 out g 100
D4 g p24 BZT52C15
M3 bus g p24 IRF9540N
RL bus 0 {RL}
C25 bus 0 100n
D3 w env D1N4148
C23 env 0 2.2u
R9 env 0 47k
R11 env 0 10k
{extra}
.end
"""
out = []
# 1) operating point vs volume setting and load
for RL in (12, 48):
    for a in (0.0, 0.5, 1.0):
        r = ngs.run(net(a, RL, 0), ('op',))
        out.append('OP  RL=%2d ohm  VR2=%3d%%  vp=%.2f V  gate=%.2f V  Vsg=%.2f V  24Vbus=%.2f V  wiper=%.2f V  env=%.2f V  P(Q3)=%.2f W'
                   % (RL, a*100, r['vp'][0], r['g'][0], 24-r['g'][0], r['bus'][0], r['w'][0], r['env'][0], (24-r['bus'][0])*r['bus'][0]/RL))
# 2) transfer: force the gate voltage, see where Q3 starts to control the bus
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
for RL in (12, 48):
    n = net(0.5, RL, 0).replace('R18 out g 100', 'R18 out gx 100\nVg g 0 DC 14').replace('D4 g p24', 'D4 gx p24')
    r = ngs.run(n, ('dc vg 10 24 0.02',))
    vg = r.get('v-sweep', r.get('vg-sweep', r['g'])); vb = r['bus']
    ax[0].plot(vg, vb, label='RL=%d ohm' % RL)
    lin = vg[(vb > 0.1*vb.max()) & (vb < 0.9*vb.max())]
    out.append('TRANSFER RL=%2d: bus goes 90%%->10%% for gate %.2f..%.2f V (Vsg %.2f..%.2f V)' % (RL, lin.min(), lin.max(), 24-lin.min(), 24-lin.max()))
ax[0].axvline(14.46, ls='--', c='gray'); ax[0].text(14.6, 2, 'idle gate\n(VR2 mid)', fontsize=8)
ax[0].set_xlabel('Q3 gate voltage (V)'); ax[0].set_ylabel('24Vbus (V)'); ax[0].set_title('Q3 control range'); ax[0].legend(); ax[0].grid(alpha=.3)
# 3) audio: 1 kHz at full volume, three levels
for amp in (0.5, 1.0, 2.0):
    r = ngs.run(net(1.0, 12, amp), ('tran 2u 8m 4m',))
    t = r['time']; m = t > 5e-3
    out.append('AUDIO VR2=100%% RL=12  in %.1f Vpk: gate %.2f..%.2f V, 24Vbus %.3f..%.3f V (swing %.1f mV pp)'
               % (amp, r['g'][m].min(), r['g'][m].max(), r['bus'][m].min(), r['bus'][m].max(), 1e3*np.ptp(r['bus'][m])))
    if amp == 1.0:
        ax[1].plot(t[m]*1e3, r['bus'][m], label='24Vbus'); ax[1].plot(t[m]*1e3, r['g'][m], label='Q3 gate')
ax[1].set_xlabel('ms'); ax[1].set_ylabel('V'); ax[1].set_title('1 kHz, 1 Vpk input, full volume, 12 ohm bridge load'); ax[1].legend(); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(ngs.out('mod.png'), dpi=110)
print('\n'.join(out))
