# Q3 alternatives (2026-12-21)

**Question:** is there a P-channel TO-220 that removes the Q3 corner (`docs/order-readiness-2026-12-21.md` section 1.3)? A Q3 with a low gate threshold, paired with a TL072 that only swings to 21 V, can't be turned down, so 24Vbus sticks near 23.5 V and there's no audio.

**Applied 2026-12-21: U4 is now OPA2171AIDR** (fix 2 below; schematic, board and `fab/` updated, section 5). Nothing was bought yet, so no Q3 sorting is needed.

**Answer: no Q3 at JLC/LCSC fixes it on its own.** Every in-stock P-channel TO-220 is specified with a minimum |Vgs(th)| of 2.0 V. The only exception is the IXYS TrenchP family at 2.5 V, and that still fails once Q3 runs hot. Two things do fix it, and neither changes the layout:

1. **Keep the IRF9540NPBF and sort them on the bench (nothing is bought yet, so buy a few extra):** fit only parts with |Vgs(th)| ≥ 3.2 V at 250 µA, room temperature. This changes nothing on the board.
2. **Swap U4 from TL072CDT to OPA2171AIDR,** a 36 V rail-to-rail-output op-amp with the same SOIC-8 dual pinout. This fixes it for any Q3, but changes the JLC BOM.

Nothing in the KiCad files or `fab/` was changed. Simulation: `simulation/sim_q3_alt.py`, results in `simulation/results/q3_alt.md`, plot `simulation/plots/q3_alt.png`.

Tags: **[DOC]** read from the datasheet named. **[JLC]** jlcpcb.com parts API, 2026-12-21. Prices are the 1–49 pcs tier in USD. **[SIM]** ngspice with the models described below. **[REASONED]** arithmetic or judgement, not measured.

## 1. What the corner needs

Q3's source is on +24V. To pull 24Vbus down, U4A has to lift Q3's gate to within |Vgs(th)| of +24V.

- **TL072 swing [DOC]:** the TL072 is only guaranteed to reach 3 V short of the rail, and typically gets to about 1.4 V short.
- **Threshold needed [SIM]:** with the weakest TL072, Q3 needs |Vth| ≥ ~2.8 V for full volume.
- **Hot Q3 [REASONED]:** Q3 runs hot at about 12 W, and |Vth| falls about 0.4 V at a ~100 °C junction (≈ −5 mV/°C). So the room-temperature threshold has to be about **3.2 V**.

Datasheet minimums are 2.0 V on nearly every part, so the fix has to come from sorting parts or from a better op-amp.

## 2. Q3 candidates

| Part | Package / pinout | Vth min / max | Vds | Vgs max | DC SOA at 12 V | Ciss / Crss | RthJC, Tj max | LCSC | Stock | Price | Corner result [SIM] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **IRF9540NPBF** (now) | TO-220, 1 G / 2 D / 3 S, tab D | −2.0 / −4.0 V [DOC] | −100 V | ±20 V | No DC line. 10 ms line ≈ 15 A [DOC fig 8]. DC is set by PD: (175 − Tc)/1.1 W ≈ 86 W at Tc = 80 °C | 1.3 nF / 240 pF [DOC] | ~1.1 °C/W [DOC fig 11], 175 °C | C2575 | 7391 [JLC] | $0.34 | **Fails** at min Vth with the weakest TL072 (bus stuck at 23.6 V). **Passes** if sorted ≥ 3.2 V (hot: bus down to 1.6 V) |
| IXTP24P085T (IXYS TrenchP) | TO-220AB, 1 G / 2 D / 3 S, tab D [DOC] | −2.5 / −4.5 V [DOC] | −85 V | **±15 V** (±25 V transient) [DOC] | No DC line (down to 100 ms). PD 83 W at 25 °C; "Extended FBSOA" [DOC] | 2.09 nF / 243 pF [DOC] | 1.5 °C/W, 150 °C [DOC] | C22450642 | 10 [JLC] | $3.54 | **Fails hot** with the weakest TL072 (23.6 V). At 25 °C it only reaches 12.7 V, barely below idle |
| IXTP28P065T (IXYS TrenchP) | TO-220AB, same pinout [DOC] | −2.5 / −4.5 V [DOC] | −65 V | **±15 V** [DOC] | As above, "Extended FBSOA" [DOC] | 2.03 nF / 270 pF [DOC] | 1.5 °C/W, 150 °C [DOC] | C17395038 | 9 [JLC] | $3.61 | Same as IXTP24P085T: one model was used for both (near-identical data) |

