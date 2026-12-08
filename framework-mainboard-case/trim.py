# Derives units/ from Framework's CC BY 4.0 CAD (github.com/FrameworkComputer/Framework-Laptop-13):
#   units/mainboard-outline.dxf  the mainboard PCB outline and its holes, from the top view of
#                                Mainboard/2D/fw_main_pcb_generic_2_w_fan_2.dxf, moved into the case frame's x, y
#   units/expansion-cards.step   the USB-C, USB-A, HDMI and SD cards from "Framework Laptop 13 CAD.stp", as placed in
#                                the laptop, whose frame the case STEP shares
# usage: python3 trim.py <fw_main_pcb_generic_2_w_fan_2.dxf> <"Framework Laptop 13 CAD.stp">
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
SC = os.environ.get("SOLIDCRAFT_CLI", "solidcraft-cli")

TOP_VIEW = (45.0, 158.0, 292.0, 275.0)  # sheet mm: the top view; the bottom view and the edge view lie to its right
# sheet to case frame: the boss under the board's Ø4.4 hole is at case (110.5, 46.43), the hole at sheet (278.097,
# 263.199); the other four bosses and both pins then land on their holes within 0.15 mm
SHEET_TO_CASE = (-167.597, -216.769)
CARDS = [
    "GFW00_3H_NB_ID_USBC_CARD_1",
    "GFW00_3H_NB_ID_USBA_CARD_1",
    "GFW00_3H_NB_ID_HDMI_CARD_1",
    "GFW00_3H_NB_ID_SD_CARD_1",
]


def dxf_entities(path):
    """(type, {code: [values]}) for each entity in the ENTITIES section."""
    lines = Path(path).read_text(errors="replace").splitlines()
    pairs = [(lines[i].strip(), lines[i + 1].strip()) for i in range(0, len(lines) - 1, 2)]
    out, cur, section = [], None, None
    for code, value in pairs:
        if code == "0":
            if cur and section == "ENTITIES":
                out.append(cur)
            cur = (value, {})
            if value == "ENDSEC":
                section = None
        elif code == "2" and cur and cur[0] == "SECTION":
            section = value
        elif cur:
            cur[1].setdefault(code, []).append(value)
    return out


def curves(path):
    """Lines ('L', p, q), arcs ('A', centre, r, a0, a1) ccw in degrees, circles ('C', centre, r)."""
    res = []
    for kind, c in dxf_entities(path):

        def f(k, c=c):
            return [float(v) for v in c.get(k, [])]

        if f("230") and f("230")[0] < 0:
            sys.exit(f"{kind} with a mirrored extrusion direction: not handled")
        if kind == "LINE":
            res.append(("L", (f("10")[0], f("20")[0]), (f("11")[0], f("21")[0])))
        elif kind == "ARC":
            res.append(("A", (f("10")[0], f("20")[0]), f("40")[0], f("50")[0], f("51")[0]))
        elif kind == "CIRCLE":
            res.append(("C", (f("10")[0], f("20")[0]), f("40")[0]))
        elif kind == "LWPOLYLINE":
            if any(abs(b) > 1e-9 for b in f("42")):
                sys.exit("LWPOLYLINE with bulges: not handled")  # shortcut: none in this drawing
            pts = list(zip(f("10"), f("20")))
            closed = int(c.get("70", ["0"])[0]) & 1
            res += [("L", pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts) if closed else len(pts) - 1)]
    return res


def ends(s):
    if s[0] == "L":
        return s[1], s[2]
    (cx, cy), r, a0, a1 = s[1:]
    return tuple((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (a0, a1))


def loops(segs, tol=0.05):
    """Closed chains of segments, by pairing each end with the nearest other segment's end."""
    pts = [p for s in segs for p in ends(s)]
    mate = {}
    for i, p in enumerate(pts):
        d, j = min((math.hypot(p[0] - q[0], p[1] - q[1]), j) for j, q in enumerate(pts) if j // 2 != i // 2)
        if d < tol:
            mate[i] = j
    used, out = set(), []
    for s0 in range(len(segs)):
        if s0 in used:
            continue
        loop, e, ok = [s0], 2 * s0 + 1, True
        used.add(s0)
        while True:
            m = mate.get(e)
            if m is None or (m // 2 != s0 and m // 2 in used):
                ok = False
                break
            if m // 2 == s0:
                break
            used.add(m // 2)
            loop.append(m // 2)
            e = m ^ 1
        if ok:
            out.append([segs[i] for i in loop])
    return out


def bbox(loop):
    pts = [p for s in loop for p in ends(s)]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def board_dxf(src):
    x0, y0, x1, y1 = TOP_VIEW

    def inside(p):
        return x0 < p[0] < x1 and y0 < p[1] < y1

    segs = [s for s in curves(src) if s[0] in "LA" and all(inside(p) for p in ends(s))]
    found = loops(segs)
    outline = max(found, key=lambda lp: (bbox(lp)[2] - bbox(lp)[0]) * (bbox(lp)[3] - bbox(lp)[1]))
    ox0, oy0, ox1, oy1 = bbox(outline)

    def within(b):
        return ox0 < b[0] and b[2] < ox1 and oy0 < b[1] and b[3] < oy1

    holes = [lp for lp in found if lp is not outline and within(bbox(lp))]
    circles = [s for s in curves(src) if s[0] == "C" and s[2] > 0.2 and within(bbox([("A", s[1], s[2], 0, 360)]))]
    assert len(outline) > 100 and abs(ox1 - ox0 - 233.3) < 0.1, "the outline is not the board's"
    dx, dy = SHEET_TO_CASE
    out = ["0", "SECTION", "2", "ENTITIES"]
    for s in [*outline, *(s for lp in holes for s in lp), *circles]:
        if s[0] == "L":
            out += [
                "0",
                "LINE",
                "8",
                "0",
                "10",
                s[1][0] + dx,
                "20",
                s[1][1] + dy,
                "11",
                s[2][0] + dx,
                "21",
                s[2][1] + dy,
            ]
        elif s[0] == "A":
            out += ["0", "ARC", "8", "0", "10", s[1][0] + dx, "20", s[1][1] + dy, "40", s[2], "50", s[3], "51", s[4]]
        else:
            out += ["0", "CIRCLE", "8", "0", "10", s[1][0] + dx, "20", s[1][1] + dy, "40", s[2]]
    out += ["0", "ENDSEC", "0", "EOF"]
    path = os.path.join(HERE, "units", "mainboard-outline.dxf")
    with open(path, "w") as f:
        f.write("\n".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in out) + "\n")
    print(f"{path}: outline of {len(outline)} curves, {len(holes)} cut-out loops, {len(circles)} holes")


def cards_step(src):
    tmp = tempfile.mkdtemp(prefix="fw-cards-")
    path = os.path.join(HERE, "units", "expansion-cards.step")
    script = os.path.join(tmp, "cards.json")
    with open(script, "w") as f:
        json.dump({"commands": [{"command": "file.export", "params": {"path": path, "bodies": CARDS}}]}, f)
    subprocess.run([SC, "run", script, "--in", src, "--quiet"], check=True)
    print(f"{path}: {', '.join(CARDS)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__ or "usage: python3 trim.py <fw_main_pcb_generic_2_w_fan_2.dxf> <Framework Laptop 13 CAD.stp>")
    board_dxf(sys.argv[1])
    cards_step(sys.argv[2])
