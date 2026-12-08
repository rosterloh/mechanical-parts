# Framework Laptop 13 mainboard desk case

A desk case that runs a bare **Framework Laptop 13 mainboard (Intel 11th–13th gen)** as a small standalone computer. It's
the [Framework Industrial Mainboard Case](https://www.printables.com/model/1049890-framework-industrial-mainboard-case)
from Printables, unchanged, plus four feet. The feet lift it 7 mm off the desk so the fan can draw air through the
bottom vents. The Printables model is itself a remix of
[Framework's printable case](https://github.com/FrameworkComputer/Framework-Laptop-13/tree/main/Mainboard/Printable%20Case).
The mainboard and four Expansion Cards from Framework's CAD sit in the model as context, and `check.py` tests the fit
against them.

![ISO view](out/framework-mainboard-case.png)

**The case STEP is not in git.** Download `Improved_Case v5.step` from the Printables page and save it as
`units/improved-case-v5.step` before building. The generator stops with a message if the file is missing.

## Bill of materials

| Qty | Item |
|-----|------|
| 1 each | `out/framework-mainboard-case-{bottom-l,bottom-r,top-l,top-main,top-r}.stl` printed (STEPs alongside) |
| 4 | `out/framework-mainboard-case-foot.stl` printed |
| 5 | Mainboard screw: M1.6 x 1.5 mm, T5, Ø5.5 head (Framework's fastener) |
| 0–3 | M2 x 3 mm, T5, Ø4.5 head, if the Audio Board or the Wi-Fi card is fitted |
| | Glue for the feet: CA, or thin double-sided foam tape |

The screw list comes from Framework's case README. The bottom covers have five Ø1.4 pilot bores where the board's
screw holes land, which suits M1.6 screws, but nobody has screwed a board in yet.

## Printing

PETG: the board's exhaust heats the case. Each cover prints outer face down: the bottoms the way they are assembled,
the tops turned over. The STLs are already in print position on z=0, so don't let the slicer auto-orient them. The
largest piece is 165 x 130 mm, so every piece fits a Core One bed.

No supports are needed. The only downward faces off the bed are the 45° edge chamfers and flat bridges of 7.4 mm at
most (vent skins and the bottom lap joint). Feet: TPU for grip, or PETG, desk face down (that face has the chamfer).
Designed for a 0.4 mm nozzle and 0.2 mm layers. Nothing has been printed yet.

## Assembly

1. Fit memory and the SSD to the mainboard.
2. Lay the two bottom halves together at the lap joint, set the mainboard on its five bosses and screw it down.
3. Push the Expansion Cards into the bays at the ends: the bumps in the bay walls click into each card's side
   grooves.
4. Press the three top pieces on: their snap pegs click into the pockets in the bottom covers.
5. Glue a foot under each corner, its edge 5 mm in from both sides of the case.
6. Power it from any USB-C PD charger and press the power button on the top right piece.

## Design notes

- **Remix rather than Framework's original.** The remix swaps the round-hole vents for diagonal slots, adds ribs
  to the top and replaces Framework's 10 loose connect pins with snap pegs printed on the top covers. Framework's
  `connect_pin` doesn't fit: placed in the remix, each pin lies wholly inside a peg.
- **Frame.** Z up, case lying flat: bottom outer face at z 0, top outer face at z 20.5, centred in x and y. The case
  STEP and Framework's laptop CAD share one frame (Y up), and `STEP_MATRIX` turns both into this one.
- **The covers aren't modified.** They fail SMLib's check as imported (B-spline edges with repeated control points,
  which `body.repair` doesn't fix), so the kernel refuses any boolean on them. Turning that check off only lasts for
  the session, so a saved design would fail on reopening. So nothing cuts or joins the covers, and `check.py` tests
  them as meshes.
- **Feet glued flat.** Feet printed onto a bottom cover would sit on its bed face, so the whole floor would need
  supports. That leaves separate Ø20 x 7 pucks, glued under the corners where the floor is flat (`check.py` ray casts
  each footprint). 7 mm because the blower draws air through both faces.
- **Mainboard placement.** `trim.py` takes the PCB outline and holes from the top view of Framework's drawing
  `FW_MAIN_PCB_GENERIC_2`. The five bosses with Ø1.4 bores each land on a screw hole or edge notch to 0.00 mm, and the
  two Ø2.5 locating pins on the board's Ø2.6 holes (one of those holes is slightly oblong, so 0.15 mm). Each boss is
  a Ø4 spigot standing 1.0 above a shoulder at z 6.1, so the 1.0 mm PCB sits at z 6.1–7.1, flush with the spigots for
  the screw heads.
- **What stands in for the board.** The PCB itself; its height limits as envelopes (3.0 above everywhere, 1.0 below
  over the drawing's H=1.0 area); the blower (R32.6, 1.1 below the PCB to 4.2 above); and the fin stack with its heat
  pipe run (6.8 tall), out to 6.7 past the board's +y edge. The fins' outer tabs have two 3.6 mm notches, and the
  case's posts at x -68 and -45 sit in them.
- **Expansion Cards.** Framework's retail card shells come from the laptop CAD in place and land in the case's bays.
  Their sides are modelled flat, but the cards have a groove along each side (Framework's printable card: 0.81 deep,
  3.1–4.25 above the base) that the bay walls' latch bumps ride in. So the fit is checked against boxes of the
  same size with that groove cut, and the bumps stay at least 0.14 mm inside it.
- **What the fit check allows.** Three places, each with a check of its own:
  - the power button plunger, whose tip is 0.2 mm above the 0.6 mm switch (sheet 1 item 11), 0.12 mm off its centre;
  - a block on the top cover over the detect switch (item 3, 1.2 tall) and its lever's zone, 0.42 mm above the
    switch (it guards the switch rather than pressing it). Its -x edge, just beside the switch, comes down to 2.04
    above the PCB, where the drawing allows 3.0 tall parts. Framework's case has the same block, so that is trusted,
    not proven;
  - a 0.1 mm preload at the seam: BottomL's ledge under the board's +y edge is at z 6.2, BottomR's and the shoulders
    at 6.1. Framework's case has the same step.
- **Openings.** The +y wall in front of the fins is 80 % open (rays from the fin tabs), and each card's port face is
  clear over 8 x 2.4 mm round its centre.
- **Standalone use.** 11th–13th gen Intel boards carry their own RTC coin cell, so the board keeps its settings and
  memory training without a battery (Framework's Mainboard README).
- **Licences.** Framework's case, mainboard drawings and laptop CAD are CC BY 4.0, © Framework Computer Inc
  (`units/LICENSE-Framework`). Their power button design is by Chris Partridge and the logo button by JimmyJammy.
  The remix's licence hasn't been checked (Printables refused automated access), so its STEP and everything this part
  makes from it (`out/*.stl`, `out/*.step`) stay out of git. Only the render is committed.

## Status

Built and checked (`check.py` passes). Not printed, and not fitted to a real board.

Known issues:

- The board is a stand-in: Framework publishes it only as 2D drawings. The envelopes are the drawing's height limits,
  not measured parts, and the heights in the thermal module are read from one section view (`FINS_H` especially).
  The heat pipe's run to the cold plate is only covered by the 3.0 envelope.
- The detect switch looks like the chassis-intrusion switch. Whether a standalone board wants it held down isn't
  known. The case leaves it free.
- The cards' latch notch (at one end of each groove) isn't modelled, and neither are the USB-C plugs.
- Not confirmed how the two bottom halves hold together beyond the lap joint and the mainboard screwed across
  them. There are "C" slots at the seam's edges that may take a key the remix ships separately.
- If you download a different version of the remix, `check.py` fails on its pinned volumes. That's on purpose:
  re-run the checks, then update `STEP_VOLUMES`.
- This part only builds where the case STEP has been downloaded, so `mise run check` without arguments fails on a
  fresh checkout until it is.

## Files

| Path | What |
|------|------|
| `framework_mainboard_case.py` | Generator: imports the case and the cards, builds the feet and the board stand-in; every dimension is a named constant at the top |
| `check.py` | Imported volumes, fit of the board and cards, openings, feet, print position and bed fit; must pass (`mise run check framework-mainboard-case`) |
| `trim.py` | Makes `units/mainboard-outline.dxf` and `units/expansion-cards.step` from Framework's `Mainboard/2D/fw_main_pcb_generic_2_w_fan_2.dxf` and `Framework Laptop 13 CAD.stp` |
| `units/improved-case-v5.step` | The remix STEP: downloaded by hand, gitignored |
| `units/mainboard-outline.dxf`, `units/expansion-cards.step` | From Framework's CAD (CC BY 4.0, `units/LICENSE-Framework`) |
| `out/` | STL and STEP to print (gitignored) and this README's render |
