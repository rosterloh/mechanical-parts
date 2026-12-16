# Verifies rebot_dual_arm_psu.py: the rig matches the Fusion design it was recreated from.
# usage: python3 check.py
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rebot_dual_arm_psu as p

SC = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
TMP = tempfile.mkdtemp(prefix=f"{p.NAME}-check-")
cmds, marks = p.build(TMP)
RAILS, BRACKETS = list(p.RAILS), list(p.BRACKETS)
OURS = RAILS + BRACKETS

# Fusion "Bimanual_reBot_Vention_Rig" (2026-12-14), mapped into this frame. Arms: extents of Fusion's display meshes
# (its occurrence bounding box is up to 14.6 mm loose); the rest: Fusion's bounding boxes, exact for boxes
WANT = {
    "Rail1": ((-315, -60, 881), (315, -30, 941)),
    "Rail2": ((-315, 30, 881), (315, 60, 941)),
    "Bracket1": ((-130, -65, 841), (-90, -25, 881)),
    "Bracket2": ((90, -65, 841), (130, -25, 881)),
    "Bracket3": ((-130, 25, 841), (-90, 65, 881)),
    "Bracket4": ((90, 25, 841), (130, 65, 881)),
    "Arm1": ((-300, -301.71, 941), (-100, 259.65, 1261.75)),
    "Arm2": ((100, -301.71, 941), (300, 259.65, 1261.75)),
    "Pedestal": ((-360, -376.1, 0), (360, 383.0, 881)),
}
RAIL_VOLUME, BRACKET_VOLUME, ARM_BODIES = 736700.8, 17760.0, 370  # Fusion's


def bodies_after(n):
    script, res = os.path.join(TMP, f"{n}.json"), os.path.join(TMP, f"{n}.r.json")
    Path(script).write_text(json.dumps({"commands": cmds[:n]}))
    subprocess.run([SC, "eval", script, "--json-out", res], check=True, capture_output=True)
    return {b["name"]: b for b in json.loads(Path(res).read_text())["bodies"]}


def close(got, want, tol, what):
    ok = abs(got - want) <= tol
    print(f"{'ok  ' if ok else 'FAIL'} {what}: got {got:.2f}, want {want:.2f} ±{tol:.2f}")
    return ok


def true(cond, what, detail=""):
    print(f"{'ok  ' if cond else 'FAIL'} {what} {detail}")
    return cond


def envelope(bodies):
    lo = [min(b["bbox"]["min"][i] for b in bodies) for i in range(3)]
    hi = [max(b["bbox"]["max"][i] for b in bodies) for i in range(3)]
    return lo, hi


def same_box(got, want, tol, what):
    (lo, hi), (wlo, whi) = got, want
    err = max(abs(a - b) for a, b in zip([*lo, *hi], [*wlo, *whi]))
    return true(err <= tol, f"{what} where the Fusion rig has it", f"(worst {err:.3f} mm, tol {tol})")


results = []
ped = {n: b for n, b in bodies_after(marks["pedestal"]).items() if n not in p.PRINTED}
results.append(
    true(not [n for n, b in ped.items() if b["bbox"]["min"][2] > 880], "pedestal's demo arm and plate removed")
)
results.append(same_box(envelope(ped.values()), WANT["Pedestal"], 0.2, "pedestal"))

mid = bodies_after(marks["brackets"])
w, h = p.RAIL_W / 2, p.RAIL_H / 2
slot = p.SLOT_NECK * p.SLOT_LIP + p.SLOT_CAVITY * (p.SLOT_DEPTH - p.SLOT_LIP)
section = p.RAIL_W * p.RAIL_H - 6 * slot - 2 * math.pi * (p.RAIL_BORE_D / 2) ** 2
for name in RAILS:
    results.append(close(mid[name]["volume_mm3"], section * p.RAIL_L, 0.5, f"{name}: six slot 8 and two bores cut"))
    results.append(close(mid[name]["volume_mm3"], RAIL_VOLUME, 0.5, f"{name} volume matches Fusion's stand-in"))
for name in BRACKETS:
    results.append(close(mid[name]["volume_mm3"], BRACKET_VOLUME, 0.01, f"{name} volume matches Fusion's stand-in"))
for name in OURS:
    b = mid[name]["bbox"]
    results.append(same_box((b["min"], b["max"]), WANT[name], 0.01, name))

