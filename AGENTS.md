# AGENTS.md — Musical Flyback (music-modulated plasma arc speaker)

Knowledge base for AI agents and humans working in this folder. Written 2026-12-01 from the full design conversation **plus a direct parse of** `Musical Flyback/Musical Flyback RevB/Musical Flyback RevB.kicad_sch` and `.kicad_pcb` (both last saved 2026-05-09). **If the KiCad files have changed since, the KiCad files win. Re-parse before relying on anything here.**

Confidence tags used below:
- **[FILE]** read directly from the KiCad files (sch/pcb/netlist)
- **[DOC]** confirmed from a datasheet or web page fetched during the project
- **[REASONED]** engineering reasoning or arithmetic, not measured or simulated
- **[UNVERIFIED]** said earlier in the conversation, never confirmed. Treat as a hypothesis.

---

## 0. Read this first

**RULE (user, 2026-12-21): all new design changes go into `Musical Flyback/Musical Flyback RevB.2/` (project `Musical Flyback RevB.2.kicad_pro`). Keep `Musical Flyback RevB Round/` (RevB) untouched: don't edit, refill, re-export or rebuild its files.** RevB.2 is RevB with one change so far: J1 is a Phoenix Contact 1755736 header (LCSC C480503, JLC-assembled) whose plug, Phoenix 1757019, is sold at DigiKey (work log, 2026-12-21 RevB.2). Everything below that says "the round board" applies to RevB.2 too, except J1. Order RevB.2 (`RevB.2/fab/`).

**Current state (checked 2026-12-21 against the files on GitHub `main`, commit 2b7e537): the ROUND board (`Musical Flyback RevB Round/`) is Ø95 mm and ready to order.** Its JLC files in `fab/` were rebuilt 2026-12-19 for the Ø95 outline. **Not ordered from JLC yet, not built, not bench-tested.** The last layout change (2026-12-19) only grew the outline and the two board-wide GND pours from Ø90 to Ø95 so Q1/Q2 sit inside the ground plane; no part or track moved. Positions that matter for the heatsink are in section 10, *Heatsink and mechanical*.

**Where the round-board history is:** the dated entries for the round board (placement, planes, routing, SMD swaps, modulator fix, stereo, C24/FET moves, Ø95) sit inside **section 6, Issue 4**, from "step 3" onward, not in the section 10 work log. Read them there; the section 10 work log points to them.

*(Earlier note, 2026-12-18: the round board was ready to order at Ø90 mm. The warning below was written 2026-12-01 about the old rectangular RevB; its "board will not work" issues are fixed on the round board.)*

Section 6 lists issues found while writing this file. The first four are "board will not work as intended" class. Several of them were **approved by the assistant in earlier reviews** and were wrong (see section 7, "Retractions"). Do not tell the user the schematic is "correct" until section 6 has been worked through and the files re-parsed.

**Current status and what was last done: section 10, *Work log*.** Every agent that changes the KiCad files adds a dated entry there and marks fixed issues in section 6, in the same turn.

---

## 1. Project goal and working agreements

**Goal:** a stereo plasma-arc speaker. A ~25 kV arc from an HV-Experimental AC flyback transformer is driven by a fixed-frequency half-bridge, and its *amplitude* is modulated by audio so the arc heats and cools the air at audio rate (thermoacoustic). Fabricate through **JLCPCB with as much SMD pre-assembly as possible**.

**Reference design:** https://franzolielectronics.com/easy-flyback-i/ (project instructions). Other reference read during the project: Marko Bakula's SG3525 half-bridge flyback driver (https://markobakula.wordpress.com/about/half-bridge-flyback-driver/). It uses a **capacitive divider (2×22 mF)** and reports poor audio linearity when audio is applied to SG3525 duty cycle.

**Hardware purchased:** 2× HV-Experimental 25 kV AC "Next-Gen" flyback transformer, 2400 t secondary, 40 + 4 t pre-wound primary. https://www.hv-experimental.com/product/flyback-transformers/flyback-transformer-ac-v2 (core data, the role of the 4 t winding and terminal polarity were never confirmed).
**Vendor page, read 2026-12-17** (Resonexus FLYBACK_AC_V2, 2400-turn "Standard Resonant" secondary, prewound primary option): self-resonant device: the secondary's own capacitance and leakage form the LC tank. **~46 kHz resonance with only a spark gap on the output**; plasma, arcs or added capacitance **lower** it, so it must be tuned under the real load (VR3 spans 34–66 kHz at the bridge). 2400 t version usable from low kHz up to ~50 kHz. Opening the core gap raises resonance ~10–20 %. Primary option: **40 t power winding + 4 t feedback winding** (the 4 t is for the vendor's self-tuning driver; unused on this board, leave it open). Max 25 kV AC (50 kV pk-pk), 300 W, U-core (detachable), 35 cm output lead, 90 × 50 × 70 mm. Vendor advice: a safety spark gap on the output, watch temperature, ventilate; oil immersion for continuous max-voltage use. Turns ratio 2400/40 = 60. **Not published:** primary/leakage inductance, core Ae/material, secondary capacitance, terminal polarity: measure the 40 t inductance with an LCR meter before trusting the simulation (it assumed 5 µH leakage, 50 µH magnetising).

**User working agreements (from the Claude Project instructions):**
1. User draws in the **latest KiCad on Windows**.
2. **Research before suggesting. Do not make claims you are not confident about.** Tag uncertainty (see legend above).
3. **When the user agrees to a decision, execute it. Do not ask more questions or ask permission.**
4. **Tell the user ahead of time which files you can and cannot provide.** In practice: markdown/CSV tables, BOMs, pin/net tables, calculations and design-review notes are fine. Hand-authored `.kicad_sch` / `.kicad_pcb` files are not reliable. Parsing the user's existing KiCad files to read connectivity *is* reliable. Say this before the user asks for CAD files.
5. **Part selection priority (user, 2026-12-01): 1. in stock with quick lead times (JLCPCB/LCSC stock first), 2. low price, 3. signal integrity.** Apply it to every part choice.
6. User style: wants direct, strategic guidance, not hedging. Experienced with HV projects, comfortable hand-soldering SMD, likes scope test-point loops for troubleshooting.

**KiCad know-how (shared by all projects):** `Projects/KiCad/` (`README.md`, `KICAD_SKILLS.md`, `projects/Musical Flyback/NOTES.md`). On the user's PC, KiCad 9's `kicad-cli` and Python (`pcbnew`) are installed and can run DRC/ERC, edit boards on a copy and render them. Write new KiCad lessons there, not here.

**How to read the design files from an agent session:** `.kicad_pcb` and `.kicad_sch` are S-expressions. Stage them from the user's computer, parse them (there is no `kicad-cli` in the sandbox), and rebuild nets from `(pad … (net …))` in the PCB. Do not rely on ref designators from older conversation text. They were renumbered (see section 5.6).

---

## 2. Folder layout

```
Musical Flyback/                      <- git repo root (GitHub: Sensei82013/Musical-Flyback, branch main)
├── AGENTS.md / CLAUDE.md / README.md this file / pointer to it / public-facing overview
├── docs/                             schematic.pdf + images/ used by README.md (schematic blocks, renders, copper)
├── simulation/                       ngspice sims: run_all.py, ngs.py, models.lib, sim_*.py, plots/, results/ (README.md says how to run them). Master copy since 2026-12-21; Projects/KiCad/projects/Musical Flyback/sim/ is a mirror
├── web-synth/                        browser synth for the AKAI MPK mini + serial logger (moved from the Claude-Music-Keyboard repo, 2026-12-20)
├── mechanical/stand/                 3D-printed upright stand on H3/H4 (FreeCAD script, fit check), 2026-12-21
├── mechanical/heatsink/              heatsink STEP variants (FreeCAD script), FET loss model, voxel thermal model, fit check, results (2026-12-21)
├── ECAD folders/                     downloaded symbols/footprints/STEP (git-ignored)
└── Musical Flyback/
    ├── Musical Flyback RevA/         first schematic/PCB attempt (superseded)
    ├── Musical Flyback RevB Round/   RevB, frozen 2026-12-21: one .kicad_pcb + one .kicad_sch (base name `Musical Flyback RevB`), Components/, fab/ (MF-RevB-*)
    └── Musical Flyback RevB.2/       THE CURRENT board, where every new change goes: `Musical Flyback RevB.2.*`, Components/ (every project library), fab/ (MF-RevB.2-*)
```

**The round project is self-contained** (2026-12-21): its library tables only point inside `${KIPRJMOD}/Components/`. The rectangular RevB folder, the pre-RevA board at this level and all `*.before-*` backups and `_*/` scratch copies were moved to the Windows Recycle Bin on 2026-12-21 (user: "only one PCB and schematics for the RevB board"); the rectangular board is still in git history (commits before that date). Don't leave backups or scratch copies in the board folder: put them in a scratch directory outside the repo. After a board or schematic change, re-export `docs/` (and `fab/`) so the README pictures match. `.gitignore` leaves out backups (`*.before-*`, `*-backups/`) and the renders beside the board. The scripts that build `fab/`, the planes and the routing live outside this repo, on the user's PC: see section 10, *Files that exist only on the user's PC*.

KiCad global labels in RevB: `24Vbus`, `Carrier Frequency`, `SG3525 Shutdown`, `U4 IN-`, `U5 IN+`, `pin1+9`, `pin2+16`, `Stereo B`; local label `Switch Node`. (Some net names are stale. For example `U4 IN-` is the TL072 output net and `U5 IN+` is the envelope net. Ignore the names, read the pins.)

---

## 3. System concept and physics (established in the conversation)

```
FREQUENCY PATH (never sees audio)
 SG3525 (U5) ──OUTA──R20──▶ IR2104 (U1) ──HO/LO──▶ Q1 / Q2 half-bridge ──▶ SW node ──▶ J1 primary
                                                                   ▲
AMPLITUDE PATH (never sees the carrier)                            │ drain of Q1 = "24Vbus"
 3.5 mm jack ▶ C21/R8 ▶ VR2 volume ▶ R10 ▶ TL072 (U4) buffer ▶ R18 ▶ Q3 (P-FET) ── +24V → 24Vbus
 volume wiper ▶ D3 envelope ▶ LM393 (U3) vs VR1 threshold ▶ "SG3525 Shutdown" (noise gate)
```

- **Arc = thermoacoustic transducer.** The carrier keeps the arc alive and is inaudible. Audio is carried as carrier *amplitude* (AM, via bus voltage). Heating and cooling of the air produces sound. **[REASONED]** Bass is limited by thermal inertia. Heating goes roughly as V², so audio-vs-Vbus linearity has not been analysed.
- **Carrier frequency must be fixed.** A ferrite flyback core saturates if the volt-second product is too large (Φ ∝ V·t/(N·A)). Driving it at audio frequency would saturate it. **[REASONED]** Core Ae and turns were never obtained, so margin was not calculated.
- **Amplitude, not frequency or PWM, carries audio.** Marko Bakula reported poor linearity doing audio on SG3525 duty cycle **[DOC]**.
- **P-channel high-side modulator:** gate drive from a ground-referenced op-amp, no level shifting. Polarity inversion was assumed acoustically irrelevant **[REASONED]**.
- **Why 46 kHz was chosen [REASONED/UNVERIFIED]:** above hearing, high enough to avoid saturation at 24 V, near the transformer's expected resonance (~30–50 kHz). No resonance measurement has been done. See Issue 4: the real drive frequency may be half of this.
- **Noise gate rationale:** without gating, a fixed carrier at idle makes a constant arc/hiss. The gate should enable the oscillator only when audio exceeds a threshold. (Implementation currently inverted, see Issue 2.)
- **Audio input:** 3.5 mm TRS jack, **not** USB-C. USB-C audio is digital and needs a DAC. Users with USB-C phones use a USB-C→3.5 mm adapter.

**Stereo plan:** two fully independent channels (own SG3525, IR2104, half-bridge, modulator). Only an empty `Stereo B` sheet placeholder exists. Power sharing between channels is undecided. **Superseded 2026-12-13:** stereo is two identical mono boards with a JP1 channel jumper and a J7 carrier-sync header (section 10, *Stereo*). The noise-gate inversion mentioned above was fixed 2026-12-01 (Issue 2).

---

## 4. Decisions already made (do not re-litigate without new information)

| Decision | Detail |
|---|---|
| Oscillator IC | SG3525ANG (DIP-16, onsemi, ≈$1.51 at DigiKey when checked). OUTA only feeds the IR2104. OUTB has a 10 kΩ pull-down. Error amp bypassed (pin1↔9 and pin2↔16). |
| Gate driver | IR2104 (DIP-8 footprint in RevB), bootstrap high side |
| Bridge FETs | IRFP260NPBF ×2 (TO-247 style THT) |
| Modulator FET | IRF9540NSTRLPBF (**D2PAK** in RevB. Earlier plans said TO-220 + heatsink) |
| 24 V → 15 V | LM2596S-ADJ, 82 µH (DR125-820-R), 1N5819 catch diode, Rfb 1 kΩ / 11.3 kΩ ⇒ Vout ≈ 1.23·(1+11.3) ≈ 15.1 V **[FILE + datasheet formula]**, Cf 330 pF across the 11.3 kΩ **[FILE: correct]**, ON/OFF tied to GND |
| Timing | CT = 1 nF NP0/C0G (C14), RD = 200 Ω (R14), RT = R16 27 kΩ + VR3 (Bourns 3296W 10 kΩ used as rheostat: pin 3 → +15 V, wiper → R16, pin 1 not connected) |
| Small electrolytics | Soft-start (1 µF) and envelope (2.2 µF) caps should be **ceramic** because small-value electrolytics are scarce. Candidate JLC parts found: C28323 (1 µF 50 V X7R 0805), C23630 (2.2 µF 16 V X5R 0603), C15850 (10 µF 25 V X5R 0805). Re-check stock. RevB still shows both as `CP_Elec_4x5.7`. The user said they were switching the soft-start cap to 10 µF; the assistant advised ≤ 4.7 µF. Final value unconfirmed. |
| KiCad naming | Plain `Cn` for every capacitor (user, 2026-12-13). The old `Cn Electrolytic1` electrolytics on the round board became C20 (was C1Electrolytic1), C22 (C3Electrolytic1), C26 (C12Electrolytic1), C21 (C21Electrolytic1), C23 (C23Electrolytic1). The rectangular RevB still uses the old names. |
| Resistor guidance given | 0603 for signal/bias, larger/SMD power packages for the 1 W gate/snubber parts (low inductance). RevB footprints do **not** match this, see Issue 7. |
| Layout guidance | See section 8. |

**Round board, as it stands 2026-12-21 [FILE, parsed from the round `.kicad_pcb` on `main`]:** some rows above describe the rectangular RevB and were later changed by decisions logged under Issue 4. Gate driver is IR2104STRPBF (SOIC-8), oscillator SG3525AP013TR (SO-16), Q3 is IRF9540NPBF in TO-220 on the bottom side under the heatsink (not D2PAK), R16 is 10 kΩ (Issue 4), and the small electrolytics stayed electrolytic: C26 1 µF 50 V, C23 2.2 µF 50 V and C21 10 µF 25 V are all `CP_Elec_4x5.7` with LCSC parts (no ceramic swap). Section 9 has the full current list.

---

## 5. As-built schematic, RevB **[FILE]**

**Note (2026-12-21):** 5.1 to 5.3 still describe the rectangular RevB as parsed on 2026-12-01, with fixes marked inline; 5.4 and 5.5 were updated for the round board's 2026-12-17 modulator fix. For the round board's current values and packages use section 9 or `fab/MF-RevB-BOM.csv`. Known differences on the round board: R16 10 kΩ, C26 1 µF 50 V (was C12Electrolytic1), C2 100 µF, C5 10 µF, C12 22 µF, R7 11 kΩ, D4 zener on Q3's gate, D5 TVS on the +24 V input, J7 sync header and JP1 channel jumper.

Connectivity below comes from the `.kicad_pcb` pad nets (saved 2026-05-09) and was cross-checked against the 2026-04-26 netlist. Refs in sch and pcb match (87 schematic symbols, of which 18 are `TP1–TP18` with no PCB footprint yet).

### 5.1 Power
- J6 barrel jack: pin 1 = +24 V, pin 2 = GND.
- U2 LM2596S-ADJ (TO-263-5): VIN = +24 V, SW → `/Switch Node` (L1.1, D2.K), GND on pins 3 and 5 (ON/OFF), FB (pin 4) = R4 1 kΩ (to GND) / R7 11k3 (to +15 V) / C11 330 pF (across R7).
- L1 82 µH: pin 1 = switch node, pin 2 = +15 V.
- Input caps: C2 (56 µ 35 V, elec), C5 (56 µ 35 V, **0805 footprint**), C1/C3 100 n bypass. Output caps: C13 (220 µ 25 V, elec), C12 (220 µ 25 V, **0805 footprint**), plus 100 n bypasses on +15 V.

### 5.2 Oscillator, SG3525ANG (U5)
| Pin | Name | Connected to |
|---|---|---|
| 1 | INV | pin 9 (`pin1+9`) |
| 2 | NI | pin 16 (`pin2+16`) |
| 3 | SYNC | R15 10 kΩ → GND |
| 4 | OSC OUT | no connect |
| 5 | CT | C14 1 nF → GND; R14 200 Ω → pin 7 |
| 6 | RT | R16 27 kΩ → VR3 wiper (VR3 pin 3 = +15 V, pin 1 NC) |
| 7 | DISCHARGE | R14 → pin 5 |
| 8 | SOFT-START | C12Electrolytic1 (1 µF) → GND |
| 9 | COMP | pin 1 |
| 10 | SHUTDOWN | `SG3525 Shutdown`: U3.1 (LM393 output) + R17 4k7 pull-up to +15 V. **No pull-down.** |
| 11 | OUTA | R20 100 Ω → `Carrier Frequency` → U1.2 |
| 12 | GND | GND |
| 13 | VC | +15 V |
| 14 | OUTB | R19 10 kΩ → GND |
| 15 | VCC | +15 V |
| 16 | VREF | pin 2; C17 100 nF → GND |

Frequency formula: f_osc = 1 / (CT·(0.7·RT + 3·RD)). Current RT range 27–37 kΩ gives f_osc ≈ **51.3 kHz (VR3 = 0 Ω) down to 37.7 kHz (VR3 = 10 kΩ)**. 46 kHz needs RT ≈ 30.2 kΩ (VR3 ≈ 3.2 kΩ). The onsemi datasheet text lists soft-start current 50 µA typ and says a positive voltage on pin 10 shuts the outputs off **[DOC]**. It did not print the frequency formula or the output-vs-oscillator relation (see Issue 4).

