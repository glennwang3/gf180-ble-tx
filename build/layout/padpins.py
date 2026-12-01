#!/usr/bin/env python3
"""Where the Chip 13 padframe expects E03's connections, in block coordinates.

PADFRAME=v9 (default): the Chip 13 padring floorplan v9 (user, 2026-11-28 and 2026-12-01).  E03 = block CV7, 705 x 1110 um at
   (965, 1475): the organizers' CV (495 x 1110 um at the same origin) made wider, pads N07 .. N13 =
   vss, reset_n, clk, clk_fdbk, Tx, ANT, vdd.  v_ctrl uses the borrowed pad N06 (an asig_5p0 left of the block), joined by a hand-drawn
   strap after integration: its pin is Metal2 in the block's top-left corner, the point closest to N06.
   CV7 is not in the organizers' blocks.data (it says so in the picture).
PADFRAME=ev2: the organizers' public floorplan: EV2, 1005 x 605 um at (965, 1980), pads N07 .. N14 in info.yaml order.

Both use the same pads: 75 um cells on a 100 um pitch, N01 at x 380 .. 455, rotated by 180 degrees, core edge at y 2585 = the top edge
of both blocks (measured on two 2025 chips with the same 2935 um die and template; the v9 picture agrees within 2 um).
Terminals and their shapes come from the PDK LEFs; only Metal2 fingers reach the pad cells' core edge.  Pin names are the
ones the organizers' padframe tool generates (<name>_IN / <name>_OUT for the bidirectional pad's Y / A).
Writes lm5/padpins.json and prints the table.        python3 padpins.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
LEF = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/lef/gf180mcu_fd_io__%s.lef"
CELLW, PITCH, N01 = 75.0, 100.0, 380.0
TERM = {"dvss": ["DVSS"], "dvdd": ["DVDD"], "asig_5p0": ["ASIG5V"], "in_c": ["Y", "PU", "PD"], "in_s": ["Y", "PU", "PD"],
        "bi_t": ["Y", "A", "OE", "IE", "PU", "PD", "CS", "SL", "PDRV0", "PDRV1"]}
FRAMES = {
    "v9": {"block": {"name": "CV7", "x": 965.0, "y": 1475.0, "w": 705.0, "h": 1110.0, "first_pad": 7},
           "pads": [(7, "vss", "dvss"), (8, "reset_n", "in_c"), (9, "clk", "in_s"), (10, "clk_fdbk", "bi_t"),
                    (11, "Tx", "in_c"), (12, "ANT", "asig_5p0"), (13, "vdd", "dvdd")],
           "hand": {"v_ctrl": {"pad": 6, "cell": "asig_5p0", "width": 3.0, "height": 3.0}}},
    "ev2": {"block": {"name": "EV2", "x": 965.0, "y": 1980.0, "w": 1005.0, "h": 605.0, "first_pad": 7},
            "pads": [(7, "vss", "dvss"), (8, "reset_n", "in_c"), (9, "clk", "in_s"), (10, "clk_fdbk", "bi_t"),
                     (11, "v_ctrl", "asig_5p0"), (12, "Tx", "in_c"), (13, "ANT", "asig_5p0"), (14, "vdd", "dvdd")],
            "hand": {}},
}


def frame_name():
    n = os.environ.get("PADFRAME", "v9")
    assert n in FRAMES, (n, "PADFRAME must be one of", sorted(FRAMES))
    return n


def lef_top(cell):
    """{pin: [(layer, x1, x2)]} of the rectangles that reach the cell's core edge (y = cell height)"""
    t = open(LEF % cell).read()
    w, h = [float(x) for x in re.search(r"SIZE\s+([0-9.]+)\s+BY\s+([0-9.]+)", t).groups()]
    assert w == CELLW, (cell, w)
    out = {}
    for m in re.finditer(r"\n\s*PIN (\S+)\s(.*?)\n\s*END \1", t, re.S):
        layer = None
        for ln in m.group(2).splitlines():
            q = ln.split()
            if q[:1] == ["LAYER"]:
                layer = q[1]
            elif q[:1] == ["RECT"]:
                x1, y1, x2, y2 = [float(v) for v in q[1:5]]
                if y2 >= h - 0.001:
                    out.setdefault(m.group(1), []).append((layer, x1, x2))
    return out


def pin_name(pad, cell, term):
    if cell in ("dvss", "dvdd", "asig_5p0"):
        return pad
    if cell == "bi_t":
        return pad + {"Y": "_IN", "A": "_OUT"}.get(term, "_" + term)
    return pad if term == "Y" else f"{pad}_{term}"


def terminal(slot, cell, term, x0):
    """rectangles of a pad cell's terminal in block coordinates (pad rotated by 180 degrees: cell x -> left + width - x)"""
    left = N01 + PITCH * (slot - 1)
    r = [[l, round(left + CELLW - b - x0, 3), round(left + CELLW - a - x0, 3)] for l, a, b in lef_top(cell).get(term, [])]
    assert r, (slot, cell, term, "no shape at the core edge")
    return sorted(r)


def table(frame=None):
    frame = frame or frame_name()
    f = FRAMES[frame]
    B = f["block"]
    res = {"frame": frame, "block": B, "pins": {}, "hand": {}}
    for slot, pad, cell in f["pads"]:
        for term in TERM[cell]:
            res["pins"][pin_name(pad, cell, term)] = {
                "pad": f"N{slot:02d}", "cell": cell, "term": term,
                "center": round(N01 + PITCH * (slot - 1) + CELLW / 2 - B["x"], 3), "rects": terminal(slot, cell, term, B["x"])}
    for pad, h in f["hand"].items():
        # the pin: Metal2 in the top-left corner (x 0 .. width, y block height - height .. block height)
        res["pins"][pad] = {"pad": f"N{h['pad']:02d} (hand strap)", "cell": h["cell"], "term": "ASIG5V",
                            "center": round(N01 + PITCH * (h["pad"] - 1) + CELLW / 2 - B["x"], 3), "hand": True,
                            "rects": [["Metal2", 0.0, h["width"]]], "height": h["height"],
                            "pad_rects": terminal(h["pad"], h["cell"], "ASIG5V", B["x"])}
        res["hand"][pad] = h["pad"]
    return res


if __name__ == "__main__":
    r = table()
    json.dump(r, open(os.path.join(HERE, "lm5", "padpins.json"), "w"), indent=1)
    b = r["block"]
    print(f"frame {r['frame']}: block {b['name']}, {b['w']:g} x {b['h']:g} um at ({b['x']:g}, {b['y']:g})")
    for n, p in r["pins"].items():
        q = p["rects"]
        print(f"{p['pad']:16s} (centre x {p['center']:7.2f}) {p['cell']:8s} {p['term']:6s} -> {n:15s} {len(q)} x {q[0][0]} "
              f"[{', '.join(f'{a:.2f}..{c:.2f}' for _, a, c in q[:3])}{' ...' if len(q) > 3 else ''}]" +
              (f"; pad terminals at {p['pad_rects'][0][1]:.2f} .. {p['pad_rects'][-1][2]:.2f}" if p.get("hand") else ""))
