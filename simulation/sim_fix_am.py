"""Whole chain with the fix: jack tone -> U4B -> U4A loop -> Q3 -> 24Vbus -> switching half-bridge (sim_bridge model,
assumed transformer, arc 3 ohm reflected). Shows the AM on the primary current."""
import numpy as np, ngs, sim_fix as S, sim_bridge as B, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def net(amp, f=1000, Rarc=3.0):
    fx = S.net(1.0, 12, f'SIN(0 {amp} {f})', Cc='10n', Cf='10n')
    fx = fx.replace('C30 n2 o1 10n', 'C30 n2 nz 10n\nR27 nz o1 4.7k').replace('C32 fb 0 10n', 'C32 fb nzf 10n\nR28 nzf 0 4.7k')
    fx = fx.replace('RL bus 0 12\n', '').replace('C25 bus 0 100n\n', '').replace('V24 p24 0 24\n', 'V24 a24 0 24\nRs24 a24 p24 0.05\nC20 p24 c20e 2000u\nRc20 c20e 0 0.03\nC1 p24 0 200n\n')
    fx = fx.replace('V15 p15 0 14.76\n', '')
    fx = fx.replace('C21 s c21n 10u', 'C21 s c21n 10u IC=-13.42')
    br = B.net(Rarc).split('\n')
    keep = [l for l in br[1:] if l and not l.startswith(('.include', 'V24', 'Rs24', 'C20', 'Rc20', 'C1 ', 'Vq3g', 'M3', '.end', '.ic', '.options'))]
    body = fx.replace('.end', '\n'.join(keep) + '\n.ic v(p24)=24 v(c20e)=24 v(bus)=12 v(sn1)=12 v(vbias)=13.42 v(aud)=13.42 v(fb)=13.42 v(n2)=13.42 v(n6)=13.42 v(n22)=13.42 v(c21n)=13.42 v(r8)=13.42 v(w)=13.42 v(o1)=20.2 v(g)=20.2 v(nz)=20.2 v(nzf)=0 v(pr)=6 v(vb)=26 v(hb)=0 v(p15)=14.76\n.options method=gear reltol=2e-3\n.end')
    return body
if __name__ == '__main__':
    res = []
    fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    for amp in (0.0, 0.5):
        r = ngs.run(net(amp), ('tran 20n 6.5m 2m 20n uic',))
        t = r['time']; ip = -r['vpri#branch']; bus = r['bus']
        res.append(f"jack {amp} Vpk 1 kHz: 24Vbus {bus.min():.1f}..{bus.max():.1f} V, primary current peak {ip.min():.1f}..{ip.max():.1f} A, Q3 gate {r['g'].min():.2f}..{r['g'].max():.2f} V")
        if amp:
            ax[0].plot((t-t[0])*1e3, bus, label='24Vbus'); ax[0].plot((t-t[0])*1e3, r['hb'], lw=.3, alpha=.5, label='switch node'); ax[0].legend(fontsize=8); ax[0].set_ylabel('V')
            ax[1].plot((t-t[0])*1e3, ip, lw=.4); ax[1].set_ylabel('primary A'); ax[1].set_xlabel('ms')
            ax[0].set_title('Fixed modulator driving the 46 kHz half-bridge: 1 kHz, 0.5 Vpk at the jack, full volume (assumed transformer)')
    for a in ax: a.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(ngs.out('fix_am.png'), dpi=110)
    print('\n'.join(res))
