# Musical Flyback round board: simulation results (2026-12-14)
ngspice (KiCad 9's `ngspice.dll`, driven by `ngs.py`). Models in `models.lib` are approximations from datasheet headline
numbers, not vendor SPICE models. SG3525/IR2104 are behavioural. The flyback transformer is NOT designed yet, so the
bridge load is an assumption (leakage 5 uH, magnetising 50 uH, reflected arc 3 ohm or 10 ohm).
Scripts: `sim_mod.py` (modulator), `sim_bridge.py [freq]` (half-bridge), `sim_gate.py` (noise gate + soft-start).

| Block | Expected | Simulated / calculated | Verdict |
|---|---|---|---|
| Buck (LM2596-ADJ, R7 11k / R4 1k) | ~15 V | 1.23 x (1 + 11k/1k) = 14.76 V; ripple current ~0.46 A pp (82 uH, 150 kHz) [calc, not simulated] | OK |
| Carrier (SG3525, R16 10k + VR3, CT 1n, RD 200) | 46 kHz at the bridge | f_bridge = 1/(2 CT (0.7 RT + 3 RD)): 65.8 kHz (VR3 0) to 34.2 kHz (VR3 10k); 46 kHz at VR3 = 4.67 k [datasheet formula] | OK |
| Gate drive (IR2104, 10 ohm, IRFP260N) | clean, no shoot-through | Vgs 13.7 V (high side) / 14.8 V; rise ~610 ns, fall ~380 ns; real dead time ~340 ns; no overlap; bootstrap holds 13.6 V | OK |
| Half-bridge losses | small | Q1 ~0.3 W, Q2 ~0.3 W at ~43 W input (3 ohm case); 0.07 W each at ~17 W | OK |
| C24 DC block | small ripple | 2.2 uF resonates with ~5 uH leakage near 48 kHz: 2.5..19.7 V swing, 3.6 A rms at 43 W. Depends on the real transformer | Watch |
| **Modulator (Q3)** | 24Vbus follows the audio (AM) | Idle gate 14.5 V (Vsg 9.5 V): Q3 fully on, bus 23.8 V. Q3 only controls the bus for gate 20.0..20.5 V. 1 Vpk input at full volume moves the bus **0.5 mV pp**. Essentially **no audio on the arc** | **FAIL** |
| **Noise gate** | opens on music, closes in silence | Envelope sits at a DC offset set by the volume pot (0.18 V at 50 %, 0.42 V at 100 %; R10 bias current through VR2 + D3). A 1 Vpk tone adds only ~0.02..0.04 V (weak detector: source ~5-10 k into 8.25 k). Usable threshold window 20..120 mV and it moves with volume | **FAIL (marginal)** |
| Soft-start (C26 1 uF, 50 uA) | quick attack | first pulses ~19 ms after the gate opens, full duty ~65 ms | Sluggish |

## Fix: closed-loop modulator (2026-12-17, applied to the board)

Circuit in `AGENTS.md` section 5.4. Scripts: `sim_fix.py` (loop, sine, envelope), `sim_fix_am.py` (full chain with
the switching bridge). Plots `plots/fix.png`, `plots/fix_am.png`.

| Check | Result | Verdict |
|---|---|---|
| Idle bus | 24Vbus = 2 AUD - 15 = 12.1 V | OK |
| Loop response, 6 ohm .. 1 kohm loads (Cc 10n + Rz 4k7 on both inputs) | <= 0.3 dB peaking, -3 dB at 71..266 kHz. Without the + input network: ~2 kHz | OK |
| 1 kHz, 0.8 Vpk at AUD | bus 2.27..21.86 V, THD ~0.6 % | OK |
| Full chain, 3 ohm arc, 0.25 / 0.5 Vpk | bus 9.3..14.9 V / 6.6..17.6 V, THD 0.2 %; primary rms envelope 0.80..2.35 A | OK |
| Q3 dissipation | ~9 W (linear pass element, on the heatsink) | Watch |
| Bus ripple at 46 kHz | ~6 V pp: half-bridge with DC-block cap draws only while Q1 is on; not a loop instability | Watch |
| Envelope (noise gate) | 0.1 / 0.2 / 0.4 / 0.8 Vpk -> 0.15 / 0.57 / 1.51 / 3.46 V; ~0 at idle; release ~220 ms | OK |


## Corner sweep (2026-12-21, board as built)

Script `sim_sweep.py` (board compensation, supply ±10 %, +15V tolerance, Q3 Vth −2/−3.2/−4 V, TL072 typical or minimum
output swing, loads 3 Ω–1 kΩ, volume 10–100 %, full chain at 34/46/66 kHz). Table `results/sweep.md`, plots `plots/sweep.png` and `plots/q3_corner.png` (why the Q3 corner fails).
Summary in `docs/order-readiness-2026-12-21.md`: phase margin 56–84° at every corner, flat response, THD ≤ 1 % to 1 Vpk,
full chain 0.1–0.2 % THD across the carrier range. **One corner fails:** Q3 |Vth| ≲ 2.5 V with a TL072 at its minimum swing.
