"""Corner / sweep check of the round board as built (2026-12-21 schematic): closed-loop modulator with the board's
compensation (C29 10n + R25 4k7 on U4A's - input, C30 10n + R26 4k7 on its + input), swept over
  supply  +24V 21.6 / 24 / 26.4 V (adapter +-10 %),  +15V 14.3 / 14.76 / 15.2 V (LM2596 reference tolerance)
  Q3      Vgs(th) -2 / -3.2 / -4 V (IRF9540N datasheet range)
  TL072   output headroom 1.4 V (typ) / 3.0 V (datasheet min swing) from the +24V rail
  load    3 ohm .. 1 kohm on 24Vbus,  volume 10 / 50 / 100 %
and the whole chain (modulator + switching half-bridge, ASSUMED transformer) at carrier 34 / 46 / 66 kHz.
Writes plots/sweep.png, plots/q3_corner.png and results/sweep.md (also printed). Takes ~6 minutes:  python sim_sweep.py"""
import sys, numpy as np, ngs, sim_fix as S, sim_bridge as B, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

EXTRA_MODELS = """
.model Q3LO VDMOS(pchan Vto=-2.0 Kp=6 Rd=60m Rs=30m Rg=3 Cgs=1.1n Cgdmax=1n Cgdmin=0.12n A=0.5 Cjo=0.9n Is=1n Rb=10m N=1.1 Tt=100n)
.model Q3MID VDMOS(pchan Vto=-2.5 Kp=6 Rd=60m Rs=30m Rg=3 Cgs=1.1n Cgdmax=1n Cgdmin=0.12n A=0.5 Cjo=0.9n Is=1n Rb=10m N=1.1 Tt=100n)
.model Q3HI VDMOS(pchan Vto=-4.0 Kp=6 Rd=60m Rs=30m Rg=3 Cgs=1.1n Cgdmax=1n Cgdmin=0.12n A=0.5 Cjo=0.9n Is=1n Rb=10m N=1.1 Tt=100n)
.subckt TL072W inp inn out vcc vee
Bg 0 x I = 0.69m*tanh((V(inp)-V(inn))*1.45)
Rx x mid 200Meg
Cx x mid 53p
Bmid mid 0 V = (V(vcc)+V(vee))/2
Bcl x 0 I = (V(x) > V(vcc)-3.0 ? (V(x)-V(vcc)+3.0)*10m : 0) + (V(x) < V(vee)+3.0 ? (V(x)-V(vee)-3.0)*10m : 0)
B2 y 0 V = V(x)
R2 y z 16
C2 z 0 1n
Bo o 0 V = V(z)
Ro o out 50
.ends
.subckt RRO inp inn out vcc vee
Bg 0 x I = 0.69m*tanh((V(inp)-V(inn))*1.45)
Rx x mid 200Meg
Cx x mid 53p
Bmid mid 0 V = (V(vcc)+V(vee))/2
Bcl x 0 I = (V(x) > V(vcc)-0.3 ? (V(x)-V(vcc)+0.3)*10m : 0) + (V(x) < V(vee)+0.3 ? (V(x)-V(vee)-0.3)*10m : 0)
B2 y 0 V = V(x)
R2 y z 16
C2 z 0 1n
Bo o 0 V = V(z)
Ro o out 50
.ends
"""
Q3M = {-2.0: 'Q3LO', -2.5: 'Q3MID', -3.2: 'IRF9540N', -4.0: 'Q3HI'}

