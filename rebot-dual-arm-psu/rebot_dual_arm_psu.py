# reBot B601-RS dual-arm power and control, on a Vention pedestal. Stage 1: the bimanual rig as context (the pedestal,
# two arms on two 30x60 rails, four corner brackets), recreated from the Fusion design "Bimanual_reBot_Vention_Rig".
# Design notes and status: README.md
# usage: python3 rebot_dual_arm_psu.py [outdir]
#   then: solidcraft-cli run <outdir>/rebot-dual-arm-psu.json --save <outdir>/rebot-dual-arm-psu.solidcraft
#
# Frame: Z up, floor (caster bottoms) at z 0, origin under the centre of the pedestal column; arms side by side along
# X, the column 180 wide in X. Fusion's rig is Y up; FRAME maps its coordinates into this one.
import json
import os
import sys
from pathlib import Path

NAME = "rebot-dual-arm-psu"  # every output file is named after the part
HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = os.path.join(HERE, "units")
PEDESTAL_STEP = os.path.join(UNITS, "vention-130890.step")  # Vention assembly 130890 v21, unmodified
ARM_STEP = os.path.join(UNITS, "rebot-b601-rs.step")
PSU_STEP = os.path.join(
    UNITS, "rsp-1000.stp"
)  # Mean Well RSP-1000..stp (2013), unmodified  # exported from the rig's reBot_B601_RS_v1.0_20260625

