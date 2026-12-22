# Simulations

ngspice simulations of the round RevB board, driven from Python. They check the carrier, the gate drive, the
half-bridge, the audio modulator and the noise gate, and sweep the modulator over supply, part-tolerance and load
corners.

**Two limits to keep in mind:**
- **The transformer is assumed.** The maker doesn't publish its inductances, so the bridge and full-chain runs
  use 5 µH leakage, 50 µH magnetising and the arc as a 3 Ω (or 10 Ω) resistor. Measure the 40-turn primary
  before trusting those runs.
- **The models are approximate.** `models.lib` is fitted to datasheet headline figures, not vendor SPICE models.
  The SG3525 and IR2104 are behavioural.

## Running them

You need Python 3 with numpy and matplotlib, plus the ngspice shared library. KiCad 9 ships one, so nothing
else is needed on a PC with KiCad 9 on Windows.

```powershell
pip install -r requirements.txt
```
```powershell
python run_all.py
```

`run_all.py` takes about 9 minutes and runs every script. Plots go to `plots/`, and the text each script prints
goes to `results/`. To run one script, use `python sim_sweep.py` (or `python run_all.py sim_gate` to also save its
output). The scripts work from any folder.

Without KiCad 9, or on Linux or macOS, point `NGSPICE_DLL` at your ngspice shared library first:

```powershell
$env:NGSPICE_DLL = "C:\path\to\ngspice.dll"
```

## Folder layout

| Path | What it is |
|---|---|
| `run_all.py` | Runs everything and saves the outputs |
| `ngs.py` | Loads the ngspice library, runs a netlist, returns the vectors as numpy arrays |
| `models.lib` | Approximate device models: IRFP260N, IRF9540N, diodes, TL072, LM393 |
| `sim_*.py` | One script per block (table below) |
| `plots/` | Every plot the scripts make |
| `results/` | What each script prints (`sweep.md` is the corner-sweep table) |
| `RESULTS.md` | Dated summary of every run and its verdict |
| `requirements.txt` | Python packages |

## Scripts

| Script | What it simulates | Matches the board? | Output |
|---|---|---|---|
| `sim_sweep.py` | **Current modulator, every corner:** supply 21.6/24/26.4 V, +15 V tolerance, Q3 threshold −2…−4 V, TL072 typical or weakest swing, loads 3 Ω–1 kΩ, volume 10–100 %. Loop gain and phase margin, frequency and step response, swing and distortion, full chain at carrier 34/46/66 kHz, and why a low-threshold Q3 can fail | Yes (as built 2026-12-21) | `plots/sweep.png`, `plots/q3_corner.png`, `results/sweep.md` |
| `sim_q3_alt.py` | **Q3 / U4 alternatives (2026-12-21):** IRF9540N at its Vth limits or bench-sorted to ≥ 3.2 V, IXYS IXTP24P085T/IXTP28P065T, each also hot; U4 as TL072 typical/weakest or OPA2171 (rail-to-rail). Lowest bus U4 can force, idle point, loop gain/phase margin, 1 kHz swing and THD. Write-up in `docs/q3-alternatives-2026-12-21.md` | Yes (as built, with the parts swapped) | `plots/q3_alt.png`, `results/q3_alt.md` |
| `sim_fix_am.py` | Current modulator driving the switching half-bridge (assumed transformer), 1 kHz tone | Yes | `plots/fix_am.png` |
| `sim_fix.py` | Design study for the closed-loop modulator: loop response, sine, noise-gate envelope. Its default compensation (4.7 nF, no R25/R26) is the first draft; the board's values are in the two scripts above | Partly (draft compensation) | `plots/fix.png` |
| `sim_bridge.py [carrier Hz]` | Half-bridge: SG3525 timing, IR2104, Q1/Q2, snubbers, bootstrap, C24 DC block, assumed transformer. Q3 is held fully on | Yes (bridge unchanged) | `plots/bridge.png` |
| `sim_gate.py` | Noise gate and SG3525 soft-start, as first built (D3 on the volume wiper, R9 ∥ R11) | No: history, replaced 2026-12-17 | `plots/gate.png` |
| `sim_mod.py` | The first, open-loop modulator, which failed (Q3 stuck fully on) | No: history, replaced 2026-12-17 | `plots/mod.png` |

## Results for the current board

| Check | Result |
|---|---|
| Modulator loop stability, every corner | Phase margin 56–84° |
| Audio response, jack → 24Vbus | About 21 dB at full volume, flat within 0.14 dB, −3 dB at 1.7 Hz and 71–252 kHz |
| Step response | ≤ 1 % overshoot, 1.7–3.5 µs rise |
| Distortion, 1 kHz | ≤ 1 % up to 1 V peak at the jack; 0.1–0.2 % through the switching bridge at 34–66 kHz |
| Idle bus / Q3 heat | 12.1 V; Q3 dissipates 9.7–14.5 W across the supply range |
| Gate drive | No Q1/Q2 overlap, about 340 ns dead time |
| **Fails one corner** | A Q3 with threshold ≲ 2.5–2.8 V **and** a TL072 at its weakest output swing: Q3 can't be turned off, so no audio. Either part alone is fine. Explained in `plots/q3_corner.png` |

![Corner sweep](plots/sweep.png)

![Why a low-threshold Q3 with a weak TL072 fails](plots/q3_corner.png)

![Current modulator driving the half-bridge](plots/fix_am.png)

The full write-up, including creepage and clearance, is in
[docs/order-readiness-2026-12-21.md](../docs/order-readiness-2026-12-21.md). Every run since 2026-12-14 is in
[RESULTS.md](RESULTS.md).
