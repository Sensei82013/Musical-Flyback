# Printed stand (RevB round board)

Holds the board, heatsink and fan upright, the disk on its edge with the south edge (audio jack J2) down. The heatsink's fins then run vertically, which is the "vertical" cooling case in `../heatsink/README.md`.

![The assembly on the stand](assembly-stand.png)

**No change to the heatsink or the board.** The stand hangs everything from the two south mounting holes, H3 and H4. The 6 mm nylon standoffs stay where they are (heatsink → PCB). Only the M4 screw that holds the PCB onto each of those two standoffs gets longer, because it now goes through the stand's clamp arm first. So the heatsink's weight goes standoff → screw → arm. The stand touches only the PCB's H3/H4 copper rings (GND) and the screw heads, never the heatsink or the fan.

| File | What it is |
|---|---|
| `stand.step`, `stand.stl` | The stand, one solid, in the heatsink frame (STL for the slicer) |
| `assembly-stand.step` | Board + heatsink J + fan + stand |
| `stand_cad.py` | FreeCAD script; every size is a constant at the top |
| `stand_check.py` | Fit check against the board's STEP, the heatsink and the fan |
| `render.py` | The pictures |

## Shape and fit

- **Clamp arms:** 10 mm wide, 6 mm thick, 2 mm above the PCB's top face, running radially out from H3 and H4 past the rim, then straight down to the base. A Ø7 boss under each arm sits on the hole's Ø7.5 copper ring.
- **Base plate:** 100 × 115 × 5 mm, 20 mm below the heatsink's lowest point, so the bottom slot ends of the fins can breathe. Four Ø12 × 1 mm pockets for stick-on rubber feet. Ribs behind and in front of each column, below the disk.
- **Fit check** (`stand_check.py` with the kicad-cli board STEP), with the recommended heatsink J and the fan (H gives the same clearances):

| Nearest | Clearance |
|---|---|
| heatsink | 7.2 mm |
| fan | 26 mm |
| 0603 caps beside H3/H4 | 1.3 mm (under the arms) |
| VR1–VR3 trimmers | 1.7 mm |
| everything else | ≥ 1.9 mm |
| PCB | touches only at the two bosses (the board model is 0.09 mm thinner than 1.6 mm; the screw pulls the boss onto the ring anyway) |

- The trimmer screws, JP1, J2 and J7 stay reachable from the front.
- Stability [estimated]: the centre of mass sits ~8 mm behind the PCB and ~72 mm above the table. The plate reaches 53 mm in front of it and 62 mm behind, so it takes a sideways push of about 70 % of its own weight (~3 N) to tip. Mind the cables: a heavy audio or barrel cable pulling forward is the most likely way to knock it over.

## Hardware

- 2 × **M4 × 14 pan-head screws** in place of the H3/H4 screws: arm 6 + boss 2 + PCB 1.6 = 9.6 mm, leaving ~4 mm in the standoff's female thread. Check that your standoffs' female thread is at least 4.5 mm deep, or use M4 × 12. Metal or nylon both work: the standoff is nylon, so the screw never reaches the heatsink.
- H1/H2 keep their normal short screws.
- 4 stick-on rubber feet, Ø ≤ 12 mm.

## Material

The stand never touches the heatsink. Its warmest contact is the PCB at H4, 4.4 mm from Q2's body. The PCB there runs cooler than the heatsink under it (nylon standoff, 5.6 mm air gap), so the heatsink temperatures below are upper bounds. It also sits in the cool intake air at the bottom, not in the hot air rising off the fins.

| Case (`../heatsink`, J standing vertical, 30 °C room) | Heatsink max |
|---|---|
| simulated load, no fan | 68 °C |
| simulated load, fan | 45 °C |
| board limit (J6 at 5 A), fan | 83 °C |
| board limit, no fan | 142 °C |

| Material | Heat deflection at 0.45 MPa | Verdict |
|---|---|---|
| PLA | ~55 °C [typical value, not from a datasheet here] | **no**: softens at the no-fan simulated load |
| PETG | ~70 °C [typical value] | marginal: fine with the fan at the simulated load, not without it or at the board limit |
| **ASA** (or ABS) | 92–103 °C (Polymaker PolyLite ASA 103 °C ISO 75; colorFabb 96 °C; Purefil 92 °C; ABS ~98 °C) | **recommended for printing at home**: covers every case except the fanless board limit, and ASA doesn't yellow in light |
| PC | 111–138 °C (sources differ) | covers everything, harder to print |
| **MJF PA12** (JLC 3D printing, HP 3D HR PA 12) | 173–175 °C | **recommended if ordered with the heatsink**: covers every case with a wide margin |

The stress in the arms is about 1 MPa, so the 0.45 MPa figures are the relevant ones, and conservative.

## Printing

- Print it as it stands: base plate on the bed. No supports needed: the arms lean ≤ 48° from vertical and the bosses are side features.
- ASA/ABS: 4 walls, ≥ 40 % infill (gyroid), enclosure to keep it from warping.
- Ream the two Ø4.5 holes if they print tight.

## Assembly

1. Build the board on the heatsink as in `../heatsink/README.md`, leaving the H3 and H4 screws out.
2. Stand the assembly on its south edge in the stand, the bosses on the H3/H4 rings, and fit the two M4 × 14 screws.
3. Tighten gently: the bosses clamp the PCB onto the standoffs.

To change the stand, edit the constants in `stand_cad.py`, then run:

```powershell
& "C:\Program Files\FreeCAD 0.21\bin\FreeCADCmd.exe" stand_cad.py
```

```powershell
$env:HS_BOARD = "<board.step from kicad-cli>"; & "C:\Program Files\FreeCAD 0.21\bin\FreeCADCmd.exe" stand_check.py
```

```powershell
python render.py
```