def board(a=1.0, RL=12, src='SIN(0 0 1k)', v24=24.0, v15=14.76, vto=-3.2, oa='TL072', inj=False):
    """Modulator only (no bridge), board values."""
    n = S.net(a, RL, src, Cc='10n', Cf='10n')
    n = n.replace('C30 n2 o1 10n', 'C30 n2 nz 10n\nR27 nz o1 4.7k').replace('C32 fb 0 10n', 'C32 fb nzf 10n\nR28 nzf 0 4.7k')
    n = n.replace('V24 p24 0 24', f'V24 p24 0 {v24}').replace('V15 p15 0 14.76', f'V15 p15 0 {v15}')
    n = n.replace(' IRF9540N\n', f' {Q3M[vto]}\n').replace(' TL072\n', f' {oa}\n')
    if inj:   # Middlebrook voltage injection between the bus (low Z) and R24 (20k, high Z) to read the loop gain
        n = n.replace('R24 bus fb', 'Vinj bus busx DC 0 AC 1\nR24 busx fb')
    return n.replace('.include models.lib', '.include models.lib' + EXTRA_MODELS)

def thd(t, y, f):
    n = int((t[-1] - t[0]) * f); t1 = t[-1] - n / f          # whole number of cycles only
    tt = np.linspace(t1, t[-1], 8192); yy = np.interp(tt, t, y)
    sp = np.abs(np.fft.rfft((yy - yy.mean()) * np.hanning(len(yy)))); fr = np.fft.rfftfreq(len(tt), tt[1] - tt[0])
    pk = lambda k: sp[max(0, np.argmin(abs(fr - k * f)) - 2):np.argmin(abs(fr - k * f)) + 3].max()
    return 100 * np.sqrt(sum(pk(k) ** 2 for k in range(2, 9))) / pk(1)

def ac(**kw):
    r = ngs.run(board(src='DC 0 AC 1', **kw), ('ac dec 40 1 2Meg',))
    f = np.real(r['frequency']); h = np.abs(r['bus']); mid = h[np.argmin(abs(f - 1e3))]
    hi = f[(f > 1e3) & (h < mid / np.sqrt(2))]; lo = f[(f < 1e3) & (h < mid / np.sqrt(2))]
    return f, h, mid, 20 * np.log10(h[f > 1e3].max() / mid), (hi[0] if len(hi) else np.nan), (lo.max() if len(lo) else 0)

def loopgain(**kw):
    r = ngs.run(board(src='DC 0', inj=True, **kw), ('ac dec 60 10 20Meg',))
    f = np.real(r['frequency']); L = -r['bus'] / r['busx']
    mag = np.abs(L); ph = np.degrees(np.unwrap(np.angle(L)))
    ph -= 360 * np.round(ph[0] / 360)          # start near 0 deg at low frequency ... (integrator: ~ -90)
    i = np.where((mag[:-1] >= 1) & (mag[1:] < 1))[0]
    if not len(i): return np.nan, np.nan, f, L
    fc = f[i[-1]]; pm = 180 + ph[i[-1]]
    while pm > 180: pm -= 360
    return fc, pm, f, L

def sine(amp, f=1000, **kw):
    r = ngs.run(board(src=f'SIN(0 {amp} {f})', **kw), ('tran %g %g %g %g' % (1 / f / 300, 0.02 + 8 / f, 0.02, 1 / f / 300),))
    return r['time'], r['bus'], r['g'], r['aud']

