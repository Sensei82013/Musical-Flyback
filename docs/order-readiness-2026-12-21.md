# Round RevB board: order readiness, sweeps, creepage and clearance (2026-12-21)

Checked against `main` at 9526ed4 (board and schematic saved 2026-12-21 19:22 / 19:08). Tags as in `AGENTS.md`:
**[FILE]** read from the KiCad files, **[SIM]** ngspice with approximate models, **[REASONED]** arithmetic,
**[DOC?]** datasheet figure from memory: check before relying on it.

## Verdict

**The layout is ready. `fab/` was rebuilt the same day with the rules (see item 1) and now matches the checked board.**

1. **Blocker: `fab/` gerbers do not match the checked board [FILE].** `scripts/fab_round.py` copies only the
   `.kicad_pcb` and `.kicad_pro` into a temp folder and refills the zones there, so the fill ignores
   `Musical Flyback RevB.kicad_dru`. The zipped copper has about 415 mm² more pour per layer than the board as
   designed. Running DRC with the real rules on that fill gives 3 errors from today's "power planes 2.35 mm from
   the M4 holes" rule (planes are 0.50, 1.25 and 1.84 mm from H1/H2), a GND pour island left unconnected on F.Cu,
   and R26.2 with 1 thermal spoke. Fix: copy the `.kicad_dru` with the board in `fab_round.py`, then rebuild `fab/`.
   The BOM and CPL don't depend on zone fill and are fine.
   **Fixed 2026-12-21:** the script now copies the rules file and runs DRC on its filled copy (it stops on any
   error). DRC on the copy: clean. The rebuilt F.Cu and B.Cu gerbers are identical to an export of the real board
   refilled with the rules. Mask, silk, paste, outline, drills, BOM and CPL are unchanged.
2. **Not a PCB blocker, but decide before the JLC BOM goes in:** the modulator fails at one datasheet corner
   (section 1.3). If U4 is swapped it's a BOM line, not a layout change.
3. **Mechanical items for the heatsink, not the PCB order:** Q3 is shorter than Q1/Q2, the screw isolation,
   and the disk is too small for Q3's ~12 W at idle (section 2.3).

KiCad checks today on a copy: **ERC 0 errors** (5 old warnings), **DRC 0 errors, 0 unconnected, parity 0**
(11 library-footprint notes, 1 silk-over-copper). The schematic netlist matches the simulated modulator
(every part value and node of U4A/U4B, Q3, D4, the compensation and the detector).

## 1. Simulations (`simulation/sim_sweep.py`, plot `simulation/plots/sweep.png`, table `simulation/results/sweep.md`)

The transformer is still a guess (5 µH leakage, 50 µH magnetising, arc as 3 Ω), so the bridge and full-chain rows
only show the board works into a plausible load. Corners used: +24 V 21.6 / 24 / 26.4 V (adapter ±10 %),
+15 V 14.3 / 14.76 / 15.2 V (LM2596 reference tolerance), Q3 Vgs(th) −2 / −3.2 / −4 V (IRF9540N range),
TL072 output headroom 1.4 V typical or 3.0 V (datasheet minimum swing), load on 24Vbus 3 Ω to 1 kΩ, volume 10–100 %.

### 1.1 Passes
| Check | Result [SIM] |
|---|---|
| Loop stability, every load × Q3 Vth × supply corner | crossover 63–796 kHz, **phase margin 56–84°** |
| Jack → 24Vbus response | 10.7–11.0 V/V (≈ 21 dB) at full volume; flat to 0.14 dB; −3 dB at 1.7 Hz and 71–252 kHz |
| Step response (±0.1 V at the jack) | overshoot ≤ 1 %, rise 1.7–3.5 µs |
| Large signal, 1 kHz, 12 Ω | 0.8 Vpk at the jack: bus 3.4–20.7 V, THD 0.6 %; 1.0 Vpk: 1.3–22.9 V, THD 1 % |
| Supply 21.6 / 26.4 V | same to 0.8 Vpk; at 21.6 V a 1 Vpk input clips on top (THD 11 %): turn VR2 down |
| Full chain at carrier 34 / 46 / 66 kHz and at 21.6 / 26.4 V | carrier-averaged bus 6.6–17.5 V for 0.5 Vpk at every corner, THD 0.1–0.2 %, primary 2.6–3.3 A pk |
| Idle bus | 12.1 V (11.7 / 12.4 V at the supply corners) |

At 10 % volume the response rises about 5 dB around 5 Hz (C27 stops holding MOD_BIAS below ~17 Hz).
That is below anything the arc reproduces, so it doesn't matter.

### 1.2 Q3 dissipation (sets the heatsink)
Q3 is a linear pass element. With the bridge drawing like ~12 Ω (the 3 Ω-arc case), idle is
**9.7 W at 21.6 V, 12.0 W at 24 V, 14.5 W at 26.4 V** [SIM]. A heavier real load raises it: up to ~48 W into 3 Ω
DC. Bridge FETs: ~0.3 W each (earlier sim).