ctx = bodies_after(marks["context"])
final = bodies_after(marks["arms"])
arm = [b for n, b in final.items() if n not in ctx]
for name, sign in (("Arm1", -1), ("Arm2", 1)):
    mine = [b for b in arm if sign * (b["bbox"]["min"][0] + b["bbox"]["max"][0]) > 0]
    results.append(true(len(mine) == ARM_BODIES, f"{name}: all {ARM_BODIES} solids", f"({len(mine)})"))
    results.append(same_box(envelope(mine), WANT[name], 0.05, name))
results.append(close(min(b["bbox"]["min"][2] for b in arm), WANT["Rail1"][1][2], 0.01, "arm bases sit on the rails"))

# rails and brackets clear of the pedestal and of each other; the arms are left out, they are slow. Vention's parts sit
# at hundredths (the column tops at Fusion y 654.21) and the stand-ins on round numbers, so the rig itself overlaps
# ~0.01 mm at each contact: the stand-ins are backed off by EASE first, and only a deeper clash fails
EASE = 0.05
ease = [{"command": "solid.move", "params": {"bodies": RAILS, "translate": [0, 0, EASE]}}]
for name in BRACKETS:  # off the column side they bear on
    side = -1 if mid[name]["bbox"]["min"][0] < 0 else 1
    ease.append({"command": "solid.move", "params": {"bodies": [name], "translate": [side * EASE, 0, 0]}})
script, res = os.path.join(TMP, "fit.json"), os.path.join(TMP, "fit.r.json")
probe = {"command": "inspect.interference", "params": {"bodies": list(mid)}}
Path(script).write_text(json.dumps({"commands": cmds[: marks["brackets"]] + ease + [probe]}))
subprocess.run([SC, "run", script, "--results", "--json-out", res, "--quiet"], check=True, capture_output=True)
out = json.loads(Path(res).read_text())[-1]
unchecked = [u for u in out["unchecked"] if {u["a"], u["b"]} & set(OURS)]
results.append(true(not unchecked, "every pair with a rail or bracket was checked", f"{unchecked}"))
found = [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in out["interferences"] if {i["a"], i["b"]} & set(OURS)]
results.append(
    true(not found, f"rails and brackets clear of the pedestal and each other (backed off {EASE} mm)", f"{found}")
)

# --- the box: every cut and join changed the volume it should (printed parts are built first, no STEP needed)
v = {
    s: bodies_after(marks[s])
    for s in (
        "shells",
        "hood_m8",
        "hood_m4",
        "cap_m8",
        "cap_m4",
        "pilots",
        "hood_side",
        "iec",
        "vents",
        "deck_plates",
        "deck_bosses",
        "deck_pilots",
        "deck_screws",
        "dc_window",
    )
}


def dv(body, a, b):
    return v[b][body]["volume_mm3"] - v[a][body]["volume_mm3"]


def sink(bore, head, t):  # countersunk hole through t, 90 deg
    r, R, h = bore / 2, head / 2, (head - bore) / 2
    return math.pi * r * r * t + math.pi * h / 3 * (R * R + R * r + r * r) - math.pi * r * r * h


def area(d):
    return math.pi * d * d / 4


