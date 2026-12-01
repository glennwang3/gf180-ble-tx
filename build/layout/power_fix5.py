#!/usr/bin/env python3
"""Post-route reinforcement of ANT (PA drain), VSS and the PA's own wiring in PLL_C5 (2026-11-30); runs between route5.py
and supply_fix5.py (VDD).  PDK tech LEF, DC average: 0.18 mA per via, 0.67 mA/um Metal1..4, 1.5 mA/um Metal5.
Sized for 12 mA in the PA (6.9 mA at FF/-40 on channel 37; 12 - 13 mA while its gate idles) and 26 mA on vss.

  * PA (top-level metal over RF_CHAIN_PA, no device changes): 6 stacks Via1..3 per drain strip instead of 1; on every
    source strip Via1 / Via2 and Metal2 / Metal3 fingers in parallel with the (wider) Metal1, into a Metal1..5 landing
  * ANT: Metal5 4.3 um + Metal2 8.4 um in parallel up the corridor and past the supply bars, ending on a 45 um wide
    Metal2 bar over all eight asig_5p0 fingers of its pad (N12 in the v9 frame).  The signals that cross it on Metal4 (TAIL_BIAS, reset_n, DAC_M,
    PFD_FB, v_ctrl) are shielded from its Metal2 by VSS Metal3
  * VSS: the riser's Metal5 4.4 um + Metal3 + Metal1 (+ Metal2 / Metal4 where free), wider Metal5 to the chain, bias strap
    and regulator, arrays along the chain's VSS (and VDD) rail, and on the router's own Metal4 / Metal5 overlaps
Every plate is clipped to clear other nets' metal (flat connectivity extraction, pwrmetal.py), so no routed wire moves:
shapes are only added, on ANT, VSS and VDD, in the top cell.
    python3 power_fix5.py IN.gds OUT.gds
"""
import json
import os
import sys
import klayout.db as db
import padpins
import pwrmetal

HERE = os.path.dirname(os.path.abspath(__file__))
LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0),
      "v4": (41, 0), "m5": (81, 0)}
METS = ("m1", "m2", "m3", "m4", "m5")
VIAS = (("v1", "m1", "m2"), ("v2", "m2", "m3"), ("v3", "m3", "m4"), ("v4", "m4", "m5"))
SPACE = {"m1": 300, "m2": 450, "m3": 450, "m4": 500, "m5": 600}      # nm to other nets (rules: 230 .. 300, M5 460 / 600)
CLOSE = {"m1": 160, "m2": 160, "m3": 160, "m4": 160, "m5": 310}        # fills same-net gaps below 2 x this (nm)
MIMSP = {"m4": 2600, "m5": 1200}                                        # nm to FuseTop
PITCH, VIA = 700, 260
YTOP = 230.82                                                           # frame top edge (route5.FRAME_TOP)
# centre of the ANT pad's eight terminals (N12 in the v9 frame, N13 in EV2; padpins.py), PLL frame
_J = json.load(open(os.path.join(HERE, "lm5", "pins_c5.json")))
AX = round(_J["frame"][0] + padpins.table({705.0: "v9", 1005.0: "ev2"}[round(_J["frame"][2] - _J["frame"][0], 1)])["pins"]["ANT"]["center"], 3)
AL, AR = round(AX - 22.45, 3), round(AX + 22.45, 3)                     # the 44.9 um Metal2 bar over the eight terminals

# PA device (PLL frame): strips along x, rows along y
DRAIN_Y = [round(60.30 + 1.6 * k, 3) for k in range(8)]
SRC_Y = [59.36] + [round(61.10 + 1.6 * k, 3) for k in range(7)] + [72.44]
DRAIN_VX = (-32.19, -31.67, -30.63, -30.11, -29.59)                     # + the cell's own stack at -31.15
SRC_VX = tuple(round(-31.93 + 0.52 * k, 3) for k in range(6))
XD1 = -29.41                                                            # right end of the drain metal