### 1.3 Fails: low-threshold Q3 with a weak TL072 (plot `simulation/plots/q3_corner.png`)
How the modulator sets the bus: Q3 is a P-channel FET with its source on +24V. The further U4A pulls Q3's gate
**below** +24V, the harder Q3 conducts and the higher 24Vbus goes. To bring the bus **down** (the low half of every
audio wave, about 2 V at full volume), U4A has to lift the gate almost up to +24V, to within Q3's threshold |Vth|.

The catch: U4 (TL072) runs from that same +24V and its output can't reach its own supply. It typically gets to about
1.4 V short (22.6 V). TI only guarantees 3 V short (21 V): ±12 V min swing on ±15 V into 10 kΩ **[DOC?]**.

- Typical parts: |Vth| 3.2 V, so Q3 is off once the gate is above 20.8 V, and U4 reaches 22.6 V. Plenty of room,
  and the bus swings 3–21 V (blue curves in the right panel).
- Failing corner: |Vth| 2.0 V and the weakest TL072. Q3 only shuts off above 22 V, but U4 stops at 21 V, so Q3
  always has 3 V on its gate and stays on. The bus sits at ~23 V whatever the audio does and nothing reaches the
  arc (red curves).

The left panel shows the lowest bus U4 can force against Q3's threshold:
| U4 output reaches | Full volume (bus down to ~2 V) needs | Any audio at all needs |
|---|---|---|
| 3 V short of +24V (weakest TL072) | threshold ≥ ~2.8 V | threshold ≥ ~2.4 V |
| 1.4 V short (typical TL072) | every Q3 in the 2–4 V range | every Q3 |
| 0.3 V short (rail-to-rail op-amp) | every Q3 | every Q3 |

So it takes **both** a low-threshold Q3 **and** a TL072 at the bottom of its spec. Either one alone is fine.

|Vth| also drops roughly 0.4 V as Q3 heats toward 100 °C [REASONED]. Choose one before the JLC order:
- **Cheapest:** you already have 5 × IRF9540NPBF. Measure each one's Vgs(th) (gate tied to drain, ~1 mA from a
  current-limited supply, read Vsg) and fit the two with |Vth| ≥ 3 V. Keep the TL072.
- **Robust:** swap U4 for a 36–40 V dual op-amp with rail-to-rail output in SOIC-8 (same pinout, e.g. OPA2991 class).
  Stock and price not checked, and the loop needs a re-run with that part's model (only the swing was modelled here).

## 2. Creepage and clearance, with Q1–Q3 on a heatsink below

