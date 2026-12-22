Musical Flyback RevB.2 (round, 95 mm): JLCPCB order files, made 2026-12-21 by KiCad/projects/Musical Flyback/scripts/fab_round.py

1. Gerbers + drill : MF-RevB.2-gerbers.zip   (upload first, at cart.jlcpcb.com/quote)
2. BOM             : MF-RevB.2-BOM.csv
3. Placement (CPL) : MF-RevB.2-CPL.csv

PCB OPTIONS
  2 layers, 95 x 95 mm, FR-4, 1.6 mm, 1 oz copper, min via hole 0.3 mm, vias tented
  Quantity 5 (JLC minimum). Colour: your choice (green is the default).
  Surface finish: lead-free HASL. Mark on PCB: "Remove mark" (or specify a place).
ASSEMBLY OPTIONS
  Top side only. Quantity 2 (one per stereo channel). Confirm parts placement: yes.
  95 parts on 43 BOM lines. All have an LCSC number.
NOT PLACED BY JLC (leave these out if JLC asks; hand-soldered)
  J2 audio jack, Q1, Q2 (IRFP260N), Q3 (IRF9540N). JP1 is bare solder pads.
CHECK IN JLC'S PLACEMENT PREVIEW
  J6 barrel jack : JLC publishes no footprint for it, so its angle could not be checked. Pins must sit in the 3 slots.
  U2 regulator   : big tab toward the board's top edge, 5 leads toward L1.
  C20, C22, C2, C13, C21, C23, C26 : + side on the board's + mark.  D1-D5 : stripe on the cathode-bar side.
  J1 transformer header (Phoenix 1755736): placed by JLC. Its mating plug, Phoenix 1757019
                 (MSTB 2,5/2-ST-5,08, DigiKey 277-1011-ND), is a loose part: buy one per board from DigiKey.
CHANGED FROM RevB
  J1: Kefa KF2EDGV-7.62-2P (C441364) -> Phoenix Contact 1755736 MSTBVA 2,5/2-G-5,08 (C480503), 5.08 mm pitch,
  so the plug can be bought at DigiKey. Nothing else changed.
