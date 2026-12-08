# Verifies framework_mainboard_case.py: the imported remix is the one measured; the mainboard (PCB and the envelopes
# its drawing allows) and the Expansion Cards fit without touching the case; the fan's exhaust and the cards' ports
# are open; the feet stand on flat floor on one plane; every print STL lies flat on a Core One bed.
# The covers are tested as meshes (ray casts on STLs), since SMLib refuses booleans on them (see the generator).
# usage: python3 check.py
import itertools
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import framework_mainboard_case as fc

SC = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")
TMP = tempfile.mkdtemp(prefix=f"{fc.NAME}-check-")
cmds, marks = fc.build(TMP)

# Improved_Case v5.step (sha256 2004102933...) as imported; another download of the remix changes these
STEP_VOLUMES = {"BottomL": 69731.16, "BottomR": 67596.70, "TopL": 21342.66, "TopMain": 35231.95, "TopR": 22423.39}
BED = (250.0, 220.0, 270.0)  # Prusa Core One
CASE = list(fc.BODIES.values())
CONTEXT = ["Board", "BoardTop", "BoardUnder", "Fan", "Fins", *(c + "Env" for c in fc.CARD_BOXES)]
TOUCH = 0.05  # overlap along a ray that counts as touching (faces that meet), not a clash
# the only case material allowed inside the context, each as (x0, x1, y0, y1, deepest overlap):
ALLOWED = {
    "BoardTop": [
        (fc.TACT[0] - 3, fc.TACT[0] + 3, fc.TACT[1] - 3, fc.TACT[1] + 3, 3.0),  # the power button plunger
        # the top cover's block over the detect switch, as in Framework's case: its -x edge (x 11.3) comes down to 2.04
        # above the PCB, inside the drawing's 3.0 limit; over the switch itself the gap is checked below
        (fc.DETECT[0] - 1, fc.DETECT[1] + 1, fc.DETECT[2] - 1, fc.DETECT[3] + 1, 3.0),
    ],
    # BottomL's ledge under the board's +y edge at the seam (x -4..14.5, y 46..53.5) is at z 6.2, BottomR's and the
    # bosses' shoulders at 6.1: 0.1 of preload. Framework's own case has the same step
    "Board": [(-4.5, 15.0, 45.5, 54.0, 0.1 + TOUCH)],
}
PRESS = (0.05, 0.5)  # plunger tip over the switch top: clear of it, and close enough to press it
STEP_XY = 0.5  # ray spacing for the fit
PORT = (4.0, 1.2)  # half-width and half-height of the opening every card needs, about its end face's centre

for body in CASE + CONTEXT:
    cmds.append({"command": "file.export", "params": {"path": os.path.join(TMP, f"fit-{body}.stl"), "bodies": [body]}})


def stage_bodies():
    """Bodies after every stage, from one run of the script with a measure probe at each stage's end."""
    script, res = os.path.join(TMP, "stages.json"), os.path.join(TMP, "stages.r.json")
    at = {}
    for s, i in marks.items():
        at.setdefault(i, []).append(s)
    probed, where = [], {}
    for i in range(len(cmds) + 1):
        if i in at:
            for s in at[i]:
                where[s] = len(probed)
            probed.append({"command": "inspect.measure", "params": {}})
        if i < len(cmds):
            probed.append(cmds[i])
    Path(script).write_text(json.dumps({"commands": probed}))
    subprocess.run([SC, "run", script, "--results", "--json-out", res, "--quiet"], check=True, capture_output=True)
    r = json.loads(Path(res).read_text())
    return {s: {b["name"]: b for b in r[k]["bodies"]} for s, k in where.items()}


def close(got, want, tol, what):
    ok = abs(got - want) <= tol
    print(f"{'ok  ' if ok else 'FAIL'} {what}: got {got:.2f}, want {want:.2f} ±{tol:.2f}")
    return ok


def true(cond, what, detail=""):
    print(f"{'ok  ' if cond else 'FAIL'} {what} {detail}")
    return cond


def stl(path):
    b = Path(path).read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    return [[struct.unpack("<3f", b[96 + 50 * i + 12 * j : 108 + 50 * i + 12 * j]) for j in range(3)] for i in range(n)]