def pa_shapes():
    out = []                                                            # (net, layer, x0, y0, x1, y1), drawn as is
    for y in DRAIN_Y:
        out.append(("ANT", "m1", -32.63, y - 0.19, XD1, y + 0.19))
        for l in ("m2", "m3"):
            out.append(("ANT", l, -32.39, y - 0.20, XD1, y + 0.20))
        for x in DRAIN_VX:
            for v in ("v1", "v2", "v3"):
                out.append(("ANT", v, x - 0.13, y - 0.13, x + 0.13, y + 0.13))
    out.append(("ANT", "m4", -32.0, 60.0, XD1, 72.4))                   # (0.31 um to the cell's VSS Metal4 strap)
    for y in SRC_Y:
        out.append(("VSS", "m1", -31.60, y - 0.35, -28.50, y + 0.35))
        for l in ("m2", "m3"):
            out.append(("VSS", l, -32.12, y - 0.30, -28.80, y + 0.30))
        for x in SRC_VX:
            for v in ("v1", "v2"):
                out.append(("VSS", v, x - 0.13, y - 0.13, x + 0.13, y + 0.13))
    # VCO ground landing: via4 from the added Metal5 down to the VCO's Metal4 strap (x -3.99 .. -1.47, y -6.59 .. -6.19)
    out.append(("VSS", "m5", -3.40, -6.55, -1.50, -6.00))
    for x in (-3.15, -2.45, -1.75):
        out.append(("VSS", "v4", x - 0.13, -6.50, x + 0.13, -6.24))
    return out