### 5.3 Half-bridge
| Part | Connections |
|---|---|
| U1 IR2104 (DIP-8) | 1 VCC = +15 V; 2 IN = `Carrier Frequency`; 3 /SD = R1 10 kΩ to +15 V (always enabled); 4 COM = GND; 5 LO → R3 → Q2 gate; 6 VS = switch node; 7 HO → R2 → Q1 gate; 8 VB = C6.1 **only** |
| Q1 IRFP260N | G = R2, D = `24Vbus`, S = switch node |
| Q2 IRFP260N | G = R3, D = switch node, S = GND |
| D1 UF4007 | A = +15 V, K = VB (U1.8) — fixed 2026-12-01 (was K = C6.2 only) |
| C6 100 nF | pin 1 = VB, pin 2 = VS (switch node) — fixed 2026-12-01 (was pin 2 = D1.K) |
| Snubbers | Q1: C9 10 n 630 V (24Vbus → R5) + R5 100 Ω 1 W (→ switch node). Q2: R6 100 Ω 1 W (switch node →) C10 10 n 630 V (→ GND) |
| J1 (primary) | A1 = switch node, **A2 = GND** |

### 5.4 Audio modulation
- **Closed-loop modulator since 2026-12-17 (fixes Issue 6).** U4 OPA2171AIDR (SOIC-8, rail-to-rail output; TL072CDT until 2026-12-21), powered +24 V/GND, C16 100 nF bypass.
  - `MOD_BIAS` ≈ 13.4 V: R12 1k from +15V, R13 10k to GND, C27 10 µF. VR2 pin 1 (bottom) goes to `MOD_BIAS`, not GND, so the volume wiper (`WIPER`) idles at MOD_BIAS and carries the audio on top.
  - **U4B, gain ×11 for audio, ×1 for DC:** pin 5 = `WIPER`, pin 6 = `U4B_FB`, pin 7 = `AUD`. R10 100k AUD→U4B_FB, R21 10k U4B_FB→`N_RG`, C28 10 µF N_RG→GND.
  - **U4A, integrator / error amp:** pin 3 (+) = `LOOP_FB` = (24Vbus + 15V)/2 through R23 20k (from 24Vbus) and R24 20k (from +15V), with C30 10 nF + R26 4k7 to GND. Pin 2 (−) = `LOOP_INN`, fed by R22 10k from AUD, with C29 10 nF + R25 4k7 to pin 1. The feedback goes to + because Q3 inverts.
  - U4 pin 1 (`U4 IN-` label, historic name) → R18 → Q3 gate. D4 15 V zener G–S stays.
  - Result: 24Vbus = 2·AUD − 15 ≈ **12 V at idle**, swinging ≈ 2–22 V. Gain ≈ 22 from the wiper, ≈ 12 V/V from the jack at full volume.
- Q3 IRF9540NS: G = R18, **S = +24 V (PSU side)**, D (tab, pin 4) = `24Vbus`.
- `24Vbus` also carries C1Electrolytic1 + C3Electrolytic1 (2 × 1000 µF 50 V), Q1 drain, C9.
- Input chain as wired: C21Electrolytic1 (10 µ) pin 1 → R8 10 kΩ → VR2 pin 3 (volume top). VR2 pin 1 = `MOD_BIAS` (since 2026-12-17), wiper = `WIPER` → U4 pin 5. **J2 jack: see Issue 9.**

### 5.5 Noise gate
- **Since 2026-12-17:** C31 10 µF AUD → `DET`, R11 10k DET → GND (removes MOD_BIAS from the detector), D3 1N4148 A = DET, K = envelope node. Envelope node = C23 (2.2 µ → GND) + R9 100 kΩ → GND (release ≈ 220 ms) + U3's envelope input. (Before: D3 on the wiper, R9 47k ∥ R11 10k, ~18 ms.)
- VR1 3296W: pin 1 = GND, pin 3 = +15 V, wiper → **U3 pin 2 (IN−)** (threshold).
- U3 LM393P: pin 1 out → `SG3525 Shutdown` (R17 4k7 pull-up to +15 V); 4 GND; 8 +15 V. Section B (pins 5/6/7) is broken out to headers J3, J4, J5.

### 5.6 Legacy names used in the conversation, mapped to current refs
| Old name | Now | Old name | Now |
|---|---|---|---|
| M_mod | Q3 | U_mod (TL072) | U4 |
| U_gate (LM393) | U3 | SG3525 | U5 |
| RV_vol | VR2 | RV_thr | VR1 |
| freq trimmer ("VR1") | VR3 | R_T fixed | R16 |
| R_D (200 Ω) | R14 | C_T | C14 |
| C_ss | C12Electrolytic1 | C_ac | C21Electrolytic1 |
| C_env | C23Electrolytic1 | R_gate_mod | R18 |
| R_in | R8 | R_ac | R10 |
| R_b1 / R_b2 | R12 / R13 | R_env1 / R_env2 | R11 / R9 |
| R_thr_pu | R17 | D_env | D3 |
| bootstrap cap | C6 | Cf / Rfb upper / Rfb lower | C11 / R7 / R4 |
| Q1 snubber R,C | R5, C9 | Q2 snubber R,C | R6, C10 |

---

## 6. KNOWN ISSUES: fix before ordering boards (most severe first)

### Issue 1. Bootstrap network miswired, high-side FET Q1 cannot be driven **[FILE]** — **FIXED 2026-12-01** (D1.K, C6.1, U1.8 on `HB_VB`; C6.2 on `HB_VS` = U1.6/switch node)
Nets: `Net-(D1-K) = {C6.2, D1.K}`, `Net-(U1-VB) = {C6.1, U1.8}`, and C6 is **not** on the VS net. The cap sits in series between the diode and VB, and nothing connects VB–VS.
**Fix:** D1 cathode → U1 pin 8 (VB) directly. C6 between U1 pin 8 (VB) and U1 pin 6 (VS = switch node). D1 anode stays on +15 V. The same miswiring is visible in the first (RevA) schematic image, so it has been there since the beginning.

### Issue 2. Noise-gate polarity is inverted **[FILE + DOC]** — **FIXED 2026-12-01, option A (user's choice)**: envelope (`U5 IN+` label) now on U3 pin 2 (IN−), VR1 threshold (`THRESH`, with TP12) on pin 3 (IN+). Music → output low → SG3525 runs; silence → R17 pulls pin 10 high → shutdown. No pin-10 pull-down added (it would fight R17). Soft-start re-ramp on every gate opening still applies (see option B note)
LM393 output pulls low only when IN− > IN+. Envelope is on IN+ (pin 3) and threshold on IN− (pin 2), so **music (envelope > threshold) → output high-Z → R17 pulls SG3525 pin 10 high → shutdown. Silence → output low → oscillator runs.** The board would hiss at idle and mute on music.
Fix options (user decides):
- **A.** Swap the U3 pin 2 / pin 3 nets (envelope → pin 2, VR1 wiper → pin 3). Add a 10 kΩ pull-down on SG3525 pin 10 if the comparator output is ever disconnected.
- **B (candidate):** gate the **IR2104 /SD (pin 3)** instead. R1 is already its pull-up and /SD is active-low, so the *current* comparator polarity is already correct (music → released → enabled; silence → pulled low → outputs off). It avoids the SG3525 soft-start restart on every note, since SG3525 shutdown re-ramps soft-start from zero (50 µA typ ⇒ ~20 ms per volt of ramp per µF **[DOC + REASONED]**). If used, SG3525 pin 10 needs a hard pull-down. **[REASONED]**, not simulated.