m8 = 2 * area(p.M8_D) * p.BACK
results += [
    close(dv("Hood", "shells", "hood_m8"), -m8, 0.5, "hood: two M8 through its back wall"),
    close(dv("Cap", "hood_m4", "cap_m8"), -m8, 0.5, "cap: two M8 through its back wall"),
    close(dv("Hood", "hood_m8", "hood_m4"), -2 * sink(p.BORE_D, p.HEAD_D, p.BACK), 1.0, "hood: two underside M4s"),
    close(dv("Cap", "cap_m8", "cap_m4"), -sink(p.BORE_D, p.HEAD_D, p.BACK), 1.0, "cap: one underside M4"),
    close(dv("Hood", "cap_m4", "pilots"), -6 * area(p.M3_PILOT) * p.POST_PILOT, 0.3, "hood: lug and cover-post pilots"),
    close(
        dv("MainsCover", "cap_m4", "pilots"),
        -4 * sink(p.M3_BORE, p.M3_HEAD, p.WALL),
        0.5,
        "mains cover: four countersunk M3",
    ),
    close(dv("Cap", "cap_m4", "pilots"), -2 * area(p.M3_PILOT) * p.POST_PILOT, 0.2, "cap: post pilots"),
    close(dv("Hood", "pilots", "hood_side"), -2 * sink(p.BORE_D, p.HEAD_D, p.WALL), 1.0, "hood: side M4s"),
]
iec = p.WALL * ((p.IEC_BODY_W + 2 * p.IEC_FIT) * (p.IEC_BODY_H + 2 * p.IEC_FIT) + 2 * area(p.IEC_SCREW_D))
results.append(close(dv("Hood", "hood_side", "iec"), -iec, 0.5, "hood: IEC inlet opening and screw holes"))
span = p.VENT_X[1] - p.VENT_X[0]
hood_vents = p.VENT * p.WALL * len(p.HOOD_VENTS) * 2 * span
cover_vents = p.VENT * p.WALL * len(p.HOOD_VENTS) * 100
cap_vents = p.VENT * p.WALL * (2 * len(p.CAP_SIDE_VENTS) * span + len(p.CAP_TOP_VENTS) * 90)
results += [
    close(dv("Hood", "iec", "vents"), -hood_vents, 0.5, "hood: exhaust slots in its sides"),
    close(dv("MainsCover", "iec", "vents"), -cover_vents, 0.5, "mains cover: exhaust slots"),
    close(dv("Cap", "iec", "vents"), -cap_vents, 0.5, "cap: intake slots, top and sides"),
]
bosses = p.deck_bosses()
for deck in ("DeckLower", "DeckUpper"):
    mine = [b for b in bosses if b[0] == deck]
    add = sum(area(b[3]) * p.STANDOFF for b in mine)
    pil = sum(area(b[4]) * (p.STANDOFF + p.DECK_T - 2) for b in mine)
    screws = 2 * sink(p.M3_BORE, p.M3_HEAD, p.DECK_T)
    results += [
        close(dv(deck, "deck_plates", "deck_bosses"), add, 0.5, f"{deck}: {len(mine)} standoffs joined"),
        close(dv(deck, "deck_bosses", "deck_pilots"), -pil, 0.5, f"{deck}: standoff pilots"),
        close(dv(deck, "deck_pilots", "deck_screws"), -screws, 0.5, f"{deck}: two countersunk M3"),
    ]
y0, y1, z0, z1 = p.DC_WINDOW
results.append(
    close(
        dv("DeckLower", "deck_screws", "dc_window"),
        -(y1 - y0) * (z1 - z0) * p.DECK_T,
        0.5,
        "lower deck: window over the 48 V studs",
    )
)
for part, body, height in (
    ("hood", "Hood", p.HOOD_Z1 - p.HOOD_Z0),
    ("mains-cover", "MainsCover", p.FRONT - 1 - p.HOOD_FRONT),
    ("cap", "Cap", p.CAP_Z1 - p.CAP_Z0),
    ("deck-lower", "DeckLower", p.DECK_T + p.STANDOFF),
    ("deck-upper", "DeckUpper", p.DECK_T + p.STANDOFF),
):
    b = bodies_after(marks[f"print:{part}"])[f"{body}Print"]["bbox"]
    results.append(close(b["min"][2], 0, 1e-6, f"{part} STL on the bed"))
    results.append(close(b["max"][2], height, 1e-6, f"{part} STL print height"))

# boards clear of each other (envelopes of the vendor models, local min/max)
LOCAL = {
    "PowerBoard": ((0, -0.12, -5.55), (90, 110, 14.56)),
    "CanHub": ((0.01, -1.08, -1.91), (64.99, 54.99, 9.69)),
    "BleederA": ((0.01, 0.01, 0), (52.06, 33.02, 15.31)),
    "BleederB": ((0.01, 0.01, 0), (52.06, 33.02, 15.31)),
}
env = {n: p.mapped_box(p.BOARDS[n][1], *LOCAL[n]) for n in LOCAL}
py, pz, pd, pz0 = p.PI
env["Pi5"] = ((p.PCB - pd, -py / 2, pz0), (p.PCB, py / 2, pz0 + pz))
hits = [
    (a, b)
    for i, a in enumerate(env)
    for b in list(env)[i + 1 :]
    if all(env[a][0][k] < env[b][1][k] and env[b][0][k] < env[a][1][k] for k in range(3))
]
results.append(true(not hits, "boards and the Pi envelope clear of each other", f"{hits}"))
results.append(
    true(
        all(max(abs(e[0][1]), abs(e[1][1])) < p.OW - p.RIB_W for e in env.values()),
        "boards inside the deck's edge ribs",
    )
)

# fit, as built: the printed parts against the PSU, the boards, the Pi and each other (they bear on the PSU and the
# boards, so touching is expected and only overlap fails)
solid = [n for n, b in ctx.items() if b["closed"]]
pedestal = set(ped)
mine = p.PRINTED + ["Pi5Env", "CASE", *p.RESISTORS]


