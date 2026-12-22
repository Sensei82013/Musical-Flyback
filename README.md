# Musical Flyback

## The 2022 prototype

I wanted to make music out of lightning, because it's cool and it sounds so good. Like my Tesla coil, it started with YouTube videos about high voltage, and a musical arc showed up in my recommendations. In the summer of 2022, after my first core EE courses, I was back home in my garage with my school lab kit and breadboard, trying to get it working in the two weeks before I left for my first internship in the Midwest. The video and photo below are what came out of it. After that, school, work and life kept me busy, and I never came back to do it better.

15kV at 1kHz and <100mA

**[Watch the 2022 prototype demo on YouTube](https://www.youtube.com/watch?v=dJZtLxLYU8c)**

![Plasma arc from the 2022 Musical Flyback Transformer prototype](docs/images/prototype-2022-arc.webp)

Now, with a full-time job and AI tools that save me a lot of time, I'm moving fast on the second version below. Since starting at Base I've learned to value speed: get a prototype built, learn from it and go again, because keeping the momentum going is what keeps the ideas coming. I don't see an end point for this one, but the short-term plan is a stereo pair I can play drums through.

A plasma arc speaker. A flyback transformer makes an arc of up to 25 kV, and the audio changes how strong that arc is. The arc heats and cools the air around it at audio rate, and that is the sound: no cone, no magnet.

![Round RevB board](docs/images/render-iso.png)

| | |
|---|---|
| Board | Ø95 mm with eight 45° rim notches, 2 layers, SMD where practical, made for JLCPCB assembly |
| Input | 24 V DC barrel jack, 3.5 mm audio jack |
| Carrier | About 46 kHz, adjustable 34 to 66 kHz (SG3525) |
| Power stage | IR2104 + 2 × IRFP260N half-bridge, series DC-blocking capacitor |
| Audio path | Closed-loop amplitude modulation of the bridge supply (OPA2171 + IRF9540N) |
| Noise gate | LM393 comparator stops the carrier when no music is playing |
| Transformer | HV-Experimental / Resonexus AC flyback: 2400-turn secondary, 40-turn primary, 25 kV AC, 300 W |
| Stereo | Two identical boards, one per channel, with a carrier sync header |

> **Danger: high voltage.** The transformer output can kill, start fires and destroy nearby electronics. An open arc also makes ozone, nitrogen oxides and UV light. Keep the secondary well away from the board, use a safety spark gap, ventilate, and never work on it while it is powered.

Working rules for this build:

- Unplug before touching anything, keep one hand away from the circuit near HV, and stand on a dry, insulated floor.
- Keep the arc and HV lead at least 10 cm from the board and from people. 25 kV jumps 1 to 2 cm in dry air, further along surfaces.
- Never add a voltage multiplier or capacitor to the output.
- Never put a scope on the secondary. Measure on the primary side only.
- The first time, bring the bus up slowly from a current-limited bench supply.

## Status

**Design complete and ready to order. Not built or bench-tested yet.** (2026-12-19)

- KiCad checks on the round board: ERC 0 errors, DRC 0 errors, 0 unconnected, schematic and board match.
- The circuit has only been simulated, and with **assumed** transformer values. See [Simulation](#simulation).

## How it works

```mermaid
flowchart LR
    JACK["3.5 mm audio"] --> VOL["VR2 volume"] --> AMP["OPA2171<br/>gain + error amp"] --> Q3["Q3 IRF9540N<br/>series modulator"]
    DC["24 V DC"] --> Q3 -->|"24Vbus: 12 V idle,<br/>follows the audio"| HB["Q1 / Q2<br/>half-bridge"]
    Q3 -.->|feedback| AMP
    DC --> BUCK["LM2596 buck<br/>15 V"]
    OSC["SG3525<br/>46 kHz carrier"] --> DRV["IR2104<br/>gate driver"] --> HB
    AMP --> GATE["LM393<br/>noise gate"] -->|shutdown| OSC
    HB --> XFMR["Flyback<br/>transformer"] --> ARC(("Plasma arc"))
```

There are two separate paths:

- **Frequency** is fixed. The SG3525 sets the carrier and never sees the audio. Driving the transformer at audio frequencies would saturate its core, and the carrier is above hearing so it can't be heard.
- **Amplitude** carries the music. Q3 sits between the 24 V input and the half-bridge and moves the bridge's supply voltage with the audio. More voltage makes a hotter arc.

Plasma arcs are weak in the bass, so the plan is to pair them with a subwoofer.

## Schematic

Full sheet: [PDF](docs/schematic.pdf) or [image](docs/images/schematic-full.png).

### Power: 24 V in, 15 V for the control circuits

![Power schematic](docs/images/schematic-power.png)

An LM2596 buck makes about 14.8 V. D5 clamps spikes on the input. The two 1000 µF capacitors sit **before** the modulator; after it, they would filter out the audio.

### Carrier oscillator

![Oscillator schematic](docs/images/schematic-oscillator.png)

Only output A of the SG3525 is used, and it runs at **half** the oscillator frequency. So R16 is 10 kΩ, and the bridge reaches 46 kHz with VR3 near 4.7 kΩ. The calculation written on the sheet, which ends at 27 kΩ, is older and leaves out that factor of two.

### Half-bridge

![Half-bridge schematic](docs/images/schematic-half-bridge.png)

The IR2104 drives Q1 and Q2 with a bootstrapped high side. Each FET has an RC snubber. C24, in series with the primary, keeps DC out of the transformer; it is drawn at the bottom left of the full sheet.

### Audio modulator

![Modulator schematic](docs/images/schematic-modulator.png)

Half of the OPA2171 (U4) amplifies the audio 11 times. The other half compares it with the actual bridge voltage and drives Q3 until they match. An earlier open-loop version left Q3 fully on, so almost no audio reached the arc. Simulation caught that before any boards were made.

### Noise gate

![Noise gate schematic](docs/images/schematic-noise-gate.png)

When the audio level falls below the threshold set by VR1, the comparator shuts the SG3525 down and the arc goes out between songs.

## Board

| Top | Bottom |
|---|---|
| ![Top render](docs/images/render-top.png) | ![Bottom render](docs/images/render-bottom.png) |
| ![Top copper](docs/images/copper-top.png) | ![Bottom copper](docs/images/copper-bottom.png) |

- **Heatsink:** Q1, Q2 and Q3 lie flat on the bottom, tabs down, on an aluminium disk the same size as the board (Ø95 mm). **All three tabs are live**, so each needs an insulator (alumina with grease) and a nylon M3 screw. The heatsink floats: nothing on the board grounds it. The M4 holes are on ground, so mount the board to the disk with nylon standoffs (or insulating washers) to keep it that way.
- **Copper:** power runs on wide planes on top, and the bottom is one ground plane with a few short jumpers. Planes stay 2 mm from the edge.
- **Spacing:** IPC-2221 voltage spacing is written into the board's design rules.
- **Test points:** 18 scope loops, TP1 to TP18.
- **Mounting:** four plated M4 holes, all on ground. The two near Q1 and Q2 sit close to their live tabs, so use standoffs and nuts no wider than 8 mm, or nylon.

### Heatsink drilling

Millimetres from the board centre, seen from the top, x to the right (toward J1), y down (toward the audio jack). Tap M3 at the three FET holes.

| Hole | x | y |
|---|---|---|
| Q1 screw | +31.11 | −16.70 |
| Q2 screw | +31.11 | +16.70 |
| Q3 screw | −13.16 | −22.04 |
| M4 mounting holes | ±26.0 | ±29.1 |

The Q3 position was read from the board file, not measured. Check it in KiCad before drilling.

**Heatsink design:** [mechanical/heatsink](mechanical/heatsink) has twelve STEP designs (plates, straight, radial and pin fins, with and without fan mounts), a FET loss model, a 3D thermal model and a fit check against the board's own STEP. Recommended: `HS-J-mid-fan.step`, 16 mm straight fins with 7 mm slots and four bosses for an optional Same Sky CFM-6015V-254-362 24 V fan on M4 screws under the fins (wired to TP2/TP4). JLC CNC quoted it at US$73 (6061, black anodised, no threads: tap the holes yourself), against $97 for the deeper 28 mm-fin design it replaced. Without a fan it holds the simulated load (~10 W, Q3 junction ~88 °C in a 30 °C room) and up to about 19 W (1.3 A average from the adapter); with the fan, about 32 W. Buy the fan only if the measured adapter current needs it. Q3, the linear pass FET, makes ~85 % of the heat. All estimated: the transformer that sets the real load hasn't been measured.

![Q3 junction temperature for each heatsink design](mechanical/heatsink/results/compare.png)

### Jumpers and adjustments

| Part | Use |
|---|---|
| VR1 | Noise gate threshold |
| VR2 | Volume |
| VR3 | Carrier frequency: tune for the strongest arc |
| JP1 | Channel select: bridge **L** or **R**, or all three pads for mono |
| J7 | Carrier sync between two boards: master pin 1 to slave pin 2, pin 3 to pin 3 (ground) |

## Simulation

Everything is simulated in ngspice from Python, and there is one script per block. How to run them, what each
one covers, and the results are in [simulation/README.md](simulation/README.md). The short version:

```powershell
pip install -r simulation/requirements.txt
```
```powershell
python simulation/run_all.py
```

`run_all.py` uses KiCad 9's ngspice library and takes about 9 minutes. Plots go to `simulation/plots/` and results to `simulation/results/`.

| Check (current board, every supply and part-tolerance corner) | Result |
|---|---|
| Modulator loop stability | Phase margin 56–84° |
| Audio response, jack → bridge supply | About 21 dB at full volume, flat within 0.14 dB from 1.7 Hz to 71 kHz or more |
| Distortion, 1 kHz | ≤ 1 % up to 1 V peak at the jack; 0.1–0.2 % through the switching bridge, carrier 34–66 kHz |
| Bridge supply at idle | 12.1 V |
| Q3 heat | 9.7–14.5 W at idle, into the heatsink |
| Gate drive | No overlap between Q1 and Q2, about 340 ns dead time |
| One failing corner, fixed | A Q3 with a low gate threshold (≲ 2.5–2.8 V) **and** a TL072 at its weakest output swing gave no audio. U4 is now an OPA2171 (rail-to-rail output), which removes it for any IRF9540N ([details](docs/q3-alternatives-2026-12-21.md)) |

![Corner sweep of the modulator](simulation/plots/sweep.png)

![Why a low-threshold Q3 with a weak TL072 fails](simulation/plots/q3_corner.png)

The transformer maker doesn't publish inductance, so the bridge runs assume 5 µH leakage and 50 µH magnetising. Measuring the real 40-turn primary comes first. Creepage, clearance and the order check are in [docs/order-readiness-2026-12-21.md](docs/order-readiness-2026-12-21.md).

## Ordering

Order **RevB.2**. Everything JLCPCB needs is in [fab](Musical%20Flyback/Musical%20Flyback%20RevB.2/fab):

| File | What it is |
|---|---|
| [MF-RevB.2-gerbers.zip](Musical%20Flyback/Musical%20Flyback%20RevB.2/fab/MF-RevB.2-gerbers.zip) | Gerbers and drill files |
| [MF-RevB.2-BOM.csv](Musical%20Flyback/Musical%20Flyback%20RevB.2/fab/MF-RevB.2-BOM.csv) | 95 parts on 43 lines, each with an LCSC number |
| [MF-RevB.2-CPL.csv](Musical%20Flyback/Musical%20Flyback%20RevB.2/fab/MF-RevB.2-CPL.csv) | Placement, in JLCPCB's own rotations |
| [README.txt](Musical%20Flyback/Musical%20Flyback%20RevB.2/fab/README.txt) | Order settings and what to check in the preview |

**Not fitted by JLCPCB:** Q1 and Q2 (IRFP260N), Q3 (IRF9540N) and J2 (Same Sky SJ3-35053A) are soldered by hand. Each board also needs a Phoenix Contact 1757019 plug for the transformer leads (J1, the board header, is fitted by JLCPCB).

Buying the extra parts, per board:

| Part | Where |
|---|---|
| Q1, Q2: Infineon IRFP260NPBF | LCSC C2678 or DigiKey. Avoid look-alikes such as `-JSM` |
| Q3: Infineon IRF9540NPBF | LCSC C2575 or DigiKey |
| J2: Same Sky SJ3-35053A | DigiKey or Mouser (not at LCSC) |
| Transformer plug: Phoenix Contact 1757019 (MSTB 2,5/2-ST-5,08, 12 A) | [DigiKey 277-1011-ND](https://www.digikey.com/en/products/detail/phoenix-contact/1757019/260379). Mates with J1, Phoenix 1755736. Trim J1's pins (4 mm long) to about 1.5 mm: the heatsink is 5 mm below |
| Fan, only if the adapter's average current with music playing is above ~1.0–1.3 A ([why](mechanical/heatsink/README.md#cost-down-study-2026-12-22)): Same Sky CFM-6015V-254-362 (24 V, 60 × 60 × 15 mm), 4 × M4 × 20 pan-head screws. Red to TP2, black to TP4 | Same Sky, DigiKey, Mouser |
| 2 TO-247 and 1 TO-220 insulators (0.635 mm alumina, not Sil-Pad: [why](mechanical/heatsink/README.md#results-in-short)), thermal grease, 3 nylon M3 screws ≈ 16 mm (a shoulder washer under the screw head can't reach the FET tab through the board), 4 nylon M4 standoffs 6 mm | Any supplier |

After mounting the FETs, check with a meter that each tab is open-circuit to the heatsink, and the heatsink open-circuit to ground.

## First power-up

1. Scope U5 pin 11 and set VR3 for about 46 kHz.
2. Check the IR2104 outputs and the switch node at low bus voltage, **before** connecting the transformer.
3. With no audio, TP3 should sit at about 12 V and then follow a test tone smoothly.
4. Check that Q3 and the heatsink stay at a comfortable temperature at idle.
5. Find the VR1 setting where the noise gate opens.
6. Measure the transformer's 40-turn primary with an LCR meter.
7. With the transformer and a spark gap connected, tune VR3 for the strongest arc, starting just below 46 kHz. An arc lowers the transformer's resonance.

## Repository layout

| Path | Contents |
|---|---|
| [Musical Flyback RevB.2](Musical%20Flyback/Musical%20Flyback%20RevB.2) | **The current board.** Open `Musical Flyback RevB.2.kicad_pro` in KiCad 9. RevB with J1 changed to a Phoenix Contact header, so the transformer plug can be bought at DigiKey |
| [Musical Flyback RevB Round](Musical%20Flyback/Musical%20Flyback%20RevB%20Round) | RevB, kept as it was (Kefa 7.62 mm J1, plug only at LCSC) |
| [Musical Flyback RevA](Musical%20Flyback/Musical%20Flyback%20RevA) | First attempt, superseded. Known wiring mistakes, don't build |
| [web-synth](web-synth) | Browser synth for the AKAI MPK mini, used to play the flyback (moved from Claude-Music-Keyboard) |
| [mechanical/stand](mechanical/stand) | 3D-printed stand that holds the board and heatsink upright from the H3/H4 mounting holes ([README](mechanical/stand/README.md)) |
| [mechanical/heatsink](mechanical/heatsink) | Heatsink STEP files, FET losses, thermal model and fit check ([results](mechanical/heatsink/README.md)) |
| [simulation](simulation) | ngspice scripts, models, plots and results ([how to run them](simulation/README.md)) |
| [docs](docs) | Schematic PDF and the images on this page |
| [AGENTS.md](AGENTS.md) | Full engineering record: every decision, issue, fix and open check |

## Background

Started from the [Easy Flyback I](https://franzolielectronics.com/easy-flyback-i/) design by Franzoli Electronics and Marko Bakula's [half-bridge flyback driver](https://markobakula.wordpress.com/about/half-bridge-flyback-driver/).

## Compare notes

This one turns music into something you can see and hear in the air. If you've built a singing arc, a plasma speaker or a Tesla coil that plays music, I'd like to hear how yours went, and questions or ideas about this board are welcome too. [Open an issue](https://github.com/Sensei82013/Musical-Flyback/issues) or message me on [LinkedIn](https://www.linkedin.com/in/tobi-spitz-58b64a1b7/).
