"""Q3 alternatives (2026-12-21): does a different P-FET, or a rail-to-rail U4, remove the Q3 corner?

The corner (sim_sweep.py, plots/q3_corner.png): Q3's source sits on +24V, so U4A must lift the gate to within
|Vgs(th)| of +24V to turn Q3 down. A TL072 is only guaranteed to reach 3 V short of +24V, so a Q3 with
|Vth| ~2 V can't be turned down and 24Vbus sticks high. This script runs the board's modulator (sim_sweep.board
netlist, board compensation) with
  Q3   IRF9540N at its datasheet limits (Vth -2.0 / -4.0 V)                      [DOC: Infineon datasheet]
       IXYS TrenchP IXTP24P085T / IXTP28P065T (Vth -2.5 / -4.5 V, gfs 10-16 S,   [DOC: IXYS datasheets]
       Ciss ~2.05 nF, Crss ~255 pF at 25 V; one model covers both)
       IRF9540N sorted on the bench to |Vth| >= 3.2 V at 25 C
       each also 'hot': |Vth| 0.4 V lower (junction ~100 C)                        [REASONED, ~ -5 mV/C]
  U4   TL072 typical (1.4 V short of +24V), TL072 weakest (3.0 V short),
       OPA2171 (36 V, rail-to-rail output: 0.35 V short over temperature, 3 MHz GBW, 1.5 V/us,
       150 ohm open-loop output resistance)                                         [DOC: TI SBOS516H]
and reports, per combination: the lowest 24Vbus U4 can force, the idle operating point, loop gain / phase
margin at 3 / 12 / 1000 ohm, and a 1 kHz 0.8 V peak swing with THD.
Writes plots/q3_alt.png and results/q3_alt.md (also printed). About 2 minutes:  python sim_q3_alt.py"""
import numpy as np, ngs, sim_sweep as W, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

IRF = 'Kp=6 Rd=60m Rs=30m Rg=3 Cgs=1.1n Cgdmax=1n Cgdmin=0.12n A=0.5 Cjo=0.9n Is=1n Rb=10m N=1.1 Tt=100n'
# IXYS TrenchP: Kp from gfs = sqrt(2 Kp Id): typ 16 S at 12-14 A -> Kp ~9; Cgs = Ciss - Crss; Cgd scaled from IRF9540N by Crss
IXT = 'Kp=9 Rd=25m Rs=15m Rg=3 Cgs=1.8n Cgdmax=1.12n Cgdmin=0.135n A=0.5 Cjo=1.2n Is=1n Rb=10m N=1.1 Tt=100n'
Q3 = {  # name: (model params, Vth at 25 C, Vth hot)
    'IRF9540N min Vth': (IRF, -2.0, -1.6),
    'IRF9540N max Vth': (IRF, -4.0, -3.6),
    'IRF9540N sorted >= 3.2 V': (IRF, -3.2, -2.8),
    'IXTP24P085T min Vth': (IXT, -2.5, -2.1),
    'IXTP24P085T max Vth': (IXT, -4.5, -4.1),
}
OPA = """
.subckt OPA2171 inp inn out vcc vee
Bg 0 x I = 80u*tanh((V(inp)-V(inn))*12.5)
Rx x mid 200Meg
Cx x mid 53p
Bmid mid 0 V = (V(vcc)+V(vee))/2
Bcl x 0 I = (V(x) > V(vcc)-0.35 ? (V(x)-V(vcc)+0.35)*10m : 0) + (V(x) < V(vee)+0.35 ? (V(x)-V(vee)-0.35)*10m : 0)
B2 y 0 V = V(x)
R2 y z 16
C2 z 0 1n
Bo o 0 V = V(z)
Ro o out 150
.ends
"""
OA = {'TL072': ('TL072 typical', 1.4), 'TL072W': ('TL072 weakest', 3.0), 'OPA2171': ('OPA2171 (RRO)', 0.35)}