### 2.1 Voltages [REASONED]
SELV everywhere: ≤ 26.4 V on +24V/24Vbus, HB_VS −1.5…27.9 V (body-diode clamps), high side (HB_VB, HO, Q1 gate)
up to ~43 V to GND but ≤ 16.7 V to HB_VS. Transients: a hot-plug spike is clamped by D5 at ≤ 42.1 V (SMAJ26A Vc)
**[DOC?]**. PRI_RET (C24's node) swings 2.5–19.7 V with the assumed transformer; I allowed −10…+36 V for a real
one. The 25 kV secondary is off the board.

### 2.2 Board copper (IPC-2221B Table 6-1; checked with a 1.5 mm all-net DRC probe, every pair classed by worst-case ΔV) [FILE]
| ΔV band | Surface | Smallest gap on the board | IPC need | Pair |
|---|---|---|---|---|
| 0–15 V | exposed (A6) | 0.235 mm | 0.13 mm | AUDIO_TIP / Stereo B at JP1 |
| 0–15 V | coated (B4) | 0.447 mm | 0.05 mm | SYNC_OUT / SYNC_IN |
| 16–30 V | exposed (A6) | 0.401 mm | 0.25 mm | GND via / +24V pour |
| 16–30 V | coated (B4) | 0.500 mm | 0.05 mm | AUD / GND pour |
| 31–50 V | exposed (A6) | 0.853 mm | 0.40 mm | HB_VB (D1 pad) / WIPER |
| 31–50 V | coated (B4) | 0.500 mm | 0.13 mm | HB_VB / GND pour |
| +24V spike to 42 V | exposed (A6) | 0.401 mm | 0.40 mm | the same GND via by the +24V pour: passes, no margin, transient only |

**Every pair passes.** The board has no slots, so creepage across its surface equals the clearance. The IEC 60664-1
functional figure for a printed board at ≤ 50 V, PD2, is far smaller (~0.04 mm **[DOC?]**). The one sub-0.25 mm
"16–30 V" hit (SYNC_OUT to CT, 0.249 mm) is two ~4 V oscillator nets that my blanket 0–15 V default mis-banded.

### 2.3 Heatsink below the FETs [FILE positions, REASONED gaps]
*Done against a generic flat Ø95 disk. Re-run this section once the real heatsink design is in.*
Stack-up: board, FET body (lying flat on B.Cu, tab down), insulator pad, Ø95 aluminium disk (floating), screws
from the top into the tapped disk. Board-to-disk gap ≈ TO-247 body height + pad ≈ 5.0–5.4 mm.

| Path | Distance | Need (≤ 30 V) | Verdict |
|---|---|---|---|
| FET tab → disk, through the insulator pad | pad thickness; creepage = pad overhang beyond the tab (~1–2 mm on standard TO-247/TO-220 pads) | ~0.25 mm on a board (A6); ~0.5–1.2 mm on other materials, PD2 (IEC table) **[DOC?]** | OK with any standard pad that is ≥ 1 mm bigger than the tab on every side |
| M3 screw head / Ø7 washer (top) → nearest copper | Q1: GND pour 0.96 mm (under mask), R5 pad (snubber node) 3.9 mm. Q2: TP4 GND pad 1.02 mm, TP6 HB_VS pad 1.58 mm. Q3: GND/+24V pour 0.96 mm, U4 out track 1.5 mm | 0.25 mm exposed | OK. Mask under a washer is not insulation, so I counted the pours as bare: still OK |
| M3 screw shank → FET tab bore | 0.25–0.3 mm radial (3.0 mm shank in a 3.5/3.6 mm hole) | needs a sleeve | **See note A** |
| M4 standoff at H2/H4 → Q1/Q2 body edge | 4.45 mm centre-to-body. Ø7 round standoff leaves 0.95 mm; 7 mm hex corners leave 0.41 mm | 0.25 mm (A6) | OK on paper but tight. Use nylon standoffs: the floating disk needs them anyway |
| Top-side THT leads through the bottom → disk | +24V: C20.1, C22.1, J6.1. HB_VS: J1.A1. PRI_RET: C24.1, J1.A2. The rest ≤ 15 V or GND. Gap ≈ 5.2 mm − lead protrusion | 0.25 mm | OK if every lead is trimmed ≤ 1.5 mm (≥ 3.5 mm left). A Kapton or fish-paper sheet on the disk outside the FET pads removes the risk entirely |
| Bottom copper → disk | B.Cu is GND pour plus FET pads; all 75 vias tented; no SMD on the bottom | — | OK |
| H1–H4 rings (GND) → other-net copper | ≥ 4.4 mm F.Cu, ≥ 8.2 mm B.Cu from hole centre (ring r 3.75) | 0.25 mm | OK |

**Note A, screw isolation.** On Q3 (TO-220) the hole is in bare tab metal. On Q1/Q2, check the parts you have: if
the bore is lined with plastic, the screw is already isolated. A top-side shoulder washer can't reach the tab:
board plus body is ~6.6 mm, and shoulder-washer sleeves are ~1–2 mm long. With the disk floating, one screw
touching only puts the disk at that tab's voltage. But Q2's screw (HB_VS) plus Q1's or Q3's screw (24Vbus) both
touching shorts the bridge. Use nylon M3 screws, or metal screws in a full-length PTFE/nylon sleeve with a nylon
washer under the head.

**Note B, Q3 height.** TO-220AB is ~3.6–4.8 mm thick and TO-247AC ~4.8–5.2 mm **[DOC?]: measure your parts.**
With the board resting on Q1/Q2, Q3's tab sits 0–1.6 mm above a flat disk, so Q3 (the part that dissipates
12 W) may not touch it at all. Machine a boss on the disk under Q3, or use a thicker compressible gap pad on Q3 only.

**Note C, disk size.** 12–15 W into a Ø95 × ~5 mm disk in still air, with one face 5 mm from the board:
roughly 6–9 °C/W [REASONED: h ≈ 10–15 W/m²K, about 0.012 m² effective], so a 70–130 °C rise. Use fins, a small
fan (~2 °C/W), or a bigger heatsink, or lower Q3's idle loss. Black anodising helps only a little.

**Floating disk potential [REASONED].** Tab-to-disk capacitance through the pads (~40 pF each) ties the disk to the
bridge, so it carries roughly an 8 V pp, 46 kHz copy of the switch node. Harmless to every gap above. Keep the
25 kV secondary and the arc ≥ 10 cm from the board and the disk.

## 3. What to do before ordering
1. ~~Fix `fab_round.py` and rebuild `fab/`~~ done 2026-12-21.
2. Decide on Q3's threshold: sort the parts you have, or swap U4 for a rail-to-rail op-amp (BOM only).
3. Plan the heatsink: Q3 boss or gap pad, nylon screws or sleeves, nylon standoffs, lead trim ≤ 1.5 mm or an
   insulating sheet, and fins or a fan.