# Fusion (x, y, z), y up -> ours (x - 1413.3, -z - 748.8, y + 226.8): column centre at x 1413.3, z -748.8; floor y -226.8
FRAME = [1, 0, 0, -1413.3, 0, 0, -1, -748.8, 0, 1, 0, 226.8]
# Fusion occurrence transforms (rows of R, then t), copied from the rig
ARMS = {
    "Arm1": [0, 0, 1, 1213.3, 0, 1, 0, 714.2, -1, 0, 0, -748.8],
    "Arm2": [0, 0, 1, 1613.3, 0, 1, 0, 714.2, -1, 0, 0, -748.8],
}
RAILS = {  # 30x60 stand-in, 630 long; local x along it, y the 60 side (up), z the 30 side
    "Rail1": [1, 0, 0, 1413.3, 0, 1, 0, 684.2, 0, 0, 1, -703.8],
    "Rail2": [1, 0, 0, 1413.3, 0, 1, 0, 684.2, 0, 0, 1, -793.8],
}
BRACKETS = {  # 40x40x40 L stand-in, 6 thick; local corner at the origin, legs along -x and -y
    "Bracket1": [1, 0, 0, 1323.3, 0, 1, 0, 654.2, 0, 0, 1, -703.8],
    "Bracket2": [-1, 0, 0, 1503.3, 0, 1, 0, 654.2, 0, 0, -1, -703.8],
    "Bracket3": [1, 0, 0, 1323.3, 0, 1, 0, 654.2, 0, 0, 1, -793.8],
    "Bracket4": [-1, 0, 0, 1503.3, 0, 1, 0, 654.2, 0, 0, -1, -793.8],
}
RAIL_L, RAIL_H, RAIL_W = 630.0, 60.0, 30.0
SLOT_NECK, SLOT_LIP, SLOT_CAVITY, SLOT_DEPTH = 8.0, 2.2, 13.0, 8.0  # slot 8: neck, lip, cavity width, face to floor
RAIL_BORE_D = 6.8  # one per 30x30 cell
BRACKET, BRACKET_T = 40.0, 6.0
# --- the box: on the -X face of the column's -X outer post (layout and its reasons: README "Placement")
POST_FACE = -90.0  # outer face of the -X post (the column's outer posts are 45 x 90)
SLOTS_Y = (-22.5, 22.5)  # that face's two 45 mm slots
WALL, BACK = 3.2, 7.0  # back wall: PSU underside to the post; M4 x 10 countersunk then reach 3 mm in (max 4)
SIDE_GAP, DECK_GAP = 1.0, 0.5
PSU_W, PSU_L, PSU_H = 127.0, 295.0, 41.0
PSU_END = 327.0  # terminal end, down: mains in from below, DC out at the top
PSU_X0 = POST_FACE - BACK  # PSU underside
FRONT = PSU_X0 - PSU_H - DECK_GAP  # deck back face; the hood's and cap's front edges
IW = PSU_W / 2 + SIDE_GAP
OW = IW + WALL
OVERLAP = 45.0  # hood and cap over the PSU's ends
HOOD_Z0, HOOD_Z1 = 252.0, PSU_END + OVERLAP  # hood bottom clear of the base gussets (z <= 250)
CAP_Z0, CAP_Z1 = PSU_END + PSU_L - OVERLAP, 647.0
# Mean Well model: case x 176.54..303.54, y 52.25 (fans)..347.25 (terminals), z 1 (underside)..42
PSU_M = [0, 0, -1, PSU_X0 + 1, 1, 0, 0, -240.04, 0, -1, 0, PSU_END + 347.25]
PSU_UNDER = [(195.04, 326.25), (285.04, 326.25), (244.54, 86.75)]  # M4 L=4, model (x, y) on z 1
PSU_SIDE = (341.25, 21.5)  # M4 L=6 near the terminal end, model (y, z) on both x faces
BORE_D, HEAD_D = 4.5, 8.9  # M4 countersunk, 90 deg
M8_D, M8_Z = 8.5, {"Hood": 300.0, "Cap": 634.0}  # into drop-in T-nuts; heads inside, reached from the open front
IEC_BODY_W, IEC_BODY_H, IEC_FIT = 27.2, 47.0, 0.3  # as rebot-psu-covers: the same inlet, here in the hood floor
IEC_SCREW_PITCH, IEC_SCREW_D = 40.0, 4.5
HOOD_FRONT = -160.0  # below the PSU the hood reaches out under the deck: the inlet's 40 mm screw pitch fits
IEC_C = ((PSU_X0 + HOOD_FRONT + WALL) / 2, -25.0)  # under the AC terminal block (model x 184..225)
VENT, VENT_PITCH = 3.0, 6.0
HOOD_VENTS = range(262, 320, 6)  # side slots, z of each bottom edge: below the PSU, the exhaust end
CAP_SIDE_VENTS = (627, 633)  # above the fans (the intake end)
CAP_TOP_VENTS = (-105, -111, -117, -123, -129)  # x centres of the slots in the cap's top
VENT_X = (-128.0, -102.0)
POST, POST_Y = 8.0, 59.0  # deck screw posts in the hood's and cap's front corners
DECK_SCREWS = {"Cap": (635.0,)}
LUG = (335.0, 365.0, 12.0, 8.0, 350.0)
COVER_SCREWS = (
    270.0,
    310.0,
)  # mains cover into the hood's front posts  # hood lugs for the lower deck: z0, z1, depth, width, screw z
M3_BORE, M3_HEAD, M3_PILOT, POST_PILOT = 3.4, 6.5, 2.5, 7.0
# --- decks: on the PSU's outer face, boards on standoffs
DECK_T, STANDOFF, DECK_SPLIT, DECK_JOINT = 5.0, 8.0, 450.0, 0.5
DECK_OUT = FRONT - DECK_T
PCB = DECK_OUT - STANDOFF  # board undersides
RIB_W = 5.0  # edge ribs along both long sides, as tall as the standoffs
DC_WINDOW = (5.0, 50.0, PSU_END, 345.0)  # y0, y1, z0, z1: over the 48 V studs (model x 250..285)
BOARDS = {  # STEP, matrix (local z -> -x), mounting holes (local x, y), local z of the PCB underside, boss, pilot
    "PowerBoard": (
        "robstride-power-board.step",
        [0, 0, -1, PCB - 1.603, 0, 1, 0, -55, 1, 0, 0, 350],
        [(5, 5), (85, 5), (5, 105), (85, 105)],
        -1.603,
        7.0,
        M3_PILOT,
    ),
    "CanHub": (
        "robstride-can-hub.step",
        [0, 0, -1, PCB, 0, 1, 0, -27.5, 1, 0, 0, 560],
        [(4, 6), (4, 49), (61, 6), (61, 49)],
        0,
        7.0,
        M3_PILOT,
    ),
    "BleederA": (
        "robstride-bleeder.step",
        [0, 0, -1, PCB, -1, 0, 0, 60, 0, 1, 0, 520],
        [(11, 2.79), (11, 30.21), (48.51, 2.79), (48.51, 30.21)],
        0,
        5.0,
        1.6,
    ),
    "BleederB": (
        "robstride-bleeder.step",
        [0, 0, -1, PCB, -1, 0, 0, -6, 0, 1, 0, 520],
        [(11, 2.79), (11, 30.21), (48.51, 2.79), (48.51, 30.21)],
        0,
        5.0,
        1.6,
    ),
}
PI = (85.0, 56.0, 35.0, 455.0)  # Pi 5 + PoE HAT (F) envelope (y, z, depth), bottom z; holes 58 x 49, 3.5 in
PI_HOLES = [(-42.5 + a, PI[3] + b) for a in (3.5, 61.5) for b in (3.5, 52.5)]
PI_BOSS, PI_PILOT = 6.0, 2.1
# RXLG 200 W bodies on the +X post (listing sizes, README): (x0, x1, y0, y1, z0, z1)
RESISTORS = {
    "ResistorA": (90, 120, -52.5, 7.5, 260, 425),
    "ResistorB": (90, 120, -52.5, 7.5, 440, 605),
    "ResistorC": (37.5, 97.5, 45, 75, 255, 420),
}
PRINTED = ["Hood", "MainsCover", "Cap", "DeckLower", "DeckUpper"]
# the pedestal STEP also holds Vention's single-arm demo (a small generic arm and its ST-RB-100-0180 plate), hidden in
# the rig; names as SolidCraft 0.64 imports them
PEDESTAL_ARM = [
    "Cut-Extrude3",
    "Fillet7",
    "Fillet14",
    "Fillet17",
    "Link_3_SmallGeneric__2",
    "Fillet17 (2)",
    "Fillet19",
    "Fillet22",
    "Fillet23",
    "Fillet5 (2)",
    "Fillet22 (2)",
    "Split3[2] (2)",
    "Split3[3]",
    "Split3[4]",
    "Fillet23 (2)",
    "Link_4_SmallGeneric__2",
    "Fillet25",
    "Link_4_SmallGeneric__2 (Pedestal:1/0:1/Link_4_SmallGeneric__2 (2))",
    "Fillet25 (Pedestal:1/0:1/Link_4_SmallGeneric__2 (2))",
]


