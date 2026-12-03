#!/usr/bin/env python3
"""Where the Chipathon 2026 padframe expects E03's connections (block EV2, pads N07.. in info.yaml order).
Sources: d-m-bailey/padring_chipathon2026 (blocks.data: EV2 = 1005 x 605 um at (965, 1980), pads N07-N16; ChatGPT_spec.md:
pins at the pad cells' own terminals, 1 um into the block; names), pad cells of the PDK (LEF) and the pad positions of the
2025 chips (north pads: 75 um cells on a 100 um pitch, N01 at x 380 .. 455, rotated by 180 degrees, core edge at y 2585 =
the top edge of EV2).
Writes lm5/ev2pads.json: per block pin the pad, the pad terminal and its rectangles at the block's top edge in block
coordinates ([layer, x1, x2]), and prints them.        python3 ev2pads.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
LEF = "/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/lef/gf180mcu_fd_io__%s.lef"
BLOCK = {"name": "EV2", "x": 965.0, "y": 1980.0, "w": 1005.0, "h": 605.0, "first_pad": 7}
CELLW, PITCH, N01 = 75.0, 100.0, 380.0
PINS = [("vss", "dvss"), ("reset_n", "in_c"), ("clk", "in_s"), ("clk_fdbk", "bi_t"), ("v_ctrl", "asig_5p0"), ("Tx", "in_c"),
        ("ANT", "asig_5p0"), ("vdd", "dvdd")]                                    # the order of info.yaml's pins
TERM = {"dvss": ["DVSS"], "dvdd": ["DVDD"], "asig_5p0": ["ASIG5V"], "in_c": ["Y", "PU", "PD"], "in_s": ["Y", "PU", "PD"],
        "bi_t": ["Y", "A", "OE", "IE", "PU", "PD", "CS", "SL", "PDRV0", "PDRV1"]}


def lef_top(cell):
    """{pin: [(layer, x1, x2)]} of the rectangles that reach the cell's core edge (y = cell height)"""
    t = open(LEF % cell).read()
    w, h = [float(x) for x in re.search(r"SIZE\s+([0-9.]+)\s+BY\s+([0-9.]+)", t).groups()]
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
    return w, h, out


def pin_name(pad, cell, term):
    if cell in ("dvss", "dvdd", "asig_5p0"):
        return pad
    if cell == "bi_t":
        return pad + {"Y": "_IN", "A": "_OUT"}.get(term, "_" + term)
    return pad if term == "Y" else f"{pad}_{term}"


def table():
    res = {"block": BLOCK, "pins": {}}
    for k, (pad, cell) in enumerate(PINS):
        w, h, top = lef_top(cell)
        assert w == CELLW, (cell, w)
        slot = BLOCK["first_pad"] + k
        left = N01 + PITCH * (slot - 1)                        # chip x of the pad cell's left edge
        for term in TERM[cell]:
            rects = []
            for layer, x1, x2 in top.get(term, []):
                # rotated by 180 degrees: cell x -> left + width - x; then chip -> block coordinates
                a, b = left + w - x2 - BLOCK["x"], left + w - x1 - BLOCK["x"]
                rects.append([layer, round(a, 3), round(b, 3)])
            assert rects, (pad, term, "no shape at the core edge")
            res["pins"][pin_name(pad, cell, term)] = {"pad": f"N{slot:02d}", "cell": cell, "term": term,
                                                        "center": round(left + w / 2 - BLOCK["x"], 3),
                                                        "rects": sorted(rects)}
    return res


if __name__ == "__main__":
    r = table()
    json.dump(r, open(os.path.join(HERE, "lm5", "ev2pads.json"), "w"), indent=1)
    for n, p in r["pins"].items():
        by = {}
        for layer, a, b in p["rects"]:
            by.setdefault(layer, []).append(f"{a:.2f}..{b:.2f}")
        print(f"{p['pad']} (centre x {p['center']:.2f}) {p['cell']:8s} {p['term']:6s} -> {n:15s} " +
              "; ".join(f"{k}: {len(v)} x [{', '.join(v[:4])}{' ...' if len(v) > 4 else ''}{v[-1] if len(v) > 4 else ''}]" for k, v in by.items()))