def net(q, hot=False, oa='TL072', a=1.0, RL=12, src='DC 0', inj=False, v24=24.0, force=None):
    par, vt, vh = Q3[q]
    n = W.board(a, RL, src, v24=v24, oa=oa, inj=inj)
    n = n.replace('M3 bus g p24 IRF9540N', 'M3 bus g p24 Q3X')
    n = n.replace('.include models.lib', f'.include models.lib\n.model Q3X VDMOS(pchan Vto={vh if hot else vt} {par})' + OPA)
    if force is not None:   # U4A output pinned at its highest possible level
        n = n.replace(f'XA fb n2 o1 p24 0 {oa}', f'Vfrc o1 0 {v24 - force}')
    return n

def loopgain(**kw):
    r = ngs.run(net(inj=True, **kw), ('ac dec 60 10 20Meg',))
    f = np.real(r['frequency']); L = -r['bus'] / r['busx']
    mag = np.abs(L); ph = np.degrees(np.unwrap(np.angle(L))); ph -= 360 * np.round(ph[0] / 360)
    i = np.where((mag[:-1] >= 1) & (mag[1:] < 1))[0]
    if not len(i): return np.nan, np.nan, f, L
    pm = 180 + ph[i[-1]]
    while pm > 180: pm -= 360
    return f[i[-1]], pm, f, L

def sine(amp=0.8, f=1000, **kw):
    r = ngs.run(net(src=f'SIN(0 {amp} {f})', **kw), ('tran %g %g %g %g' % (1 / f / 300, 0.02 + 8 / f, 0.02, 1 / f / 300),))
    return r['time'], r['bus'], r['g'], r['fb'], r['n2']

