# Framework Laptop 13 mainboard desk case: the Printables "Framework Industrial Mainboard Case" remix
# (printables.com/model/1049890) of Framework's printable case, on four glued-on printed feet, with the mainboard and
# Expansion Cards as context to check the fit against. Design notes and status: README.md
# usage: python3 framework_mainboard_case.py [outdir]
#   then: solidcraft-cli run <outdir>/framework-mainboard-case.json --save <outdir>/framework-mainboard-case.solidcraft
#
# Frame: Z up, case lying flat. Bottom covers' outer face z 0, top covers' outer face z 20.5; x -149.8..149.8 (the
# BottomL/TopL end at -x), y -64.9..64.9 without the tab at -y. The case STEP and Framework's laptop CAD share one
# frame (Y up), which STEP_MATRIX turns into this one.
import json
import os
import sys
from pathlib import Path

NAME = "framework-mainboard-case"  # every output file is named after the part
HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = os.path.join(HERE, "units")
STEP = os.path.join(UNITS, "improved-case-v5.step")  # downloaded by hand, not in git
CARDS_STEP = os.path.join(UNITS, "expansion-cards.step")  # trim.py, from Framework's laptop CAD
BOARD_DXF = os.path.join(UNITS, "mainboard-outline.dxf")  # trim.py, from Framework's mainboard drawing

# STEP y up to z, z to -y; bottom face to z 0, the case centred in y (its z 9.0168..138.8468)
STEP_MATRIX = [1, 0, 0, 0, 0, 0, -1, 73.9318, 0, 1, 0, 14.75]
BODIES = {  # STEP body: ours
    "9_FW_BOT_COVER_L_1": "BottomL",
    "9_FW_BOT_COVER_R_1": "BottomR",
    "9_FW_TOP_COVER_LEFT_1": "TopL",
    "9_FW_TOP_COVER_MAIN_1": "TopMain",
    "9_FW_TOP_COVER_RIGHT_3": "TopR",
}
CARDS = {
    "GFW00_3H_NB_ID_USBC_CARD_1": "CardUSBC",
    "GFW00_3H_NB_ID_USBA_CARD_1": "CardUSBA",
    "GFW00_3H_NB_ID_HDMI_CARD_1": "CardHDMI",
    "GFW00_3H_NB_ID_SD_CARD_1": "CardSD",
}
CASE_H = 20.5  # outer face to outer face
CASE_HALF = (149.815, 64.915)  # outer half-length and half-width, without the tab

# feet: printed Ø20 pucks glued flat under the corners, each edge 5 mm in from both sides of the case
FOOT_D, FOOT_H, FOOT_CHAMFER = 20.0, 7.0, 0.8  # FOOT_H: case underside to desk
FOOT_INSET = 15.0  # foot centre from each outer edge
FEET = [(sx * (CASE_HALF[0] - FOOT_INSET), sy * (CASE_HALF[1] - FOOT_INSET)) for sx in (-1, 1) for sy in (-1, 1)]

# mainboard (Framework drawing FW_MAIN_PCB_GENERIC_2): PCB on the bosses' shoulders, its holes over their spigots
PCB_BOTTOM, PCB_T = 6.1, 1.0  # the spigots stand 1.0 from the shoulder at z 6.1
TOP_H, UNDER_H = 3.0, 1.0  # component height limits above and below the PCB ("H=3.0", "H=1.0")
UNDER_RECT = (-105.87, 105.92, -44.12, 42.51)  # where the underside may carry parts 1.0 tall (the rest is H=0)
FAN_C, FAN_R = (-56.5, 7.91), 32.6  # blower housing in the PCB's R33 cut-out
FAN_DOWN, FAN_UP = 1.1, 4.2  # below the PCB's underside and above its top
# fin stack and heat pipe run (sheet 4), out to 6.7 past the board's +y edge (the exhaust); its outer tabs leave two
# 3.6 mm notches, which the case's posts at x -68 and -45 sit in
FINS = [
    (-89.0, 41.0),
    (-21.06, 41.0),
    (-21.06, 55.98),
    (-24.2, 55.98),
    (-24.2, 59.11),
    (-43.4, 59.11),
    (-43.4, 55.98),
    (-47.0, 55.98),
    (-47.0, 59.11),
    (-66.2, 59.11),
    (-66.2, 55.98),
    (-69.8, 55.98),
    (-69.8, 59.11),
    (-89.0, 59.11),
]
FINS_H = 6.8  # from the fan's underside; the drawing's section height, not a dimension of the fins alone
TACT, TACT_H = (101.88, 48.76), 0.6  # power button (sheet 1 item 11), under the top cover's plunger
# detect switch (sheet 1 item 3, ALPS SPVR310200 H1.2) with the H=0 zone its lever swings in, x0, x1, y0, y1; the top
# cover has a block over it (Framework's case too)
DETECT, DETECT_H = (11.9, 15.5, 42.86, 50.26), 1.2