### Issue 3. No DC blocking on the half-bridge primary **[FILE + REASONED]** — **FIXED 2026-12-01 (user's choice: series DC-blocking cap)**: C24 in the primary return, J1.A2 → `PRI_RET` → C24 → GND. Value 2.2 µF 250 V, Faratronic C222E225J60C000 (LCSC C401210, metallized polyester, P15; ~980 in stock, ~$0.28 when searched, confirm). Footprint `C_Rect_L18.0mm_W11.0mm_P15.00mm_FKS3_FKP3` (wide enough for any P15 box). [REASONED] 2.2 µF resonates with ~0.5 mH primary at ~5 kHz, well under the carrier, so it acts as a DC block, not a tank. **Check:** polyester has higher loss than polypropylene; measure its temperature at real primary current, swap for a P15 polypropylene part (e.g. 450 V JOEY MPH225K2L6AS6035A1, low stock) or two in parallel if it runs hot
J1 is connected directly from the switch node to GND, and the bulk caps are not a split divider. A 50 % duty 0↔Vbus square across a transformer primary has ~Vbus/2 DC, and a winding of mΩ resistance cannot support DC volt-seconds. Expect core saturation and large DC current through Q1/Q2. Standard half-bridges either (a) return the primary to the **midpoint of a capacitor divider** across the bus (Bakula's reference uses 2×22 mF) or (b) add a **series DC-blocking film cap** (value to be chosen from measured primary inductance, because it forms a resonant tank with the primary). Decide and add before layout continues.

### Issue 4. SG3525 output frequency is f_osc / 2 **[REASONED + DOC (SG3524 datasheet, same flip-flop)]** — **FIXED 2026-12-01 (user OK): R16 27k → 10k**, bridge range ≈ 34–66 kHz, 46 kHz at VR3 ≈ 4.7 kΩ
SG3525 outputs A and B alternate (internal toggle flip-flop), so each output toggles at half the oscillator frequency. With OUTA → IR2104 the bridge would run at ≈ **19–26 kHz** (37.7–51.3 kHz ÷ 2), not 46 kHz, and at the low end it is audible. For a 46 kHz bridge, set f_osc ≈ 92 kHz: with CT = 1 nF and RD = 200 Ω, RT ≈ 14.7 kΩ. Resize R16/VR3 (for example 10 kΩ fixed + 10 kΩ trim ≈ 10–20 kΩ ⇒ 130–66 kHz). **Verify on a scope at U5 pin 11 before trusting.** Also re-do the saturation margin at the true frequency.

**Status 2026-12-01: confirmed real, a required fix (not a nice-to-have); user approved, R16 changed to 10k (schematic and board).** The user asked whether it is a real issue. Answer given:
- **Why it's real:** OUTA is the only SG3525 output used, and it switches at f_osc / 2 (the SG3524 datasheet, the same architecture, states push-pull outputs run at half the oscillator frequency; the onsemi SG3525A block diagram shows the same toggle flip-flop). With R16 = 27 kΩ + VR3 0–10 kΩ the bridge runs at **18.9–25.7 kHz**, and VR3 cannot reach 46 kHz at any setting.
- **Consequences:** (1) the low end is in the audible band, so the carrier would whine; (2) each half-cycle is about twice as long as at 46 kHz, so the core sees about **2× the volt-seconds**, which eats the (uncalculated) saturation margin.
- **Proposed fix, zero cost:** change **R16 from 27 kΩ to 10 kΩ** and keep VR3 (10 kΩ trimmer). RT = 10–20 kΩ gives f_osc ≈ 132–68 kHz, so the **bridge runs ≈ 66–34 kHz**, and 46 kHz is at VR3 ≈ 4.7 kΩ (mid-travel). R16 stays a 0603 resistor, only the value changes (pick a JLC basic 10 kΩ 0603, e.g. 0603WAF1002T5E, LCSC C25804; confirm stock).

- **2026-12-01, step 3 (user: "yes please, proceed"): R16 → 10k, placement, routing, DRC. DONE and applied.** Backups `Musical Flyback RevB.before-route-20261201-072306.kicad_pcb/.kicad_sch/.kicad_pro`.
  - **Net classes** (in `.kicad_pro`): Power 2.0 mm / 0.3 mm clearance (`+24V`, `24Vbus`, `/HB_VS`, `/PRI_RET`); Drive 0.6 mm (`+15V`, `/Switch Node`, `/HB_VB`, the three gate nets, both snubber midpoints); Ground 0.8 mm (`GND`); Default 0.2 mm. Vias 1.2/0.6, 0.8/0.4, 0.6/0.3 (all JLC standard).
  - **Placement** (script `Projects/KiCad/projects/Musical Flyback/scripts/place_revb.py`): the user's buck section and power stage (Q1, Q2, J1, U1, bulk caps) untouched. Bridge support around U1/Q1/Q2: D1 + C6 bootstrap next to U1 VB/VS, C4 at U1 VCC, R2/R3 between U1 and the gates, snubbers R5/C9 (Q1) and R6/C10 (Q2), C25 near Q1 drain, C24 film right of J1. Modulator top-centre: Q3 (D2PAK) beside Q1, U4 + R18 + bias network to its right. SG3525 group below the power stage (timing parts and VR3 left of U5, bypass/output parts right). Audio group on the right: **J2 on the right board edge** (outline now joins J2's notch), C21, R8, VR2, D3, envelope parts, U3 + VR1 + J3–J5. Mounting holes H1–H4 in the corners (were stacked mid-board). Test points next to the net they probe.
  - **Routing:** Freerouting 2.5.0 (all 131 connections in 27 s), then **GND pours on both layers** over the whole board at priority 0 (the buck's own zones keep priority). Two THT/SMD GND pads (U2.5, U5.12) set to solid zone connection to clear `starved_thermal`.
  - **Checks on the real files: DRC 0 errors, 0 unconnected, schematic parity 0; ERC 0 errors.** Left: 53 silkscreen warnings (reference text overlapping other text/copper, H1–H4 labels near the edge): cosmetic, JLC clips silk off pads. Pictures: `Musical Flyback RevB-top.png`, `Musical Flyback RevB-tracks.png` (red F.Cu, blue B.Cu) next to the board.
  - **Before ordering, still open (user decisions / checks):** (1) Issue 7 leftovers: C5 "56u 35V" and C12 "220u 25V" on 0805 pads, R2/R3 "10 Ω 1 W" on 0805, R18 gate stopper is a 1 W axial (a 0603/0805 would do), C9/C10 1206 part not chosen; (2) Issue 6 (modulator bias/gain, Q3 gate zener) and Issue 8 (gate release τ, VR1 range) unresolved; (3) the board is 240 × 134 mm and about half empty, so shrinking it would cut JLC cost; (4) Q1/Q2 (TO-247, standing) need heatsinks, sized from real losses; (5) LCSC part numbers on every part for JLC assembly (only C24, C25 have them). Gerbers, drill, CPL and BOM are the user's to export.
- **2026-12-01, step 4 (user: "rip it again ... make the board circular and geometrically aesthetic? In a new copy, no routing just component placement, though rotate parts in consideration of routing paths"): DONE, new project `Musical Flyback/Musical Flyback RevB Round/`.** The rectangular routed RevB is untouched and stays the reference. The round copy has the same schematic (R16 10k, all step 1–3 fixes) and net classes; its library tables point at `../Musical Flyback RevB/Components`. Files keep the base name `Musical Flyback RevB.*` on purpose: the schematic's symbol instances are stored under the project name, so renaming the project would lose the references.
  - **Board:** Ø120 mm circle (one Edge.Cuts arc joined to J2's notch lines at the bottom), all tracks, vias and zones removed (the buck's old pours too: they belonged to the old positions). **Placement only, nothing routed:** DRC 0 errors, 151 unconnected (expected), parity 0, 30 silk warnings.
  - **Layout by sector** (script `Projects/KiCad/projects/Musical Flyback/scripts/place_round.py`, all positions in it):
    - **West:** the user's buck block moved rigidly, J6 barrel jack mouth on the edge.
    - **North:** Q3 on the vertical axis, C1E/C3E mirrored either side with + pins toward Q3, R18 below, then U4 with its bias column (R10/R12/R13) and C16.
    - **East:** Q1/Q2 mirrored about the horizontal axis with gates toward U1, J1 on the axis at the edge, C24 on the axis between U1 and J1, R2/R3 on the gate paths, bootstrap D1 + C6 at U1, snubbers R5/C9 and R6/C10 mirrored outside the FETs, C25 above Q1's drain.
    - **Centre:** U5 (SG3525), timing parts left, bypass/output parts right.
    - **South:** J2 on the bottom edge, **VR1, VR2, VR3 in one row** above it, envelope parts (D3, C23E, R9, R11), U3 turned so its inputs face them, J3–J5.
    - **Rings:** mounting holes H1–H4 at 45° steps, r 54 mm; **the 18 test points on a ring (r 55.8 mm) on a 6° grid**, each at the free slot nearest the part it probes, long side tangential.
  - Render: `Musical Flyback RevB Round/Musical Flyback RevB Round-top.png`.
  - Not done (ask the user): routing, ground pours, black solder mask/silkscreen colours, silkscreen graphics; the Issue 7 / 6 / 8 items listed above still apply to this copy.
- **2026-12-01, step 5 (user, with a photo of a round reference board: "cut edges and slits in a similar fashion ... If there's no need for the fr4, would love to cut it as empty space. Unless you see benefit in ground planes, then keep a good balance of planes and slits"): DONE on `Musical Flyback RevB Round/`.** Script `Projects/KiCad/projects/Musical Flyback/scripts/cutouts_round.py` (run after `place_round.py`).
  - **Design rule (keep it):** the four functional sectors (W buck, N modulator, E half-bridge, S audio) and the whole interior stay solid FR4. They will carry the ground planes and the ground returns (bulk caps → bridge, buck → everything) plus the routing corridors between groups. The unused FR4 is on the four diagonals, where the mounting holes are, so the cuts go there.
  - **Cuts:**
    - Four concentric crescent slots, 4 mm wide at r 47 mm, each 14.8 mm long, sitting just inward of each mounting hole. They are mirror-symmetric about both board axes: each leans toward the nearest horizontal axis (NE/SW span −14°/+4° about the diagonal, NW/SE the mirror). The span is the largest that clears every part by 1.2 mm.
    - Eight rectangular rim notches, 6 mm wide and 3.5 mm deep, walls parallel to their radius like the reference, two flanking each crescent (25, 55, 125, 155, 205, 235, 305, 335°).
    - Hole + crescent + notches read as one bracket motif per diagonal.
  - **Parts moved for it:** J3–J5 headers now sit under the barrel jack (were in the SW crescent's way); C7 sits beside U3. Test points re-ringed: each takes the ring slot nearest its net (r 55.8, else an inner ring) only within 20° and with a clear radial lane inward past the cuts. Otherwise it sits next to the part it probes: TP5 (VB), TP6 (VS), TP7 (LO), TP8 (HO), TP10 (+15 V) are next to the bridge parts, which also keeps the switching-node stubs short.
  - Checks: DRC 0 errors, 151 unconnected (not routed), parity 0. Render: `Musical Flyback RevB Round/Musical Flyback RevB Round-top.png`.
  - **Outer corners rounded (user, 2026-12-01: "Round outer corners so its not sharp to the touch please. Inner corners can stay sharp"):** every rim-to-notch corner has a 1.0 mm tangent fillet (`FILLET` in `cutouts_round.py`). The notch bottoms stay sharp; the router's bit leaves its own small radius there anyway. The crescents already have round ends. Not changed: the small steps inside J2's own footprint edge lines (under the jack's nose), and the rim-to-J2 joins, which are nearly flat (~174°). Placement unchanged; DRC 0 errors.
  - **Mounting holes M4 plated (user, 2026-12-01: "make the 4 holes be like the chess or Thermocouple Logger holes"):** H1–H4 are now KiCad's stock `MountingHole:MountingHole_4.3mm_M4_DIN965_Pad` (4.3 mm drill, 7.5 mm copper ring both sides), the part the Thermocouple Logger uses. The Chess tiles use their own-library M4 with a 9 mm pad. Changed in the round copy's schematic Footprint fields and on its board; the rectangular RevB still has M3 NPTH. Pads have no net (the symbols are pinless `Mechanical:MountingHole`). To ground them through the screws, swap the symbols for `Mechanical:MountingHole_Pad` and wire pin 1 to GND. Crescents re-fitted around the bigger holes: r 46 mm, 13.6 mm long. Backups `*.before-m4holes-*` in the round folder. DRC 0 errors, parity 0.
  - **Holes centred on the slots (user, 2026-12-01: "center the holes with the cut up slits"):** each hole now sits at its crescent's centre angle (H2 40.5°, H1 139.5°, H3 220.5°, H4 319.5°, r 54 mm), and its two rim notches sit symmetrically ±14.5° either side, so every hole / crescent / notch-pair group is symmetric about its own radius. The whole pattern stays mirror-symmetric about both board axes. `cutouts_round.py` now sizes the crescents first (ignoring the holes), then moves the holes onto them and checks them against every part. DRC 0 errors, parity 0.
  - **Power planes routed first (user, 2026-12-01: "route power planes first? Make planes, not just traces, and include ground pours as needed"): DONE.** Scripts: `scripts/power_planes_round.py`, then `tools/refill.py`, `tools/stitch_vias.py`, then a power-only Freerouting pass (`tools/dsn_only_nets.py` hides every other net). Backups `*.before-power-20261201-171813.kicad_pcb/.kicad_pro`.
    - **B.Cu:** one solid GND plane (rim cuts only). 96 GND stitching vias on a 7 mm staggered grid, wherever both layers are GND, none under parts.
    - **F.Cu planes:**
      - The user's original buck zones, moved with the block: +24V input, GND ×2, +15V output, switch node.
      - **+24V:** buck input → up the NW inside the crescent → C1E+ / C1 / Q3 source → over the top of Q3 (TP17) → down between Q3's tab and C3E → C3E+ / C3.
      - **24Vbus:** out of Q3's drain tab → under C3E → C9 / C25 / Q1 drain. TP3 moved inside this plane, at (+31, −23) mm from the centre; its ring spot needed a trace that split the HB_VS plane.
      - **/HB_VS:** Q1 source, R5, J1.A1, down J1's right side, Q2 drain, R6, TP6.
      - **/PRI_RET:** J1.A2 → C24.
      - GND fills the rest.
      - Power planes join their pads solidly; GND uses thermals.
    - C1, C3 and C25 have their GND pad inside a power plane, so each has a 0.6 mm track to a GND via.
    - **Traces (power-only pass):** +15V tree from the buck's +15V zone to U5, U1/D1/C4/R1, U3/C7, VR1/VR3/C8/C15, R17, C18/C19, TP10. +24V to U4/C16/R12 and TP2. HB_VS from U1.6/C6 to the plane. HB_VB bootstrap (D1, U1.8, C6, TP5). Power class trace width lowered to **1.0 mm** in the `.kicad_pro`: the planes carry the bridge current, the traces only feed small loads.
    - **Result: every power and ground net connected (0 unconnected on GND, +24V, 24Vbus, +15V, HB_VS, HB_VB, PRI_RET, switch node), DRC 0 errors, parity 0.** 56 signal connections left for the signal pass. Plots: `Musical Flyback RevB Round-power-F.png` / `-power-B.png` (fills by net, tracks black).
    - **For the signal pass:** keep long runs on F.Cu so B.Cu stays one plane, and hop under power planes with short B.Cu jumpers. Q3's gate (R18.2 → Q3.1) must hop the +24V plane. The SG3525 → U1 IN (Carrier Frequency) and the U3 → U5 shutdown line cross the centre.
  - **Planes 2 mm from every edge (user, 2026-12-01: "ensure any planes ever are at least 2mm from any edge ... re-direct the power plane to not cross through it, and same for any other power planes"):**
    - Rule file `Musical Flyback RevB Round/Musical Flyback RevB.kicad_dru`: every zone keeps ≥ 2 mm from the rim, notches, crescents and holes' edges. It is now a house rule in `Projects/KiCad/KICAD_SKILLS.md`.
    - The +24V diagonal was rerouted ~4 mm inside the NW crescent (it used to squeeze past it and, with the rule, split in two). 24Vbus was rebuilt to stay ≥ 4 mm from the NE crescent. Every power zone fills as one piece.
    - Three GND vias were added in the narrow top-layer GND strip east of the HB_VS plane, which held TP4 with no via.
    - Q2.3 (bridge source), the bulk caps' GND pins, C24.2 and J6.2 now join the planes solidly instead of through four thermal spokes.
    - Result: all power/GND nets connected, DRC 0 errors, parity 0, 56 signal links left. Backup `*.before-edge2mm-20261201-181358.kicad_pcb`.
    - The rectangular RevB folder doesn't have the rule file yet.
  - **Plane corners (user asked: 90° or 45°?):** 90° is fine electrically at this board's speeds: a 46 kHz bridge with ~10–100 ns edges. Right-angle effects only matter at GHz edge rates, and 90° copper etches cleanly. What matters is width, short current loops, no necks, no acute (< 90°) notches, and distance from edges. 45° chamfers would be cosmetic (KiCad zone corner smoothing can do it). Not applied unless the user wants it.
  - **Signals routed (user, 2026-12-01: "start routing signal traces ... estimate the amount of current each would need and pick widths appropriately"): DONE.** Backups `*.before-signals-20261201-224652.kicad_pcb/.kicad_pro`.
    - **Current estimates → widths** (1 oz copper: 0.25 mm ≈ 0.5–0.7 A, 0.6 mm ≈ 1.2 A at a 10 °C rise; every signal has > 10× margin):
      - Gate drive U1 HO/LO → R2/R3 → Q1/Q2: IR2104 peaks ~0.13 A source / 0.27 A sink for < 1 µs; average Qg·f ≈ 234 nC × 46 kHz ≈ 11 mA. **0.6 mm (Drive)**, kept short.
      - Snubber midpoints (C9↔R5, R6↔C10): peaks 24 V/100 Ω = 0.24 A, RMS ≈ √(C·V²·f/R) ≈ 51 mA. **0.6 mm (Drive)**.
      - Q3 gate (TL072 → R18 → Q3): ~1 mA at audio rates (TL072 limit ~20 mA). **0.6 mm (Drive)**.
      - Everything else (SG3525 timing/outputs, comparator, buck FB, audio, envelope, threshold, headers): µA to ~16 mA peak (CT discharge via 200 Ω). **0.25 mm (Default, raised from 0.2)**. Freerouting necked a few segments to 0.19 mm at pads (fine for JLC, min 0.127).
    - Method (Freerouting): power planes as keep-outs, GND pours hidden, B.Cu 4× cost so signals stay on top; then only the signal nets' tracks are merged onto the pre-signal board (tools `dsn_prepare.py`, `ses_cleanup.py`), GND islands re-stitched (`gnd_island_fix.py`). 6 orphan vias and their stubs removed.
    - Result: 824 mm on F.Cu, 213 mm on B.Cu (short jumpers), every power plane one piece, the B.Cu GND plane one piece.
    - **Known compromise:** TP8 (HO test point) sits past the 24Vbus plane, so HO has a ~25–30 mm stub to it. Moving TP8 next to R2 would shorten it.
  - **Crescent slots removed (user, 2026-12-02: "please remove the 4 slits"):** the 16 Edge.Cuts arcs of the four crescents deleted. The rim notches (with their 1 mm fillets) and the M4 holes stay where they are; holes remain at 40.5° / 139.5° / 220.5° / 319.5°. The GND pours now run through the old slot areas; 13 more stitching vias added there. `cutouts_round.py` still draws crescents if rerun: don't rerun it on this board. Backup `*.before-noslots-20261202-212153.kicad_pcb`.
    - **Checks on the real files: DRC 0 errors, 0 unconnected, schematic parity 0.** Left: cosmetic warnings only (16 silk overlap, 8 silk-to-edge, 5 silk over copper, 5 test-point footprint text differs from library, 1 copper sliver).
    - Renders: `Musical Flyback RevB Round-top.png`, `-bottom.png`; copper plots `-routed-F.png`, `-routed-B.png`.
  - **45° planes and deliberate traces (user, 2026-12-02: "re-do the power planes to match the 45° angle aesthetic ... make sure any and all traces are taking the shortest path and traveling with intent"): DONE.** Backup `*.before-45deg-20261202-222226.kicad_pcb`. Whole pipeline in `Projects/KiCad/projects/Musical Flyback/scripts/route_round_pipeline.sh`: strip copper (outline kept) → `power_planes_round.py` → refill → `tools/grid_router.py` → refill → stitching vias → `gnd_island_fix.py` ×2 → DRC.
    - **Planes:** the +24V NW diagonal and the 24Vbus diagonal are now exact 45° bands (5.9 / 4.2 mm wide). Every power plane, the user's buck zones included, has 1.5 mm 45° corner chamfers (`CHAMFER` in the script). TP3 moved to (+34, −15.5) inside the 24Vbus plane, clear of R5.
    - **Traces:** Freerouting's output wandered (e.g. the SG3525 shutdown line was 122 mm, the soft-start trace looped round C12). Every non-GND net was re-routed with the new `tools/grid_router.py`: a shortest-path A* on a 0.25 mm grid with 0/45/90° moves, turn penalties, B.Cu 3× cost, power planes and footprint keep-outs as walls, widths from the net classes. Results: shutdown 122 → 87 mm, Carrier Frequency 62 → 54 mm, R8 node 35 → 27 mm, CT 15 → 11 mm. B.Cu use dropped from 213 to 79 mm (short jumpers only). 31 signal vias.
    - **Checks on the real files: DRC 0 errors, 0 unconnected, parity 0**; cosmetic warnings only. Every power plane is one piece; the B.Cu GND plane is one piece.
    - C16's +24V pin (TL072 bypass) is fed by a 0.5 mm trace (3.2 mm long), because the 1.0 mm Power width couldn't fit beside the 24Vbus plane. It carries only the op-amp's few mA.
  - **3D models on every part (user, 2026-12-02: "gather all the proper step models and populate the board"): DONE.** Backup `*.before-3d-20261202-232847.kicad_pcb`. Script `Projects/KiCad/projects/Musical Flyback/scripts/models_round.py`.
    - Vendor STEPs copied into `Musical Flyback RevB Round/Components/<part>/` so `${KIPRJMOD}` resolves (J1, J6 and L1 pointed there already but the files only existed in the rectangular project). Models: U3 LM393P, U4 TL072CP, U5 SG3525ANG, Q3 IRF9540NS, TP1–TP18 RCWCTE (vendor files, Y-up → rotation X −90).
    - Q1/Q2 IRFP260N use KiCad's `TO-247-3_Vertical` (offset −5.45, +0.25); U1 IR2104 uses `DIP-8_W7.62mm` (offset −3.81, +3.81). No vendor STEP for either was on disk.
    - Pin 1 checked in the render for every DIP; Q3's tab sits on its tab pad. H1–H4 have no model (plain plated holes).
    - Models follow the footprints, so the Issue 7 mismatches show: C5 (56 µF) and C12 (220 µF) render as 0805 ceramics.
    - Checks: DRC 0 errors, 0 unconnected, parity 0; every footprint's model resolves. Renders `Musical Flyback RevB Round-3d-top.png`, `-3d-iso.png`.
  - **Tower connectors (user, 2026-12-03: power and audio plug in from below, transformer plugs in on top, connectors pulled in from the edge): DONE.** Backups `*.before-tower-20261203-071922.kicad_pcb/.kicad_sch/.kicad_pro`, `fp-lib-table.before-tower`.
    - **J6 → Same Sky PJ-044AH** (vertical 2.1 mm barrel jack, 5 A, LCSC C22457866), **bottom side**, at (−34, −20) mm from centre. Pin 1 +24V, 2 GND, 3 NC.
    - **J2 → Same Sky SJ3-35053A** (vertical 3.5 mm stereo jack, M8 panel bushing + nut, through-hole), **bottom side**, at (0, +46.5). S GND, T AUDIO_TIP, R Stereo B. Not on LCSC: DigiKey/Mouser. J2's old rim notch closed with an arc.
    - **J1 → Cixi Kefa KF2EDGV-7.62-2P** (vertical pluggable header, 7.62 mm pitch, LCSC C441364), **top side**, at (+34, 0); mating plug **KF2EDGK-7.62-2P (LCSC C440890)** takes the transformer primary leads. A1 HB_VS, A2 PRI_RET. Replaces the Würth 691411410002.
    - Footprints in `Musical Flyback RevB Round/Components/TowerConnectors.pretty`, STEPs in `Components/TowerConnectors.3dshapes/`. **The two Same Sky STEPs are simplified models drawn from the datasheets** (Same Sky's own need their CAD terms accepted); the Kefa STEP is EasyEDA's.
    - Moved to fit: C24, Q1, Q2, R5, R6, C25, TP3, TP4; HB_VS / PRI_RET / 24Vbus / +24V planes re-shaped (`power_planes_round.py`). All traces re-routed with `grid_router.py`.
    - Checks on the real files: DRC 0 errors, 0 unconnected, parity 0; ERC 0 errors. Every power plane one piece. Renders `-3d-top/-bottom/-iso/-iso-bottom.png`.
    - **Check:** PJ-044AH is rated 5 A; bridge supply current was never measured. If the 24 V draw can exceed ~4 A, use a higher-current jack or a screw terminal.
  - **Heatsink layout (user, 2026-12-13: "we'll likely need to place heatsinks on the mosfets ... have them face the bottom where we can add a large machined aluminum heatsink"): DONE.** Backups `*.before-heatsink-20261213-181054.kicad_pcb/.kicad_sch`.
    - **Q1/Q2 lie flat on the bottom side**, footprint `Package_TO_SOT_THT:TO-247-3_Horizontal_TabUp` (schematic Footprint field changed): leads bent 90°, metal tab facing **down, away from the board**, onto one heatsink plate about 5 mm below the board. Pads in one column at x = +23 mm from centre (Q1 G/D/S at y −19.7/−14.3/−8.8, Q2 at +8.8/+14.2/+19.7), bodies running east to x +49. Heatsink contact area drawn on Dwgs.User: x +20.5…+49.3, y −22.5…+22.5 mm. The jacks (J6 west, J2 south) are clear of it.
    - **Mounting:** each FET has an M3 hole (footprint NPTH) at (+42.9, ∓14.3) mm; screw from the top through board and tab into the tapped heatsink. **Both tabs are live** (Q1 tab = 24Vbus, Q2 tab = switch node HB_VS): use thermal insulator pads and insulating shoulder washers (or nylon screws), or the plate shorts the bridge. No copper within 4.5 mm of either hole on both layers.
    - Moved: J1 to (+32, 0) and C24 to (+42.6, 0) (between the bodies, where no FET body is under their leads); R5/R6 snubbers north/south of the bodies at y ∓28.5; C9/C10, R2/R3 (gate), D1, C25, TP1/5/6/7/8 re-placed. Planes re-shaped (24Vbus band, HB_VS band with spurs to R5/R6, PRI_RET bar). All traces re-routed.
    - 3D: KiCad 9 has no TabUp model, so `Components/Power.3dshapes/TO-247-3_Horizontal_TabUp.step` is a simplified model drawn to the TO-247AC outline.
    - Checks on the real files: DRC 0 errors, 0 unconnected, parity 0; ERC 0 errors. Every power plane one piece. Renders `-3d-top/-bottom/-iso/-iso-bottom/-side.png`.
    - **Still open:** heatsink size not calculated (bridge losses never estimated); Q3 (D2PAK modulator, possibly the hottest part in linear mode, Issue 6) still cools only through PCB copper.
  - **Q3 onto the heatsink, jacks facing up (user, 2026-12-13: "flip Q3 to the bottom too? then have the audio and barrel jack to face the top"): DONE.** A first version put Q3 in the FET column next to Q1/Q2 (R5/R6 → 2512); the user disliked it ("put it where it was before, just facing under. the heatsink will be a disk the same diameter as the PCB"), so it was redone from the pre-change files. Backups `*.before-q3-20261213-183950.*` (layout before any Q3 change) and `*.before-q3north-20261213-185951.*` (the rejected column version).
    - **Heatsink = an aluminium disk the full board diameter** under the board, so every bottom-side part position is over it.
    - **Q3 → IRF9540NPBF, TO-220** (LCSC C2575, ~36k in stock, ~$0.25 @100 vs $0.62 for the D2PAK), `Package_TO_SOT_THT:TO-220-3_Horizontal_TabUp`, **bottom side at its old north spot**: pads at x −6.4 mm (G/D/S y −44.5/−42.0/−39.5, the D2PAK's old gate/source spots), body east over where the D2PAK sat, M3 hole at (+10.3, −42.0). Tab faces down onto the disk.
    - Symbol: the D2PAK symbol's drain was pin 4 (tab); TO-220 pads are 1 G / 2 D / 3 S, so Q3 uses `Power:IRF9540NPBF` (project library `Components/Power.kicad_sym`, in sym-lib-table) with the drain on pin 2.
    - **All three tabs are live: Q3 tab = 24Vbus, Q1 tab = 24Vbus, Q2 tab = HB_VS.** Insulating pads and shoulder washers (or nylon screws) on every FET, or the disk shorts the bridge.
    - **J6 (barrel) and J2 (audio) on the top side**, same positions, openings facing up. TP13 moved clear of J2.
    - Q1/Q2, R5/R6 (axial), C9/C10 and the rest unchanged from the heatsink layout. C3 (+24V bypass) moved to (+4, −48.6), out of Q3's screw keep-out. Planes: 24Vbus leaves Q3's drain pin eastward then down; +24V runs across the top and down east of the screw hole to C3E+; 4.5 mm copper keep-out round Q3's hole. All traces re-routed.
    - Checks on the real files: DRC 0 errors, 0 unconnected, parity 0; ERC 0 errors. Every power plane one piece; B.Cu GND one piece. Renders `-3d-top/-bottom/-iso/-iso-bottom/-side.png`.
    - **Still open:** heatsink/disk thermal check (Q1/Q2 losses and Q3's linear-mode dissipation never estimated, Issue 6).
  - **ICs to SMD (user, 2026-12-13: "is it possible to use SMD instead of THT components for U3, U4, U5, and U1?" then "Yes, swap all four"): DONE.** Backup `*.before-smd-20261213-194317.kicad_pcb/.kicad_sch` (= the board as the user saved it in KiCad at 19:36).
    - Same pinouts as the DIPs, only footprint / value / LCSC changed (script `Projects/KiCad/projects/Musical Flyback/scripts/smd_ics_sch.py`):
      - U1 IR2104 → **IR2104STRPBF**, SOIC-8, LCSC C2960 (~20.8k stock, $0.58)
      - U3 LM393P → **LM393DR2G**, SOIC-8, LCSC C7955 (JLC basic, ~210k, $0.05)
      - U4 TL072CP → **TL072CDT**, SOIC-8, LCSC C6961 (JLC basic, ~152k, $0.12)
      - U5 SG3525ANG → **SG3525AP013TR** (ST), narrow SO-16 (3.9 mm body, 1.27 mm pitch; pinout pin 1 INV … 16 VREF checked against the LCSC symbol), LCSC C68323 (~25.7k, $0.36). The onsemi SG3525ADWR2G (C30293) is the wide 300 mil SO-16 and costs $0.74: not used.
    - Parts stay where the DIPs were (same centres and rotation). Only the 27 nets those ICs touch were re-routed (GND excepted); every other trace is exactly as the user saved it. GND vias added for the SMD GND pins (U1.4, U5.12, C14.2); U3.4 joins the pour solidly.
    - **The user's 19:36 KiCad save had dropped the "Electrolytic1" suffix from five references** (C1/C3/C12/C21/C23Electrolytic1 → C1/C3/C12/C21/C23, duplicating the real C1, C3, C12): 16 parity errors. Restored from the schematic by link path (`Projects/KiCad/tools/refs_from_netlist.py`); the user's other edits in that save (silkscreen clean-up, R2/R3/TP7 moved) are kept.
    - Checks on the real files: DRC 0 errors, 0 unconnected, parity 0; ERC 0 errors. Every power plane one piece. Renders refreshed.
  - **Placement / label clean-up + remaining THT passives to SMD (user, 2026-12-13: "clean up the footprint labels and comonent placement? looks too cramped. Is it also possible and worth to turn other throughole components (diodes and resistors) into SMD? or is it thermally better to keep throughole?"; chose "Swap + cleanup"): DONE.** Backup `*.before-cleanup-20261213-200057.kicad_pcb/.kicad_sch`.
    - **Thermal answer given:** SMD is fine. Snubbers R5/R6 dissipate ≈ C·V²·f = 10 nF × 24² × 46 kHz ≈ 0.27 W each [REASONED]: a 1 W 2512 runs at ~27 % of rating, roughly a 20–25 °C rise, on copper that spreads it (R5/R6 sit on the HB_VS spurs). R18 carries a few mA, D1 ~11 mA average (Qg·f), D3 µA–mA. SMD also cuts snubber lead inductance at the switch node, and JLC assembles it.
    - Swaps (`smd_ics_sch.py --passives`): **R5, R6 → 100 Ω 1 W 2512** (LCSC C24920); **R18 → 100 Ω 0603** (C22775, basic; "1 W" was never needed); **D1 UF4007 → US1M** SMA (C412437, basic; same 1 kV / 1 A / 75 ns); **D3 1N4148 → 1N4148W** SOD-123 (C81598, basic).
    - Placement (`Projects/KiCad/projects/Musical Flyback/scripts/cleanup_place.py`): SG3525 satellites in two columns in pin order (3–3.5 mm pitch); C4/R1 at U1's pins 1/3; D1 beside U1/C6; U4 bias column, buck feedback row (R4/C11/R7/C12) and envelope resistors spread to 3–4 mm pitch; snubbers as compact chains on the HB_VS spurs (24Vbus | C9 | R5 | HB_VS north, GND | C10 | R6 | HB_VS south); **R18 moved next to Q3's gate pad** (a gate stopper belongs at the gate). Power stage, buck block, jacks, trimmers, test-point ring and the user's own R2/R3/TP7 moves untouched. HB_VS spurs re-shaped for the 2512s. Whole board re-routed.
    - Labels (`Projects/KiCad/tools/label_place.py`): every reference 0.8 mm (1.0 mm on big parts), upright, placed clear of pads, holes, other labels and silk outlines; values and stray fields (manufacturer, LCSC numbers, "ON Semiconductor", "1=K 2=A") hidden from the silkscreen. Silk warnings 33 → 1 (J6's own outline over its pad, from the footprint).
    - Checks on the real files: DRC 0 errors, 0 unconnected, parity 0; ERC 0 errors. Every power plane one piece; B.Cu GND one piece. Renders refreshed.
    - Still through-hole on purpose: Q1–Q3 (heatsink), C1E/C3E (1000 µF bulk), C24 (2.2 µF 250 V film, no SMD equivalent), the 3296W trimmers, connectors.
  - **Compact Ø90 board + plain capacitor names (user, 2026-12-13: "tweak the names like from C#Electrolytic1 to just C# ... complexly shrink the layout to cover as little space as possible while still looking clean and not cramped. seems like theres a lot of open unused space in the north west and center south region"): DONE.** Backups `*.before-compact-20261213-205754.kicad_pcb/.kicad_sch`.
    - **Renamed** in the schematic and on the board: C1Electrolytic1 → **C20**, C3Electrolytic1 → **C22**, C12Electrolytic1 → **C26**, C21Electrolytic1 → **C21**, C23Electrolytic1 → **C23** (C20/C22/C26 because C1/C3/C12 are taken by ceramics). ERC 0 errors.
    - **Board Ø120 → Ø90 mm** (area −44 %), plain circle. The rim-notch motif was dropped: at Ø90 no symmetric set of 6 mm notches clears the parts (the free rim angles are 56–58°, 146–165°, 187–199°, 296–297° only). M4 holes H1–H4 at (±27.6, ±27.6) mm.
    - Placement (`Projects/KiCad/projects/Musical Flyback/scripts/compact_place.py`, all positions in it): buck block moved rigidly into the west; Q3 (bottom) with C20/C22 either side of J6 on the north axis; Q1/Q2 (bottom) closer in at x +12.5 with J1/C24 between them on the east axis, snubber chains outside; U1/U4/U5 groups in the centre with their satellites aligned to their pins (U5 turned 180°); trimmers VR1–VR3 in one row above J2; U3 envelope group and J3–J5 in the south-west. The old empty north-west and centre-south are now used.
    - Planes re-drawn for the new layout (`scripts/power_planes_compact.py`), with fixed links the router can't make itself: a 1 mm +24V track from the north plane to the buck's input zone (the router treats every zone of a net as already joined), U5 pin1↔9 under the body and pin2↔16 round its end, U5.12 and U4.4 GND links. Whole board re-routed (`scripts/route_compact_pipeline.sh`).
    - Labels re-placed with an improved `tools/label_place.py`: every reference 0.8 mm, never beside the wrong part.
    - Checks on the real files: **DRC 0 errors, 0 unconnected, parity 0; ERC 0 errors.** Warnings: 11 footprint-vs-library, 1 J6 silk over its own pad (from the footprint). Renders `-3d-top/-bottom/-iso/-iso-bottom/-side.png` refreshed.
    - Heatsink disk is now Ø90 too (same diameter as the board). All three FET tabs still live: insulate.
  - **JLC parts + creepage/clearance check (user, 2026-12-13: "match the footprints to components present in JLCs library? let me know if there's any that don't work ... check the creepage and clearances for the maximum expected voltage"): DONE.** Backups `*.before-lcsc-20261213-220216.kicad_pcb/.kicad_sch`, `*.before-ipc-*.kicad_dru`.
    - **LCSC field on every part** (schematic and board; `scripts/jlc_parts_round.py`, looked up and each C-number confirmed on jlcpcb.com 2026-12-13). **Not at JLC: J2 (Same Sky SJ3-35053A): buy from DigiKey/Mouser.** Thin stock: L1 DR125-820-R C2638600 (85), J6 PJ-044AH C22457866 (40), J1 C441364 (162): enough for a few boards, recheck at order time.
    - Basic parts: all 0603/0805 resistors except R5/R6 (2512) and R7 (11k Preferred), C14663 100 nF, C440198, C45783, US1M, 1N4148W, LM393, TL072. Everything else is Extended (loading fee each): IR2104S, SG3525, LM2596S (UMW clone C347423, 42k stock), C14 1 nF C0G (C106246), C11 330 pF C0G (C107116), C9/C10 10 nF 630 V X7R (C77501), C2 C2836442, C13 C2992606, C21 C46550403, C23 C51953422, C26 C72491, R5/R6, D2 B5819W (Preferred), the TP RCWCTE loops (C159868), and the THT parts: C20/C22 Rubycon 50PX 1000 µF 12.5×25 (C88721), C24, Q1/Q2 IRFP260NPBF (C2678), Q3 (C2575), VR1–VR3 3296W (C48997937), J1, J3–J5 (C32713268), J6.
    - **Value changes that came with it** (values that no real part on that pad could have): C5 "56u 35V" on 0805 → **10 µF 50 V X5R**; C12 "220u 25V" on 0805 → **22 µF 25 V X5R**; C2 56 µF → **100 µF 35 V** (no 56 µF SMD 6.3×7.7); R2/R3 "10 1W" → **10 Ω 0805** (gate-resistor dissipation is ~30 mW: most of Qg·V·f = 0.16 W per FET is spent in the driver); R7 11k3 → **11k** Preferred (buck output 14.8 V instead of 15.1 V); D2 → **B5819W**; all 100 nF → 50 V; C23/C26 → 50 V parts.
    - **Recommend hand-soldering Q1/Q2/Q3** (bottom side, leads bent flat, insulators and heatsink screws) even though JLC stocks them.
    - **Worst-case voltages [REASONED]:** +24V input ≤ 26.4 V (adapter +10 %); 24Vbus ≤ +24V + ~1 V (Q3's body diode returns any pump-back into C20/C22); HB_VS 0…24Vbus, overshoot clamped by Q1/Q2 body diodes (~+1.5 V); **HB_VB, HO and Q1's gate ride 15 V above HB_VS: up to ~40 V to GND, the highest on the board**; PRI_RET ≈ Vbus/2 (C24's DC), within 0…Vbus; everything else ≤ 15 V (Q3 gate / TL072 output ≤ 24 V). **Peak ≤ 50 V: SELV, only functional insulation on this board.** The 25 kV secondary must stay off the board (transformer design later).
    - **IPC-2221B Table 6-1** (31–50 V: B4 coated 0.13 mm, A6 exposed pad 0.4 mm; 16–30 V: B4 0.05 mm, A6 0.25 mm). Checked with KiCad DRC rules (now in `Musical Flyback RevB.kicad_dru`): high-side nets (HB_VB, U1-HO, Q1 gate) to everything except HB_VS ≥ 0.4 mm where a pad or via is involved; 24 V nets (+24V, 24Vbus, HB_VS, PRI_RET, switch node, snubber mids, Q3 gate, TL072 output/bias) to low-voltage nets ≥ 0.25 mm. **Measured minimum 0.50 mm in both classes (pour-to-pad gap); coated copper ≥ 0.20 mm (the board rule); DRC 0 violations.** Creepage: on a slot-free board the surface path equals the clearance; IEC 60664-1 functional creepage for 50 V, PD2 printed board is 0.04 mm, so IPC governs.
    - **Part ratings vs those voltages:** all fine (C2 35 V on 24 V = 69 %, D2 40 V on 24 V, C9/C10 630 V, R5/R6 200 V, C24 250 V, U2 40 V input). **One real gap, already Issue 6:** Q3's Vgs abs max is ±20 V and the TL072 output can reach ~1.5 V with Q3's source at 24 V (Vgs ≈ −22.5 V) if the audio or a start-up transient drives it low; at the 18 V bias point Vgs ≈ −6 V. A 15 V zener G–S on Q3 closes it. Optional: an SMBJ26A TVS across the +24V input against hot-plug spikes; J6 is rated 24 V.
  - **Q3 gate zener + input TVS (user, 2026-12-13: "Yes, add both"): DONE.** Backups `*.before-protect-20261213-222626.*`. **D4 BZT52C15** (SOD-123, LCSC C19077412 Preferred): K = +24V (Q3 source), A = Q3 gate (net now `Net-(D4-A)`), west of Q3's pins; closes Issue 6's Vgs abs-max gap. **D5 SMAJ26A** (SMA, LCSC C309879; SMA instead of SMB for room): +24V input to GND, west of U2 on the +24V feed. Scripts `scripts/protect_sch.py` (a junction in mid-wire does not join a T in kicad-cli: split the wire), `power_planes_compact.py` (Q3.S tab widened onto D4.K, +24V feed moved to x −36.5 with a stub to D5). Re-routed; DRC 0 errors (IPC rules included), 0 unconnected, parity 0, ERC 0. Note: if the TL072 output is driven low, D4 conducts through R18 and the TL072 current-limits (~40 mA); harmless but R18 could go to ~1 kΩ.
  - **USER HAND EDITS (2026-12-14): the user tweaked routing and silkscreen in KiCad after the stereo change. Keep them as is.** Never re-run `route_compact_pipeline.sh` / `label_place.py` over the real board or copy a scratch board over it; any later change starts from the current real `.kicad_pcb` and touches only what it must (ask before re-routing anything).
  - **Modulator fix (user 2026-12-17: "Yes, design the fix"): DONE, applied in place on the real files.** Backups `*.before-modfix-20261217-082128.*` (pcb, sch, dru). Closed-loop modulator per section 5.4: 11 new parts (R21–R26, C27–C31), R9 47k→100k, R12 33k→1k on +15V, R13 100k→10k, R10 reused as U4B feedback, R11 rewired to DET. Scripts in `Projects/KiCad/projects/Musical Flyback/scripts/`: `modfix_sch.py` (schematic), `jlc_parts_round.py` (values/LCSC), `modfix_strip.py` (removes copper of the changed nets only), `modfix_place.py` (placement + hand-drawn short links), `modfix_labels.py` (hand silk labels for the new cluster). **The user's routing and silkscreen are kept:** only copper on nets the fix changes was removed, plus 3 GND stitch vias and the U4 pin 4–5 GND link; R10, R12, R13 and TP15 moved; existing labels changed only for R10, R12, R13, TP15 (moved parts), R7/C12 (slid 0.5 mm down, still right above their parts) and C18. Changed nets routed with `grid_router.py --only` (keeps existing copper). `.kicad_dru` 24 V-class net lists updated (`/LOOP_FB`, `/LOOP_INN`, `/N_CC`, `/AUD` replace `Net-(U4-1IN_+)`). U4 pin 4 and C28 pin 2 use solid zone connections (thermal spokes were starved). Checks on the real files: ERC 0 errors, DRC 0 errors (IPC rules included), 0 unconnected, parity 0; warnings identical to before (J6 silk, library-footprint notes). 3D renders refreshed (top, bottom, iso); the older 2D `-routed-F/B` and `-power-F/B` PNGs predate this change.
  - **Label check + order files (user 2026-12-18: "make sure no component label is covered/touching another ... order"): DONE.** Backup `*.before-labels-20261218.kicad_pcb`. Two labels were hidden under L1's body (L1, C13); Q3's overlapped its own outline, R12's nearly touched U5's, and nine sat on via holes. Moved 12 labels only (R12, R23, L1, C28, C15, R21, C16, R17, C14, C12, C13, Q3); tracks, parts and zones verified identical. **The board file was also missing most LCSC fields** (they were in the schematic only; the 2026-12-13 script wrote them to the wrong field): now 98 on the board, copied from the schematic. DRC 0 errors, 0 unconnected, parity 0.
  - **Heatsink floating again + angled rim notches (user 2026-12-21: "lets keep the heatsink floating instead. Then please add some edges so its not perfectly round ... older design with these types of cut edges but more angled like the chess board"): DONE.** Backup `Musical Flyback RevB-backups/*.before-notches-20261221.kicad_pcb`.
    - HS1–HS3 ground rings removed, FET-hole keep-outs back on both copper layers (`scripts/float_hs.py`), their footprint deleted from the library. **H1–H4 stay on GND** (the user asked for that separately): mount the board to the disk with nylon standoffs or insulating washers, or metal M4 hardware grounds the disk after all.
    - Outline (`scripts/rim_notches.py`): Ø95 circle with 8 trapezoid notches, 2.5 mm deep, 4 mm flat bottom, 45° walls like the Chess tiles' edge steps, 1 mm fillets on the outer corners, inner corners sharp. Two flank each M4 hole at ±10° (centres 38.2/58.2/121.8/141.8/218.2/238.2/301.8/321.8°, CCW from east), so the pattern is mirror-symmetric about both axes and each hole sits in its own lobe. Angles picked from a rim-clearance map (nothing within ~1.5 mm of a notch). No part, track or plane outline changed; zones refill 2 mm from the notches; every power plane still one piece. DRC 0 errors, 0 unconnected, parity 0. The heatsink disk can stay a plain Ø95 circle.
  - **Mounting holes and heatsink grounded (user 2026-12-21: "ground all mounting holes, and please put grounded pads around the mosfet mounting holes as well"): DONE.** Backups `Musical Flyback RevB-backups/*.before-gndholes-20261221.*`.
    - Schematic: H1–H4 are now `Mechanical:MountingHole_Pad` with pin 1 to GND (laid out in a row, value hidden). Board: their pads are GND with solid zone connection.
    - Each FET screw hole (Q1, Q2, Q3) has a board-only footprint HS1–HS3, `TowerConnectors:HeatsinkScrew_GND_Ring_TopOnly_D6.6_ID4.4`: an exposed GND copper ring on the **top side only** (OD 6.6, ID 4.4), under the screw head. Not in the BOM/CPL. OD 6.6 instead of 7.5 because Q3's ring would touch C20's outline. The bottom copper keep-outs round the holes stay (FET and washer side); the top ones were removed so the GND pour feeds the rings.
    - Result: with metal M3 screws (and/or metal M4 standoffs) the heatsink disk is at GND.
    - **Risks told to the user:** a single missing insulator or shoulder washer now shorts the 24 V bus (Q1/Q3 tab) or the switch node (Q2 tab) straight to GND (before, a floating disk needed two faults). Meter each tab to GND before power-up. The tab-to-heatsink capacitance (~50–100 pF through a pad) now loads the switch node to GND: a few mW at 46 kHz, negligible, and it keeps that edge current local instead of radiating from a floating disk. Two boards on one metal frame are then grounded together through it (they already share audio ground).
    - DRC 0 errors, 0 unconnected, parity 0; ERC unchanged (5 old warnings). README assembly notes updated. Scripts `scripts/gnd_holes_sch.py`, `gnd_holes_row.py`, `gnd_holes_pcb.py`.
  - **Power planes offset from the M4 holes (user 2026-12-21: "same geometrical clearance with the power planes please"): DONE.** New rule in `Musical Flyback RevB.kicad_dru`: every non-GND zone keeps 2.35 mm from the H1–H4 pads (the C20/C22 gap). The +24V plane was 0.5 mm from H1 and 1.25 mm from H2, 24Vbus 1.84 mm from H2: now all exactly 2.35 mm. GND pours keep the normal 0.5 mm. Only the zone fill changed; parts and tracks identical. DRC 0 errors, 0 unconnected, parity 0.
  - **C20/C22 vs the M4 holes (user 2026-12-21: "have the capacitors be geometrically offset from the mounting holes and vise versa, whatever is easiest"): DONE.** The user had just hand-edited the board in KiCad (J7 moved beside J2, routing): those edits are kept and are in this commit. C20 and C22 were centred on J6 (x −1), the holes on the board, so C20's body was 1.4 mm from H1's ring and C22's 3.3 mm from H2's. Both caps moved 1 mm east: bodies now at (∓14, −32), each 2.35 mm from its hole ring, mirror-symmetric with H1/H2. Holes and heatsink drilling unchanged. Backup in `Musical Flyback RevB-backups/` (gitignored). DRC 0 errors, 0 unconnected, parity 0. Script `scripts/c20_c22_shift.py`.
  - **Folder clean-up (user 2026-12-21: "clean the kicad project folders ... only one PCB and schematics for the RevB board"): DONE.** See section 2. The 2 footprint and 7 symbol libraries the round board used from the rectangular folder were copied into `Musical Flyback RevB Round/Components/`; 9 unused library entries dropped from its tables. No board or schematic file changed; DRC/ERC results identical before and after (also checked with the project copied on its own).
  - **Board Ø90 → Ø95 mm (user 2026-12-19: "make the PCB diameter bigger to fit the mosfets within the ground plane"): DONE.** Backup `*.before-dia95-20261219.kicad_pcb`. Only the outline and the two board-wide GND pours grew; no part or track moved, so every position below still holds (same centre). Plane edge now r 45.5 mm (2 mm rule kept); outermost FET corner r 44.76 mm. **The heatsink disk should be Ø95 too.** Still under JLC's 100 mm size. DRC 0 errors, 0 unconnected, parity 0. Script `scripts/grow_outline.py <board> 47.5`.
  - **C24 beside J1, Q1/Q2 parallel and further apart (user 2026-12-19): DONE. This is the current layout** and replaces the positions in the next entry. The user marked C24's spot on a render; a version with Q1/Q2 tilted 14° was built and rejected ("looks too weird ... move the mosfets to be parallel"). Backups `*.before-c24tilt-20261219.*` (C24 at the rim), `*.before-parallel-20261219.*` (tilted). Positions in mm from the board centre, x east, y south.
    - **C24** body centre (+31.1, 0), vertical, pins (+31.1, ∓7.5), between the FET bodies: 0.2 mm from pad edge to FET plastic, so trim and solder the leads flush.
    - **Q1/Q2** middle pins (+11.25, ∓16.7), were (+12.5, ∓12.65). **Heatsink drilling changed:** FET screw holes (+31.11, ∓16.7), were (+32.36, ∓12.65). Q3's hole is unchanged. Outer FET corners at r 44.8 mm. They can't go further apart: rim and M4 holes are the limit.
    - Q1/Q2 use `TowerConnectors:TO-247-3_Horizontal_TabUp_ShortPads`: KiCad's footprint with pads 1 mm shorter on the side away from the body, so J7 could stay where it was.
    - **M4 holes H1–H4** (±26.0, ±29.1), were (±27.6, ±27.6): a 52.0 × 58.2 mm rectangle. H2/H4 centres are 4.4 mm from the FET bodies, whose tabs are live: standoffs and nuts ≤ 8 mm across, or nylon.
    - Also moved: TP3 (+6.2 right), TP6 (2.5 down), TP10 (0.27 right), labels of R2, R3, TP8, VR1, C24, Q1, Q2. Re-routed only: both FET gates, the VR3–R16 trace, the +15 V link by H3. 24Vbus, HB_VS and PRI_RET planes adjusted.
    - DRC 0 errors, 0 unconnected, parity 0; ERC unchanged. `fab/`, renders and copper images rebuilt. Script `scripts/c24_parallel_fets.py`.
  - **C24 turned 90° (user 2026-12-19: "flip C24 90degrees, move the mounting holes farther apart if needed"): DONE.** Backups `*.before-c24-20261219.*`. C24 now stands vertically at the east rim: body centre (+39.8, 0) mm, pads at (+39.8, ∓7.5), pin 1 (PRI_RET) north, pin 2 (GND) south. **No holes or FETs moved:** the pins clear the ends of the flat Q1/Q2 bodies (x +38.58) and the body clears the FET screw heads. Any position further in would put C24's leads into Q1/Q2 underneath.
    - New footprint `TowerConnectors:C_Film_Dipped_L17.8mm_W8.0mm_P15.00mm`, from the Faratronic C22 datasheet (2.2 µF 250 V P15: 17.8 × 8.0 mm max, 16.6 mm high, 0.8 mm leads). The old generic footprint was 11 mm wide and would overhang the rim. **A replacement C24 must be ≤ 8 mm thick** (matters if swapping to polypropylene). Trim its leads short: they sit beside the FET bodies, above the heatsink.
    - PRI_RET plane redrawn to reach it (2.8 mm at the narrowest). All tracks and other parts verified identical. DRC 0 errors, 0 unconnected, parity 0; ERC 0. `fab/`, renders and copper images rebuilt. Script `scripts/c24_rotate.py`.
  - **GitHub repo (user 2026-12-19: "make a github repo for this project like all others"):** README, `docs/` images and `simulation/` added (section 2). No KiCad file changed.
  - **Stereo-ready (user, 2026-12-13: "Two mono boards" ... "yes please add both"): DONE.** Backups `*.before-stereo-20261213-233502.*`. JP1 (`Jumper:SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm`, not in BOM) at (−7.6, +38.7) mm, vertical, ring pad top; J2's tip net is now `/JACK_TIP`, C21's side stays `/AUDIO_TIP`, ring `Stereo B`. J7 (LCSC C32713269) at (+8.75, +13.5). R8 turned horizontal at (−9.8, +33.6). C14's GND pad has its own via (the sync traces cut it off). Scripts `scripts/stereo_sch.py`, `power_planes_compact.py`. DRC 0 errors, 0 unconnected, parity 0, ERC 0.
  - **Before ordering this round board, still open:** Issue 7 leftovers (C5/C12 values on 0805 pads, R2/R3 "1 W" on 0805, R18 1 W axial, C9/C10 part choice), Issues 6 and 8, heatsink sizing for Q1/Q2/Q3 (layout done 2026-12-13, full-diameter disk, live tabs), LCSC numbers on every part, solder mask colour (still green), and a final look at silkscreen. Gerbers, drill, CPL and BOM are the user's to export.
    - **Status of that list on 2026-12-21:** Issue 7 leftovers done (2026-12-13); Issue 6 done (2026-12-17 modulator fix); LCSC numbers on every JLC-placed part, in the schematic and on the board (2026-12-13, board copy 2026-12-18); Gerbers, drill, BOM and CPL exported to `fab/` (2026-12-18, rebuilt 2026-12-19 for Ø95); silkscreen label check done (2026-12-18). **Still open:** Issue 8 (VR1 range, hysteresis, LM393 section B inputs), heatsink sizing (losses never estimated), and the solder mask colour (fab README leaves it to the order page, green by default).
- **Bench check before the transformer:** scope U5 pin 11 (OUTA), set VR3 for 46 kHz there, and confirm the IR2104 HO/LO and switch node follow at the same frequency.

### Issue 5. 2000 µF on the modulated bus will low-pass the audio **[REASONED]** — **FIXED 2026-12-01 (user agreed)**: C1Electrolytic1/C3Electrolytic1 moved to +24V (before Q3). New **C25 100 nF 50 V 0603** (LCSC C14663, JLC basic, confirm) on `24Vbus` as the half-bridge's local HF decoupling: place it at Q1 drain / Q2 source. 100 nF × ~10 Ω ≈ 1 µs, far above audio. TP3 stays on 24Vbus
Q3 is a series pass element that can only *source* current. Bulk C1Electrolytic1/C3Electrolytic1 sit on its output (`24Vbus`) and discharge only through the load. With an assumed ~10 Ω equivalent load, τ ≈ 20 ms (corner ≈ 8 Hz), so falling audio edges are smeared. (Load not measured. Use real bridge current.) **Fix:** put bulk capacitance **upstream** of Q3 (on +24 V). Keep only a small low-ESR film/ceramic on `24Vbus` at the half-bridge (value from simulation; target R_load·C ≪ 1/(2π·20 kHz) for the bandwidth wanted). The earlier advice "bulk caps must be on the Vbus side" was wrong (section 7).

### Issue 6. Modulator operating point and gain are unvalidated **[FILE + REASONED]** — **FIXED 2026-12-17 (user: "Yes, design the fix")**: closed-loop modulator (section 5.4), simulated in ngspice (section 10, Simulation). The notes below describe the OLD circuit
- DC bias: 24 V·100 k/(33 k+100 k) ≈ **18.05 V** at U4 pin 3 → Vsg ≈ 6 V. IRF9540N Vgs(th) is roughly −2…−4 V (from memory, confirm in datasheet), so Q3 is probably well on and Vbus ≈ 24 V with almost no control at idle. The earlier claim "idle Vbus ≈ 10 V, ~28 W in M_mod" is inconsistent with this bias.
- Signal gain: R10 100 k into (R12‖R13 ≈ 24.8 k) attenuates audio by ≈ **0.2×**, so ±1 V line level becomes ±0.2 V at the gate.
- Abs-max: IRF9540N Vgs is ±20 V; the gate swings 0–24 V relative to a 24 V source. Add a ~12–15 V zener (G–S) as protection **[REASONED]**.
- Thermal: D2PAK on PCB copper only. Any linear-region dissipation must be calculated.
**Suggestion:** simulate (LTspice) the pass element with the real load, or close a feedback loop (op-amp compares divided Vbus to audio + DC offset) so Vbus follows the audio regardless of FET threshold. **[REASONED]**, not designed.

### Issue 7. Footprint/package errors in the PCB **[FILE]** — **PARTLY FIXED 2026-12-01**: all 0201 R/C → 0603, C9/C10 → 1206. Still open: C5, C12, R2, R3, snubber/gate resistor packages, C12Electrolytic1/C23Electrolytic1 ceramic swap. **Round board: FIXED 2026-12-13** (C5 10 µF 50 V and C12 22 µF 25 V ceramics, R2/R3 10 Ω 0805, R5/R6 2512, R18 0603, C9/C10 C77501; entries "Placement / label clean-up" and "JLC parts" under Issue 4). The ceramic swap for C26/C23 was not done: both stayed electrolytic with LCSC parts, which is fine. The rectangular RevB still has the old footprints.
- Every "0603" resistor/cap in RevB uses `R_0201_0603Metric` / `C_0201_0603Metric`. That is imperial **0201** (0.6 × 0.3 mm), not imperial 0603 (`*_0603_1608Metric`). KiCad names are imperial + metric, which is a classic trap. **10 nF 630 V snubber caps (C9, C10) cannot exist in 0201.** Change to 0603 (and a ≥1206/THT film part for the 630 V caps).
- R2/R3 (10 Ω "1 W") are 0805 (~0.125 W). R5, R6, R18 ("100 Ω 1 W") are THT axial P25.4 mm. That contradicts the low-inductance SMD decision for the snubbers and adds lead inductance at the switch node.
- C5 ("56 µ 35 V") and C12 ("220 µ 25 V") have **0805** footprints (electrolytic values on ceramic pads). One of value/footprint is wrong.
- C12Electrolytic1 and C23Electrolytic1 are still `CP_Elec_4x5.7`. The decision (section 4) was ceramic.
- Q3 is D2PAK (thermal plan changed from TO-220 + heatsink).
- THT/hand-solder items (not JLC-assembled by default): IR2104/SG3525/TL072/LM393 DIPs (SOIC on the round board since 2026-12-13), IRFP260N, trimmers, jack, J1, headers, axial resistors, DO-41 diodes (D1, D3), 1000 µF caps.

### Issue 8. Noise-gate analogue details **[FILE + REASONED]** — **PARTLY FIXED 2026-12-17**: detector now AC-coupled from AUD (C31/R11), release ≈ 220 ms (R9 100k, R11 no longer in parallel). Still open: VR1 range and hysteresis
- Release τ = C23 · (R9 ‖ R11) = 2.2 µF · 8.25 kΩ ≈ **18 ms**, not the ~80–103 ms previously quoted. Remove R11 (47 kΩ alone → 103 ms) or resize.
- Half-wave 1N4148 drops ~0.6 V, comparable to line-level audio, so the useful threshold is ~0.05–0.5 V. VR1 spans 0–15 V, which puts it in the first few % of a 25-turn trimmer. Feed VR1 through a divider or from a small reference. Add hysteresis to avoid chatter.
- Unused LM393 section B inputs go to headers J3/J4/J5. If the headers are left open, tie the inputs off.
- Envelope is taken post-volume, so the threshold depends on volume (acceptable, but note it).

### Issue 9. Audio input path looks broken or unverified **[FILE]** — **FIXED 2026-12-01**: J2 pins renumbered S/T/R (pin 1 sleeve, 2 tip, 3 ring by pad position), a GND symbol shorting the tip removed, tip → C21.2 (`AUDIO_TIP`), C21.1 → R8, sleeve → GND, ring → `Stereo B`
In the 2026-04-26 netlist, J2 pins 1 and 2 and C21.2 were all on GND, and J2 pin 3 was only on `Stereo B`. The signal pin never reached C21. In the 2026-05-09 PCB, **J2 has no net assignments at all**. C21Electrolytic1 is wired as a *shunt* (pin 1 to the R8 node, pin 2 to GND) instead of a series coupling cap. The jack's pin-to-tip/ring/sleeve mapping (CUI SJ1-3523N) was never checked against its datasheet. Verify in KiCad: J2 signal pin → C21 (series, polarity: + toward the circuit) → R8 → VR2 top.

### Issue 10. Smaller items
- ~~18 test points (`TP1–TP18`) exist in the schematic but have no PCB footprints.~~ **FIXED 2026-12-01**: footprints added and linked (parked in a row, not placed).
- IR2104 /SD has no external enable header any more (R1 pull-up only).
- No input fuse / overcurrent protection anywhere (not discussed yet).
- Buck-section PCB review done 2026-12-01 (generic: keep D2/L1/U2 switching loop tight, SW pour short and wide, input caps at VIN, output caps at L1, Cf across R7, Kelvin FB ground). The reviewer worked from a screenshot and used stale ref names.

---

## 7. Retractions: earlier assistant statements that were wrong or unsupported
1. "Envelope above threshold → comparator pulls SD low → oscillator runs." **Wrong polarity** for the pin assignment given (Issue 2).
2. Noise-gate "release ≈ 80 ms / 103 ms". Actual ≈ 18 ms with R9 ‖ R11 (Issue 8).
3. Soft-start "≈ 5 ms at 1 µF / 50 ms at 1 µF / 500 ms at 10 µF". Inconsistent. Datasheet gives 50 µA typ, so ramp ≈ C·ΔV/50 µA ≈ tens of ms per µF.
4. "Bulk caps must be on the Vbus (M_mod output) side." **Backwards** (Issue 5).
5. "Idle Vbus ≈ 10 V, M_mod dissipates ≈ 28 W" while also biasing the gate at ~18 V. Never reconciled (Issue 6).
6. Repeated approval of the bootstrap wiring (Issue 1) and of the gate polarity.
7. Assumed the user's "0603" parts were 0603. KiCad footprints are 0201 (Issue 7).
8. "46 kHz carrier" assumed OUTA runs at f_osc (Issue 4).
9. Transformer "resonance ≈ 30–50 kHz" and "no saturation at 24 V/46 kHz" were never measured or computed with real core data.

---

## 8. Layout guidance carried forward (generic, apply when layout resumes)
- Bulk caps and half-bridge HF decoupling as close as possible to Q1 drain / Q2 source (revisit placement after Issues 3 and 5 settle).
- IR2104 VCC bypass directly at pin 1. Bootstrap cap between VB and VS with the shortest loop, with D1 right next to it (after the Issue 1 fix).
- Snubbers directly drain-to-source on each FET, loop area minimised.
- Switch-node copper: wide, short, away from SG3525 timing network and audio.
- SG3525 timing parts (R14, R16, VR3, C14) close to pins 5–7. Bypasses at pins 15 and 16.
- Q3 with real copper area or a heatsink, thermally separated from analogue parts.
- Star/segregated grounds: audio and feedback grounds separate from power returns.
- Creepage/clearance around J1 and the transformer secondary (25 kV): keep HV out of the PCB area entirely if possible.
- Test-point loops on key nets (add footprints).

---

## 9. Current BOM (from `Musical Flyback RevB.kicad_pcb`, 2026-05-09)

`(was 0201)` = footprint changed from imperial 0201 on 2026-12-01 (Issue 7). **Round board, 2026-12-13: every part has an `LCSC` field (schematic + board) except J2 (not stocked by JLC); the full pick list with stock and notes is in `Projects/KiCad/projects/Musical Flyback/scripts/jlc_parts_round.py` and the work-log entry "JLC parts". All 100 nF caps are now 100n 50V (C14663); C23 → 2u2 50V, C26 → 1u 50V.** Added since: C24 (2.2u 250V film, PRI_RET→GND), C25 (100n 0603, 24Vbus→GND); C1/C3 Electrolytic1 now on +24V. Mounting holes H1–H4 (M3) omitted.

**Checked 2026-12-21 against the round board on `main` and `fab/MF-RevB-BOM.csv` [FILE]:** 104 footprints on the board, 95 parts on 43 BOM lines. Not in the JLC BOM/CPL: Q1, Q2, Q3, J2 (hand-soldered), JP1 (bare pads), H1–H4 (plated M4 holes, `MountingHole_4.3mm_M4_DIN965_Pad`, no net). Rows below were corrected where the board disagreed, and rows for parts added after this table was written are at the end.

| Ref | Value | Footprint | Role (current wiring) |
|---|---|---|---|
| C1 | 100n 50V | C 0603 (was 0201) | +24V HF bypass |
| C2 | 100u 35V (was 56u; LCSC C2836442) | C_Elec_6.3x7.7 | LM2596 input bulk (+24V) |
| C3 | 100n 50V | C 0603 (was 0201) | +24V HF bypass |
| C4 | 100n 50V (was 25V) | C 0603 (was 0201) | +15V bypass |
| C5 | 10u 50V X5R (was "56u 35V"; LCSC C440198) | C 0805 | LM2596 input ceramic (+24V) — mismatch fixed 2026-12-13 |
| C6 | 100n 50V | C 0603 (was 0201) | IR2104 bootstrap cap, VB–VS (fixed 2026-12-01, Issue 1) |
| C7 | 100n 50V (was 25V) | C 0603 (was 0201) | +15V bypass |
| C8 | 100n 50V (was 25V) | C 0603 (was 0201) | +15V bypass |
| C9 | 10n 630V (LCSC C77501) | C 1206 (was 0201) | Q1 snubber cap (24Vbus → R5) |
| C10 | 10n 630V (LCSC C77501) | C 1206 (was 0201) | Q2 snubber cap (R6 → GND) |
| C11 | 330p 50V | C 0805 | LM2596 feedforward Cf, across R7 |
| C12 | 22u 25V X5R (was "220u 25V"; LCSC C45783) | C 0805 | +15V output ceramic — mismatch fixed 2026-12-13 |
| C13 | 220u 25V | C_Elec_6.3x7.7 | +15V output bulk |
| C14 | 1n 50V | C 0603 (was 0201) | SG3525 CT (pin 5) |
| C15 | 100n 50V (was 25V) | C 0603 (was 0201) | +15V bypass |
| C16 | 100n 50V | C 0603 (was 0201) | +24V bypass (U4) |
| C17 | 100n 50V (was 25V) | C 0603 (was 0201) | SG3525 VREF bypass (pin 16) |
| C18 | 100n 50V (was 25V) | C 0603 (was 0201) | +15V bypass (SG3525) |
| C19 | 100n 50V (was 25V) | C 0603 (was 0201) | +15V bypass (SG3525) |
| C20 (was C1Electrolytic1) | 1000u 50V | CP_Radial_D12.5mm_P5.00mm | +24V bulk, before Q3 (moved 2026-12-01, Issue 5) |
| C22 (was C3Electrolytic1) | 1000u 50V | CP_Radial_D12.5mm_P5.00mm | +24V bulk, before Q3 (moved 2026-12-01, Issue 5) |
| C26 (was C12Electrolytic1) | 1u 50V (LCSC C72491) | CP_Elec_4x5.7 | SG3525 soft-start (pin 8) |
| C21 (was C21Electrolytic1) | 10u 25V (LCSC C46550403) | CP_Elec_4x5.7 | Audio coupling cap, in series: J2 tip → C21 → R8 (fixed 2026-12-01) |
| C23 (was C23Electrolytic1) | 2u2 50V (LCSC C51953422) | CP_Elec_4x5.7 | Envelope detector storage |
| D1 | US1M (LCSC C412437; UF4007 DO-41 on RevB) | D_SMA (round board) | Bootstrap diode, A = +15V, K = VB (fixed 2026-12-01) |
| D2 | B5819W (LCSC C64885; 1N5819 equivalent, 40 V 1.5 A) | Nexperia_CFP3_SOD-123W | LM2596 catch diode (K = switch node) |
| D3 | 1N4148W (LCSC C81598; 1N4148 DO-41 on RevB) | D_SOD-123 (round board) | Envelope rectifier (A = volume wiper side, K = envelope node) |
| J1 | **RevB.2: MSTBVA 2,5/2-G-5,08 (Phoenix 1755736, LCSC C480503), plug Phoenix 1757019.** RevB: KF2EDGV-7.62-2P | RevB.2: TowerConnectors:PhoenixContact_MSTBVA_2,5_2-G-5,08_1x02_P5.08mm_Vertical; RevB: TerminalBlock_Kefa_KF2EDGV-7.62-2P_Vertical | Transformer primary plug-in header (round board, 2026-12-03; plug KF2EDGK-7.62-2P): A1 = HB_VS, A2 = PRI_RET |
| J2 | SJ3-35053A (round board; SJ1-3523N on RevB) | Jack_3.5mm_SameSky_SJ3-35053A_Vertical, top side (2026-12-13) | 3.5 mm audio jack, pins S/T/R: sleeve GND, tip AUDIO_TIP, ring Stereo B (fixed 2026-12-01) |
| J3 | Conn_01x02_Pin | PinHeader_1x02_P2.54mm_Vertical | Header: GND / U3.5 (LM393 section B) |
| J4 | Conn_01x02_Pin | PinHeader_1x02_P2.54mm_Vertical | Header: U3.5 / U3.6 (LM393 section B) |
| J5 | Conn_01x02_Pin | PinHeader_1x02_P2.54mm_Vertical | Header: U3.7 / GND (LM393 section B) |
| J6 | PJ-044AH (round board; PJ-102A on RevB) | Jack_DC_SameSky_PJ-044AH_Vertical, top side (2026-12-13) | 24V DC barrel jack input, 5 A |
| L1 | 82u | DR125 | LM2596 inductor 82 µH |
| Q1 | IRFP260NPBF | TO-247-3_Horizontal_TabUp_ShortPads (project lib `TowerConnectors`, since 2026-12-19), bottom side (round board) | High-side half-bridge FET (D=24Vbus, S=SW) |
| Q2 | IRFP260NPBF | TO-247-3_Horizontal_TabUp_ShortPads (project lib `TowerConnectors`, since 2026-12-19), bottom side (round board) | Low-side half-bridge FET (D=SW, S=GND) |
| Q3 | IRF9540NPBF (LCSC C2575; IRF9540NSTRLPBF D2PAK on RevB) | TO-220-3_Horizontal_TabUp, bottom side, north (round board) | M_mod: P-ch series pass (S=+24V, D=24Vbus = tab) |
| R1 | 10k | R 0603 (was 0201) | IR2104 /SD pull-up to +15V |
| R2 | 10 (0805 125 mW, LCSC C17415; "1W" dropped) | R 0805 | Q1 gate resistor (HO) |
| R3 | 10 (0805 125 mW, LCSC C17415) | R 0805 | Q2 gate resistor (LO) |
| R4 | 1k | R 0805 | LM2596 FB lower (1 kΩ) |
| R5 | 100 1W | R_2512_6332Metric (LCSC C24920; axial on RevB) | Q1 snubber R |
| R6 | 100 1W | R_2512_6332Metric (LCSC C24920; axial on RevB) | Q2 snubber R |
| R7 | 11k (was 11k3; LCSC C17429, Preferred) | R 0805 | LM2596 FB upper: Vout = 1.23·(1+11/1) ≈ 14.8 V |
| R8 | 10k | R 0603 (was 0201) | Audio series input (to volume pot top) |
| R9 | 100k (was 47k, 2026-12-17) | R 0603 | Envelope shunt, release ≈ 220 ms with C23 |
| R10 | 100k | R 0603 | U4B feedback AUD→U4B_FB (gain ×11 with R21) (2026-12-17) |
| R11 | 10k | R 0603 | Detector input load DET→GND (after C31) (2026-12-17) |
| R12 | 1k (was 33k, 2026-12-17; LCSC C21190) | R 0603 | MOD_BIAS top, from +15V (was +24V) |
| R13 | 10k (was 100k, 2026-12-17; LCSC C25804) | R 0603 | MOD_BIAS bottom (GND) |
| R14 | 200 | R 0603 (was 0201) | SG3525 dead-time RD (pin 5–7) |
| R15 | 10k | R 0603 (was 0201) | SG3525 SYNC pull-down |
| R16 | 10k (was 27k, Issue 4) | R 0603 (was 0201) | SG3525 RT fixed part |
| R17 | 4k7 | R 0603 (was 0201) | Comparator pull-up on SG3525 Shutdown |
| R18 | 100 (0603 on the round board, LCSC C22775; 100 1W axial on RevB) | R_0603_1608Metric (round board) | Q3 gate stopper, at Q3's gate pad |
| R19 | 10k | R 0603 (was 0201) | SG3525 OUTB pull-down |
| R20 | 100 | R 0603 (was 0201) | SG3525 OUTA series → IR2104 IN |
| R21 | 10k (LCSC C25804) | R 0603 | U4B gain leg U4B_FB→N_RG (2026-12-17) |
| R22 | 10k (LCSC C25804) | R 0603 | U4A input AUD→LOOP_INN (2026-12-17) |
| R23, R24 | 20k (LCSC C4184) | R 0603 | LOOP_FB divider from 24Vbus / +15V (2026-12-17) |
| R25, R26 | 4k7 (LCSC C23162) | R 0603 | Loop compensation zeros, in series with C29 / C30 (2026-12-17) |
| C27 | 10u 25V (LCSC C15850) | C 0805 | MOD_BIAS filter (2026-12-17) |
| C28 | 10u 25V (LCSC C15850) | C 0805 | U4B DC-gain block N_RG→GND (2026-12-17) |
| C29, C30 | 10n 50V (LCSC C57112) | C 0603 | Loop compensation (integrator / matching network) (2026-12-17) |
| C31 | 10u 25V (LCSC C15850) | C 0805 | Detector coupling AUD→DET (2026-12-17) |
| U1 | IR2104STRPBF (LCSC C2960; IR2104 DIP on RevB) | SOIC-8_3.9x4.9mm_P1.27mm (round board) | Half-bridge gate driver |
| U2 | LM2596S-ADJ | TO-263-5_TabPin3 | LM2596 buck 24V → 15V |
| U3 | LM393DR2G (LCSC C7955; LM393P DIP on RevB) | SOIC-8_3.9x4.9mm_P1.27mm (round board) | LM393 comparator (noise gate) |
| U4 | **OPA2171AIDR** (LCSC C40904, Extended, since 2026-12-21; was TL072CDT C6961; TL072CP DIP on RevB) | SOIC-8_3.9x4.9mm_P1.27mm (round board) | A: modulator loop error amp → Q3 gate; B: audio gain ×11 (2026-12-17) |
| U5 | SG3525AP013TR (LCSC C68323; SG3525ANG DIP on RevB) | SOIC-16_3.9x9.9mm_P1.27mm (round board) | SG3525 oscillator / PWM |
| VR1 | 3296W1103LF | Potentiometer_Bourns_3296W_Vertical | Noise-gate threshold (wiper → U3.2) |
| VR2 | 3296W1103LF | Potentiometer_Bourns_3296W_Vertical | Volume (top via R8, bottom = MOD_BIAS, wiper → U4 pin 5) |
| VR3 | 3296W1103LF | Potentiometer_Bourns_3296W_Vertical | Carrier frequency trim (wiper → R16 → U5.6; pin 1 NC) |
| C24 | 2.2u 250V film (Faratronic, LCSC C401210) | C_Film_Dipped_L17.8mm_W8.0mm_P15.00mm (project lib, 2026-12-19) | Series DC block in the primary return, PRI_RET → GND (Issue 3). Replacement must be ≤ 8 mm thick |
| C25 | 100n 50V (LCSC C14663) | C 0603 | 24Vbus HF decoupling at the bridge (Issue 5) |
| D4 | BZT52C15 (LCSC C19077412) | D_SOD-123 | Q3 gate clamp, K = +24V (Q3 source), A = Q3 gate (2026-12-13) |
| D5 | SMAJ26A (LCSC C309879) | D_SMA | +24V input TVS to GND (2026-12-13) |
| J7 | SYNC, 1×3 header (LCSC C32713269) | PinHeader_1x03_P2.54mm_Vertical | Carrier sync: 1 SYNC_OUT (U5.4), 2 SYNC_IN (U5.3), 3 GND (2026-12-13) |
| JP1 | CH_SELECT, 3-pad solder jumper | SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm | Channel select L / R / mono; not in the BOM (2026-12-13) |
| H1–H4 | M4 plated mounting holes | MountingHole_4.3mm_M4_DIN965_Pad | At (±26.0, ±29.1) mm from the board centre; no net |

---

## 10. Status and next steps
**Status (2026-12-21):** round board Ø95 mm, routed, ERC 0 errors, DRC 0 errors, 0 unconnected, parity 0 (as reported by the 2026-12-19 KiCad run on the user's PC; not re-run since). JLC order files in `fab/`. Not ordered, not built, not bench-tested. Next: place the JLC order (the user signs in and confirms the total), buy the hand-soldered parts and hardware below, then the bench plan in README *First power-up*.

*(Earlier status, 2026-12-01: schematic RevB drafted, iterated and netlist-checked. PCB layout started (buck section reviewed). Not yet fab-ready.)*

**Rule: keep this section current.** Every agent adds a dated line to the *Work log* below whenever it changes the KiCad files or learns something that changes the plan, and updates Section 6 (mark an issue FIXED with the date) in the same turn. KiCad how-to lessons go in `Projects/KiCad/` instead.

### Ordering status (round board, 2026-12-13)
- **Nothing purchased yet (user, 2026-12-21: "I haven't purchased anything yet"; an earlier note here said J2 and Q1–Q3 were ordered: wrong).** J2 (Same Sky SJ3-35053A) is not at JLC: buy from DigiKey/Mouser. **Q1/Q2/Q3 are hand-soldered by the user**: leave them out of the JLC assembly (DNP in the JLC BOM/CPL), keep them on the board and in the schematic.
- Everything else goes through JLC assembly with the LCSC numbers on the parts (`Projects/KiCad/projects/Musical Flyback/scripts/jlc_parts_round.py`).
- **Order package made 2026-12-18 (user: "can we order this please? Compile all the necessary files"):** `Musical Flyback RevB Round/fab/` = Gerber zip, BOM (43 lines, 95 parts), CPL, README with the order options. Rebuild with `scripts/fab_round.py` after any board change. **The order itself is NOT placed yet:** the user signs in to JLC and confirms the total.
- Stock on 2026-12-18, thin ones: J6 C22457866 (40), L1 C2638600 (85), J1 C441364 (86), C24 C401210 (109). The rest is in the thousands. J6 has no JLC/EasyEDA footprint, so its angle must be checked in JLC's preview.
- J1 is only the board half: the plug for the transformer leads is bought separately, one per board. **RevB.2 (2026-12-21): Phoenix Contact 1757019 (MSTB 2,5/2-ST-5,08), DigiKey 277-1011-ND**, mates with the board's Phoenix 1755736. RevB: KF2EDGK-7.62-2P (LCSC C440890).
- **Where to buy the plug (2026-12-14):** no DigiKey listing was found for KF2EDGK-7.62-2P (DigiKey blocked the automated check, so not confirmed). LCSC stocks it (C440890) and it can ship with the JLC order. Any 7.62 mm pitch 2-position pluggable plug that mates with the KF2EDGV header also works; check pitch and series against the KF2EDGV drawing. **[DOC, partial]**
- **Hand-soldered FETs (2026-12-14):** buy the exact Infineon parts, IRFP260NPBF (Q1, Q2; LCSC C2678) and IRF9540NPBF (Q3; LCSC C2575). Avoid look-alikes with suffixes such as `-JSM`.
- **Fan (user chose 2026-12-21, RevB round board; since 2026-12-22 buy it only if the measured adapter current needs it, see Heatsink sizing below): Same Sky CFM-6015V-254-362**, 24 V 98 mA, 60×60×15 mm, 30.4 CFM, 36.2 dBA, picked for availability (Same Sky 7,265 in stock, $9.24). Not at LCSC: buy from Same Sky / DigiKey / Mouser. Mounts under the heatsink fins on 4 × M4 × 20 pan-head screws (Ø4.3 frame holes, 50 mm square), blowing up into the fins. Leads 290 mm 26 AWG: red → TP2 (+24V), black → TP4 (GND); no board change.
- **Insulating hardware, per board:** 2 TO-247 and 1 TO-220 thermal insulator pads (silicone or Kapton), 3 insulating shoulder washers for M3 (or nylon M3 screws). After mounting, check with a meter that each tab is open-circuit to the heatsink disk: all three tabs are live.

### Heatsink and mechanical (round board, parsed from the `.kicad_pcb` on `main`, 2026-12-21) **[FILE]**
Positions in mm from the board centre, seen from the top, x east, y south (KiCad's y axis).
| Feature | Position | Hole on the board |
|---|---|---|
| Board outline | Ø95.0 circle | |
| M4 mounting holes H1–H4 | (−26.0, −29.1), (+26.0, −29.1), (−26.0, +29.1), (+26.0, +29.1) | 4.3 mm plated |
| Q1 screw hole (TO-247, bottom side) | (+31.11, −16.70) | 3.6 mm NPTH |
| Q2 screw hole (TO-247, bottom side) | (+31.11, +16.70) | 3.6 mm NPTH |
| Q3 screw hole (TO-220, bottom side) | (−13.16, −22.04) | 3.5 mm NPTH |
- The heatsink is an aluminium disk the same diameter as the board (Ø95), about 5 mm below it, tapped M3 at the three FET holes. Q1/Q2 positions match the 2026-12-19 session's own numbers; the Q3 hole was computed from Q3's footprint position and rotation (no session stated it for the compact layout), so check it in KiCad before drilling. **Confirmed 2026-12-21** from the NPTH pad positions read with pcbnew (same numbers for all three).
- **Designed 2026-12-21: `mechanical/heatsink/`** (README there). Seven STEP variants in a CAD frame with **y north** (= −KiCad y), top face at z = 0 and 5.0 mm + insulator below the PCB's bottom copper. Recommended since 2026-12-22: `HS-J-mid-fan.step` (16 mm fins, 7 mm slots; cost-down entry); before that `HS-H-skirt-fan.step` (G below plus smooth east/west walls). `HS-G-straight-fan.step`: 6 mm base, 22 mm straight fins running north–south (2.5 mm thick, 5 mm slots), Ø9 bosses under all 7 tapped holes (M3 Ø2.5 at the FETs, M4 Ø3.3 at H1–H4), 0.5 mm land under Q3 and a 2 mm relief slot under VR1–VR3 (both removed later on 2026-12-21: flat top, 0.55 mm spacer above Q3), four Ø8 fan bosses (M4 Ø3.3 blind 10 mm since the fan entry below). Fit check against kicad-cli's board STEP: no overlap, tabs 0.55/0.60 mm above the disk with a 0.635 mm alumina insulator.
- Standoffs on H2/H4 sit about 4.4 mm from the live FET bodies: keep standoffs and nuts ≤ 8 mm across, or use nylon.
- C24's leads sit 0.2 mm from the FET plastic: solder and trim them flush before fitting Q1/Q2.

### HV working rules (from the 2026-12-14 side chat; general HV practice, **[REASONED]**)
A 25 kV flyback driven by a 24 V half-bridge with no current limit can kill, even though it is usually less dangerous than a microwave-oven transformer: tens of mA at 25 kV is hundreds of watts. Rules given to the user:
- Power off and unplug before touching anything. Keep one hand away from the circuit near HV, and stand on a dry, insulated floor.
- Keep the HV output and the arc at least 10 cm from the board and from people; use a fixed, insulated safety spark gap. 25 kV jumps about 1–2 cm in dry air, further along surfaces and from points.
- Never add a voltage multiplier or capacitor to the output: stored charge is what makes a shock lethal.
- Never scope the secondary directly; measure on the primary side only.
- Bring the bus up slowly from a current-limited bench supply the first time.
- Ventilate: the open arc makes ozone, nitrogen oxides and UV light.
- RF burns at 46 kHz go deep without much pain, and the muscle jerk from a shock can throw a hand into the bridge or a hot heatsink.

### Files that exist only on the user's PC (not in this repo)
- `Projects/KiCad/` knowledge base: `README.md`, `KICAD_SKILLS.md`, `projects/Musical Flyback/NOTES.md`, and the zipped copy of it.
- Every script named in this file: `Projects/KiCad/projects/Musical Flyback/scripts/*.py` and `*.sh` (for example `fab_round.py`, `grow_outline.py`, `c24_parallel_fets.py`, `c24_rotate.py`, `jlc_parts_round.py`, `power_planes_compact.py`, `route_compact_pipeline.sh`, the `modfix_*.py` and `stereo_sch.py`), and the shared tools in `Projects/KiCad/tools/` (`grid_router.py`, `label_place.py`, `refs_from_netlist.py`, `refill.py`, `stitch_vias.py` and others). `fab/` can only be rebuilt there.
- A mirror of `simulation/` in `Projects/KiCad/projects/Musical Flyback/sim/` (the repo's `simulation/` is the master since 2026-12-21).
- KiCad backups `*.before-*` and `*-backups/`, local renders beside the board (`Musical Flyback RevB Round-*.png`, including the older `-power-F/B` and `-routed-F/B` plots), `ECAD folders/` vendor downloads, and `*.kicad_prl`. All git-ignored on purpose.

### Stereo (user, 2026-12-13): two identical mono boards, one per arc and flyback. IMPLEMENTED 2026-12-13
Both boards are the same design, built twice (plan: 5 of each hand-soldered part, enough for both; nothing bought yet as of 2026-12-21).
- **JP1 channel select** (3-pad solder jumper, open, next to J2): bridge **1–2 (silk "L") = jack tip / left**, **2–3 (silk "R") = jack ring / right**. Feed each board's own J2 from a stereo Y-splitter.
- **Mono on both boards** (user wants this option): bridge all three JP1 pads on both boards. This ties the source's L and R outputs together, giving a passive L+R sum; fine at line/phone level, but a few sources dislike it. Alternatively bridge 1–2 on both (both play left), or feed a mono source.
- **J7 carrier sync** (1×3 header beside U5): pin 1 SYNC_OUT (U5 pin 4, OSC OUTPUT), pin 2 SYNC_IN (U5 pin 3, SYNC, R15 10k pull-down kept), pin 3 GND. Cable: **master J7.1 → slave J7.2, J7.3 ↔ J7.3**; the slave's J7.1 stays open. Set the slave's VR3 a little lower in frequency than the master so the sync pulse leads it [REASONED from SG3525 sync practice, verify on the bench]. Without the cable each board free-runs (fine for a single-board test).
- The user also adds a subwoofer/speaker for bass (plasma arcs are weak below a few hundred Hz).

### Open checks: for root-cause analysis if testing goes wrong (user, 2026-12-13: track them here, **don't remind the user**)
Use these as the first suspects when a bench test fails. Each says what to look at.
- **24 V adapter:** output ≤ 26 V (D5 SMAJ26A starts conducting at ~28.9 V and would heat), current well under J6's 5 A. Symptom if wrong: D5 hot, J6 hot, U2 failing.
- **Heatsink design (2026-12-21, `mechanical/heatsink/`):** fit check done against the board STEP (no overlap; tabs 0.55/0.60 mm above the disk with 0.635 mm alumina; 3296W pins 2.1 mm with the relief slot; J1 pins 3.5 mm). Not re-run: the IPC creepage check of `docs/order-readiness-2026-12-21.md` 2.3 against the drawn bosses and screws. Symptom if wrong: tab-to-disk leakage, a part touching the disk.
- **Heatsink sizing (estimated 2026-12-21, recommendation J-mid-fan since 2026-12-22, `mechanical/heatsink/README.md`):** with J and alumina, standing vertical, fanless holds ~19 W into the heatsink (~1.3 A average from 24 V; simulated load ~10 W, Q3 Tj 88 °C); the fan raises it to ~32 W (2.2 A). At J6's 5 A (39 W) Q3's junction reaches ~145 °C even with the fan (H: 132 °C): its RθJC + insulator is the limit. Check: adapter average current at quiet music with the gate open; ≤ 1.0 A nothing, 1.0–1.3 A fan for comfort, 1.3–2.2 A fan, > 2.2 A Q3 or the modulator must change. Symptom: Q3 hot, disk hot to touch.
- **C24 (2.2 µF polyester DC block):** loss at real primary current; may need polypropylene. Symptom: C24 warm/hot, drift in arc strength.
- **C20/C22 ripple current:** Rubycon 50PX is general purpose; bridge ripple via Q3 not calculated. Symptom: bulk caps warm, +24V ripple large.
- **Modulator loop (2026-12-17 fix):** simulated only with an ASSUMED transformer (5 µH leakage, 50 µH magnetising, 3–10 Ω arc). Q3 is a linear pass element: ≈ 9–12 W at idle-to-mid volume, on the heatsink. Compensation (C29/R25, C30/R26) was matched for flat response from 6 Ω to 1 kΩ loads; a real transformer or arc could still make it ring. The bus also carries ~6 V pp at the carrier (46 kHz): this is the half-bridge's own current draw, not the loop. Symptoms: Q3/heatsink too hot (lower volume or idle bus); 24Vbus oscillating in the audio or 100 kHz range (scope TP3; raise C29/C30 to 22 n); audio clipping (bus hits 2 V or 22 V: lower VR2).
- **Q3 threshold vs TL072 swing (sweep 2026-12-21):** with |Vgs(th)| ≲ 2.5 V and a TL072 that swings only 3 V short of +24V, Q3 can't be turned down. Symptom: 24Vbus stuck near 24 V or clipped at ~6 V, no or distorted audio. Check: TL072 pin 1 voltage vs +24V; Q3 Vth. **Q3 search 2026-12-21 (`docs/q3-alternatives-2026-12-21.md`):** no JLC P-channel TO-220 guarantees |Vth| ≥ 2.8 V (best: IXYS TrenchP −2.5 V, still fails hot). Fix used: fit only IRF9540NPBFs measured ≥ 3.2 V at 250 µA, or swap U4 to OPA2171AIDR (C40904, same pinout, BOM only). U4 swap checked 2026-12-21: drop-in, same SOIC-8 land pattern, pad nets and JLC footprint/rotation (doc section 5). **Fixed 2026-12-21: U4 is now OPA2171AIDR** (swings to 0.35 V of +24V), so any IRF9540N in the datasheet range works, hot too [SIM]. If the bus still sticks high, check U4 pin 1 vs +24V and that the right op-amp was placed.
- **Q3 thermal contact:** TO-220 is 4.45 mm thick vs 5.0 mm for the TO-247s; the heatsink top is flat (2026-12-21), so a 0.55 mm spacer between Q3's plastic top and the PCB pushes its tab onto the insulator (fit check). Assemble FETs to the disk first, solder the leads last. Symptom: Q3 hot while the disk stays cool.
- **Old modulator (before 2026-12-17):** Q3 sat fully on, no audio. Kept for history only.
- **D4 clamp current:** if U4's output is driven low, D4 conducts through R18 (100 Ω) and U4 current-limits (OPA2171: +25/−35 mA). Symptom: U4 warm, distortion on loud peaks. Fix: R18 → ~1 kΩ.
- **Noise gate (Issue 8):** since 2026-12-17 the envelope idles at ~0 V and reaches 0.15 / 0.57 / 1.5 / 3.5 V for 0.1 / 0.2 / 0.4 / 0.8 V peak at AUD; release ≈ 220 ms. VR1 still spans 0–15 V, so the useful threshold sits in the first few % of travel, there is no hysteresis, and LM393 section B inputs are open at J3–J5. Symptom: gate chatters, clicks, or never opens.
- **Soft-start C26 (1 µF):** ramp on every gate opening re-ramps from zero. Symptom: notes start soft / sluggish attack.
- **SG3525 frequency (Issue 4):** OUTA = f_osc/2; 46 kHz at VR3 ≈ 4.7 kΩ. Symptom: audible whine (too low) or weak arc (off resonance).
- **Transformer:** core data, resonance and saturation margin unknown. Symptom: primary current spikes, FETs hot, arc collapses as frequency drops.
- **Buck output 14.8 V** (R7 11k): fine for IR2104/SG3525; if a part misbehaves at the rail, check it.
- **C2/C5 input caps:** 100 µF 35 V elec + 10 µF ceramic; LM2596 datasheet suggests more bulk at 3 A, load here is small. Symptom: buck instability.

### Simulation (2026-12-14, user: "run simulations on this board, does it match expected?")
ngspice results, scripts and plots in `simulation/` (`RESULTS.md`, `README.md`). Buck, carrier range, gate drive and bridge: OK (bridge with an ASSUMED transformer). **Modulator FAILS:** Q3 sits fully on (gate 14.5 V, needs 20-20.5 V to control the bus), a 1 Vpk input moves 24Vbus ~0.5 mV, so no audio on the arc (confirms Issue 6). **Noise gate marginal:** envelope DC offset 0.18-0.42 V set by VR2, tone adds only 20-40 mV. Soft-start: ~19 ms to first pulse, ~65 ms to full duty.

**Fix, simulated (2026-12-17, `sim/sim_fix.py`, `sim/sim_fix_am.py`, plots `fix.png`, `fix_am.png`):** closed-loop modulator, section 5.4.
- Loop: ≤ 0.3 dB peaking for 6 Ω to 1 kΩ loads, −3 dB at 71–266 kHz. Without the feedback-side network (C30/R26) bandwidth collapses to ~2 kHz, so it is needed.
- 1 kHz sine at 0.8 V peak at AUD: bus 2.3–21.9 V, THD ≈ 0.6 %.
- Full chain with the switching bridge (assumed transformer, 3 Ω arc): 0.25 V peak → bus 9.3–14.9 V, THD 0.2 %; 0.5 V peak → bus 6.6–17.6 V, THD 0.2 %, primary rms envelope 0.8–2.35 A. Q3 ≈ 9 W. The ~6 V pp 46 kHz bus ripple is the half-bridge's draw, not loop instability.
- Envelope: 0.1 / 0.2 / 0.4 / 0.8 V peak at AUD → 0.15 / 0.57 / 1.51 / 3.46 V; ~0 at idle.

### Work log
- **2026-12-01, step 1 (user: "fix the issues in step 1"): DONE and applied to the real RevB files.** Backups `Musical Flyback RevB.before-step1-20261201-070131.kicad_sch/.kicad_pcb` (plus the two vendor symbol files in `Components/`). Checks on the real files: **ERC 0 errors** (4 harmless warnings), **schematic parity 0** (was 21), **DRC 11 errors** (was 38): 9 `copper_edge_clearance` from parts still parked over the right edge (U5, VR3) and 2 `invalid_outline` from J2's edge-notch lines; both go away when those parts are placed. 127 unconnected (layout/routing not done).
  - Schematic: bootstrap rewired with labels `HB_VB` (D1.K, C6.1, U1.8) and `HB_VS` (C6.2, U1.6 = Q1.S/Q2.D/J1.A1/R5/R6/TP6); J2 symbol pins renumbered 1/2/3 → **S/T/R** (by pad position, vendor pin 1 = sleeve, 2 = tip, 3 = ring) to match KiCad's stock footprint; **a GND power symbol (#PWR014) sat on J2's tip pin and shorted the audio input: removed**; C21 now in series, J2 tip → C21.2 (`AUDIO_TIP`), C21.1 → R8; 25 imperial-0201 R/C → 0603, C9/C10 → 1206; PWR_FLAGs on +24V, GND, +15V; SG3525 VREF pin typed power_out; stray bus entry removed.
  - Board: pad nets synced to the schematic; the 25 R/C footprints swapped 0201 → 0603 (`R_0603_1608Metric_Pad0.98x0.95mm_HandSolder` / `C_0603_1608Metric_Pad1.08x0.95mm_HandSolder`) and C9/C10 → `C_1206_3216Metric_Pad1.33x1.80mm_HandSolder`, same positions and links; the parked passives spread out so courtyards don't overlap (all 27 old clearance errors gone); **TP1–TP18 added** (KOA RCWCTE SMD loop, `RCWCTE (3):TP420X150`), linked, parked in a row at y = 100 mm; nothing routed or placed for real yet.
  - Libraries: the global KiCad tables point the vendor libs at `C:/Users/15129/Downloads/...`, which no longer exist. Added project `fp-lib-table` and `sym-lib-table` in `Musical Flyback RevB/` pointing the same nicknames at `${KIPRJMOD}/Components/...`: the 24 footprint and 27 symbol library warnings are gone.
  - **Not done in step 1, still open:** C5 "56u 35V" and C12 "220u 25V" on 0805 footprints, and R2/R3 "10 1W" on 0805 (value vs footprint, Issue 7); the 630 V rating of C9/C10 on 1206 needs a real part chosen (≥ 100 V is plenty on a 24 V bus; pick a JLC part); Issues 2, 3, 4, 5, 6, 8 (user decisions).
  - **Next (step 2):** the user decides Issues 2 (gate option A/B), 3 (cap divider vs series DC-block cap), 4 (RT values) and 5 (bulk caps upstream of Q3); then schematic update, placement (J2 on the board edge, U5/VR2/VR3 inside), routing and DRC to 0 errors / 0 unconnected for JLCPCB.
- **2026-12-01, step 2 (user decisions: comparator inputs swapped, series DC-block cap, bulk caps before Q3; new standing rule: parts in stock → cheap → signal integrity): DONE and applied.** Issues 2, 3, 5 FIXED (details in section 6): U3 inputs swapped (`THRESH` label), C24 2.2 µF film in J1's return (`PRI_RET`), bulk caps on +24V, C25 100 nF on 24Vbus, TP3 kept on 24Vbus. New parts carry an `LCSC` field. Board synced (C24, C25 added and parked). Real files: ERC 0 errors, parity 0, DRC 10 errors (the known placement ones: 9 edge clearance, 1 J2 outline), 130 unconnected. Backups `*.before-step2-20261201-071407.*`. Script for reference: `Projects/KiCad/projects/Musical Flyback/scripts/step2_fix_sch.py`.
  - **Issue 4 (user asked if it is real): yes, it is.** The SG3525's toggle flip-flop alternates OUTA/OUTB, so OUTA (the only output used) switches at f_osc/2: with R16 27 kΩ + VR3 0–10 kΩ the bridge runs at **18.9–25.7 kHz**, partly audible, and twice the volt-seconds per half-cycle of 46 kHz (more saturation margin needed). VR3 can't reach 46 kHz. Proposed fix, free: R16 27k → 10k (VR3 unchanged) gives f_osc 68–132 kHz → bridge **34–66 kHz**, 46 kHz at VR3 ≈ 4.7 kΩ. Waiting for the user's OK.
- **2026-12-01 to 2026-12-19: round-board entries are logged under section 6, Issue 4** (step 3 onward: routing, round copy, planes, 3D, tower connectors, heatsink layout, SMD swaps, Ø90 compact board, JLC parts and IPC spacing, D4/D5, modulator fix, stereo, label check and order files, C24 and FET moves, Ø95 outline, GitHub repo). Last KiCad change: Ø90 → Ø95 outline, 2026-12-19, commit 2b7e537.
- **2026-12-21, documentation sync (no KiCad, fab or image file changed):** compared the repo with the Claude Code sessions up to 2026-12-20 01:33 UTC; the KiCad files, `fab/` and renders on `main` already match the final Ø95 state. Updated: section 0 (current state and where the history is), stale notes in sections 3, 4, 5 and Issue 7 marked as superseded, status of the old "before ordering" list, section 9 BOM corrected against the board (100 nF caps are 50 V, C23/C26 50 V, LCSC numbers) with rows added for C24, C25, D4, D5, J7, JP1, H1–H4, and new section 10 notes: buying the J1 plug and FET insulators, heatsink drilling positions parsed from the board, HV working rules, and the list of files that exist only on the user's PC. README got the same buying, drilling and safety notes.
- **2026-12-21, 2022 prototype added (user: "add the 2022 prototype contents on the flyback page of the github website into the flyback repo"):** `docs/prototype-2022.md` with the site's text, the output spec as stated there (15 kV at 1 kHz, <100 mA), the YouTube demo link and the arc photo (`docs/images/prototype-2022-arc.webp`, 600 × 414, the site's copy); linked from README *Repository layout* and *Background*. No KiCad file changed.
- **2026-12-21, 2022 prototype moved into the README (user: "have the prototype on the readme same as its done on the website"):** README now opens with *The 2022 prototype* (the site's wording, minus "also shown on the home page"; spec, YouTube link, arc photo) before the project intro, as on the site; `docs/prototype-2022.md` removed, the photo stays at `docs/images/prototype-2022-arc.webp`. The portfolio site's own copy (`extra_top` in its project-sync config) should go so the section shows once.

- **2026-12-21, order-readiness check (user: "confirm ... if the PCB is ready for order ... then run a creepage and clearance analysis ... fets attached to a heat sink below them"): no KiCad file changed.** Report `docs/order-readiness-2026-12-21.md`; sweep script `simulation/sim_sweep.py`, results `simulation/results/sweep.md`, plots `simulation/plots/sweep.png` and `q3_corner.png`. ERC 0 errors, DRC 0/0/parity 0 on a copy. **Found: the `fab/` gerbers were filled without `Musical Flyback RevB.kicad_dru`** (`fab_round.py` copies only .kicad_pcb/.kicad_pro to its temp dir): with the rules that fill has 3 M4-hole plane violations, a loose F.Cu GND island and a starved R26 thermal. Rebuild `fab/` after fixing the script. Sweeps (supply ±10 %, +15V tolerance, Q3 Vth −2…−4 V, loads 3 Ω–1 kΩ, carrier 34–66 kHz): phase margin 56–84°, flat to 0.14 dB, −3 dB 1.7 Hz / 71–252 kHz, THD ≤ 1 % to 1 Vpk. **Fails one corner:** Q3 |Vth| ≲ 2.5 V with a TL072 at its minimum output swing (3 V from the rail) loses control (bus stuck high at Vth −2 V). Fix: sort Q3 parts for |Vth| ≥ 3 V or use a rail-to-rail-output 36–40 V op-amp for U4. Copper spacing passes IPC-2221B in every band. Heatsink notes: TO-220 Q3 may sit 0–1.6 mm short of a flat disk (boss or thicker pad), the screw shank isn't insulated by a top shoulder washer (nylon screws or full-length sleeves), nylon standoffs at H2/H4, trim leads ≤ 1.5 mm, and the Ø95 disk alone runs ~70–130 °C over ambient at Q3's 12 W idle (fins or a fan).

- **2026-12-21, `fab/` rebuilt with the rules (user: "fix and rebuild"):** `scripts/fab_round.py` now copies `Musical Flyback RevB.kicad_dru` beside its temp copy (named after the copy) and runs DRC there after the refill, stopping on any error (backup `fab_round.before-dru.py`). DRC on the copy: clean. The new F.Cu/B.Cu gerbers are identical to the real board refilled with the rules; mask, silk, paste, outline, drills, BOM and CPL are unchanged. **Next (user): the heatsink design is coming; re-run the creepage/clearance check with it** (`docs/order-readiness-2026-12-21.md` section 2.3 used a generic flat Ø95 disk).

- **2026-12-21, simulations organised and added to the README (user: "add these sims to the github repo readme as well as the files needed to run them. Keep it organized"):** `simulation/` now has `README.md` (how to run, a table of what each script covers and whether it matches the board, results), `run_all.py` (runs every script, text to `results/<script>.txt`), `requirements.txt`, and outputs in `plots/` and `results/`. `ngs.py` resolves `models.lib` and `plots/` next to itself (scripts run from any folder) and takes `NGSPICE_DLL` for a non-KiCad ngspice. `sim_bridge.py` reads its carrier argument only when run directly. The main README's Simulation section is rewritten with the sweep results and plots, and its buying list now says nylon M3 screws (shoulder washers can't reach the tab). No KiCad file changed.

- **2026-12-21, Q3 alternatives (user: "search for a different Q3"; forked session): no KiCad or `fab/` file changed.** Report `docs/q3-alternatives-2026-12-21.md`, sim `simulation/sim_q3_alt.py` (results `results/q3_alt.md`, plot `plots/q3_alt.png`, added to `run_all.py` and the sim README). All ~88 in-stock P-channel TO-220s at JLC have a −2.0 V (or lower) minimum threshold; IXTP24P085T / IXTP28P065T (−2.5…−4.5 V, ±15 V gate, ~10 pcs, $3.5) still lose control hot with the weakest TL072. Recommended: keep IRF9540NPBF and bench-sort to |Vth| ≥ 3.2 V (sim: bus reaches 1.6 V hot with the weakest TL072), optionally U4 → OPA2171AIDR (sim: corner gone for any Q3; phase margin 58 → 49° at 12 Ω with a macro model, check with TI's model). 

- **2026-12-21, U4 → OPA2171AIDR (user: "look into swapping U4, is the layout doable?" then "Make the swap"): DONE.** Backups `Musical Flyback RevB-backups/*.before-opa2171-20261221.*`; fab-script backups `*.before-opa2171.*` beside them on the PC. Only U4's Value (`TL072CDT` → `OPA2171AIDR`) and LCSC (`C6961` → `C40904`) fields changed, in the schematic and on the board: same SOIC-8 footprint, pad nets match the OPA2171 dual pinout, no placement or routing change. Fab scripts: `jlc_parts_round.py` U4 line; `jlc_footprints.json` / `jlc_rotations.json` got a `C40904` entry (EasyEDA pads identical to C6961, alpha 270). `fab/` rebuilt: only BOM line 42 changed; CPL, README, gerbers and drills identical. Checks on a copy: ERC 0 errors (5 old warnings), DRC 0 errors, 0 unconnected, parity 0 (11 TP lib-footprint warnings + 1 silk, as before). `docs/schematic.pdf`, `docs/images/schematic-full.png` and `-modulator.png` re-rendered (kicad-cli SVG → Edge headless at 3600 / 6000 px wide, the same pipeline as before: only the U4 label changed). README updated. The sims still model U4 as a TL072 except `sim_q3_alt.py` (OPA2171 macro, phase margin 49–51° vs 58–64°; not checked with TI's model). User has not bought anything yet: no Q3 sorting needed now.

- **2026-12-21, fab files renamed (user: "rename all the fab files from musical-flyback to MF"):** `fab/MusicalFlyback-RevB-*` → `fab/MF-RevB-*` (`NAME = 'MF-RevB'` in `scripts/fab_round.py`, backup `fab_round.before-mfname.py`), rebuilt: the gerber/drill files inside the zip are `MF-RevB-*` too. BOM and CPL byte-identical; gerbers differ only in the `%TF.ProjectId` header (derived from the name) and timestamps. README.md, `fab/README.txt` updated. No KiCad file changed.

- **2026-12-21, heatsink designed (user: "Design the heat sink ... thermal model to test with various step files ... Have the fets mount/screw into the heatsink"): no KiCad or `fab/` file changed.** New folder `mechanical/heatsink/` (README there has every number). `fet_losses.py`: 24Vbus idles 12 V, bridge as R_eq (13.4 Ω = the ngspice run, 4.4 Ω = J6's 5 A at the 22 V peak), Rds(on) 40 mΩ max × temperature, hard switching with Qrr as a bound, 100 % duty: Q1/Q2 0.14–2.9 W each, **Q3 10–33 W (~85 % of the heat)**, 10.4 W typical, 38.6 W at the board limit. `heatsink_cad.py` (FreeCAD 0.21): seven Ø95 STEP variants (A plate, B straight, C radial, D pins, E radial + fan, F deep radial, G straight + fan), M3 tapped at the three FET holes, M4 tapped under H1–H4, Ø9 bosses, 0.5 mm land under Q3, relief slot under VR1–VR3. `thermal_model.py`: 0.5 mm voxel conduction + channel/plate convection + radiation, validated (energy balance, fin efficiency 0.846 vs 0.844, grid ≤ 0.6 °C). **Recommended HS-G-straight-fan:** typical sink 64 °C, Q3 Tj 84 °C fanless (Ta 30 °C, alumina); fanless limit ~21 W, fan ~35 W; board limit Q3 132 °C even with the fan. Alumina + grease, not Sil-Pad 900S (+20 °C on Q3 at typical). `fit_check.py` with the board STEP: no overlap. Nylon M3 screws, 6 mm nylon M4 standoffs, FETs screwed to the disk before the leads are soldered. Root README: heatsink paragraph, chart, layout row, buying list.

- **2026-12-21, heatsink smoothed, fan and ordering (user: "make it smoother on the lateral sides ... find the matching fan ... order this CNC-ed from JLCPCB ... cheaper alternative ... tap the screw holes myself"; chose E/W skirt and fan on test points): no KiCad or `fab/` file changed.** New **recommended `HS-H-skirt-fan.step`** (299 g): G with a 2.5 mm curved wall on the east/west arcs; slots within ±30 mm of the axis run through (air exits N/S), the outer two a side are closed pockets with Ø5 full-round ends. Thermal within 1 °C of G (pockets not penalised by the model, ≤ ~2 °C). All FET and M4 holes now **blind 14 mm** (tap 10 mm by hand) instead of 28 mm through; thermal runs used the through holes. Bare aluminium (ε 0.08, `HS_EPS`/`HS_TAG` env vars in `thermal_model.py`): +0.3 °C on Q3 with the fan, +7 °C fanless at typical, +20 °C at the limit, so skip anodising only with the fan. Fan: 24 V 60×60×15, Mechatronics G6015L24B-RHR (14 CFM, 26 dBA) or Same Sky CFM-6015V-254-362 (30 CFM, 36 dBA); none quiet at LCSC; power red → TP2 (+24V), black → TP4 (GND). JLC CNC: 6061, no threads, standard tolerance; 22 mm × 5 mm slots exceed JLC's ~2–3× tool-diameter cavity guideline, the likely cost driver. Cheaper: Wakefield-Vette STRTLED-9550 (Ø95×50, 1.25 °C/W, ~$30–35, low stock) or a generic round LED heatsink, drilled and tapped by hand (check base thickness under the holes first). Not quoted at JLC (no upload).

- **2026-12-21, RevB.2: J1 to a DigiKey-sourceable connector (user: "find a connector that digikey can source and change the design accordingly", then "call this new design RevB.2 ... keep RevB untouched"): DONE.** New project `Musical Flyback/Musical Flyback RevB.2/`, copied from `RevB Round` (Components/, lib tables, .kicad_pcb/.kicad_sch/.kicad_pro/.kicad_dru renamed to `Musical Flyback RevB.2.*`; schematic `(project ...)` instances, the board's `sheetfile` and the .kicad_pro filename updated to the new name). RevB Round's files are byte-identical to before.
  - **J1: Kefa KF2EDGV-7.62-2P → Phoenix Contact 1755736, MSTBVA 2,5/2-G-5,08** (vertical, 5.08 mm, 12 A, 250 V UL; LCSC C480503, 8,253 in stock, $0.24, Extended), so the mating plug **Phoenix 1757019 MSTB 2,5/2-ST-5,08 (DigiKey 277-1011-ND)** is guaranteed to fit (same series). The Kefa plug was LCSC-only. Same arrangement as before: plug goes in from above, wires leave upward.
  - Footprint `TowerConnectors:PhoenixContact_MSTBVA_2,5_2-G-5,08_1x02_P5.08mm_Vertical` = KiCad's stock footprint with pads renamed 1/2 → A1/A2 (the symbol is unchanged), model copied to `Components/TowerConnectors.3dshapes/`. Placed with A2 exactly where the old A2 was (+21.11, 0) on the PRI_RET plane; A1 moved 2.54 mm east to (+16.03, 0), onto the HB_VS plane strip. No plane, track or other part changed. Script `Projects/KiCad/projects/Musical Flyback/scripts/j1_phoenix.py`.
  - **J1's pins reach 4.0 mm below the board** (Kefa 3.5 mm): about 1 mm to a heatsink 5 mm down. Trim them to ~1.5 mm. They sit between the Q1/Q2 bodies, at ≤ 24 V.
  - `fab_round.py` now takes the project's base name from its `.kicad_pro` (RevB → `MF-RevB-*`, RevB.2 → `MF-RevB.2-*`; RevB rebuild checked byte-identical for BOM/CPL); `jlc_footprints.json` / `jlc_rotations.json` got `C480503` (EasyEDA pads 1/2 as A1/A2, alpha 0, origin between the pins). `RevB.2/fab/` built: BOM 43 lines / 95 parts, CPL 95, every JLC footprint check passes (J1 included); only BOM line 22 and J1's CPL line differ from RevB. fab README notes the DigiKey plug.
  - Checks on RevB.2: ERC 0 errors (5 old warnings), DRC 0 errors, 0 unconnected, parity 0, same 12 warnings as RevB; every power plane one piece. `docs/images/` renders and copper images now show RevB.2. Root README: ordering points at RevB.2, plug from DigiKey.

- **2026-12-21, fan chosen and drawn (user: "went with the Same Sky CFM-6015V-254-362 bc of availability, update the agents file and find CAD for it"; "this step can go on RevB"): no KiCad or `fab/` file changed.** Belongs to the RevB round board. Datasheet (sameskydevices.com cfm-60v.pdf p. 11): 8 × Ø4.3 holes on 50 ± 0.3 mm, M4 pan-head machine screws 3–4 kgf·cm (M5 self-tapping), 15 +0.5 mm deep, leads 290 mm UL1007 26 AWG red/black. So the heatsink's fan bosses changed from M3 (Ø2.5 blind 8) to **M4 (Ø3.3 blind 10 mm, Ø8 bosses)** in E, G and H; STEPs rebuilt. Same Sky's STEP is behind their CAD Model Terms (not accepted for the user): `mechanical/heatsink/fan_cad.py` draws a simplified `step/FAN-CFM-6015V-254-362.step` from the drawing instead; `fit_check.py` takes `HS_FAN` and puts the fan in `assembly-H-skirt-fan.step` (no overlap). The fan moves ~2× the air the thermal model assumed, so the fan results are conservative [estimated]; 36 dBA is audible between songs.

- **2026-12-21, heatsink top face flat (user: "make this top part flat ... only keep the mounting holes, I'll space the rest of the board with 3D printed spacer"): RevB round board, no KiCad or `fab/` file changed.** `heatsink_cad.py`: `Q3_LAND = 0`, `TRIM_RELIEF = False`, all variants rebuilt; the FET face now has only the 3 FET holes and 4 M4 holes (0.8 mm rim chamfer kept). Fit check (flat H + fan): TO-247 tabs 0.55 mm above the disk (= the 0.635 alumina's space), TO-220 tab 1.10 mm, so **Q3 needs a 0.55 mm spacer between its plastic top and the PCB** (cold side, nothing added to the heat path); VR1–VR3 pins 1.21 mm from the disk. The user's printed board spacers must clear the FETs, insulators and holes and be ≤ 5.6 mm thick. Thermal re-run for H with the flat top.

- **2026-12-21, printed stand (user: "make a 3D printed base to stand this up vertically ... doesn't have to touch the heatsink ... use the PCBA mounting holes and stand-offs"): RevB round board, no KiCad or `fab/` file changed.** `mechanical/stand/` (README there). South edge down, fins vertical. Two clamp arms on the PCB's top side at H3/H4 (Ø7 bosses on the copper rings, arms 2 mm above the board, radial so they miss the 0603 caps), columns down to a 100 × 115 × 5 mm base 20 mm below the rim, ribs below the disk. The H3/H4 screws become M4 × 14 through the arm into the existing nylon standoffs; no heatsink change. Fit check: heatsink 7.2 mm, fan 26 mm, 0603 caps 1.3 mm, trimmers 1.7 mm. Material: not PLA (~55 °C) or PETG (~70 °C); ASA/ABS (92–103 °C HDT) at home, or JLC MJF PA12 (173–175 °C) to cover even the fanless board limit (heatsink 126 °C).

- **2026-12-21, G and H square rim + through holes: tried and reverted** (user: "that made everything more expensive lol, go back to the previous versions"). G and H are back to the flat top with the 0.8 mm rim chamfer and blind holes (FET/M4 14 mm, fan 10 mm); `base_plate(chamfer=False)` and `finish(through=True)` stay in `heatsink_cad.py` as unused options. Rebuilt volumes identical to before (G 103.3, H 111.4 cm³).

- **2026-12-22, heatsink cost-down study (user: "how can we cost optimize these? ... maybe we don't need such a big heatsink and fan too? Do a deep dive"): RevB round board, no KiCad or `fab/` file changed; recommendation switched to J the same day (next entry).** `mechanical/heatsink/README.md` *Cost-down study*. New variants in `heatsink_cad.py`: L-wide-fan (22 mm fins, 7 mm slots / 10 mm pitch), **J-mid-fan (16 mm fins, 2.3 × D, 224 g)**, I-short-fan (12 mm), K-plate6 (6.0 mm 5052 for JLC sheet metal, all holes through; `HS_K=138` in `thermal_model.py`). Vertical, alumina, Ta 30 °C, limits at Q3 Tj 125 °C scaled to H's README numbers: H 21 W no fan / 35 W fan, L 21/33, J 19/32 (typical 68/88 °C sink/Q3 fanless), J bare 16/31, I 17/30, A-plate 12/21, K 10/19 W. Wider slots cost nothing; plates need the fan. Plan given: order J anodised without threads, no fan until the adapter's average current is measured (≤ 1.0 A nothing, 1.0–1.3 A fan for comfort, 1.3–2.2 A fan, > 2.2 A Q3/modulator change), optional K plate for a bench-first bring-up. Off-the-shelf (Multicomp MP008469 ~US$26, Alpha N100-20B $19 out of stock) not clearly cheaper. Fit check J: same as H; stand clears it (7.2 mm). `stand_check.py` takes `HS_VARIANT`. No JLC quote made (needs the user's upload).

- **2026-12-22, heatsink J chosen (user, with JLC CNC quotes: "J is significantly cheaper, J with black anodized feature is of no cost difference"): RevB round board, no KiCad or `fab/` file changed.** Quote (1 pc, 6061, ISO 2768-m, before shipping): H-skirt-fan US$97.24 bead blasted, J-mid-fan US$73.06 bead blasted or black anodised. **Recommended heatsink is now `HS-J-mid-fan.step`, black anodised, no threads; fan only if the bench current needs it.** Heatsink README (results, variant table, ordering, quote), stand README (J temperatures, fit) and root README switched to J; `make_report.py` renders `results/assembly-J-mid-fan.png`, `stand_check.py` defaults to J. Fit checks re-run with J: no overlap, same clearances as H; stand 7.2 mm from the heatsink, fan lowest point 31 mm above the table.

- **2026-12-22, thread drawing for J (user: "can you give me mechanical drawings for tapping? curious how much cost that adds"): RevB round board, no KiCad or `fab/` file changed.** `mechanical/heatsink/drawing/HS-J-mid-fan-threads.pdf` (+ .png): A3 at 1:1, top and bottom views, sections A-A (fan holes), B-B (T1/T2), C-C (S1/S2) cut from the STEP, hole table (T1-T3 M3×0.5-6H 10 deep in Ø2.5 × 14; S1-S4 M4×0.7-6H 10 deep in Ø3.3 × 14, from the top; F1-F4 M4×0.7-6H 8 deep in Ø3.3 × 10, from the fin side), notes (6061-T6, ISO 2768-m, black anodise, 6H after anodising). Scripts `drawing_extract.py` (FreeCAD; a slice exactly on a hole axis fails in OCC, so C-C is at y 29.05) and `make_drawing.py`. The STEP is unchanged; the tapped price is the user's quote to get.

- **2026-12-22, landed cost for 5 heatsinks (user: "customs/duties/tax adds a significant amount, can u compare this to xometry ... total quantity of 5"): no KiCad or `fab/` file changed.** JLC (user's checkout, J, 5 pcs): $284.75 + $56.05 shipping + $256.28 duties + $6.41 fee = $603.49 ($120.70 each); duties = 75 % of parts + shipping (Section 232 aluminium 50 % + Section 301 25 %, from web sources). JLC's instant quote doesn't price threads (manual review). Xometry, new quote Q82-1465-2365, CNC 6061 black anodise, 5 pcs: Least Expensive $398.77 ($79.75 each, Jan 14), Standard $927.72; free shipping, tariffs included for prototype quantities. Xometry's $33 quote (Q71-7381-7346) is MJF nylon, not usable as a heatsink. Table in the heatsink README *Landed cost for 5*.

1. Fix Issues 1–4 in the schematic (bootstrap, gate polarity, primary DC blocking, SG3525 frequency).
2. Decide the modulation architecture (Issues 5–6) and simulate it before layout.
3. Fix audio input wiring (Issue 9) and the footprints (Issue 7).
4. Run ERC, "Update PCB from Schematic", re-parse the files, and regenerate this file's tables.
5. Build the Stereo B channel, assign TP footprints, finish layout, then do DRC.
6. Re-check JLC stock for any parts chosen (stock numbers quoted in section 4 came from public mirrors and may be stale).
7. Bench plan: scope U5 pin 11 first (frequency), then IR2104 HO/LO and the switch node at low bus voltage before connecting a transformer.