PLATES = [
    # ---------------------------------------------------------------------------------------------- ANT
    # PA: Metal4 / Metal5 collector, west of the gate bar down to Metal3 / Metal2
    ("ANT", "m4", -41.0, 59.4, XD1, 74.7), ("ANT", "m5", -41.2, 59.6, -30.6, 75.0),
    ("ANT", "m3", -41.0, 59.4, -34.6, 74.9), ("ANT", "m2", -41.0, 59.4, -34.6, 74.9),
    ("ANT", "m3", -34.7, 73.2, -31.0, 75.0), ("ANT", "m2", -34.7, 73.2, -29.6, 75.0),
    # corridor
    ("ANT", "m5", -34.9, 74.5, -30.6, 190.2), ("ANT", "m5", -35.4, 190.0, -30.6, 229.92),
    ("ANT", "m2", -38.6, 74.8, -29.5, 84.0), ("ANT", "m2", -38.6, 83.0, -26.95, 103.0), ("ANT", "m2", -34.3, 97.2, -25.9, 135.5), ("ANT", "m2", -36.8, 106.4, -25.9, 135.5),
    ("ANT", "m2", -38.5, 135.0, -25.9, 222.5),
    *[("ANT", l, -34.2, ya, -31.0, yb) for l in ("m3", "m4") for ya, yb in ((83.5, 93.5), (106.0, 114.0), (128.0, 135.0), (158.0, 170.5))],
    ("ANT", "m2", -34.7, 72.5, -33.1, 75.0), ("ANT", "m2", -41.0, 74.0, -38.0, 86.0),
    # pin: Metal2 bar over the eight ASIG5V fingers of the pad (AX +- 22.2), fed from Metal3..5
    ("ANT", "m2", AL, 222.0, AR, YTOP),
    ("ANT", "m3", AL, 227.8, AR, 229.92), ("ANT", "m4", AL, 227.8, AR, 229.92),
    ("ANT", "m5", AL, 227.42, AR, 229.92),
    # ---------------------------------------------------------------------------------------------- VSS
    # PA landing (Metal1..5) east of the PA
    ("VSS", "m1", -28.9, 58.34, -19.0, 75.0), ("VSS", "m2", -29.0, 58.34, -19.0, 74.0),
    ("VSS", "m3", -29.0, 58.34, -16.0, 74.7), ("VSS", "m4", -29.1, 58.34, -22.5, 74.7),
    ("VSS", "m5", -30.0, 58.6, -22.65, 73.0),
    # riser
    ("VSS", "m5", -30.0, 72.5, -25.4, 159.5), ("VSS", "m3", -30.4, 74.6, -16.0, 190.2),
    ("VSS", "m1", -35.0, 72.4, -19.0, 96.5), ("VSS", "m1", -35.0, 108.0, -12.5, 226.8),
    ("VSS", "m2", -29.05, 73.9, -19.0, 77.0), ("VSS", "m2", -29.05, 76.0, -26.4, 82.5),
    ("VSS", "m2", -26.5, 79.6, -19.0, 96.5), ("VSS", "m2", -25.4, 108.0, -12.5, 226.8),
    *[("VSS", l, x0, 96.0 + 3.0 * i, -19.0 + 1.6 * i, 99.5 + 3.0 * i) for l, x0 in (("m1", -35.0), ("m2", -25.4)) for i in range(4)],
    *[("VSS", "m3", -38.9, ya, -30.0, yb) for ya, yb in ((77.4, 82.6), (94.4, 98.6), (140.9, 145.1), (152.6, 157.0))],
    # (Metal1 / Metal2 go on under the supply bars; Metal1 also in parallel with the vss bar's underpass below ANT)
    ("VSS", "m1", -66.0, 203.3, -34.0, 226.8), ("VSS", "m2", -66.0, 203.3, -39.0, 221.5),
    ("VSS", "m4", -20.85, 66.3, -15.0, 86.5), ("VSS", "m4", -29.6, 155.4, -12.4, 171.4),
    # the vss bar's Metal3 / Metal4 underpass below the ANT Metal5
    ("VSS", "m3", -66.0, 203.3, -12.0, 227.3), ("VSS", "m4", -66.0, 203.3, -12.0, 227.3),
    ("VSS", "m5", -66.0, 203.3, -36.0, 226.82),
    # chain return, chain rail, strap to the bias block / regulator, regulator
    ("VSS", "m5", -29.4, 24.0, -22.65, 59.0), ("VSS", "m5", -29.4, 9.0, -25.0, 24.5),
    *[("VSS", l, -28.9, 8.0, -26.2, 24.6, "quiet") for l in ("m1", "m2", "m3", "m4")],
    *[("VSS", l, -28.9, 24.5, -22.7, 58.5, "quiet") for l in ("m1", "m2", "m3", "m4")],
    ("VSS", "m5", -80.0, 55.3, -24.4, 58.95), ("VSS", "m5", -77.2, -149.2, -73.15, 56.0),
    # prescaler / VCO / divider branches
    ("VSS", "m4", -11.9, 15.4, -4.9, 21.4), ("VSS", "m4", -16.65, 70.5, -10.0, 73.0),
    ("VSS", "m4", -15.1, 17.9, -9.3, 23.1), ("VSS", "m4", -7.2, 12.9, -4.9, 16.0),
    ("VSS", "m5", -16.65, 18.97, -10.2, 24.0), ("VSS", "m5", -29.4, 24.2, -13.2, 28.6),
    ("VSS", "m5", -22.8, 28.5, -20.0, 31.0), ("VSS", "m4", -6.9, 15.4, -1.9, 17.4),
    ("VSS", "m3", -15.1, 17.7, -4.9, 21.6), ("VSS", "m3", -6.9, 15.3, -4.9, 17.8),
    # VCO ground: more via4 at its landing, a second landing on the existing Metal4 wire at y 11.6
    ("VSS", "m5", -4.14, -6.55, -1.4, -5.2), ("VSS", "m5", -8.3, -4.6, -5.5, -2.7),
    ("VSS", "m4", -7.53, 11.42, -2.9, 13.3), ("VSS", "m4", -4.0, 7.5, -2.1, 11.9),
    # ---------------------------------------------------------------------------------------------- VDD: chain rail
    # only beside S6 / S7 (y >= 42), where the rail's vias need it: from y 8 up (main 993cc34, b195f8e) it added 0.2 .. 0.7 fF
    # to the chain's internal wires, mainly the small first stages, and cost output power at SS/85
    *[("VDD", l, -43.6, 42.0, -41.6 if l != "m4" else -41.4, 57.4, "quiet") for l in ("m1", "m2", "m3", "m4")],
    ("VDD", "m5", -43.4, 43.0, -41.0, 54.6),
    # ... and two 0.8 um Metal5 pieces: VTN / prescaler / VCO feed, feed of the blocks west of the bias block
    ("VDD", "m5", -23.4, 4.3, -21.2, 7.0), ("VDD", "m5", -78.9, 104.0, -74.5, 110.0),
]
# windows for via arrays: (net, levels, x0, y0, x1, y1)
VIAWIN = [
    ("ANT", "v2 v3 v4", -41.3, 59.3, -29.4, 75.0), ("ANT", "v2 v3 v4", -34.3, 83.0, -30.9, 171.0),
    ("ANT", "v2 v3 v4", AL - 0.1, 221.9, AR + 0.1, 230.0),
    ("VSS", "v1 v2 v3 v4", -29.2, 58.2, -15.9, 77.1), ("VSS", "v3 v4", -20.9, 66.2, -14.9, 87.6),
    ("VSS", "v1 v2", -29.2, 79.5, -18.9, 96.6), ("VSS", "v1 v2", -26.3, 118.0, -12.4, 126.0),
    ("VSS", "v1 v2 v3 v4", -30.1, 155.3, -12.3, 171.5), ("VSS", "v3 v4", -66.1, 203.2, -36.0, 227.4),
    ("VSS", "v3 v4", -30.0, 203.2, -12.0, 227.4),
    ("VSS", "v1 v2 v3 v4", -29.2, 4.5, -22.6, 58.6), ("VSS", "v3 v4", -15.3, 12.8, -1.8, 23.3),
    ("VSS", "v1 v2", -26.3, 204.0, -12.4, 226.9), ("VSS", "v1 v2", -66.1, 203.2, -38.9, 221.6),
    ("VSS", "v4", -7.6, -5.0, -2.8, 13.4), ("VSS", "v4", -4.2, -6.7, -1.3, -5.1),
    ("VSS", "v4", -75.2, -149.3, -73.1, -13.0),
    ("VSS", "v3 v4", -16.7, 70.4, -9.9, 73.1),
    ("VDD", "v1 v2 v3 v4", -43.7, 4.5, -41.3, 57.5),
]