def main(quick=False):
    out = []; P = out.append
    fig, ax = plt.subplots(2, 3, figsize=(16, 9))
    # ---- 1. DC operating point at idle across corners
    P('## 1. Idle operating point (no audio), full volume')
    P('| +24V | +15V | Q3 Vth | TL072 | load | 24Vbus | Q3 gate | Vsg | P(Q3) |'); P('|---|---|---|---|---|---|---|---|---|')
    for v24, v15, vto, oa, RL in [(24, 14.76, -3.2, 'TL072', 12), (21.6, 14.3, -3.2, 'TL072', 12), (26.4, 15.2, -3.2, 'TL072', 12),
                                   (24, 14.76, -2.0, 'TL072W', 1000), (24, 14.76, -4.0, 'TL072W', 3), (21.6, 15.2, -4.0, 'TL072W', 3),
                                   (26.4, 14.3, -2.0, 'TL072W', 1000), (24, 14.76, -2.0, 'TL072W', 12), (24, 14.76, -2.5, 'TL072W', 12), (24, 14.76, -2.0, 'TL072', 12), (24, 14.76, -2.0, 'RRO', 12), (24, 14.76, -3.2, 'TL072', 3)]:
        r = ngs.run(board(1.0, RL, 'DC 0', v24, v15, vto, oa), ('op',))
        b, g = r['bus'][0], r['g'][0]
        P(f'| {v24} | {v15} | {vto} | {dict(TL072="typ", TL072W="min swing", RRO="rail-to-rail")[oa]} | {RL} | {b:.2f} | {g:.2f} | {v24 - g:.2f} | {(v24 - b) * b / RL:.1f} W |')
    # ---- 2. loop gain / phase margin
    P('\n## 2. Loop gain (Middlebrook injection at R23): crossover and phase margin')
    P('| load | Q3 Vth | +24V | crossover | phase margin |'); P('|---|---|---|---|---|')
    for RL in (3, 6, 12, 48, 200, 1000):
        for vto in ((-3.2,) if quick else (-2.0, -3.2, -4.0)):
            for v24 in ((24,) if (quick or vto != -3.2) else (21.6, 24, 26.4)):
                fc, pm, f, L = loopgain(RL=RL, vto=vto, v24=v24)
                P(f'| {RL} ohm | {vto} | {v24} | {fc/1e3:.0f} kHz | {pm:.0f} deg |')
                if vto == -3.2 and v24 == 24:
                    ax[0, 1].semilogx(f, 20 * np.log10(np.abs(L)), label=f'load {RL} ohm, PM {pm:.0f} deg')
    for RL in (3, 12, 1000):
        fc, pm, f, L = loopgain(RL=RL, vto=-2.0, oa='RRO'); P(f'| {RL} ohm | -2.0, rail-to-rail op-amp | 24 | {fc/1e3:.0f} kHz | {pm:.0f} deg |')
    ax[0, 1].axhline(0, color='k', lw=.5); ax[0, 1].set_ylim(-40, 80); ax[0, 1].set_title('Modulator loop gain (typical Q3, 24 V)\nstable: crosses 0 dB with 56-84 deg phase margin'); ax[0, 1].legend(fontsize=7); ax[0, 1].grid(alpha=.3, which='both')
    ax[0, 1].set_xlabel('frequency (Hz)'); ax[0, 1].set_ylabel('loop gain |L| (dB)')
    # ---- 3. closed-loop frequency response jack -> 24Vbus
    P('\n## 3. Frequency response, jack -> 24Vbus')
    P('| volume | load | Q3 Vth | gain @1 kHz | peaking | high -3 dB | low -3 dB |'); P('|---|---|---|---|---|---|---|')
    for a in (1.0, 0.5, 0.1):
        for RL in ((3, 12, 1000) if a == 1.0 else (12,)):
            for vto in ((-2.0, -3.2, -4.0) if (a == 1.0 and RL == 12) else (-3.2,)):
                f, h, mid, pkdb, fh, fl = ac(a=a, RL=RL, vto=vto)
                P(f'| {int(a*100)} % | {RL} ohm | {vto} | {mid:.1f} V/V ({20*np.log10(mid):.1f} dB) | {pkdb:.2f} dB | {fh/1e3:.0f} kHz | {fl:.1f} Hz |')
                if vto == -3.2: ax[0, 0].semilogx(f, 20 * np.log10(h), label=f'volume {int(a*100)} %, load {RL} ohm')
    ax[0, 0].set_title('Audio frequency response, jack -> 24Vbus'); ax[0, 0].set_ylim(-20, 30); ax[0, 0].legend(fontsize=7); ax[0, 0].grid(alpha=.3, which='both')
    ax[0, 0].set_xlabel('frequency (Hz)'); ax[0, 0].set_ylabel('gain, 24Vbus / jack (dB)')
    # ---- 4. large-signal sweep: bus swing and THD vs input level, at supply / part corners
    P('\n## 4. Large signal, 1 kHz, full volume, 12 ohm: bus swing and THD vs jack level')
    cases = [('typical parts, 24 V', dict()), ('low supply 21.6 V', dict(v24=21.6, v15=15.2)), ('high supply 26.4 V', dict(v24=26.4, v15=14.3)),
             ('Q3 Vth -2 V + weakest TL072', dict(vto=-2.0, oa='TL072W')), ('21.6 V + Q3 Vth -2 V + weakest TL072', dict(v24=21.6, vto=-2.0, oa='TL072W')),
             ('Q3 Vth -2.5 V + weakest TL072', dict(vto=-2.5, oa='TL072W')), ('Q3 Vth -2 V + typical TL072', dict(vto=-2.0)),
             ('Q3 Vth -2 V + rail-to-rail op-amp', dict(vto=-2.0, oa='RRO')), ('21.6 V + Q3 Vth -2 V + rail-to-rail op-amp', dict(v24=21.6, vto=-2.0, oa='RRO'))]
    sty = {'typical parts, 24 V': ('C0', '-'), 'low supply 21.6 V': ('C1', '-'), 'high supply 26.4 V': ('C2', '-'),
           'Q3 Vth -2 V + weakest TL072': ('C3', '-'), '21.6 V + Q3 Vth -2 V + weakest TL072': ('C3', ':'), 'Q3 Vth -2.5 V + weakest TL072': ('C5', '-'),
           'Q3 Vth -2 V + typical TL072': ('C4', '--'), 'Q3 Vth -2 V + rail-to-rail op-amp': ('C7', '--'), '21.6 V + Q3 Vth -2 V + rail-to-rail op-amp': ('C8', ':')}
    amps = (0.2, 0.4, 0.6, 0.8, 1.0)
    P('| case | ' + ' | '.join(f'{x} Vpk' for x in amps) + ' |'); P('|---|' + '---|' * len(amps))
    for name, kw in (cases[:2] if quick else cases):
        row = []; th = []; pp = []
        for amp in amps:
            t, b, g, au = sine(amp, **kw); d = thd(t, b, 1000); swing = b.max() - b.min()
            pp.append(swing); th.append(d if swing > 2 else np.nan)       # THD of a bus that doesn't move means nothing
            row.append(f'{b.min():.1f}..{b.max():.1f} V, ' + (f'{d:.1f} %' if swing > 2 else 'no swing'))
        P(f'| {name} | ' + ' | '.join(row) + ' |')
        c, ls = sty[name]
        ax[1, 0].plot(amps, pp, marker='o', color=c, ls=ls, label=name); ax[1, 1].plot(amps, th, marker='o', color=c, ls=ls, label=name)
    ax[1, 0].set_title('How far 24Vbus swings (1 kHz, full volume, 12 ohm load)\nflat at 0 = no audio reaches the arc'); ax[1, 0].set_xlabel('jack input (V peak)'); ax[1, 0].set_ylabel('24Vbus swing, peak-to-peak (V)')
    ax[1, 0].legend(fontsize=6.5); ax[1, 0].grid(alpha=.3)
    ax[1, 1].set_yscale('log'); ax[1, 1].set_title('Distortion of 24Vbus (only cases where it swings > 2 V)'); ax[1, 1].set_xlabel('jack input (V peak)'); ax[1, 1].set_ylabel('THD (%)'); ax[1, 1].grid(alpha=.3, which='both')
    # ---- 5. step response
    P('\n## 5. Step response (+-0.1 V square at the jack, full volume)')
    P('| load | overshoot | 10-90 % rise |'); P('|---|---|---|')
    for RL in (3, 12, 200, 1000):
        r = ngs.run(board(1.0, RL, 'PULSE(-0.1 0.1 0 1u 1u 50u 100u)'), ('tran 20n 400u 0 20n',))
        t = r['time']; m = t > 200e-6; bb = r['bus'][m]; tm = t[m]
        m = t > 150e-6; bb = r['bus'][m]; tm = t[m]
        lo = bb[(tm > 180e-6) & (tm < 200e-6)].mean(); hi = bb[(tm > 235e-6) & (tm < 250e-6)].mean()
        seg = (tm > 200e-6) & (tm < 250e-6); ov = 100 * (bb[seg].max() - hi) / (hi - lo)
        x = tm[seg]; y = bb[seg]; t10 = x[np.argmax(y > lo + .1 * (hi - lo))]; t90 = x[np.argmax(y > lo + .9 * (hi - lo))]
        P(f'| {RL} ohm | {ov:.0f} % | {1e6*(t90-t10):.1f} us |')
        ax[0, 2].plot((tm - 150e-6) * 1e6, bb, label=f'load {RL} ohm')
    ax[0, 2].set_title('Step response: +-0.1 V square wave at the jack\n(no ringing, <= 1 % overshoot)'); ax[0, 2].legend(fontsize=7); ax[0, 2].grid(alpha=.3); ax[0, 2].set_xlabel('time (us)'); ax[0, 2].set_ylabel('24Vbus (V)')
    # ---- 6. full chain with the switching bridge across the carrier range
    P('\n## 6. Full chain: modulator + switching half-bridge (ASSUMED transformer: 5 uH leakage, 50 uH magnetising, arc 3 ohm), 1 kHz 0.5 Vpk')
    P('| carrier | +24V | 24Vbus | Q3 gate | primary current pk | THD of the bus (1 kHz) |'); P('|---|---|---|---|---|---|')
    import sim_fix_am as A
    for F, v24 in ([(46e3, 24)] if quick else [(34e3, 24), (46e3, 24), (66e3, 24), (46e3, 21.6), (46e3, 26.4)]):
        B.F = F; B.T = 1 / F; B.INH = B.T / 2 - B.TDIS
        n = A.net(0.5).replace('V24 a24 0 24\n', f'V24 a24 0 {v24}\n')
        r = ngs.run(n, ('tran 20n 6.5m 2m 20n uic',))
        t = r['time']; bus = r['bus']; ip = -r['vpri#branch']
        # remove the carrier ripple: average over one carrier period before the THD
        k = max(1, int(round((1 / F) / np.median(np.diff(t)))))
        tt = np.linspace(t[0], t[-1], int((t[-1] - t[0]) * F * 40)); bi = np.interp(tt, t, bus)
        bf = np.convolve(bi, np.ones(40) / 40, mode='same')[40:-40]; tf = tt[40:-40]
        P(f'| {F/1e3:.0f} kHz | {v24} | {bf.min():.1f}..{bf.max():.1f} V (avg), {bus.min():.1f}..{bus.max():.1f} V (with ripple) | {r["g"].min():.1f}..{r["g"].max():.1f} V | {np.abs(ip).max():.1f} A | {thd(tf, bf, 1000):.1f} % |')
        if F == 46e3 and v24 == 24:
            ax[1, 2].plot((t - t[0]) * 1e3, bus, lw=.4, label='24Vbus (with the 46 kHz carrier ripple)'); ax[1, 2].plot((tf - t[0]) * 1e3, bf, label='24Vbus averaged over each carrier cycle')
    ax[1, 2].set_title('Whole chain with the switching bridge: 1 kHz, 0.5 V peak\n46 kHz carrier, ASSUMED transformer'); ax[1, 2].legend(fontsize=7, loc='lower right'); ax[1, 2].grid(alpha=.3); ax[1, 2].set_xlabel('time (ms)'); ax[1, 2].set_ylabel('24Vbus (V)')
    plt.tight_layout(); plt.savefig(ngs.out('sweep.png'), dpi=105)
    q3_corner()
    print('\n'.join(out))
    open(ngs.out('sweep.md', 'results'), 'w', encoding='utf-8').write('# sim_sweep.py results\n\n' + '\n'.join(out) + '\n')

