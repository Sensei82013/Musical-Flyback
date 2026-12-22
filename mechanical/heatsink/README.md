# Heatsink for the round RevB board

A machined aluminium disk, Ø95 mm like the board, under the PCB. Q1, Q2 (TO-247) and Q3 (TO-220) lie flat on the bottom of the board with their tabs facing down, and screw through the PCB into tapped holes in the disk. Eight heatsink designs (a plain plate and seven fin layouts) were drawn as STEP files and compared with a 3D thermal model.

**Status (2026-12-21): designed and simulated only.** Nothing is machined or measured, and the transformer that sets the real load is not characterised yet. Treat every temperature here as an estimate (see [Accuracy](#accuracy)).

## Results in short

![Board, the recommended heatsink and the fan](results/assembly-H-skirt-fan.png)

![Q3 junction temperature, every variant and cooling case](results/compare.png)

1. **Q3 sets the heatsink, not the bridge.** Q3 is a linear pass element: it drops 24 V − 24Vbus at the full bus current. With the bus idling at 12 V that is ~10 W with the simulated load and ~33 W if the bridge ever draws J6's 5 A. Q1 and Q2 together add 0.3–6 W.
2. **Recommended: H-skirt-fan** (`step/HS-H-skirt-fan.step`, 299 g). It is G-straight-fan with a smooth curved wall on the east and west arcs instead of a staircase of short fin ends; the north and south slot ends stay open, because that is where the fan's air leaves. The outer slots stop short of the rim with full-round ends (the 5 mm cutter's own path), which leaves the wall 2.5 mm thick, like a fin. It models within 1 °C of G in every case. Straight fins came out best in every case, they are the easiest to machine (one straight slot per fin), and G adds four bosses for an optional 60 mm fan. The radial and pin designs are 2–10 °C worse, because Q3 sits over the radial design's open centre, and the pins have less fin area.
3. **Without a fan,** H holds the simulated load comfortably: 10–14 W into the heatsink, sink 64–72 °C, Q3 junction 84–92 °C (alumina insulators, 30 °C room). It stays under a 125 °C junction up to about **21 W into the heatsink** (Q3 17.5 W): a bridge load down to ~8 Ω, 1.5 A average from the adapter, about twice the simulated load.
4. **With the fan** the same 125 °C limit is reached at about **35 W** (bridge load ~4.8 Ω, 2.5 A average), close to J6's 5 A limit (4.4 Ω). At the board's absolute limit (J6's 5 A, 39 W) the sink stays at 70 °C, but **Q3's junction still reaches ~132 °C**: 33 W through Q3's own 1.1 °C/W junction-to-case plus the insulator is ~66 °C that no heatsink can remove. If the real transformer pulls that much, Q3's package or the modulator has to change (see [What would fix the 39 W case](#what-would-fix-the-39-w-case)).
5. **Use alumina (or AlN) insulators with grease, not Sil-Pad 900S.** Bergquist rates the 900S at 2.9 °C/W on a TO-220 at 50 psi: that alone adds 20 °C to Q3 at the simulated load (104 °C instead of 84 °C) and 66 °C at the limit.
6. **Fins down or standing vertical makes little difference** for straight fins (≤ 4 °C). The fins-down number depends on the least certain input of the model (sensitivity below).
7. **Fan (chosen): Same Sky CFM-6015V-254-362**, 24 V 60 × 60 × 15 mm, on four M4 screws under the fins, soldered to TP2 (+24V) and TP4 (GND). See [Fan](#fan).
8. **Ordering:** at JLC CNC, order it with **no threads** and tap the holes yourself (they are already drilled to tap size). Skip the anodising if you fit the fan. An off-the-shelf Ø95 LED heatsink you drill yourself is the cheaper route. See [Ordering and cost](#ordering-and-cost).


## Files

| Path | What it is |
|---|---|
| `step/HS-*.step` | The seven heatsinks, one solid each, in the frame below |
| `step/HS-*.stl` | Meshes of the same (git-ignored, rebuilt by `heatsink_cad.py`) |
| `step/assembly-H-skirt-fan.step` | Board, all its 3D models, the recommended heatsink and the fan, as they fit together |
| `step/FAN-CFM-6015V-254-362.step` | Simplified fan model drawn from the datasheet (`fan_cad.py`) |
| `heatsink_cad.py` | FreeCAD script that draws all variants: every size is a named constant at the top |
| `fet_losses.py` | Loss model for Q1, Q2 and Q3 (prints the loss table) |
| `step_slices.py` | Slices **any** heatsink STEP into outlines for the thermal model |
| `thermal_model.py` | 3D voxel conduction + convection + radiation solver, `--validate` runs its self-checks |
| `fan_cad.py` | FreeCAD script for the simplified fan STEP |
| `fit_check.py` | Puts a heatsink under the board's own STEP and reports overlaps and clearances |
| `sensitivity.py` | Cooling-coefficient sensitivity and the largest load each cooling case can take |
| `make_report.py` | Preview renders, the tables in this file, and `results/compare.png` |
| `results/` | Temperature maps (`HS-<variant>-<cooling>.png`, all at the board-limit case), previews, per-variant JSON, `losses.json` |

### Rebuild everything

```powershell
cd "mechanical/heatsink"
& "C:\Program Files\FreeCAD 0.21\bin\FreeCADCmd.exe" heatsink_cad.py
```

```powershell
foreach ($v in "A-plate","B-straight","C-radial","D-pins","E-radial-fan","F-radial-deep","G-straight-fan","H-skirt-fan") { & "C:\Program Files\FreeCAD 0.21\bin\FreeCADCmd.exe" step_slices.py "step/HS-$v.step" "results/slices/HS-$v.json" 0.5 }
```

```powershell
python thermal_model.py results/slices/HS-H-skirt-fan.json
```

```powershell
python make_report.py
```

`thermal_model.py` takes about 3–5 minutes per variant (0.7–1.1 million cells, three cooling cases). It needs `numpy`, `scipy`, `pyamg` and `matplotlib`. To test a heatsink drawn in SolidWorks or anything else, export it as STEP in the frame below, slice it, and run the model on the slice file.

### Coordinate frame

Origin at the board centre, on the heatsink's top face. **+x east** (toward J1), **+y north** (toward J6 and C20/C22), **+z up** toward the PCB. KiCad's y points south, so KiCad y = −(CAD y). The top face sits 5.0 mm plus the insulator thickness below the PCB's bottom copper.

## Mechanical design

Common to every variant:

| Feature | Size | Why |
|---|---|---|
| Base | Ø95 × 6 mm (plate variant: 10 mm, no fins) | spreads Q3's heat; Q3 is ~85 % of the total |
| Fins | 22 mm deep below the base (F: 34 mm) | 28 mm total height |
| FET screws | Ø2.5 tap drill for M3, blind 14 mm from the top (tap the top 10 mm yourself), at Q1 (+31.11, +16.70), Q2 (+31.11, −16.70), Q3 (−13.16, +22.04) | the screws go in from the top of the PCB, through the FET tab, into the disk |
| Board mounting | Ø3.3 tap drill for M4, blind 14 mm (tap 10 mm), at (±26.0, ±29.1) under H1–H4 | M4 **nylon** standoffs: H1–H4 are on ground and the disk floats |
| Bosses | Ø9 solid columns under all seven holes, full fin depth | full thread engagement wherever a hole lands in a slot |
| Q3 land | 0.5 mm raised pad under the TO-220's metal back | the TO-220 is 4.45 mm thick, the TO-247s 5.0 mm, so all three seat on one plane |
| Trimmer relief | 2 mm deep, 4 mm wide slot under VR1–VR3, y = −29.5, x −19…+19 | the 3296W pins reach 4.4 mm below the board, 1.2 mm from a flat disk |
| Rim | 0.8 mm chamfer on the top edge | |
| Material | 6061-T6, black anodised (ε ≈ 0.85; bare aluminium radiates almost nothing) | anodise is also a thin insulator, not to be relied on |

| Variant | Grill under the base | Machining |
|---|---|---|
| A-plate | none, 10 mm plate | facing and drilling only |
| B-straight | 25 parallel fins, 2.5 mm thick, 5 mm slots, running north–south | slitting saw or Ø5 end mill, one straight pass per slot |
| C-radial | 30 wedge fins round a Ø60 open plenum: constant 5 mm radial slots, so fins thicken from 1.3 to 5 mm toward the rim | Ø5 end mill, one straight radial pass per slot, plus the plenum pocket |
| D-pins | 4 × 4 mm square pins on a 9 mm grid (5 mm slots both ways) | two sets of straight slots at 90° |
| E-radial-fan | C plus four Ø8 bosses for a 60 mm fan (50 mm hole square, turned 45°) | as C |
| F-radial-deep | C with 34 mm fins | as C, long-reach tool |
| G-straight-fan | B plus four Ø8 bosses for a 60 mm fan (50 mm hole square, turned 45°), Ø3.3 (M4 tap drill) blind 10 mm from below | as B |
| **H-skirt-fan** (recommended) | G with a smooth 2.5 mm wall on the east and west arcs: slots within ±30 mm of the axis run through, the outer two each side stop with full-round ends tangent to the wall | as B, the outer slots as closed pockets with the Ø5 cutter |

Previews: `results/preview-<variant>.png`.

### Assembly

The fit check (`fit_check.py` with the board STEP from `kicad-cli pcb export step --user-origin 150x100mm`) finds no overlap between the heatsink and any part. With a 0.635 mm alumina insulator, the TO-247 tabs sit 0.55 mm above the disk and the TO-220 tab 0.60 mm: within 0.05 mm of each other, so one insulator thickness serves all three. Nearest other parts: the trimmer pins (2.1 mm with the relief slot, 1.2 mm without), J1's pins (3.5 mm), everything else ≥ 4 mm.

Order of assembly, so the FET leads take up the height tolerances instead of the solder joints:

1. Grease and place the insulators on the disk, then the FETs, tabs down, leads up. Screw each FET down loosely.
2. Fit the four M4 nylon standoffs (5 mm + insulator thickness, rounded up: 6 mm).
3. Lower the PCB over the leads onto the standoffs and screw it down.
4. Tighten the three FET screws, then solder the FET leads from the top.
5. Meter each tab to the disk (open) and the disk to ground (open) before power-up.

Hardware per board: 3 × M3 screw ≈ 16 mm (PCB 1.6 + FET 5.0 + insulator 0.6 + 8 mm thread), 4 × M4 nylon standoff 6 mm and screws, insulators for 2 × TO-247 and 1 × TO-220, thermal grease.

**All three tabs are live** (Q1 and Q3 on 24Vbus, Q2 on the switch node). The screw passes through the tab, so use **nylon or PEEK M3 screws** (a shoulder washer under the head sits on the PCB and does not reach the tab; the alternative is a full-length insulating sleeve through PCB and tab). A metal screw touching a tab makes the floating disk live; two such faults short the bridge.

## Fan

**Chosen: Same Sky CFM-6015V-254-362** (picked for availability: Same Sky listed 7,265 in stock at $9.24 on 2026-12-21).

| | |
|---|---|
| Ratings | 24 V (8–27.6 V), 98 mA max, 2.36 W, 5,400 rpm, 30.4 CFM, 0.22 inH₂O, 36.2 dBA [datasheet] |
| Size | 60 ± 0.5 × 60 ± 0.5 × 15 (+0.5/−0) mm, 35.5 g. Its corners (85 mm across) stay inside the Ø95 disk |
| Mounting | 8 × Ø4.3 holes on a 50 ± 0.3 mm square; Same Sky specifies **M4 pan-head machine screws, 3–4 kgf·cm** (or M5 self-tapping). The heatsink has four Ø8 bosses on the same square turned 45°, drilled Ø3.3 blind 10 mm: tap M4, 8 mm deep. Screws: **4 × M4 × 20 pan head** (15 mm frame + 5 mm of thread), no more than finger-tight plus a quarter turn: the frame is plastic |
| Direction | blowing **up into the fins**: the frame carries moulded arrows for airflow and rotation; the airflow arrow points at the heatsink. The air leaves through the open north and south slot ends. Leave 10–15 mm free under the fan for intake (feet or a stand) |
| Wires | 290 ± 10 mm, UL1007 26 AWG, **red +Vin, black −Vin** (this part number has no signal wires) |
| Power | red to **TP2** (+24V, north edge near J6; TP17 is the same net), black to **TP4** (GND, beside Q2; or TP14). Run the leads up round the rim (290 mm is plenty), solder to the test-point loops and tie them down, because the loops are small SMD parts. The fan runs whenever the board has power, on the +24V side of Q3, so the audio doesn't touch it. 98 mA is ~2 % of J6's rating |

It moves about twice the air the model assumed (~1 m/s through the slots, 14 CFM class), so it should cool at least as well as the fan rows in the tables [estimated: no fan curve was run against the fin pressure drop]. It is not quiet: 36 dBA at 1 m is audible in a quiet room between songs.

CAD: `step/FAN-CFM-6015V-254-362.step` is a simplified model drawn from the datasheet's drawing (frame, holes, flanges, hub, blades, struts; flange thickness and bore approximate). Same Sky's own STEP is on the product page under *3D Model*, after you tick their CAD Model Terms; download it yourself to replace mine (put it in the same frame: intake at z = 0, exhaust at z = 15) and rerun `fit_check.py` with `HS_FAN`.

Alternative if the noise bothers you: Mechatronics G6015L24B-RHR (14 CFM, 26 dBA, 0.07 A), same size and mounting, about the air the model assumed.

## Ordering and cost

### JLC CNC

Upload `step/HS-H-skirt-fan.step` to JLC's CNC quote and choose:

- **Material:** aluminium 6061-T6.
- **Threads: none.** Every hole is already drilled at tap size: Ø2.5 for M3 (3 FET holes) and Ø3.3 for M4 (4 standoff holes, 4 fan holes). Threads are an extra charge and need a drawing; tapping 11 holes in aluminium by hand takes half an hour (below).
- **Tolerance:** standard (ISO 2768-m). Nothing here needs better. The top face only has to be flat and free of burrs where the FETs sit.
- **Finish:** **as machined if you fit the fan.** Bare aluminium radiates little (ε ≈ 0.08 against 0.85 for black anodise), but with the fan that only moves Q3 by 0.3 °C at the typical load and 1.4 °C at the limit (model run `results/HS-H-skirt-fan-bare.json`). **Without a fan it costs 7 °C on Q3 at the typical load and 20 °C at the limit:** then anodise black, or spray the fins (not the top face) with matte black high-temperature paint, which radiates about as well [ε ≈ 0.9, typical for matte black paint, not measured].

I did not upload the part, so I have no price. What drives it: the fin slots are 22 mm deep and 5 mm wide, 4.4 × the cutter's diameter, and JLC's CNC guidelines suggest cavities within about 2–3 × the tool diameter. Expect the slots to be most of the machining time, and possibly a manual review. If the quote is high, the cheapest geometry change is wider slots (7 mm slots with fewer, thicker fins is 3.1 ×) or shallower fins; I can draw and simulate either. The blind 14 mm holes (instead of 28 mm through) already avoid a deep-drilling charge.

### Cheaper alternatives

| Option | Cost | Thermal | Catch |
|---|---|---|---|
| **Off-the-shelf Ø95 radial LED heatsink, drilled and tapped by you:** Wakefield-Vette STRTLED-9550 (Ø95 × 50 mm, black anodised, 353 g) | ~US$30–35 each at DigiKey (AU/NZ listings) | **1.25 °C/W in Wakefield's table** (rated 40.5 W), better than H without a fan (2.1–2.8 K/W here) because it is nearly twice as tall | Few in stock, 16-week factory lead time. Core diameter and base thickness not published in anything I found: get the drawing and check that all 7 holes (r 26–39 mm from the centre) land in solid metal ≥ 5 mm thick. No Q3 land (put a 0.5 mm aluminium shim under Q3's insulator) and no fan mounts. The trimmer pins clear a flat top by 1.2 mm, which is fine |
| **Generic Ø90–100 round LED heatsink** (radial or "sunflower", AliExpress/Amazon) | a few dollars to ~$15 | unknown, no data | Same drilling and checks as above; dimensions are loose. Cheapest route; measure it before drilling |
| **JLC CNC, H as drawn**, no threads, as machined, with the fan | quote | as modelled | The design, at the lowest-cost options |

### Tapping by hand

| Holes | Drill (done by JLC) | Tap | Depth to tap |
|---|---|---|---|
| 3 × FET (top face) | Ø2.5, blind 14 mm | M3 × 0.5 | 10 mm |
| 4 × standoff, H1–H4 (top face) | Ø3.3, blind 14 mm | M4 × 0.7 | 10 mm |
| 4 × fan (underside, on the bosses) | Ø3.3, blind 10 mm | M4 × 0.7 | 8 mm |

Use a taper or spiral-point tap first and a bottoming tap to finish the blind holes, in a tap wrench, with cutting fluid (tapping fluid, or WD-40 on aluminium). Keep the tap square: start it in a drill press chuck turned by hand, or through a guide block. Back off half a turn every turn or two to break the chip, and blow the chips out before the last pass. Then deburr the top face round each hole: a raised burr lifts the insulator and the FET off the disk.

## Losses

`python fet_losses.py`. All figures are averages over the audio, at Tj(Q1/Q2) = 100 °C (Rds(on) 64 mΩ). The thermal model re-evaluates Q1/Q2 at their own junction temperature.

| Case | Load seen by the bridge | Audio on the bus | Switching | Primary current | Q1, Q2 each | Q3 | Into the heatsink |
|---|---|---|---|---|---|---|---|
| typical | 13.4 Ω (ngspice, assumed transformer, 3 Ω arc) | ±4 V | soft (as simulated) | 2.0 A rms | 0.14 W | 10.2 W | 10.4 W |
| sim_worst | 13.4 Ω | none (gate open, quiet) | hard | 2.0 A rms | 1.4 W | 10.8 W | 13.6 W |
| max_loud | 4.4 Ω (J6's 5 A at the 22 V bus peak) | ±10 V (full swing) | hard | 7.0 A rms | 3.6 W | 21.4 W | 28.5 W |
| **max_quiet** | 4.4 Ω | none | hard | 6.1 A rms | 2.9 W | **32.7 W** | **38.6 W** |
| max_quiet_26V | 4.4 Ω, adapter at +10 % (26.4 V) | none | hard | 6.1 A rms | 2.9 W | 39.3 W | 45.1 W |

How it is worked out (assumptions in `fet_losses.py`'s header):

- **Bus and load.** The modulator idles 24Vbus at 12 V and swings it 2–22 V. The bridge, transformer and arc are treated as a resistor R_eq on 24Vbus. 13.4 Ω reproduces the ngspice run (43 W at 24 V); 4.4 Ω is the most the board can take, J6's 5 A rating at the 22 V bus peak. The real value waits for the transformer measurement.
- **Q3:** P = (24 V − Vbus) · Vbus / R_eq, worst at Vbus = 12 V, which is where the bus sits whenever the gate is open and the music is quiet. Loud music lowers Q3's average (21 W at full swing) because the bus spends time near 22 V.
- **Q1, Q2 conduction:** primary current = fundamental of the ±Vbus/2 square wave into a resistive (resonant) load, 0.45 · Vbus / R_eq rms (24 V, 13.4 Ω gives 4.0 A, ngspice gave 3.6 A). Each FET carries half: I²/2 · Rds(on). IRFP260N Rds(on) 40 mΩ max at 25 °C, ×2.0 at 150 °C.
- **Switching, hard case:** turn-off at the current peak every cycle, 0.3 µs drain transition (from the gate simulation), plus the body diode's reverse recovery every cycle (Qrr 1.9 µC typ, the datasheet's 28 A test point) as if running off resonance. The soft case is what ngspice showed: near zero-voltage switching.
- **Duty:** 100 %, continuous play. The disk's time constant is several minutes (275 g of aluminium, ~250 J/K, over ~2 K/W), so short loud passages average out, and a long quiet passage with the gate open is the steady worst case.
- **Junction:** RthJC 0.50 °C/W (IRFP260N) and 1.1 °C/W (IRF9540N) max. Case to sink: alumina 0.635 mm + grease ~0.45 (TO-247) / 0.9 (TO-220) °C/W [estimated]; Sil-Pad 900S 1.4 / 2.9 °C/W [Bergquist, 50 psi; TO-247 scaled by area]; bare greased tab 0.24 / 0.5 °C/W [datasheets].


## Thermal model

`thermal_model.py`: a steady-state finite-volume model of the actual STEP geometry.

- **Geometry:** `step_slices.py` slices the STEP into 0.5 mm layers in FreeCAD, and the model fills each layer on a 0.5 mm grid (0.65–1.1 million cells). Voxel and STEP volumes agree within 0.1 %.
- **Conduction:** 6061-T6, 167 W/m·K, between neighbouring cells. Solved with algebraic multigrid (pyamg).
- **Heat input:** each FET's power enters through its die area on the top face (Q1/Q2: the first 11.7 mm of the TO-247 body from the leads; Q3: the TO-220's body, not the tab). Tj = mean sink temperature under the die + P · (RthJC + RthCS).
- **Film coefficients,** per cell face, from its orientation relative to gravity:
  - vertical faces: Bar-Cohen & Rohsenow parallel-plate channel correlation, gap = distance to the next fin along the face normal, flow length = fin depth (fins down) or the chord of the disk (standing vertical). An exposed face falls back to the isolated vertical plate.
  - horizontal faces: 0.54 Ra¼ facing up, 0.27 Ra¼ facing down.
  - **fins down:** air heated in a channel is trapped by the base above it and has to leave sideways, so channel faces and channel floors get F_DOWN = 0.5 of the vertical-channel value. Literature on downward-facing arrays reports roughly 0.4–0.7; the sensitivity is below.
  - top face, under the PCB: 3 W/m²·K. The 5–6 mm gap is too thin for convection (Rayleigh number < 1708), so it conducts into the PCB, which then sheds it.
  - fan: 25 W/m²·K on every wetted face. That is a laminar developing-channel estimate for a 24 V 60 mm fan pushing ~1 m/s through the slots. [estimated, not a fan curve]
  - radiation: black anodise ε = 0.85, linearised, on faces that see out, scaled to the heatsink's envelope area (bottom disk + rim). Inner fin faces mostly see each other.
  - h depends on the temperature rise, so it is iterated to self-consistency; Q1/Q2 losses are iterated with their own Tj.
- **Ambient:** 30 °C (a warm room, or inside a case). Every temperature moves 1:1 with ambient.
- **Checks** (`python thermal_model.py --validate`): energy balance exact; a single fin's efficiency 0.8456 against the analytic 0.8440. Grid: 1.0 mm cells change C-radial's results by ≤ 0.6 °C.

### All variants

Ta 30 °C, alumina insulators unless stated. "Typical" = 10.4 W, "board limit" = max_quiet, ~39 W. Temperature maps for the board-limit case: `results/HS-<variant>-<cooling>.png`. Any junction above 175 °C means that FET would fail; those numbers are only there to rank the designs.

| Variant | Mass | Cooling | R_sa at 39 W | Sink max, typical (10 W) | Q3 Tj, typical | Sink max, board limit (39 W) | Q1/Q2/Q3 Tj, board limit |
|---|---|---|---|---|---|---|---|
| A-plate | 189 g | fins-down | 4.57 K/W | 90 °C | 109 °C | 229 °C | 218 / 216 / 290 °C |
| A-plate | 189 g | vertical | 4.76 K/W | 91 °C | 111 °C | 236 °C | 226 / 223 / 298 °C |
| B-straight | 270 g | fins-down | 2.15 K/W | 64 °C | 84 °C | 130 °C | 118 / 116 / 192 °C |
| B-straight | 270 g | vertical | 2.06 K/W | 64 °C | 84 °C | 127 °C | 114 / 113 / 188 °C |
| B-straight | 270 g | fan | 0.65 K/W | 41 °C | 61 °C | 71 °C | 59 / 57 / 133 °C |
| C-radial | 225 g | fins-down | 2.31 K/W | 67 °C | 86 °C | 140 °C | 126 / 122 / 201 °C |
| C-radial | 225 g | vertical | 2.10 K/W | 64 °C | 83 °C | 131 °C | 117 / 113 / 192 °C |
| C-radial | 225 g | fan | 0.77 K/W | 43 °C | 63 °C | 79 °C | 65 / 61 / 140 °C |
| D-pins | 217 g | fins-down | 2.37 K/W | 68 °C | 87 °C | 142 °C | 128 / 124 / 203 °C |
| D-pins | 217 g | vertical | 2.12 K/W | 64 °C | 84 °C | 132 °C | 118 / 114 / 193 °C |
| D-pins | 217 g | fan | 0.76 K/W | 43 °C | 63 °C | 78 °C | 64 / 61 / 139 °C |
| E-radial-fan | 231 g | fins-down | 2.31 K/W | 67 °C | 86 °C | 140 °C | 126 / 122 / 201 °C |
| E-radial-fan | 231 g | vertical | 2.08 K/W | 63 °C | 83 °C | 131 °C | 117 / 113 / 192 °C |
| E-radial-fan | 231 g | fan | 0.76 K/W | 43 °C | 63 °C | 78 °C | 64 / 61 / 140 °C |
| F-radial-deep | 286 g | fins-down | 1.96 K/W | 62 °C | 82 °C | 126 °C | 112 / 108 / 187 °C |
| F-radial-deep | 286 g | vertical | 1.65 K/W | 58 °C | 78 °C | 114 °C | 100 / 96 / 175 °C |
| F-radial-deep | 286 g | fan | 0.55 K/W | 41 °C | 61 °C | 70 °C | 57 / 53 / 132 °C |
| G-straight-fan | 275 g | fins-down | 2.14 K/W | 64 °C | 84 °C | 130 °C | 118 / 116 / 191 °C |
| G-straight-fan | 275 g | vertical | 2.06 K/W | 64 °C | 84 °C | 127 °C | 114 / 113 / 188 °C |
| G-straight-fan | 275 g | fan | 0.64 K/W | 41 °C | 61 °C | 70 °C | 58 / 56 / 132 °C |
| H-skirt-fan | 297 g | fins-down | 2.12 K/W | 64 °C | 83 °C | 129 °C | 117 / 115 / 190 °C |
| H-skirt-fan | 297 g | vertical | 2.05 K/W | 64 °C | 83 °C | 126 °C | 114 / 112 / 187 °C |
| H-skirt-fan | 297 g | fan | 0.63 K/W | 41 °C | 61 °C | 70 °C | 58 / 56 / 132 °C |

Q3 junction at the board limit (max_quiet, 39 W, Ta 30 °C) by Q3 insulator:

| Variant | Cooling | Sil-Pad 900S | alumina + grease | bare tab + grease (live heatsink) |
|---|---|---|---|---|
| A-plate | fins-down | 356 °C | 290 °C | 277 °C |
| A-plate | vertical | 363 °C | 298 °C | 284 °C |
| A-plate | fan | 268 °C | 202 °C | 189 °C |
| B-straight | fins-down | 257 °C | 192 °C | 179 °C |
| B-straight | vertical | 254 °C | 188 °C | 175 °C |
| B-straight | fan | 198 °C | 133 °C | 120 °C |
| C-radial | fins-down | 266 °C | 201 °C | 188 °C |
| C-radial | vertical | 258 °C | 192 °C | 179 °C |
| C-radial | fan | 205 °C | 140 °C | 127 °C |
| D-pins | fins-down | 268 °C | 203 °C | 189 °C |
| D-pins | vertical | 258 °C | 193 °C | 179 °C |
| D-pins | fan | 205 °C | 139 °C | 126 °C |
| E-radial-fan | fins-down | 266 °C | 201 °C | 188 °C |
| E-radial-fan | vertical | 257 °C | 192 °C | 178 °C |
| E-radial-fan | fan | 205 °C | 140 °C | 126 °C |
| F-radial-deep | fins-down | 253 °C | 187 °C | 174 °C |
| F-radial-deep | vertical | 240 °C | 175 °C | 162 °C |
| F-radial-deep | fan | 197 °C | 132 °C | 119 °C |
| G-straight-fan | fins-down | 257 °C | 191 °C | 178 °C |
| G-straight-fan | vertical | 254 °C | 188 °C | 175 °C |
| G-straight-fan | fan | 198 °C | 132 °C | 119 °C |
| H-skirt-fan | fins-down | 256 °C | 190 °C | 177 °C |
| H-skirt-fan | vertical | 253 °C | 187 °C | 174 °C |
| H-skirt-fan | fan | 197 °C | 132 °C | 119 °C |

Grid check, C-radial fins-down board limit: 0.5 mm cells sink max 140.0 °C / Q3 Tj 200.9 °C; 1.0 mm cells 140.2 °C / 201.5 °C.

### Fins-down sensitivity (G-straight-fan; H is within 1 °C of it)

| F_DOWN | Typical: sink max / Q3 Tj | Board limit: sink max / Q3 Tj |
|---|---|---|
| 0.35 | 67 / 87 °C | 140 / 201 °C |
| **0.5 (used)** | 64 / 84 °C | 130 / 191 °C |
| 0.7 | 61 / 81 °C | 120 / 181 °C |

The fanless verdict at the simulated load holds across the whole range.

Largest load that keeps every junction ≤ 125 °C (G-straight-fan, H the same within 1 °C, alumina, quiet music with the gate open, Ta 30 °C; `sensitivity.py`):

| Cooling | Bridge load down to | Adapter current (average / at the 22 V bus peak) | Into the heatsink | Sink max |
|---|---|---|---|---|
| fins down, still air | 8.25 Ω | 1.45 A / 2.7 A | 20.9 W (Q3 17.5 W) | 90 °C |
| standing vertical, still air | 8.0 Ω | 1.5 A / 2.75 A | 21.5 W | 91 °C |
| 60 mm fan | 4.75 Ω | 2.5 A / 4.6 A | 35.3 W (Q3 30.3 W) | 68 °C |

Practical check once the transformer is running: if the adapter's average current with quiet music stays under ~1.4 A, no fan is needed; up to ~2.5 A, fit the fan.

### What would fix the 39 W case

The heatsink can hold the disk at 70 °C with the fan, but Q3 still sits ~60 °C above it. Options, roughly in order of effort (none is done; each is a design decision):

| Option | Q3 Tj at 39 W, fan | Cost |
|---|---|---|
| Alumina insulators (baseline here) | 132 °C | none |
| Q3 (and Q1, same net) bare and greased on the disk, only Q2 insulated | 119 °C | the disk is then live at 24Vbus: nylon standoffs, and nothing grounded may touch it |
| Limit the bridge load to what the cooling supports (current limit, or the transformer simply draws less) | ≤ 125 °C by definition | measure the transformer first |
| Q3 in TO-247 (RthJC ~0.6–0.7 °C/W, alumina 0.45 °C/W) | ≈ 100–110 °C [estimated: 33 W × 0.9 °C/W less] | new footprint and part, check P-channel TO-247 stock |
| Two pass FETs sharing the drop | ≈ 95–100 °C [estimated: half the power through each junction] | board change, and linear-mode FETs need source resistors or separate loops to share |
| Switching (buck-type) modulator instead of linear Q3 | Q3's ~33 W mostly disappears | redesign |

The first measurement of the real transformer decides which of these, if any, is needed: with the ngspice load (13.4 Ω) the fanless heatsink already keeps Q3 under 95 °C.


## Accuracy

- **The load is the biggest unknown.** R_eq comes from an assumed transformer. Measure the 40-turn primary and the real bridge current, then rerun `fet_losses.py` and `thermal_model.py` with that load (`LOADS` in `fet_losses.py`).
- **Natural convection from a downward-facing array** is the weakest correlation (F_DOWN). The sensitivity table brackets it.
- The thermal runs used the earlier through-holes; the STEPs now have blind 14 mm holes (a little more metal, a fraction of a degree better). Masses in the tables are from the runs.
- **H's closed outer pockets** (four a side, ~12 % of the fin area) get the same film coefficient as the open channels in the model. Their air can only leave downward, so they work less well: at worst ~2 °C at the typical load.
- **The fan's h is an estimate,** not a fan curve through this fin pressure drop. A 60 mm fan in a tight case may move half the air; a ducted one more.
- Interface resistances for alumina are estimates; Sil-Pad and bare-greased values are from datasheets. Contact quality (flatness, clamping force, grease) easily moves them ±30 %.
- Not modelled: the PCB as a second heat path (it adds a little cooling, and some heat from the buck), enclosure walls, and transients.
- Correlations and voxel solver checked against textbook cases only. **Measure before trusting:** a thermocouple on the disk next to Q3 at a known load, compared with `results/HS-H-skirt-fan-*.png`, calibrates F_DOWN and h_fan in one run.

## Clearance and insulation with this heatsink

Board voltages are ≤ 50 V (SELV, functional insulation only; IPC-2221B B4/A6 asks for 0.13–0.4 mm). From the fit check:

| Path | Distance | Note |
|---|---|---|
| FET tab → disk | 0.55–0.60 mm, through the insulator | alumina or Sil-Pad, both rated in kV. Make each insulator ≥ 1 mm bigger than the tab on every side so creepage round its edge is ≥ 1 mm |
| FET leads (bend) → disk | 2.55 mm air | |
| VR1–VR3 pins → disk | 2.1 mm air (with the relief slot) | trim to ≤ 1.5 mm and it grows to ~4 mm |
| J1 pins (HB_VS, PRI_RET) → disk | 3.5 mm air | trim flush |
| PCB bottom copper → disk | 5.1 mm air | |
| Screw shank → FET tab | depends on hardware | the shank passes the live tab: nylon/PEEK screws, or a full-length insulating sleeve |
| M4 standoffs (H1–H4 on GND) → disk | nylon | a metal standoff grounds the disk |

So the heatsink adds no spacing problem; the two items that need care are the screw isolation and the insulator overlap.

