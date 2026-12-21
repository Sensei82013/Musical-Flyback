"""Noise gate + SG3525 soft-start. Real input chain (C21, R8, VR2, R10 to the bias node, D3, C23, R9||R11),
LM393 vs VR1 threshold, R17 pull-up to +15 V on SG3525 /SHUTDOWN (pin 10). SG3525 behavioural: shutdown >0.8 V
discharges C26 and stops the outputs; otherwise C26 charges at 50 uA; PWM duty ~ (Vss-0.9)/(3.3-0.9) of max.
1 kHz tone burst from 20 ms to 220 ms."""
import numpy as np, ngs, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def net(a, amp, vth):
    a = min(max(a, 1e-3), 0.999)
    return f"""gate
.include models.lib
V24 p24 0 24
V15 p15 0 14.76
Vs s0 0 SIN(0 {amp} 1k 20m)
Sw s0 s ctl 0 SWM
Vctl ctl 0 PWL(0 1 220m 1 220.01m 0)
.model SWM SW(Ron=100 Roff=1G Vt=0.5)
C21 s c21n 10u
R8 c21n r8 10k
Rvt r8 w {(1-a)*1e4}
Rvb w 0 {a*1e4}
R10 w vp 100k
R12 p24 vp 33k
R13 vp 0 100k
D3 w env D1N4148
C23 env 0 2.2u
R9 env 0 47k
R11 env 0 10k
Vth th 0 {vth}
X3 th env sd 0 LM393
R17 p15 sd 4.7k
C26 ss 0 1u
Bss 0 ss I = V(sd) < 0.8 ? (V(ss) < 5 ? 50u : 0) : -V(ss)/200
Bduty duty 0 V = V(sd) < 0.8 ? 0.49*min(max((V(ss)-0.9)/2.4,0),1) : 0
Rd duty 0 1Meg
.end
"""
rep = []; fig, ax = plt.subplots(2, 2, figsize=(12, 7)); k = 0
for a, amp, vth in ((0.5, 1.0, 0.6), (1.0, 1.0, 0.6), (0.5, 0.3, 0.6), (1.0, 0.3, 0.6), (0.5, 1.0, 0.25), (1.0, 0.0, 0.3)):
    r = ngs.run(net(a, amp, vth), ('tran 20u 400m 0 20u',))
    t = r['time']; d = r['duty']; sd = r['sd']
    on = t[d > 0.01]; full = t[d > 0.48]
    open_ = t[sd < 0.8]
    s = f"VR2 {a*100:3.0f}%, input {amp:.1f} Vpk, VR1 threshold {vth:.2f} V: envelope max {r['env'].max():.2f} V (idle {r['env'][t<19e-3].max():.2f} V); "
    if len(open_):
        s += (f"gate open {1e3*open_[0]:.1f} ms, first pulses {1e3*on[0]:.1f} ms" if len(on) else "no pulses") + \
             (f", full duty {1e3*full[0]:.1f} ms" if len(full) else ", never full duty") + f", gate closes {1e3*open_[-1]:.1f} ms"
        if open_[0] < 19e-3: s += '  (OPEN AT IDLE)'
        # chatter: count gate transitions during the burst
        tr = np.sum(np.abs(np.diff((sd < 0.8).astype(int))))
        s += f", {tr} gate transitions"
    else:
        s += "gate never opens"
    rep.append(s)
    if k < 4 and amp > 0:
        x = ax.flat[k]; x.plot(t*1e3, r['env'], label='envelope (C23)'); x.plot(t*1e3, r['ss'], label='soft-start (C26)')
        x.plot(t*1e3, 10*d, label='duty x10'); x.plot(t*1e3, sd/5, label='/SHUTDOWN /5', alpha=.6)
        x.axhline(vth, ls=':', c='k'); x.set_title(f'VR2 {a*100:.0f}%, {amp} Vpk tone 20-220 ms, threshold {vth} V', fontsize=9)
        x.set_xlabel('ms'); x.grid(alpha=.3); x.legend(fontsize=7); k += 1
plt.tight_layout(); plt.savefig(ngs.out('gate.png'), dpi=110)
print('\n'.join(rep))