def q3_corner():
    """q3_corner.png: why a low-threshold Q3 plus a weak TL072 loses control of 24Vbus."""
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.5))
    vths = np.arange(2.0, 4.01, 0.25)
    for head, name, c in ((0.3, 'rail-to-rail op-amp (0.3 V short of +24V)', 'C7'), (1.4, 'TL072 typical (1.4 V short)', 'C0'), (3.0, 'TL072 weakest guaranteed (3 V short)', 'C3')):
        low = []
        for v in vths:
            n = board(1.0, 12, 'DC 0').replace('M3 bus g p24 IRF9540N', 'M3 bus g p24 Q3X').replace('XA fb n2 o1 p24 0 TL072', f'Vfrc o1 0 {24 - head}')
            n = n.replace('.include models.lib', f'.include models.lib\n.model Q3X VDMOS(pchan Vto={-v} Kp=6 Rd=60m Rs=30m Rg=3 Cgs=1.1n Cgdmax=1n Cgdmin=0.12n A=0.5 Cjo=0.9n Is=1n Rb=10m N=1.1 Tt=100n)')
            low.append(ngs.run(n, ('op',))['bus'][0])
        ax[0].plot(vths, low, 'o-', color=c, label=name)
    ax[0].axhline(12.1, color='k', ls='--', lw=.8); ax[0].text(3.95, 12.5, 'idle 24Vbus (12 V): the bus must get well below this', ha='right', fontsize=8)
    ax[0].axhline(2.0, color='g', ls='--', lw=.8); ax[0].text(3.95, 2.6, 'needed for full volume (~2 V)', ha='right', fontsize=8, color='g')
    ax[0].axvspan(2.0, 4.0, ymin=0, ymax=0, alpha=0)
    ax[0].set_xlabel('Q3 gate threshold |Vgs(th)| (V)   (IRF9540N datasheet: 2 to 4 V)'); ax[0].set_ylabel('lowest 24Vbus U4 can force (V)\n(U4 output at its maximum, 12 ohm load)')
    ax[0].set_title('Can U4 turn Q3 down far enough?\nlower is better; above the 12 V line the bus is stuck and there is no audio'); ax[0].set_ylim(0, 25); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8, loc='upper right', title='U4 (op-amp) type; blue and grey both sit at 0 V', title_fontsize=7.5)
    # time view at 24 V, 0.8 V peak: typical parts vs the failing corner
    t, b, g, au = sine(0.8); t2, b2, g2, au2 = sine(0.8, vto=-2.0, oa='TL072W'); ms = (t - t[0]) * 1e3; ms2 = (t2 - t2[0]) * 1e3
    ax[1].plot(ms, b, color='C0', label='24Vbus, typical parts (Q3 Vth -3.2 V, TL072 typical)')
    ax[1].plot(ms, g, color='C0', ls='--', label='Q3 gate (U4 output), typical parts')
    ax[1].plot(ms2, b2, color='C3', label='24Vbus, Q3 Vth -2 V + weakest TL072')
    ax[1].plot(ms2, g2, color='C3', ls='--', label='Q3 gate, Q3 Vth -2 V + weakest TL072')
    ax[1].axhline(24, color='k', lw=.8); ax[1].text(ms[-1], 24.3, '+24V supply = Q3 source', ha='right', fontsize=8)
    ax[1].axhline(21, color='C3', ls=':', lw=1); ax[1].text(ms[-1], 21.25, 'weakest TL072 cannot go above 21 V', ha='right', fontsize=8, color='C3')
    ax[1].set_xlabel('time (ms)'); ax[1].set_ylabel('voltage (V)'); ax[1].set_ylim(0, 26); ax[1].grid(alpha=.3); ax[1].legend(fontsize=7.5, loc='lower left')
    ax[1].set_title('Same input (1 kHz, 0.8 V peak, 24 V supply)\ntypical parts vs the failing corner')
    plt.tight_layout(); plt.savefig(ngs.out('q3_corner.png'), dpi=105)

if __name__ == '__main__':
    main(quick='quick' in sys.argv)