Other parts I checked and ruled out:

- **The other 85 in-stock P-channel TO-220s at JLC** [JLC]:
  - IRF5305, IRF4905, IRF5210, IRF9530N, IRF9Z24N, IRF9640, IRF9630, FQP27P06 (incl. UMW), FQP47P06, SPP18P06P, SPP80P06P and the Chinese trench parts.
  - JLC lists only Vth max (4 V or less).
  - The datasheets I read give a −2.0 V minimum: FQP27P06 and FQP17P10 [DOC onsemi]. Trench parts are lower still (1.2–2.5 V max).
  - Nothing beats the IXYS −2.5 V.
- **IXTP10P50P** (C5359029, 406 pcs, $6.65): −2.0 / −4.5 V [DOC]. No better.
- **IXTP36P15P / IXTP32P05T** (−2.5 / −4.5 V [DOC]): not stocked at JLC.
- **Fully isolated TO-220F parts:**
  - IRFI9Z34GPBF (C222460, 25 pcs, $3.02) has the same −2…−4 V class [JLC; min not read].
  - VBMB2102M (C481042) is a low-threshold trench part (2.5 V max).
  - An isolated package doesn't help the threshold. It also adds thermal resistance, which Q3 can't spare at 12–15 W.

**Why the IXYS parts aren't worth it:**
- They still fail hot with the weakest TL072.
- They cost 10× more and only about 10 are stocked.
- Their gate is rated ±15 V while D4 (BZT52C15) clamps at up to 15.8 V, so D4 would have to become a 12 V zener.
- They run hotter: RthJC 1.5 vs 1.1 °C/W and Tj max 150 vs 175 °C.
- Their larger Ciss costs 6–9° of phase margin (section 3).

Their one real advantage is the "Extended FBSOA" rating for linear mode. At Q3's ~12 V / 1 A operating point the IRF9540N's power-limited DC rating already has a big margin [REASONED].

## 3. Simulation [SIM]

`simulation/sim_q3_alt.py` runs the board's modulator: the `sim_sweep.board()` netlist with the board's compensation. Models:

- **IRF9540N:** the existing VDMOS model (Kp 6, Ciss ≈ 1.3 nF) at Vto −2.0 / −3.2 / −4.0 V. The datasheet's typical transfer curve (0.4 A at Vgs −4 V, 5 A at −5 V [DOC fig 3]) is consistent with it.
- **IXYS TrenchP:** Kp 9, from gfs 16 S at 12–14 A. Cgs 1.8 nF (Ciss − Crss), Cgd scaled from the IRF9540N by Crss.
- **"Hot":** |Vto| 0.4 V lower.
- **Op-amps:**
  - TL072 typical: 1.4 V headroom.
  - TL072 weakest: 3.0 V headroom.
  - OPA2171 macro [DOC TI SBOS516H]: 0.35 V headroom (the over-temperature limit), 3 MHz GBW, 1.5 V/µs, 150 Ω open-loop output resistance.

Full results are in `simulation/results/q3_alt.md`. Key rows:

| Q3 | U4 | Lowest bus U4 can force, hot, 24 V (need ≪ 12 V) | Idle bus, 25 °C | Phase margin 3 / 12 / 1000 Ω | 1 kHz 0.8 V pk, hot: swing, THD |
|---|---|---|---|---|---|
| IRF9540N, min Vth | TL072 weakest | **23.6 V (stuck)** | 23.3 V (no control) | 64 / 58 / 84° (TL072 typ) | **stuck** |
| IRF9540N, min Vth | OPA2171 | 0 V (Q3 fully off) | 12.08 V | 51 / 49 / 83° | 3.4–20.7 V, 0.60 % |
| IRF9540N, sorted ≥ 3.2 V | TL072 weakest | 1.6 V | 12.08 V | 64 / 58 / 84° (TL072 typ) | 3.4–20.7 V, 0.60 % |
| IRF9540N, max Vth | TL072 weakest | 0 V | 12.08 V | 66 / 60 / 83° (TL072 typ) | 3.4–20.7 V, 0.60 % |
| IXTP24P085T, min Vth | TL072 weakest | **23.6 V (stuck)** | 12.26 V (at the limit) | 57 / 49 / 82° (TL072 typ) | **stuck** |
| IXTP24P085T, min Vth | OPA2171 | 0 V | 12.08 V | 45 / 40 / 82° | 3.4–20.8 V, 0.52 % |
| IXTP24P085T, max Vth | TL072 weakest | 0 V | 12.08 V | 59 / 51 / 82° (TL072 typ) | 3.4–20.8 V, 0.52 % |

Notes on the results:

- **Q3 dissipation:** 12.0 W at idle (24 V, 12 Ω) in every working case.
- **OPA2171 at 20 kHz:** 0.8 V peak gives 4.3–20.0 V on the bus, 1.03 % THD (TL072: 1.02 %). The 1.5 V/µs slew rate is enough.
- **OPA2171 input range:** U4A's inputs peak at 16.7 V. The OPA2171's limit is (V+) − 2 V = 22 V at 24 V, or 19.6 V at 21.6 V [DOC], so there is margin.
- **Phase margin with the OPA2171** falls by about 9° (58 → 49° at 12 Ω) because of its 150 Ω output resistance into Q3's gate capacitance. That is a macro-model result: check it with TI's own OPA2171 PSpice model before ordering.

## 4. Recommendation and what changes on the board

**First choice: keep IRF9540NPBF and bench-sort them (nothing is bought yet: buy a few extra at $0.34).** Measure each part's threshold:

- Source to a 12 V supply, gate and drain tied together, 36 kΩ from gate/drain to GND (≈ 250 µA).
- Read the voltage between source and gate.

Fit parts reading **≥ 3.2 V** (with an OPA2171 as U4, no sorting is needed). The datasheet's typical curve suggests most parts sit near 3–3.5 V [REASONED], but that is not guaranteed, so buy a few spares to sort from.

- **Board changes:** none. Q3 is hand-soldered and not in the JLC BOM.

**Belt and braces (recommended if the board is re-ordered anyway): U4 TL072CDT → OPA2171AIDR.**

- Same SOIC-8 dual pinout: 1 OUT A, 2 −IN A, 3 +IN A, 4 V−, 5 +IN B, 6 −IN B, 7 OUT B, 8 V+ [DOC].
- LCSC C40904: 18,575 in stock, $0.38 [JLC], Extended part (loading fee).
- With it, any IRF9540N in the datasheet range works, even hot.
- **Board changes:**
  - U4's Value and LCSC fields in the schematic and on the board.
  - Rebuild `fab/` (BOM line).
  - No footprint, placement or routing change.
- Check the phase margin with TI's model first (section 3).

**Not recommended: IXTP24P085T / IXTP28P065T.** If you used one anyway:

- **Board changes:** Q3's value (same TO-220-3 Horizontal TabUp footprint, same pinout).
- D4 → a 12 V zener in SOD-123 for the ±15 V gate rating, which means a BOM and `fab/` rebuild.
- It still needs the sorting or the OPA2171 to remove the corner.

## Sources