def compose(a, b):
    """3x4 row-major a·b (b applied first)."""
    out = []
    for r in range(3):
        row = a[4 * r : 4 * r + 4]
        out += [sum(row[k] * b[4 * k + c] for k in range(3)) for c in range(3)]
        out.append(sum(row[k] * b[4 * k + 3] for k in range(3)) + row[3])
    return out


def apply(m, p, w=1):
    return [sum(m[4 * r + k] * p[k] for k in range(3)) + w * m[4 * r + 3] for r in range(3)]


def mapped_box(m, lo, hi):
    """World box of a local box under m. shortcut: m must be an axis permutation (all of the rig's are)."""
    a, b = apply(m, lo), apply(m, hi)
    return [min(a[i], b[i]) for i in range(3)], [max(a[i], b[i]) for i in range(3)]


def world_holes(m, holes, z):
    return [apply(m, [x, y, z]) for x, y in holes]


def deck_bosses():
    """(deck, y, z, boss d, pilot d) for every standoff."""
    out = []
    for _, m, holes, z, boss, pilot in BOARDS.values():
        for _, y, zz in world_holes(m, holes, z):
            out.append(("DeckLower" if zz < DECK_SPLIT else "DeckUpper", y, zz, boss, pilot))
    out += [("DeckLower" if z < DECK_SPLIT else "DeckUpper", y, z, PI_BOSS, PI_PILOT) for y, z in PI_HOLES]
    return out