def rbox(x0, y0, x1, y1):
    return db.Box(*[round(v * 200) * 5 for v in (x0, y0, x1, y1)])


def via_array(lap, taken):
    """via squares on a 0.70 um grid inside each polygon of `lap` (already shrunk by the enclosure), clear of `taken`"""
    r = db.Region()
    for p in (lap - taken).merged().each():
        bb, inside = p.bbox(), db.Region(p)
        nx, ny = (bb.width() - VIA) // PITCH + 1, (bb.height() - VIA) // PITCH + 1
        if nx < 1 or ny < 1:
            continue
        ox = (bb.left + (bb.width() - VIA - (nx - 1) * PITCH) // 2) // 5 * 5
        oy = (bb.bottom + (bb.height() - VIA - (ny - 1) * PITCH) // 2) // 5 * 5
        c = db.Region()
        for i in range(nx):
            for k in range(ny):
                x, y = ox + i * PITCH, oy + k * PITCH
                c.insert(db.Box(x, y, x + VIA, y + VIA))
        r += c.inside(inside)
    r = r.merged()
    bad = r.space_check(360).polygons()                                 # neighbouring pieces: keep the spacing
    if not bad.is_empty():
        drop = r.interacting(bad.sized(5))
        kept = r - drop
        for p in drop.each():
            q = db.Region(p)
            if (q.sized(360) & kept).is_empty():
                kept += q
        r = kept.merged()
    return r


def main(src, dst):
    j = json.load(open(os.path.join(HERE, "lm5", "pins_c5.json")))
    e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
    keep = pwrmetal.power_metal(src, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"], "ANT": e["ANT"]})
    fly, nets = keep[0], keep[2]
    flat = fly.top_cell()
    allm = {k: db.Region(flat.begin_shapes_rec(fly.layer(*LD[k]))).merged() for k in LD}
    fuse = db.Region(flat.begin_shapes_rec(fly.layer(75, 0))).merged()
    ly = db.Layout(); ly.read(src)
    top = ly.cell("PLL_C5")
    own = {n: {k: nets[n][LD[k]].merged() for k in LD} for n in nets}
    old = {n: {k: own[n][k].dup() for k in LD} for n in nets}
    add = {n: {k: db.Region() for k in LD} for n in nets}
    # 1. the PA's explicit shapes
    for n, l, *b in pa_shapes():
        add[n][l].insert(rbox(*b))
    for n in nets:
        for k in LD:
            add[n][k].merge()
            own[n][k] = (own[n][k] + add[n][k]).merged()
            allm[k] = (allm[k] + add[n][k]).merged()
    for k in METS:                                                       # minimum spaces of the hand-drawn PA metal
        for n in nets:
            assert (add[n][k].sized(235 if k == "m1" else 290) & (allm[k] - own[n][k])).is_empty(), ("PA spacing", n, k)
    # 2. the plates, ANT first ("quiet" ones keep 0.4 um away from every signal wire on Metal1..4, also above / below it)
    sig = db.Region()
    for k in ("m1", "m2", "m3", "m4"):
        sig += (allm[k] - own["ANT"][k] - own["VSS"][k] - own["VDD"][k])
    sig = sig.merged().sized(400)
    for n in ("ANT", "VSS", "VDD"):
        for k in METS:
            want, qw = db.Region(), db.Region()
            for p in PLATES:
                if p[0] == n and p[1] == k:
                    (qw if len(p) > 6 else want).insert(rbox(*p[2:6]))
            want += qw.merged() - sig
            if want.is_empty():
                continue
            other = allm[k] - own[n][k]
            # the PA fingers / drain pads of the neighbour net only need the plain minimum space
            paother = db.Region()
            for m in nets:
                if m != n:
                    paother += add[m][k] if k in ("m1", "m2", "m3") else db.Region()
            pa = paother.merged()
            block = (other - pa).sized(SPACE[k]) + pa.sized(320)
            if k in MIMSP:
                block += fuse.sized(MIMSP[k])
            free = (want.merged() - block.merged()).sized(-250).sized(250)
            assert (free.sized(290) & other).is_empty(), ("plate spacing", n, k)
            new = (free - own[n][k]).merged()
            own[n][k] = (own[n][k] + free).merged()
            # narrow gaps between the new metal and the net's older metal
            gap = (own[n][k].sized(CLOSE[k]).sized(-CLOSE[k]) - own[n][k]).interacting(new.sized(10)) - block
            own[n][k] = (own[n][k] + gap).merged()
            add[n][k] = (add[n][k] + new + gap).merged()
            allm[k] = (allm[k] + free + gap).merged()
    # 3. via arrays in the windows, and (VSS) on every overlap of the top cell's own Metal4 and Metal5
    tl = {k: db.Region(top.shapes(ly.layer(*LD[k]))) & old["VSS"][k] for k in ("m4", "m5")}
    for n in ("ANT", "VSS", "VDD"):
        for v, a, b in VIAS:
            win = db.Region()
            for w in VIAWIN:
                if w[0] == n and v in w[1].split():
                    win.insert(rbox(*w[2:]))
            if n == "VSS" and v == "v4":
                win += tl["m4"] & tl["m5"] & db.Region(rbox(-600.0, -200.0, 200.0, 160.0))      # (not the bars)
            if win.is_empty():
                continue
            lap = (own[n][a] & own[n][b] & win.merged()).sized(-70)
            r = via_array(lap, allm[v].sized(360) + (fuse.sized(2600) if v == "v4" else db.Region()))
            add[n][v] = (add[n][v] + r).merged()
            own[n][v] = (own[n][v] + r).merged()
            allm[v] = (allm[v] + r).merged()
    for n in nets:
        for k, r in add[n].items():
            if not r.is_empty():
                top.shapes(ly.layer(*LD[k])).insert(r)
        print(f"added on {n}: " + ", ".join((f"{k} {r.area() / 1e6:.0f} um2" if k in METS else f"{k} {r.count()} vias")
                                            for k, r in add[n].items() if not r.is_empty()), flush=True)
    ly.write(dst)


if __name__ == "__main__":
    main(*sys.argv[1:3])