class Mesh:
    """Ray casts along one axis (2: z, 1: y, 0: x) through a closed mesh, over a grid of its triangles."""

    def __init__(self, tris, axis=2, cell=2.0):
        u, v = [a for a in range(3) if a != axis]
        self.cell, self.grid = cell, {}
        for t in tris:
            t = [(p[u], p[v], p[axis]) for p in t]
            us, vs = [p[0] for p in t], [p[1] for p in t]
            for i in range(int(min(us) // cell), int(max(us) // cell) + 1):
                for j in range(int(min(vs) // cell), int(max(vs) // cell) + 1):
                    self.grid.setdefault((i, j), []).append(t)

    def hits(self, a, b):
        """Sorted coordinates along the axis where the line through (a, b) crosses the mesh."""
        a, b = a + 1.3e-5, b + 0.7e-5  # off-axis, so the ray misses shared edges
        out = []
        for (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) in self.grid.get((int(a // self.cell), int(b // self.cell)), ()):
            d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
            if abs(d) < 1e-12:
                continue
            p = ((y2 - y3) * (a - x3) + (x3 - x2) * (b - y3)) / d
            q = ((y3 - y1) * (a - x3) + (x1 - x3) * (b - y3)) / d
            if p >= 0 and q >= 0 and p + q <= 1:
                out.append(p * z1 + q * z2 + (1 - p - q) * z3)
        return sorted(out)

    def spans(self, a, b):
        """Material along the line through (a, b), as (in, out) pairs."""
        h = self.hits(a, b)
        return list(zip(h[0::2], h[1::2])) if len(h) % 2 == 0 else []  # odd: grazed an edge, no answer


def overlap(s1, s2):
    """Longest single overlap between two lists of spans, and where it starts."""
    best = (0.0, None)
    for a0, a1 in s1:
        for b0, b1 in s2:
            d = min(a1, b1) - max(a0, b0)
            if d > best[0]:
                best = (d, max(a0, b0))
    return best


results = []
st = stage_bodies()

for name, want in STEP_VOLUMES.items():
    results.append(close(st["import"][name]["volume_mm3"], want, 1.0, f"{name} imported volume"))

# --- fit: nothing of the case inside the PCB, the envelopes, the fan, the fins or a card
case_z = [Mesh(stl(os.path.join(TMP, f"fit-{b}.stl"))) for b in CASE]
case_at = {}  # case spans per column, shared by the context bodies over the same columns
for body in CONTEXT:
    tris = stl(os.path.join(TMP, f"fit-{body}.stl"))
    own = Mesh(tris)
    xs, ys = [p[0] for t in tris for p in t], [p[1] for t in tris for p in t]
    clashes, n = [], 0
    for i in range(math.floor(min(xs) / STEP_XY), math.ceil(max(xs) / STEP_XY)):
        for j in range(math.floor(min(ys) / STEP_XY), math.ceil(max(ys) / STEP_XY)):
            x, y = (i + 0.5) * STEP_XY, (j + 0.5) * STEP_XY  # one grid for every body
            mine = own.spans(x, y)
            if mine:
                n += 1
                if (i, j) not in case_at:
                    case_at[i, j] = [s for m in case_z for s in m.spans(x, y)]
                depth, z = overlap(mine, case_at[i, j])
                ok = any(
                    x0 <= x <= x1 and y0 <= y <= y1 and depth <= dmax for x0, x1, y0, y1, dmax in ALLOWED.get(body, [])
                )
                if depth > TOUCH and not ok:
                    clashes.append((depth, round(x, 1), round(y, 1), round(z, 2)))
    worst = sorted(clashes, reverse=True)[:4]
    detail = (
        f"({n} rays; {len(clashes)} clash, deepest {[f'{d:.2f} at {p}' for d, *p in worst]})"
        if clashes
        else f"({n} rays)"
    )
    results.append(true(not clashes and n > 0, f"{body} clear of the case", detail))

# the plunger: its tip over the power button, just clear of it
tip = min(
    (
        s0
        for dx in range(-4, 5)
        for dy in range(-4, 5)
        for m in case_z
        for s0, _ in m.spans(fc.TACT[0] + dx / 4, fc.TACT[1] + dy / 4)
        if s0 > fc.PCB_BOTTOM + fc.PCB_T
    ),
    default=None,
)
gap = None if tip is None else tip - (fc.PCB_BOTTOM + fc.PCB_T + fc.TACT_H)
results.append(
    true(
        gap is not None and PRESS[0] <= gap <= PRESS[1],
        "plunger over the power button",
        f"(tip {gap if gap is None else round(gap, 2)} above the switch, want {PRESS[0]}..{PRESS[1]})",
    )
)

# the block over the detect switch: clear of the switch's height everywhere over it and its lever's zone
x0, x1, y0, y1 = fc.DETECT
low = min(
    (
        s0
        for i in range(9)
        for j in range(9)
        for m in case_z
        for s0, _ in m.spans(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * j / 8)
        if s0 > fc.PCB_BOTTOM + fc.PCB_T
    ),
    default=None,
)
gap = None if low is None else low - (fc.PCB_BOTTOM + fc.PCB_T + fc.DETECT_H)
results.append(
    true(
        gap is not None and gap >= TOUCH,
        "case clear of the detect switch",
        f"({gap if gap is None else round(gap, 2)} above it)",
    )
)

# the grooved card envelopes stand where Framework's cards do
for card in fc.CARD_BOXES:
    a, b = st["context"][card]["bbox"], st["context"][card + "Env"]["bbox"]
    d = max(abs(a[k][i] - b[k][i]) for k in ("min", "max") for i in range(3))
    results.append(close(d, 0.0, 0.05, f"{card}Env on the retail card's box"))

# --- openings, by horizontal rays: case material between the face and just past the outside of the case
case_y = [Mesh(stl(os.path.join(TMP, f"fit-{b}.stl")), axis=1) for b in CASE]
case_x = [Mesh(stl(os.path.join(TMP, f"fit-{b}.stl")), axis=0) for b in CASE]


def blocked(meshes, a, b, lo, hi):
    return any(s0 < hi and s1 > lo for m in meshes for s0, s1 in m.spans(a, b))


# exhaust: in front of the fin stack's outer tabs (the edges at its largest y; the notches between hold posts)
fy1 = max(p[1] for p in fc.FINS)
ring = fc.FINS + fc.FINS[:1]
tabs = [sorted((p[0], q[0])) for p, q in itertools.pairwise(ring) if p[1] == q[1] == fy1]
fz0 = fc.PCB_BOTTOM - fc.FAN_DOWN
pts = [
    (a + (b - a) * (i + 0.5) / 12, fz0 + fc.FINS_H * (j + 0.5) / 10)
    for a, b in tabs
    for i in range(12)
    for j in range(10)
]
shut = [p for p in pts if blocked(case_y, p[0], p[1], fy1, fc.CASE_HALF[1] + 2)]  # Mesh(axis=1) takes (x, z)
open_frac = 1 - len(shut) / len(pts)
results.append(true(open_frac >= 0.5, "exhaust in front of the fins at least half open", f"({open_frac:.0%} open)"))

for card in fc.CARDS.values():
    b = st["context"][card]["bbox"]
    side = 1 if b["min"][0] > 0 else -1
    face = b["max"][0] if side > 0 else b["min"][0]
    cy, cz = (b["min"][1] + b["max"][1]) / 2, (b["min"][2] + b["max"][2]) / 2
    hw, hh = PORT
    pts = [(cy + hw * (i / 4 - 1), cz + hh * (j / 2 - 1)) for i in range(9) for j in range(5)]
    lo, hi = sorted((face, side * (fc.CASE_HALF[0] + 2)))
    shut = [p for p in pts if blocked(case_x, p[0], p[1], lo, hi)]  # Mesh(axis=0) takes (y, z)
    results.append(true(not shut, f"{card} port opening clear", f"{[tuple(round(v, 1) for v in p) for p in shut[:4]]}"))

# --- feet: one plane, the right size, each glued to flat floor
foot_v = math.pi * (fc.FOOT_D / 2) ** 2 * fc.FOOT_H
c = fc.FOOT_CHAMFER
foot_v -= 2 * math.pi * (fc.FOOT_D / 2 - c / 3) * c * c / 2  # 45° chamfer ring at the desk edge
floor = {-1: Mesh(stl(os.path.join(TMP, "fit-BottomL.stl"))), 1: Mesh(stl(os.path.join(TMP, "fit-BottomR.stl")))}
for i, (fx, fy) in enumerate(fc.FEET, 1):
    b = st["feet"][f"Foot{i}"]
    results.append(close(b["volume_mm3"], foot_v, 0.5, f"Foot{i} volume"))
    results.append(close(b["bbox"]["min"][2], -fc.FOOT_H, 0.01, f"Foot{i} on the desk plane"))
    results.append(close(b["bbox"]["max"][2], 0.0, 0.01, f"Foot{i} top on the case underside"))
    r = fc.FOOT_D / 2
    pts = [(fx + r * i / 4, fy + r * j / 4) for i in range(-4, 5) for j in range(-4, 5) if math.hypot(i, j) <= 4]
    off = [p for p in pts if not (h := floor[1 if fx > 0 else -1].hits(*p)) or abs(h[0]) > 0.01]
    results.append(true(not off, f"Foot{i} glued to flat floor at z 0", f"{off[:4]}"))

# --- print STLs: on z=0, outer face down (most of the footprint touching the bed), within the bed
for part in ("bottom-l", "bottom-r", "top-l", "top-main", "top-r", "foot"):
    tris = stl(os.path.join(TMP, f"{fc.NAME}-{part}.stl"))
    pts = [p for t in tris for p in t]
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    dx, dy, dz = (hi[k] - lo[k] for k in range(3))
    results.append(close(lo[2], 0.0, 0.01, f"{part} print STL on z=0"))
    fits = max(dx, dy) <= BED[0] and min(dx, dy) <= BED[1] and dz <= BED[2]
    results.append(true(fits, f"{part} fits the bed", f"({dx:.1f} x {dy:.1f} x {dz:.1f})"))
    on_bed = 0.0
    for p, q, r in tris:
        if max(p[2], q[2], r[2]) < 0.01:
            on_bed += abs((q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1])) / 2
    results.append(
        true(on_bed >= 0.4 * dx * dy, f"{part} outer face on the bed", f"({on_bed:.0f} mm² of {dx * dy:.0f})")
    )

sys.exit(0 if all(results) else 1)
