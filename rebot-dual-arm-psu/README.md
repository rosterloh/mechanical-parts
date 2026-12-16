# reBot B601-RS dual-arm power and control on a Vention pedestal

Power and control for two Seeed [reBot Arm B601-RS](https://github.com/Seeed-Projects/reBot-DevArm/tree/main/hardware/reBot_B601_RS)
arms on one Vention pedestal: a Mean Well **RSP-1000-48**, a RobStride power board, two RobStride bleeder
(discharge) modules and a RobStride USB-CAN hub, to be mounted on the pedestal's 45 mm extrusion.

The bimanual rig is recreated as context from the Fusion design "Bimanual_reBot_Vention_Rig". The box (first
revision) holds the PSU upright on the column, terminals down, with the boards on two decks over its outer face.

![ISO view](out/rebot-dual-arm-psu.png)

## Bill of materials

Printed (PETG), STLs in `out/` (STEPs alongside, in assembly position):

| Qty | Part |
|-----|------|
| 1 | `rebot-dual-arm-psu-hood.stl`: holds the PSU's terminal end; mains compartment with the IEC inlet |
| 1 | `rebot-dual-arm-psu-mains-cover.stl`: the compartment's front and roof |
| 1 | `rebot-dual-arm-psu-cap.stl`: holds the PSU's fan end; intake slots |
| 1 | `rebot-dual-arm-psu-deck-lower.stl`: power board; covers the PSU's terminals |
| 1 | `rebot-dual-arm-psu-deck-upper.stl`: Pi 5, both bleeders, USB-CAN hub |

Hardware:

| Qty | Item |
|-----|------|
| 4 | M8 x 16 button head + Vention M8 drop-in T-nut (hood and cap to the post; 7 mm walls) |
| 3 | M4 x 10 countersunk (PSU underside: 3 mm into it, Mean Well's max 4) |
| 2 | M4 x 8 countersunk (PSU sides at the terminal end: 3.8 mm in, max 6) |
| 2 | M4 screw, nut and washers for the IEC inlet's flange (3.2 mm floor plus the flange) |
| 8 | M3 x 10 countersunk, self-tapping into printed pilots (4 cover to hood, 2 lower deck to hood lugs, 2 upper deck to cap) |
| 8 | M3 x 8 pan head, self-tapping (power board and CAN hub onto their standoffs) |
| 8 | M2 x 6 pan head, self-tapping (bleeders; RobStride specify M2) |
| 4 | M2.5 x 6, or the PoE HAT kit's standoffs, into the Pi's standoffs |
| 6 | M5 x 10 + M5 drop-in T-nut for the 45 mm slot (resistors) |

Electrics, as decided:

| Qty | Item |
|-----|------|
| 1 | Mean Well RSP-1000-48 (48 V, 21 A) |
| 1 | RobStride power board (V1.2/V1.3 pinout) |
| 2 | RobStride discharge (bleeder) module, DIP switch on "1" (48 V) |
| 1 | RobStride USB-CAN hub |
| 3 | RXLG 200W10RJ braking resistor, 10 Ω 200 W (uxcell): 165 x 60 x 30 mm aluminium body, 5.5 mm end slots, 300 mm leads with ring terminals (465 mm overall). One on the power board's PRE/DIS_R, one per bleeder |
| 6 | M5 screw + M5 drop-in T-nut for the pedestal's 45 mm slot (resistor fixings) |
| 1 | Raspberry Pi 5 with Waveshare PoE HAT (F), fed PoE+ (802.3at) over its Ethernet cable |
| 1 | IEC inlet with switch (as in `rebot-psu-covers`) |

The rig as modelled:

| Qty | Item |
|-----|------|
| 1 | Vention pedestal, assembly 130890 v21 (its single demo arm and robot plate left out) |
| 2 | reBot Arm B601-RS, 400 mm apart |
| 2 | 30x60 slot 8 extrusion, 630 mm, across the top of the column (stand-ins in the Fusion rig) |
| 4 | 40 mm corner bracket, rails to column (stand-ins in the Fusion rig) |

## Printing

PETG, 0.4 mm nozzle, 0.2 mm layers, no supports. The STLs are in print position on z=0; don't let the slicer
re-orient them.

- Hood: on its floor (the IEC opening on the bed), open side up. The deck lugs overhang 8 mm.
- Mains cover: on its front face, roof standing up.
- Cap: on its top (the intake slots on the bed).
- Decks: on their back face, standoffs and edge ribs up.

No elephant's-foot chamfers yet; the fits that matter (PSU in the hood and cap) have 1 mm per side.

## Assembly

Mains wiring must be done by someone qualified, with the PSU unplugged. Order matters: the M8s are reached through
the hood's open front and the cap's open front, before the covers go on.

1. On the bench: fit the IEC inlet in the hood floor (2 x M4 through its flange) and wire it to the PSU's terminal
   block (L, N, and earth to FG) from below.
2. Still on the bench: the hood onto the PSU's terminal end, the cap onto its fan end, and screw the three together:
   2 x M4 x 10 through the hood's back wall and 1 through the cap's, into the PSU's underside, and 2 x M4 x 8 through
   the hood's sides. **Screws: no more than 4 mm into the underside and 6 mm into the sides.**
3. Drop two M8 T-nuts into each slot of the column's outer post face, offer the unit up (hood floor at z 252, clear of
   the base gussets) and bolt it with 4 x M8: the hood's through the open front of the mains compartment, the cap's
   through its open front above the fans.
4. Close the mains compartment: mains cover on, 4 x M3.
5. Boards onto the decks: the power board on the lower deck (XT60 down, XT30s up), the Pi, the bleeders (DIP switch
   on 1) and the CAN hub on the upper.
6. DC: PSU studs through the lower deck's window to the power board's XT60. Upper deck on (2 x M3 into the cap),
   then the lower deck (2 x M3 into the hood lugs; it stands on the mains cover's roof).
7. Resistors on the +X post (M5 into T-nuts), leads extended to PRE/DIS_R and to each bleeder's R+/R-.
8. Before the first power-up: set the power board's max voltage to 48 V over CAN (see Electrical).

## Design notes

### Electrical (decided 2026-12-14; not yet tested)

Sources: RobStride's Discharge Module User Manual V1.0 and Power Supply Board User Manual V1.3 (2025-12-26) from
[RobStride/Product_Information](https://github.com/RobStride/Product_Information), and Mean Well's RSP-1000 datasheet
(2024-12-23).

Power path: **mains → IEC inlet → RSP-1000 → power board XT60 → one XT30 branch per arm → bleeder (tapped on the
arm side) → arm**. Each arm also gets one CAN port from the USB-CAN hub; the hub's USB goes to the Pi.

- The bleeder is a shunt, not in series: B+/B- tap the bus, R+/R- drive its external resistor (RobStride:
  3 Ω/500 W to 10 Ω/200 W). In 48 V mode it starts at 64 ±0.5 V and stops at 59 ±0.5 V, fixed.
- The RSP-1000-48's over-voltage protection trips anywhere from 56.6 to 66.2 V and latches until mains is cycled, so
  a 64 V bleeder alone can let regenerated energy trip the PSU (or hold its output at 64 V). The power board's own
  discharge (through the PRE/DIS_R resistor, which is also its pre-charge resistor) starts at *max voltage + 6 V* and
  stops at *+ 2 V*, max voltage set over CAN (default 64/60 V). **Set max voltage to 48 V: bleeding then starts at 54 V,
  below the PSU's lowest trip point.** This is the primary clamp.
- The bleeders sit on the arm side of each branch because the power board's e-stop opens the branches (about 5 µs):
  an arm still moving is then cut off from the board's discharge, and its bleeder is the 64 V backstop. Wiring a
  bleeder between the PSU and the board would leave exactly that case unclamped.
- Why keep the power board rather than PSU → bleeder → arm: e-stop on the branches, pre-charge into the arms'
  capacitors, per-branch over-current (20 A rated, 40 A peak) and CAN telemetry; and it closes the 56.6–64 V gap above.
- Power board limits: input 20–65 V (above 65 V is a latched fault), 24 V output off below 30 V input, 5 V output 2 A
  (too little for a Pi 5), 12 V fan connector, e-stop input EM_NO normally open by default.
- With 10 Ω resistors the peaks are about 5.4 A / 290 W (board, at 54 V) and 6.4 A / 410 W (bleeder, at 64 V), above
  the 200 W rating but only for regeneration bursts; within RobStride's recommended ranges.
- Pi 5: PoE+ through the Waveshare PoE HAT (F) (Pi 5 only, 5 V up to 4.5 A, own fan, 56.5 x 70 mm). Without USB-C PD
  negotiation the Pi 5 limits USB to 3 A total; set `PSU_MAX_CURRENT=5000` in its EEPROM config.

### Placement (decided 2026-12-14)

- One box on the outer -X face of the column's outer post (both sides are equivalent), fixed by a plate with M8 drop-in
  T-nuts in the post's 45 mm slots. The column is adjusted between tasks and fixed in use, so the cables to the arms
  need one loop for its travel, nothing that flexes during use.
- RSP-1000 upright, **terminals down**: AC and DC terminals are at the same end, and mains should come in from below
  and DC leave upwards. The IEC inlet sits in a bottom hood beside the terminal block (short mains run), the fans are
  at the top (intake) and the exhaust leaves through the bottom hood (Mean Well's airflow runs fans to terminals).
- The boards and the Pi sit on two decks on the PSU's outer face, inside its 127 mm width: from the bottom the power
  board (z 350-440, right above the 48 V studs), the Pi (455-511), the bleeders (520-553) and the CAN hub (560-625).
  Arm power and CAN leave from the top.

### Box

- Hood and cap hold the PSU's ends (45 mm over each) on 7 mm back walls, which also space it off the post. Each bolts
  to the post's two slots (y +-22.5) with M8s. The PSU is screwed in through its underside M4s (2 in the hood, 1 in
  the cap) and the two side M4s at its terminal end; the side pair near the fan end is not used until its position
  is measured (datasheet 7.8 mm from the end, model 17.3 mm).
- The PSU's thickness (41 mm) leaves no room for the inlet's 40 mm screw pitch, so below the PSU the hood reaches out
  to x -160 under the decks: a 60 mm deep mains compartment, the inlet in its floor, L/N/earth up into the terminal
  block from below (Mean Well's terminal end is open). Its front and roof are a separate cover so the M8s and the
  inlet stay reachable; the cover is screwed (tool to open) and its slots, like all the vents, are 3 mm.
- Airflow: the fans (top) draw through the cap's top and side slots; the exhaust leaves the terminal end into the
  mains compartment and out through its side and cover slots.
- Decks: 5 mm plates lying on the PSU's outer face (0.5 mm off), each screwed at one end (the lower deck to two hood
  lugs, the upper to two cap posts) and butted at z 450. They carry the boards on 8 mm standoffs with self-tapping
  pilots, and 5 x 8 mm edge ribs stiffen the free ends. The lower deck covers the PSU's terminal strip: the mains
  terminal block is under solid plastic, the 48 V studs under a 45 x 18 mm window for the DC cables.
- The decks have no lid yet (open-frame boards), and there is no EM_NO opening: both undecided.
- The three 200 W resistors are aluminium-cased and made to be bolted to metal, so they go on the extrusion (as heat
  sink), not in the printed box (PETG softens near 80 °C). All three are on the other outer post (+X), upright: two on
  its +X face, on the slot at y -22.5, z 260-425 and 440-605, and one on its +Y face, z 255-420. The base gussets
  cover the post faces below z 250 and the column clamps the +Y face above z 432, which is why they don't all fit on
  one face. Each bolts through its two end slots with M5 screws into drop-in T-nuts, which slide to whatever slot
  pitch the resistor has. Envelope check against the pedestal: clear (layout study).
- Resistor data (RXLG 200 W, from the uxcell listing and generic RXLG tables): 165 x 60 x 30 mm body (uxcell 164),
  slots 5.5 mm wide (uxcell 8 x 6 mm), slot pitch 140, 145 or 147 mm depending on maker, 300 mm leads, about 450 g.
  The leads reach round the column to the box only with extensions: they end in ring terminals, so they join the
  board and bleeder screw terminals through extension wires, not directly.

### Rig model

- Frame: Z up, the floor (caster bottoms) at z 0, origin under the column centre; arms along X at x -200 and +200,
  their bases on the rails' top at z 941. The Fusion rig is Y up; `FRAME` maps it (x - 1413.3, -z - 748.8,
  y + 226.8).
- The arms are one STEP of the rig's `reBot_B601_RS_v1.0_20260625` component, exported from Fusion (370 solids) and
  placed twice with the occurrence transforms copied from the rig. Fusion's occurrence bounding box reaches 14.6 mm
  past the arm; its display meshes don't, and match the import, so `check.py` uses the mesh extents.
- The pedestal STEP is Vention's, unmodified; it carries a demo arm and an ST-RB-100-0180 plate that are hidden in the
  rig, and the generator removes them by name (`PEDESTAL_ARM`, names as SolidCraft 0.64 imports them).
- The rails and corner brackets are Fusion stand-ins, rebuilt exactly: 30x60 with six slot-8 grooves (8 neck, 2.2 lip,
  13 cavity, 8 deep) and two Ø6.8 bores; brackets are 40 mm L angles 6 mm thick. Volumes match Fusion's.
- Pedestal extrusion slots, read from its model: 17 mm chamfered mouth 2.4 deep, 8 mm neck, 2.8 mm lip, 20 mm cavity
  12.8 deep (M8 drop-in T-nuts).
- RSP-1000 (Case 952B datasheet): airflow from the fans to the terminal end, so the terminal end exhausts. M4 fixings:
  3 underneath (4 mm max into the case) and 3 each side (6 mm max).

## Status

First revision of the box, **not printed or fitted**. `check.py` verifies:
- the rig: pedestal, arms, rails and brackets where the Fusion rig has them, the demo arm gone, no clashes;
- every cut and join on the printed parts by volume, and the STLs on the bed at their print heights;
- that the printed parts, the PSU, the Pi envelope and the resistors clash with nothing (PSU model, boards, pedestal);
- with pins: the M4s line up with the PSU's holes, the M8s with the post's slots, every board hole with its standoff
  pilot and every M3 with its pilot;
- that the boards and the Pi envelope don't overlap and stay inside the decks' edge ribs.

Open:

- Resistor body and slot pitch from listings, not measured: check the received parts against 165 x 60 x 30 mm.
- Whether EM_NO gets a panel connector for the e-stop remote (`protective-stop-remote`), and a lid over the decks.
- Cable routing (arm power and CAN out of the top, the PoE cable to the Pi, the resistor leads round the column) is
  not modelled; nor are the IEC inlet's back and the mains wiring in the compartment.
- The PoE HAT (F) stack height: an 85 x 56 x 35 mm envelope until its 3D file is in `units/`.
- The RSP-1000's side M4 pair near the fan end: the datasheet puts it 7.8 mm from the end, Mean Well's 2013 model
  17.3 mm. To be measured on the real unit before anything is fixed to it.
- A full build imports the 42 MB arm STEP twice (about 3 minutes each run).
- Mechanical design only. Mains insulation, touch protection, protective earth (PSU FG and the extrusion), strain
  relief, fusing and material fire ratings must be resolved on the real assembly before it is powered.

## Files

| Path | What |
|------|------|
| `rebot_dual_arm_psu.py` | Generator: transforms and dimensions are named constants at the top |
| `check.py` | Placement and stand-in checks against the Fusion rig; must pass (`mise run check rebot-dual-arm-psu`) |
| `units/vention-130890.step` | Vention assembly 130890 v21, unmodified; Vention's |
| `units/rebot-b601-rs.step` | reBot B601-RS arm, exported from the Fusion rig; Seeed's design (CERN-OHL-W-2.0, see `units/LICENSE-Seeed`) |
| `units/rsp-1000.stp` | Mean Well `RSP-1000..stp` (2013), unmodified; Mean Well's |
| `units/robstride-*.step` | RobStride power board, bleeder (discharge module) and USB-CAN hub, unmodified; RobStride's |
| `out/` | STL (print position) and STEP (assembly position) of each printed part, the build, and this README's render |

The STEPs in `units/` are in Git LFS.