def build(d):
    """Command script for solidcraft-cli, and the index where each checked stage ends."""
    cmds, marks = [], {}

    def mark(stage):
        marks[stage] = len(cmds)

    def wbox(name, lo, hi, **kw):
        size = [hi[i] - lo[i] for i in range(3)]
        p = {"length": size[0], "width": size[1], "height": size[2], "corner": list(lo), "body_name": name, **kw}
        cmds.append({"command": "solid.box", "params": p})

    def box(name, m, lo, hi, **kw):
        wbox(name, *mapped_box(m, lo, hi), **kw)

    def cut(target, m, lo, hi):
        box("cut", m, lo, hi, operation="cut", targets=[target])

    def wcut(target, lo, hi):
        wbox("cut", lo, hi, operation="cut", targets=[target])

    def cyl(target, d, base, axis, h, op):
        p = {"radius": d / 2, "height": h, "base": list(base), "axis": list(axis), "operation": op, "targets": [target]}
        cmds.append({"command": "solid.cylinder", "params": p})

    def countersink(target, pos, depth, bore, head):
        p = {"position": list(pos), "diameter": bore, "depth": depth, "type": "countersink"}
        p |= {"cs_diameter": head, "cs_angle": 90, "targets": [target]}
        cmds.append({"command": "solid.hole", "params": p})

    # --- printed parts first: their volume checks then need no STEP import
    wbox("Hood", (HOOD_FRONT + WALL, -OW, HOOD_Z0), (POST_FACE, OW, PSU_END))  # mains compartment under the PSU
    wbox("Hood", (FRONT, -OW, PSU_END), (POST_FACE, OW, HOOD_Z1), operation="join", targets=["Hood"])
    wcut("Hood", (HOOD_FRONT - 1, -IW, HOOD_Z0 + WALL), (PSU_X0, IW, HOOD_Z1 + 1))  # open front: the cover closes it
    for s in (-1, 1):
        y0, y1 = sorted((s * (POST_Y - POST / 2), s * IW))  # cover screw posts in the compartment's front corners
        x0 = HOOD_FRONT + WALL
        wbox("Hood", (x0, y0, HOOD_Z0 + WALL), (x0 + POST, y1, PSU_END - WALL), operation="join", targets=["Hood"])
        y0, y1 = sorted((s * OW, s * (OW + LUG[3])))  # lugs the lower deck screws to
        wbox("Hood", (FRONT, y0, LUG[0]), (FRONT + LUG[2], y1, LUG[1]), operation="join", targets=["Hood"])
    # mains cover: the compartment's front and roof; the lower deck stands on the roof
    wbox("MainsCover", (HOOD_FRONT, -OW, HOOD_Z0), (HOOD_FRONT + WALL, OW, PSU_END))
    wbox(
        "MainsCover",
        (HOOD_FRONT + WALL, -IW, PSU_END - WALL),
        (FRONT - 1, IW, PSU_END),
        operation="join",
        targets=["MainsCover"],
    )
    wbox("Cap", (FRONT, -OW, CAP_Z0), (POST_FACE, OW, CAP_Z1))
    wcut("Cap", (FRONT - 1, -IW, CAP_Z0 - 1), (PSU_X0, IW, CAP_Z1 - WALL))  # open front: the deck closes it
    for s in (-1, 1):  # deck screw posts in the front corners, joined to the side walls
        y0, y1 = sorted((s * (POST_Y - POST / 2), s * IW))
        wbox("Cap", (FRONT, y0, 626.0), (FRONT + POST, y1, CAP_Z1 - WALL), operation="join", targets=["Cap"])
    mark("shells")
    for name, z0, z1 in (("Hood", HOOD_Z0, HOOD_Z1), ("Cap", CAP_Z0, CAP_Z1)):
        for y in SLOTS_Y:
            cyl(name, M8_D, (POST_FACE, y, M8_Z[name]), (-1, 0, 0), BACK, "cut")
        mark(f"{name.lower()}_m8")
        for _, y, z in [p for p in world_holes(PSU_M, PSU_UNDER, 1) if z0 < p[2] < z1]:
            countersink(name, (POST_FACE, y, z), BACK + 0.5, BORE_D, HEAD_D)
        mark(f"{name.lower()}_m4")
    for s in (-1, 1):
        cyl("Hood", M3_PILOT, (FRONT, s * (OW + LUG[3] / 2), LUG[4]), (1, 0, 0), POST_PILOT, "cut")
        for z in COVER_SCREWS:
            cyl("Hood", M3_PILOT, (HOOD_FRONT + WALL, s * POST_Y, z), (1, 0, 0), POST_PILOT, "cut")
            countersink("MainsCover", (HOOD_FRONT, s * POST_Y, z), WALL + 0.5, M3_BORE, M3_HEAD)
        for z in DECK_SCREWS["Cap"]:
            cyl("Cap", M3_PILOT, (FRONT, s * POST_Y, z), (1, 0, 0), POST_PILOT, "cut")
    mark("pilots")

    side_z = apply(PSU_M, [0, PSU_SIDE[0], PSU_SIDE[1]])
    for s in (-1, 1):  # into the PSU's side M4s near its terminal end
        countersink("Hood", (side_z[0], s * OW, side_z[2]), WALL + SIDE_GAP, BORE_D, HEAD_D)
    mark("hood_side")
    x, y = IEC_C
    w, h = IEC_BODY_W + 2 * IEC_FIT, IEC_BODY_H + 2 * IEC_FIT  # body across x, its screws either side in x
    wcut("Hood", (x - w / 2, y - h / 2, HOOD_Z0 - 1), (x + w / 2, y + h / 2, HOOD_Z0 + WALL + 1))
    for dx in (-IEC_SCREW_PITCH / 2, IEC_SCREW_PITCH / 2):
        cyl("Hood", IEC_SCREW_D, (x + dx, y, HOOD_Z0 - 1), (0, 0, 1), WALL + 2, "cut")
    mark("iec")
    for s in (-1, 1):
        y0, y1 = sorted((s * (IW - 1), s * (OW + 1)))
        for z in HOOD_VENTS:
            wcut("Hood", (VENT_X[0], y0, z), (VENT_X[1], y1, z + VENT))
        for z in CAP_SIDE_VENTS:
            wcut("Cap", (VENT_X[0], y0, z), (VENT_X[1], y1, z + VENT))
    for z in HOOD_VENTS:  # and through the mains cover
        wcut("MainsCover", (HOOD_FRONT - 1, -50, z), (HOOD_FRONT + WALL + 1, 50, z + VENT))
    for xc in CAP_TOP_VENTS:
        wcut("Cap", (xc - VENT / 2, -45, CAP_Z1 - WALL - 1), (xc + VENT / 2, 45, CAP_Z1 + 1))
    mark("vents")

    split = (("DeckLower", PSU_END, DECK_SPLIT - DECK_JOINT / 2), ("DeckUpper", DECK_SPLIT + DECK_JOINT / 2, CAP_Z1))
    for name, z0, z1 in split:
        wbox(name, (DECK_OUT, -OW, z0), (FRONT, OW, z1))
        for s in (-1, 1):  # edge ribs: stiffness where the plate hangs past its screws
            y0, y1 = sorted((s * OW, s * (OW - RIB_W)))
            wbox(name, (PCB, y0, z0), (DECK_OUT, y1, z1), operation="join", targets=[name])
    for s in (-1, 1):  # ears over the hood's lugs
        y0, y1 = sorted((s * OW, s * (OW + LUG[3])))
        wbox("DeckLower", (DECK_OUT, y0, LUG[0]), (FRONT, y1, LUG[1]), operation="join", targets=["DeckLower"])
    mark("deck_plates")
    bosses = deck_bosses()
    for deck, y, z, boss, _ in bosses:
        cyl(deck, boss, (DECK_OUT, y, z), (-1, 0, 0), STANDOFF, "join")
    mark("deck_bosses")
    for deck, y, z, _, pilot in bosses:  # self-tapping, 2 mm floor left in the plate
        cyl(deck, pilot, (PCB, y, z), (1, 0, 0), STANDOFF + DECK_T - 2, "cut")
    mark("deck_pilots")
    for s in (-1, 1):
        countersink("DeckLower", (DECK_OUT, s * (OW + LUG[3] / 2), LUG[4]), DECK_T + 0.5, M3_BORE, M3_HEAD)
        for z in DECK_SCREWS["Cap"]:
            countersink("DeckUpper", (DECK_OUT, s * POST_Y, z), DECK_T + 0.5, M3_BORE, M3_HEAD)
    mark("deck_screws")
    y0, y1, z0, z1 = DC_WINDOW
    wcut("DeckLower", (DECK_OUT - 1, y0, z0), (FRONT + 1, y1, z1))
    mark("dc_window")

    # --- context: the rig
    cmds.append({"command": "file.insert_step", "params": {"path": PEDESTAL_STEP, "name": "Pedestal", "matrix": FRAME}})
    cmds.append({"command": "solid.remove", "params": {"bodies": PEDESTAL_ARM}})
    mark("pedestal")

    h, w = RAIL_H / 2, RAIL_W / 2
    for name, t in RAILS.items():
        m = compose(FRAME, t)
        box(name, m, [-RAIL_L / 2, -h, -w], [RAIL_L / 2, h, w])
        for s in (-1, 1):  # slot 8: two in each 60 face (local z = +-15), one in each 30 face (local y = +-30)
            for yc in (-w, w):
                n0, n1 = yc - SLOT_NECK / 2, yc + SLOT_NECK / 2
                c0, c1 = yc - SLOT_CAVITY / 2, yc + SLOT_CAVITY / 2
                face, lip, floor = s * w, s * (w - SLOT_LIP), s * (w - SLOT_DEPTH)
                cut(name, m, [-RAIL_L, n0, min(face, lip)], [RAIL_L, n1, max(face, lip)])
                cut(name, m, [-RAIL_L, c0, min(lip, floor)], [RAIL_L, c1, max(lip, floor)])
            face, lip, floor = s * h, s * (h - SLOT_LIP), s * (h - SLOT_DEPTH)
            cut(name, m, [-RAIL_L, min(face, lip), -SLOT_NECK / 2], [RAIL_L, max(face, lip), SLOT_NECK / 2])
            cut(name, m, [-RAIL_L, min(lip, floor), -SLOT_CAVITY / 2], [RAIL_L, max(lip, floor), SLOT_CAVITY / 2])
        for yc in (-w, w):
            cyl(name, RAIL_BORE_D, apply(m, [-RAIL_L / 2, yc, 0]), apply(m, [1, 0, 0], 0), RAIL_L, "cut")
    mark("rails")

    for name, t in BRACKETS.items():
        m = compose(FRAME, t)
        box(name, m, [-BRACKET, -BRACKET, -BRACKET / 2], [0, 0, BRACKET / 2])
        cut(name, m, [-BRACKET - 1, -BRACKET - 1, -BRACKET], [-BRACKET_T, -BRACKET_T, BRACKET])
    mark("brackets")

    # --- context: what the box holds, and the resistors
    cmds.append({"command": "file.insert_step", "params": {"path": PSU_STEP, "name": "PSU", "matrix": PSU_M}})
    for name, (step, m, *_) in BOARDS.items():
        cmds.append(
            {"command": "file.insert_step", "params": {"path": os.path.join(UNITS, step), "name": name, "matrix": m}}
        )
    py, pz, pd, pz0 = PI
    wbox("Pi5Env", (PCB - pd, -py / 2, pz0), (PCB, py / 2, pz0 + pz))
    for name, (x0, x1, y0, y1, z0, z1) in RESISTORS.items():
        wbox(name, (x0, y0, z0), (x1, y1, z1))
    mark("context")

    for name, t in ARMS.items():
        cmds.append(
            {"command": "file.insert_step", "params": {"path": ARM_STEP, "name": name, "matrix": compose(FRAME, t)}}
        )
    mark("arms")

    # --- outputs: STEP as assembled, STL in print position from a throwaway copy
    flat = {"axis": [0, 1, 0], "angle": "90 deg", "origin": [0, 0, 0]}  # deck back face down, standoffs up
    for body, part, turn, lift in (
        ("Hood", "hood", None, -HOOD_Z0),  # floor down
        ("MainsCover", "mains-cover", {"axis": [0, 1, 0], "angle": "-90 deg", "origin": [0, 0, 0]}, -HOOD_FRONT),
        ("Cap", "cap", {"axis": [1, 0, 0], "angle": "180 deg", "origin": [0, 0, 0]}, CAP_Z1),  # top down
        ("DeckLower", "deck-lower", flat, FRONT),
        ("DeckUpper", "deck-upper", flat, FRONT),
    ):
        cmds.append(
            {"command": "file.export", "params": {"path": os.path.join(d, f"{NAME}-{part}.step"), "bodies": [body]}}
        )
        cmds.append({"command": "solid.move", "params": {"bodies": [body], "translate": [0, 0, 0], "copy": True}})
        cmds.append({"command": "body.rename", "params": {"body": f"{body} (2)", "name": f"{body}Print"}})
        if turn:
            cmds.append({"command": "solid.move", "params": {"bodies": [f"{body}Print"], **turn}})
        cmds.append({"command": "solid.move", "params": {"bodies": [f"{body}Print"], "translate": [0, 0, lift]}})
        mark(f"print:{part}")
        cmds.append(
            {
                "command": "file.export",
                "params": {"path": os.path.join(d, f"{NAME}-{part}.stl"), "bodies": [f"{body}Print"]},
            }
        )
        cmds.append({"command": "solid.remove", "params": {"bodies": [f"{body}Print"]}})

    cmds.append({"command": "appearance.assign", "params": {"bodies": [*RAILS, *BRACKETS], "color": "#9e9e9e"}})
    cmds.append({"command": "appearance.assign", "params": {"bodies": PRINTED, "color": "#37474f"}})
    cmds.append({"command": "appearance.assign", "params": {"bodies": ["Pi5Env"], "color": "#c62828", "opacity": 0.5}})
    cmds.append({"command": "appearance.assign", "params": {"bodies": list(RESISTORS), "color": "#e0e0e0"}})
    return cmds, marks


if __name__ == "__main__":
    d = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out"))
    os.makedirs(d, exist_ok=True)
    Path(d, f"{NAME}.json").write_text(json.dumps({"commands": build(d)[0]}, indent=1))
