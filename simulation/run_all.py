"""Run every simulation and save what each prints to results/<script>.txt (sim_sweep.py writes results/sweep.md
itself). Plots go to plots/. About 9 minutes in total, most of it sim_sweep.py.
   python run_all.py              all scripts
   python run_all.py sim_gate     only the ones named"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ['sim_mod', 'sim_bridge', 'sim_gate', 'sim_fix', 'sim_fix_am', 'sim_sweep', 'sim_q3_alt']
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
fails = []
for name in (sys.argv[1:] or SCRIPTS):
    t0 = time.time()
    r = subprocess.run([sys.executable, os.path.join(HERE, name + '.py')], cwd=HERE, capture_output=True, text=True)
    if name not in ('sim_sweep', 'sim_q3_alt'):
        with open(os.path.join(HERE, 'results', name + '.txt'), 'w', encoding='utf-8') as f:
            f.write(r.stdout)
    ok = r.returncode == 0
    print('%-12s %s  %5.0f s' % (name, 'ok    ' if ok else 'FAILED', time.time() - t0))
    if not ok:
        fails.append(name); print(r.stderr[-2000:])
sys.exit(1 if fails else 0)