- Infineon IRF9540NPbF datasheet (rev. 2.1): electrical table, Fig 3 transfer curve, Fig 8 SOA, Fig 9 current derating, Fig 11 ZthJC.
- IXYS/Littelfuse datasheets: IXTA/IXTP24P085T, IXTA/IXTP28P065T (DS99968B), IXTA/IXTP/IXTQ36P15P, IXTA/IXTP/IXTY32P05T, IXTA/IXTP/IXTY15P15T, IXTA/IXTH/IXTP/IXTQ10P50P. Copies from the CERN EPC component library, e.g. https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/IXT28P065T-P%20Signal%20MOSFET-Littelfuse.PDF
- onsemi FQP27P06 and FQP17P10 datasheets: https://www.onsemi.com/download/data-sheet/pdf/fqp27p06-d.pdf , https://www.onsemi.com/download/data-sheet/pdf/fqp17p10-d.pdf
- TI OPA171/OPA2171/OPA4171 datasheet SBOS516H (June 2024): https://www.ti.com/lit/ds/symlink/opa2171.pdf
- JLCPCB parts library API (stock, price, attributes), 2026-12-21: https://jlcpcb.com/parts

## 5. U4 swap: is the layout doable? (checked 2026-12-21)

**Yes: it is a drop-in.** No footprint, placement or routing change.

- **Footprint:** U4 is `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` on F.Cu at (145.5, 85.5), 0° [FILE]. OPA2171AIDR is the TI D package, SOIC-8 [DOC]: the same JEDEC body and land pattern as the TL072CDT.
- **Pinout [FILE vs DOC]:** U4's pad nets match the OPA2171's standard dual pinout one for one:

  | Pin | OPA2171 | Board net |
  |---|---|---|
  | 1 | OUT A | `U4 IN-` (to R18, Q3 gate) |
  | 2 | −IN A | `/LOOP_INN` |
  | 3 | +IN A | `/LOOP_FB` |
  | 4 | V− | GND |
  | 5 | +IN B | `/WIPER` |
  | 6 | −IN B | `/U4B_FB` |
  | 7 | OUT B | `/AUD` |
  | 8 | V+ | +24V |

- **JLC placement:** EasyEDA's footprint for C40904 (`SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL`) has exactly the same pad coordinates as the one for C6961 [JLC/EasyEDA, 2026-12-21]. The CPL row stays `U4, 145.5, -85.5, Top, 270`.
- **Ratings in this circuit [DOC SBOS516H]:**
  - **Supply:** 40 V abs max, 2.7–36 V operating. The TL072 is 36 V abs max, so this is more headroom over the 26.4 V worst case and the D5 clamp.
  - **Inputs:** common-mode range up to (V+) − 2 V. In the sim the inputs peak at 16.7 V, against a limit of 22 V at 24 V and 19.6 V at 21.6 V. No phase reversal beyond the rails, and input pins are rated ±10 mA.
  - **Output:** short circuit to ground is continuous, at +25/−35 mA. In a fault through D4 the op-amp current-limits, the same as the TL072 (about 0.2 W in the package).
  - **Quiescent current:** 475 µA per amplifier.
  - **Moisture sensitivity:** MSL-2 (the TL072 is MSL-1). JLC handles it.
- **Schematic symbol:** U4 uses the project's `TL072CP:TL072CP` symbol, pins 1–8 in the same dual layout. Only the Value and LCSC fields change; the symbol name stays (cosmetic).

**Files to change for the swap:**
1. Schematic and board: U4 Value `TL072CDT` → `OPA2171AIDR`, LCSC `C6961` → `C40904`.
2. Fab scripts on the PC (`KiCad/projects/Musical Flyback/scripts/`):
   - In `jlc_parts_round.py`, the U4 line.
   - In `jlc_footprints.json` and `jlc_rotations.json`, a `C40904` entry: a copy of `C6961` (same pads, alpha 270, origin 0). Without it, `fab_round.py` stops on a part with no rotation.
3. Rebuild `fab/`. BOM line 42 changes; the CPL and gerbers don't.
4. Docs: the AGENTS.md section 9 row and the README BOM.

**Cost:** $0.38 vs $0.12 per board [JLC]. The TL072CDT is a JLC Basic part, but the OPA2171AIDR is Extended, so it adds a loading fee per order (about $3 [UNVERIFIED, JLC's usual fee]).