# Expansion Cards: Framework's retail cards (laptop CAD) as placed, x0, x1, y0, y1, z0, z1. Their shells have flat
# sides; the cards' side grooves (Framework's printable enclosure: 45° from 3.1 above the base, 0.81 deep, to 4.25)
# take the case's latch bumps, so the fit is checked against these boxes with the grooves cut
CARD_BOXES = {
    "CardUSBC": (118.31, 148.31, 16.13, 46.13, 4.2, 11.0),
    "CardSD": (118.31, 148.31, -24.47, 5.53, 4.2, 11.0),
    "CardHDMI": (-148.32, -118.31, 16.13, 46.13, 4.2, 11.0),
    "CardUSBA": (-148.32, -118.31, -24.47, 5.53, 4.2, 11.0),
}
GROOVE = [(-0.5, 2.6), (0.81, 3.91), (0.81, 4.25), (-0.5, 4.25)]  # (depth in from the side, height over the base)


def build(d):
    """Command script for solidcraft-cli, and the index where each checked stage ends."""
    for path in (STEP, CARDS_STEP, BOARD_DXF):
        if not os.path.isfile(path):
            sys.exit(f"missing {path}: see README.md (the case STEP is downloaded by hand, the rest come from trim.py)")
    cmds, marks = [], {}

    def mark(stage):
        marks[stage] = len(cmds)

    def cyl(name, dia, base, height, **kw):
        cmds.append(
            {
                "command": "solid.cylinder",
                "params": {"diameter": dia, "height": height, "base": list(base), "body_name": name, **kw},
            }
        )

    def box(name, x0, x1, y0, y1, z0, z1):
        params = {"length": x1 - x0, "width": y1 - y0, "height": z1 - z0, "corner": [x0, y0, z0], "body_name": name}
        cmds.append({"command": "solid.box", "params": params})

    def prism(name, pts, plane, distance, **kw):
        """Closed polygon on `plane`, extruded `distance` along its normal."""
        cmds.append({"command": "sketch.create", "params": {"plane": plane, "name": name + "Sk"}})
        cmds.append({"command": "sketch.line", "params": {"points": [list(p) for p in pts], "closed": True}})
        cmds.append({"command": "sketch.finish", "params": {}})
        cmds.append({"command": "solid.extrude", "params": {"distance": distance, "body_name": name, **kw}})

    def board_layer(name, z, height):
        """The PCB outline with its holes, from z up `height`."""
        plane = {"origin": [0, 0, z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
        cmds.append({"command": "sketch.create", "params": {"plane": plane, "name": name + "Sk"}})
        # the drawing's curves meet within 0.05 mm, not exactly
        cmds.append({"command": "sketch.insert_dxf", "params": {"path": BOARD_DXF, "tolerance": 0.05}})
        cmds.append({"command": "sketch.finish", "params": {}})
        cmds.append({"command": "solid.extrude", "params": {"distance": height, "body_name": name}})

    def export_print(body, part, flip, lift):
        """STEP as assembled; STL in print position on z=0, from a throwaway copy turned over about X if `flip`."""
        cmds.append(
            {"command": "file.export", "params": {"path": os.path.join(d, f"{NAME}-{part}.step"), "bodies": [body]}}
        )
        cmds.append({"command": "solid.move", "params": {"bodies": [body], "translate": [0, 0, 0], "copy": True}})
        cmds.append({"command": "body.rename", "params": {"body": f"{body} (2)", "name": f"{body}Print"}})
        move = {"axis": [1, 0, 0], "angle": "180 deg", "origin": [0, 0, 0]} if flip else {"translate": [0, 0, 0]}
        cmds.append({"command": "solid.move", "params": {"bodies": [f"{body}Print"], **move}})
        cmds.append({"command": "solid.move", "params": {"bodies": [f"{body}Print"], "translate": [0, 0, lift]}})
        mark(f"print:{part}")
        path = os.path.join(d, f"{NAME}-{part}.stl")
        cmds.append({"command": "file.export", "params": {"path": path, "bodies": [f"{body}Print"]}})
        cmds.append({"command": "solid.remove", "params": {"bodies": [f"{body}Print"]}})

    # the remix's covers fail SMLib's check as imported (B-spline edges with repeated control points, which
    # body.repair doesn't fix), and the setting that lets a boolean through isn't saved with the design: so nothing
    # here cuts or joins them, and check.py tests them as meshes
    cmds.append({"command": "file.insert_step", "params": {"path": STEP, "name": "Case", "matrix": STEP_MATRIX}})
    for old, new in BODIES.items():
        cmds.append({"command": "body.rename", "params": {"body": old, "name": new}})
    mark("import")

    for i, (x, y) in enumerate(FEET, 1):
        cyl(f"Foot{i}", FOOT_D, (x, y, -FOOT_H), FOOT_H)
        edge = [x + FOOT_D / 2, y, -FOOT_H]
        cmds.append(
            {"command": "solid.chamfer", "params": {"body": f"Foot{i}", "edges": [edge], "distance": FOOT_CHAMFER}}
        )
    mark("feet")

    # --- context, never exported: the mainboard as its PCB and the envelopes its drawing allows, and the cards
    board_layer("Board", PCB_BOTTOM, PCB_T)
    board_layer("BoardTop", PCB_BOTTOM + PCB_T, TOP_H)
    ux0, ux1, uy0, uy1 = UNDER_RECT
    box("BoardUnder", ux0, ux1, uy0, uy1, PCB_BOTTOM - UNDER_H, PCB_BOTTOM)
    fan_z = PCB_BOTTOM - FAN_DOWN
    cyl("Fan", 2 * FAN_R, (*FAN_C, fan_z), FAN_DOWN + PCB_T + FAN_UP)
    prism("Fins", FINS, {"origin": [0, 0, fan_z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, FINS_H)
    cmds.append({"command": "file.insert_step", "params": {"path": CARDS_STEP, "name": "Cards", "matrix": STEP_MATRIX}})
    for old, new in CARDS.items():
        cmds.append({"command": "body.rename", "params": {"body": old, "name": new}})
    for card, (x0, x1, y0, y1, z0, z1) in CARD_BOXES.items():
        env = card + "Env"
        box(env, x0, x1, y0, y1, z0, z1)
        end = {"origin": [x0, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}  # normal +x, along the card
        for tag, side, sign in (("Lo", y0, 1), ("Hi", y1, -1)):
            pts = [(side + sign * d, z0 + h) for d, h in GROOVE]
            prism(env + "Groove" + tag, pts, end, x1 - x0, operation="cut", targets=[env])
    mark("context")

    for body, part, flip, lift in (  # covers outer face down, the foot desk face down
        ("BottomL", "bottom-l", False, 0),
        ("BottomR", "bottom-r", False, 0),
        ("TopL", "top-l", True, CASE_H),
        ("TopMain", "top-main", True, CASE_H),
        ("TopR", "top-r", True, CASE_H),
        ("Foot1", "foot", False, FOOT_H),
    ):
        export_print(body, part, flip, lift)

    colours = {
        "#5a5e66": ["BottomL", "BottomR"],
        "#c8ccd2": ["TopL", "TopMain", "TopR"],
        "#202020": [f"Foot{i}" for i in range(1, len(FEET) + 1)],
        "#2e7d32": ["Board"],
        "#9e9e9e": ["Fan", "Fins", *CARDS.values()],
    }
    for colour, bodies in colours.items():
        cmds.append({"command": "appearance.assign", "params": {"bodies": bodies, "color": colour}})
    envelopes = ["BoardTop", "BoardUnder", *(c + "Env" for c in CARD_BOXES)]
    cmds.append({"command": "appearance.assign", "params": {"bodies": envelopes, "color": "#66bb6a", "opacity": 0.3}})
    return cmds, marks


if __name__ == "__main__":
    d = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out"))
    os.makedirs(d, exist_ok=True)
    Path(d, f"{NAME}.json").write_text(json.dumps({"commands": build(d)[0]}, indent=1))