def clashes(extra, bodies, against):
    probe = {"command": "inspect.interference", "params": {"bodies": bodies, "against": against}}
    Path(script).write_text(json.dumps({"commands": cmds[: marks["context"]] + extra + [probe]}))
    subprocess.run([SC, "run", script, "--results", "--json-out", res, "--quiet"], check=True, capture_output=True)
    out = json.loads(Path(res).read_text())[-1]
    return out["unchecked"], [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in out["interferences"]]


unchecked, found = clashes([], [n for n in solid if n not in pedestal], p.PRINTED + ["Pi5Env"])
results.append(true(not unchecked, "every pair with a printed part or the Pi checked", f"{unchecked[:5]}"))
results.append(true(not found, "printed parts and the Pi clear of the PSU, the boards and each other", f"{found[:8]}"))
# and against the pedestal: what bears on a post is backed off it by EASE first (the rig's hundredths, see above)
ease = [
    {"command": "solid.move", "params": {"bodies": p.PRINTED + ["CASE"], "translate": [-EASE, 0, 0]}},
    {"command": "solid.move", "params": {"bodies": ["ResistorA", "ResistorB"], "translate": [EASE, 0, 0]}},
    {"command": "solid.move", "params": {"bodies": ["ResistorC"], "translate": [0, EASE, 0]}},
]
unchecked, found = clashes(ease, [n for n in solid if n in pedestal], mine)
results.append(
    true(not unchecked, "every pedestal pair with the box, PSU, Pi or a resistor checked", f"{unchecked[:5]}")
)
results.append(true(not found, "box, PSU, Pi and resistors clear of the pedestal (backed off 0.05 mm)", f"{found[:8]}"))

# pins: through each M4 into the PSU's holes (3 mm), each M8 into the post's slot (6 mm), each standoff's board hole
# into its pilot (3 mm); a pin that hits metal, a board or plastic means a hole is off
pins = []
for _, y, z in p.world_holes(p.PSU_M, p.PSU_UNDER, 1):
    pins.append(((p.POST_FACE + p.PSU_X0 - 3) / 2, y, z, p.BACK + 3, 2, 2))
sx, _, sz = p.apply(p.PSU_M, [0, p.PSU_SIDE[0], p.PSU_SIDE[1]])
for s in (-1, 1):  # the model's side holes are 2.65: 1.6 square
    pins.append((sx, s * (p.OW + p.PSU_W / 2 - 3) / 2, sz, 1.6, p.OW - p.PSU_W / 2 + 3, 1.6))
for z in p.M8_Z.values():
    for y in p.SLOTS_Y:
        pins.append((p.PSU_X0 + 13 / 2, y, z, 13, 6, 6))
for _, y, z, _, pilot in bosses:  # from above the board to 3 mm into the pilot; square, its diagonal inside the pilot
    a = 0.65 * pilot
    pins.append((p.PCB + 0.5, y, z, 7, a, a))
a = 0.65 * p.M3_PILOT
for s in (-1, 1):  # M3s: decks into the hood lugs and cap posts, cover into the hood posts, through to 3 mm in
    pins.append((p.FRONT + (3 - p.DECK_T) / 2, s * (p.OW + p.LUG[3] / 2), p.LUG[4], p.DECK_T + 3, a, a))
    for z in p.DECK_SCREWS["Cap"]:
        pins.append((p.FRONT + (3 - p.DECK_T) / 2, s * p.POST_Y, z, p.DECK_T + 3, a, a))
    for z in p.COVER_SCREWS:
        pins.append((p.HOOD_FRONT + (p.WALL + 3) / 2, s * p.POST_Y, z, p.WALL + 3, a, a))
extra = [
    {
        "command": "solid.box",
        "params": {"length": lx, "width": ly, "height": lz, "center": [x, y, z], "body_name": f"pin{i}"},
    }
    for i, (x, y, z, lx, ly, lz) in enumerate(pins)
]
names = [f"pin{i}" for i in range(len(pins))]
probe = {"command": "inspect.interference", "params": {"bodies": [n for n in solid if n != "Pi5Env"], "against": names}}
Path(script).write_text(json.dumps({"commands": cmds[: marks["context"]] + extra + [probe]}))
subprocess.run([SC, "run", script, "--results", "--json-out", res, "--quiet"], check=True, capture_output=True)
out = json.loads(Path(res).read_text())[-1]
found = [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in out["interferences"]]
results.append(
    true(
        not out["unchecked"] and not found,
        f"{len(pins)} pins: M4s into the PSU, M8s into the slots, boards onto their pilots",
        f"{found[:8]}",
    )
)
sys.exit(0 if all(results) else 1)