def main():
    out = []; P = out.append
    fig, ax = plt.subplots(1, 3, figsize=(18, 5.6))
    # ---- 1. corner: lowest bus U4 can force (U4A output pinned at its ceiling), 24 V supply, 12 ohm
    P('## 1. Lowest 24Vbus U4 can force (U4A output at its ceiling), 12 ohm, +24V = 24 V and 21.6 V')
    P('Needed: well under 12 V (idle) for any audio, ~2 V for full volume.\n')
    P('| Q3 | U4 | 25 C, 24 V | hot, 24 V | hot, 21.6 V |'); P('|---|---|---|---|---|')
    corner = {}
    for q in Q3:
        for oa, (oname, head) in OA.items():
            v = [ngs.run(net(q, hot, oa, force=head, v24=s), ('op',))['bus'][0] for hot, s in ((False, 24), (True, 24), (True, 21.6))]
            corner[(q, oa)] = v
            P(f'| {q} | {oname} | {v[0]:.1f} V | {v[1]:.1f} V | {v[2]:.1f} V |')
    # plot: hot 24 V corner per option
    names = list(Q3); x = np.arange(len(names))
    for k, (oa, (oname, head)) in enumerate(OA.items()):
        ax[0].bar(x + (k - 1) * 0.27, [corner[(q, oa)][1] for q in names], 0.27, label=oname, color=('C0', 'C3', 'C2')[k])
    for k, oa in enumerate(OA):
        for i, q in enumerate(names):
            if corner[(q, oa)][1] < 0.3: ax[0].text(x[i] + (k - 1) * 0.27, 0.3, '0', ha='center', fontsize=7, color=('C0', 'C3', 'C2')[k])
    ax[0].text(0.02, 0.97, '"0" = U4 can turn Q3 fully off (good)', transform=ax[0].transAxes, fontsize=8, va='top')
    ax[0].axhline(12.1, color='k', ls='--', lw=.8); ax[0].text(len(names) - .5, 12.5, 'idle bus 12 V', ha='right', fontsize=8)
    ax[0].axhline(2.0, color='g', ls='--', lw=.8); ax[0].text(len(names) - .5, 2.4, 'full volume needs ~2 V', ha='right', fontsize=8, color='g')
    ax[0].set_xticks(x); ax[0].set_xticklabels([n.replace(' ', '\n', 1) for n in names], fontsize=7.5)
    ax[0].set_ylabel('lowest 24Vbus U4 can force (V)\nQ3 hot (|Vth| - 0.4 V), +24V = 24 V, 12 ohm')
    ax[0].set_title('Corner check: lower is better\n(a bar above the 12 V line = bus stuck, no audio)'); ax[0].set_ylim(0, 25); ax[0].legend(fontsize=8, title='U4', title_fontsize=8); ax[0].grid(alpha=.3, axis='y')
    # ---- 2. idle operating point
    P('\n## 2. Idle operating point (no audio, full volume), 24 V, 12 ohm, 25 C')
    P('| Q3 | U4 | 24Vbus | Q3 gate | Vsg | P(Q3) |'); P('|---|---|---|---|---|---|')
    for q in Q3:
        for oa in ('TL072W', 'OPA2171'):
            r = ngs.run(net(q, False, oa), ('op',)); b, g = r['bus'][0], r['g'][0]
            P(f'| {q} | {OA[oa][0]} | {b:.2f} | {g:.2f} | {24 - g:.2f} | {(24 - b) * b / 12:.1f} W |')
    # ---- 3. loop gain
    P('\n## 3. Loop gain at R23 (Middlebrook): crossover / phase margin, 24 V, 25 C')
    P('| Q3 | U4 | 3 ohm | 12 ohm | 1 kohm |'); P('|---|---|---|---|---|')
    for q in Q3:
        for oa in ('TL072', 'OPA2171'):
            cells = []
            for RL in (3, 12, 1000):
                fc, pm, f, L = loopgain(q=q, oa=oa, RL=RL)
                cells.append(f'{fc/1e3:.0f} kHz / {pm:.0f} deg')
                if RL == 12 and q in ('IRF9540N min Vth', 'IXTP24P085T min Vth', 'IXTP24P085T max Vth'):
                    ax[2].semilogx(f, 20 * np.log10(np.abs(L)), label=f'{q}, {OA[oa][0]}', ls='-' if oa == 'TL072' else '--')
            P(f'| {q} | {OA[oa][0]} | ' + ' | '.join(cells) + ' |')
    ax[2].axhline(0, color='k', lw=.8); ax[2].set_xlim(10, 2e7); ax[2].set_ylim(-40, 100)
    ax[2].set_xlabel('frequency (Hz)'); ax[2].set_ylabel('loop gain |L| (dB)'); ax[2].grid(alpha=.3, which='both')
    ax[2].set_title('Modulator loop gain, 12 ohm load\n(phase margins in the table)'); ax[2].legend(fontsize=6.5, loc='lower left')
    # ---- 4. large signal: 1 kHz 0.8 V peak at the jack, full volume, hot Q3, weakest/RRO U4
    P('\n## 4. 1 kHz, 0.8 V peak at the jack, full volume, 24 V, 12 ohm, Q3 hot')
    P('| Q3 | U4 | 24Vbus min..max | THD | max U4A input (LOOP_FB / LOOP_INN) |'); P('|---|---|---|---|---|')
    for q in Q3:
        for oa in ('TL072W', 'TL072', 'OPA2171'):
            t, b, g, fb, n2 = sine(q=q, hot=True, oa=oa)
            sw = b.max() - b.min(); th = W.thd(t, b, 1000) if sw > 2 else float('nan')
            P(f'| {q} | {OA[oa][0]} | {b.min():.1f} .. {b.max():.1f} V | ' + (f'{th:.2f} %' if sw > 2 else 'stuck') + f' | {fb.max():.1f} / {n2.max():.1f} V |')
            if (q, oa) in (('IRF9540N min Vth', 'TL072W'), ('IXTP24P085T min Vth', 'TL072W'), ('IRF9540N sorted >= 3.2 V', 'TL072W'), ('IRF9540N min Vth', 'OPA2171')):
                ax[1].plot((t - t[0]) * 1e3, b, label=f'{q}, {OA[oa][0]}')
    ax[1].axhline(24, color='k', lw=.8)
    ax[1].set_xlabel('time (ms)'); ax[1].set_ylabel('24Vbus (V)'); ax[1].set_ylim(0, 26); ax[1].grid(alpha=.3)
    ax[1].set_title('1 kHz, 0.8 V peak in, Q3 hot, 24 V\nworking parts swing 3.4 to 20.7 V (traces overlap); failing ones sit at ~23.5 V'); ax[1].legend(fontsize=7, loc='lower left')
    plt.tight_layout(); plt.savefig(ngs.out('q3_alt.png'), dpi=105)
    print('\n'.join(out))
    open(ngs.out('q3_alt.md', 'results'), 'w', encoding='utf-8').write('# sim_q3_alt.py results\n\n' + '\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
