"""Closed-loop modulator (proposed fix).
U4B: audio gain x11 (Rf R21 100k, Rg R22 10k + C29 10u). Its + input is VR2's wiper; VR2's bottom goes to VB
  (R12 1k from +15V, R13 10k to GND, C27 10u) so the wiper sits at VB ~13.4 V and no coupling cap is needed.
U4A: balanced integrator. + input: FB = (24Vbus + 15V)/2 (R24/R25 20k) with C32 to GND; - input: AUD via R23 10k,
  C30 from U4A out. Q3 inverts, so feedback on + is negative. 24Vbus = 2*AUD - 15V ~ 12 V idle, gain 22 from the wiper.
Detector: AUD -> C31 10u -> D3 (R11 10k to GND) -> C23 2.2u / R9 100k -> LM393 IN-."""
import sys, numpy as np, ngs, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P = dict(Cc='4.7n', Rin='10k', Rfb='20k', Rf='100k', Rg='10k', R12='1k', R13='10k')
def net(a=1.0, RL=12, src='SIN(0 0 1k)', extra='', **kw):
    p = dict(P, **kw); a = min(max(a, 1e-3), 0.999)
    return f"""fix
.include models.lib
V24 p24 0 24
V15 p15 0 14.76
Vs s0 0 {src}
Rsrc s0 s 100
C21 s c21n 10u
R8 c21n r8 10k
Rvt r8 w {(1-a)*1e4}
Rvb w vbias {a*1e4}
R12 p15 vbias {p['R12']}
R13 vbias 0 {p['R13']}
C27 vbias 0 10u
XB w n6 aud p24 0 TL072
R21 aud n6 {p['Rf']}
R22 n6 n22 {p['Rg']}
C29 n22 0 10u
R23 aud n2 {p['Rin']}
C30 n2 o1 {p['Cc']}
R24 bus fb {p['Rfb']}
R25 p15 fb {p['Rfb']}
C32 fb 0 {p.get('Cf', str(2*float(p['Cc'][:-1]))+'n')}
XA fb n2 o1 p24 0 TL072
R18 o1 g 100
D4 g p24 BZT52C15
M3 bus g p24 IRF9540N
RL bus 0 {RL}
C25 bus 0 100n
C31 aud det 10u
R11 det 0 10k
D3 det env D1N4148
C23 env 0 2.2u
R9 env 0 100k
{extra}
.end
"""
if __name__ == '__main__':
    out = []
    fig, ax = plt.subplots(2, 2, figsize=(12, 8))
    for RL in (6, 12, 48, 200):
        r = ngs.run(net(1.0, RL), ('op',))
        out.append(f"OP RL={RL:3d}: vb {r['vbias'][0]:.2f}  aud {r['aud'][0]:.2f}  fb {r['fb'][0]:.2f}  gate {r['g'][0]:.2f}  24Vbus {r['bus'][0]:.2f} V  P(Q3) {(24-r['bus'][0])*r['bus'][0]/RL:.1f} W  env {r['env'][0]:.3f}")
        # frequency response jack -> bus
        r = ngs.run(net(1.0, RL, 'DC 0 AC 1'), ('ac dec 40 10 1Meg',))
        f = np.real(r['frequency']); h = np.abs(r['bus'])
        ax[0, 0].semilogx(f, 20*np.log10(h), label=f'RL={RL}')
        mid = h[np.argmin(abs(f-1e3))]; f3 = f[(f > 1e3) & (h < mid/np.sqrt(2))]
        out.append(f"   AC jack->bus: {mid:.1f} V/V at 1 kHz, peaking {20*np.log10(h.max()/mid):.1f} dB, -3 dB at {f3[0]/1e3 if len(f3) else float('nan'):.0f} kHz, low -3 dB {f[(f<1e3)&(h<mid/np.sqrt(2))].max() if ((f<1e3)&(h<mid/np.sqrt(2))).any() else 0:.0f} Hz")
        # step: 10 kHz square, small, watch ringing
        r = ngs.run(net(1.0, RL, 'PULSE(-0.1 0.1 0 1u 1u 50u 100u)'), ('tran 50n 400u 0 50n',))
        t = r['time']; m = t > 200e-6; b = r['bus'][m]
        hi = b[(t[m] > 260e-6) & (t[m] < 300e-6)].mean(); lo = b[(t[m] > 210e-6) & (t[m] < 250e-6)].mean()
        ov = (b[(t[m] > 250e-6) & (t[m] < 300e-6)].max() - hi) / (hi - lo) if hi != lo else 0
        out.append(f"   step: {lo:.2f} -> {hi:.2f} V, overshoot {100*ov:.0f} %")
        ax[0, 1].plot((t[m]-200e-6)*1e6, b, label=f'RL={RL}')
    ax[0, 0].set_title('jack -> 24Vbus gain (full volume)'); ax[0, 0].set_xlabel('Hz'); ax[0, 0].set_ylabel('dB'); ax[0, 0].legend(); ax[0, 0].grid(alpha=.3, which='both')
    ax[0, 1].set_title('step response (+-0.1 V at the jack)'); ax[0, 1].set_xlabel('us'); ax[0, 1].legend(); ax[0, 1].grid(alpha=.3)
    # large signal 1 kHz and 100 Hz, 12 ohm
    for k, (f, amp) in enumerate(((1000, 0.4), (1000, 0.8), (100, 0.8), (10000, 0.4))):
        r = ngs.run(net(1.0, 12, f'SIN(0 {amp} {f})'), ('tran %g %g %g %g' % (1/f/400, 6/f + 0.3, 0.3, 1/f/400),))
        t = r['time']; b = r['bus']; g = r['g']
        tt = np.linspace(t[0], t[-1], 4096); bb = np.interp(tt, t, b); spec = np.abs(np.fft.rfft((bb-bb.mean())*np.hanning(len(bb))))
        fr = np.fft.rfftfreq(len(tt), tt[1]-tt[0]); i1 = np.argmin(abs(fr-f)); fund = spec[i1-2:i1+3].max()
        harm = np.sqrt(sum(spec[max(0, np.argmin(abs(fr-n*f))-2):np.argmin(abs(fr-n*f))+3].max()**2 for n in range(2, 8) if n*f < fr[-1]))
        out.append(f"SINE {f} Hz {amp} Vpk, RL 12: 24Vbus {b.min():.2f}..{b.max():.2f} V, gate {g.min():.2f}..{g.max():.2f} V, THD ~{100*harm/fund:.1f} %, env {r['env'].max():.2f} V")
        if k == 1:
            ax[1, 0].plot((t-t[0])*1e3, b, label='24Vbus'); ax[1, 0].plot((t-t[0])*1e3, r['aud'], label='AUD (U4B out)'); ax[1, 0].plot((t-t[0])*1e3, g, label='Q3 gate')
            ax[1, 0].set_title('1 kHz, 0.8 Vpk at the jack, full volume, 12 ohm'); ax[1, 0].legend(fontsize=8); ax[1, 0].grid(alpha=.3); ax[1, 0].set_xlabel('ms')
    # noise gate: envelope vs input level
    lv = [0.02, 0.05, 0.1, 0.2, 0.4, 0.8]; ev = []
    for amp in lv:
        r = ngs.run(net(1.0, 12, f'SIN(0 {amp} 1k)'), ('tran 20u 1.2 0.9 20u',))
        ev.append(r['env'].max())
    out.append('GATE envelope (full volume) for jack 1 kHz ' + ', '.join(f'{a} Vpk -> {e:.2f} V' for a, e in zip(lv, ev)))
    ax[1, 1].semilogx(lv, ev, 'o-'); ax[1, 1].set_title('noise-gate envelope vs input (full volume)'); ax[1, 1].set_xlabel('jack Vpk'); ax[1, 1].set_ylabel('V at LM393 IN-'); ax[1, 1].grid(alpha=.3, which='both')
    plt.tight_layout(); plt.savefig(ngs.out('fix.png'), dpi=110)
    print('\n'.join(out))
