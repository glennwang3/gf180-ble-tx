#!/usr/bin/env python3
"""Post-route VDD reinforcement of PLL_C5 (2026-11-30).  The grid router carried the whole analog VDD (~7.7 mA) under
the bias block's VSS strap on a 0.6 um Metal4 wire with ONE via4 at each end, then on 0.8 um Metal5 (PDK limits, DC
average: 0.18 mA per via, 0.67 mA/um Metal1..4, 1.5 mA/um Metal5).  Sized here for 14 mA:

  * since 2026-12-01 the supply comes from the south (route5.supply_slim5): a Metal5 trunk from the regulator's vdd bar up to
    the chain, then one Metal4 link under the vss strap and 2.2 um Metal5 to the blocks in the west (1.25 mA)
  * the old underpass beside the bias block's vss strap, the digital branch, and a direct Metal4 strip to the prescaler's
    VDD rail (kept 2.9 um wide: it runs over the prescaler)
  * via arrays sized for their current (VIAWIN), and small ones on the router's own VDD overlaps
Not touched: the VCO cell's own 0.22 um Metal1 supply neck (landing A, 0.28 mA at TT against ~0.15 mA).

Every plate is clipped to clear other nets' metal (they come from a flat connectivity extraction of the routed layout,
pwrmetal.py) and the MIM capacitors, so no routed wire moves: shapes are only added, on the VDD net, in the top cell.
    python3 supply_fix5.py IN.gds OUT.gds
"""
import json
import os
import sys
import klayout.db as db
import pwrmetal
from power_fix5 import via_array

HERE = os.path.dirname(os.path.abspath(__file__))
T = 150.82                                                     # top edge of the circuit (build_top.TOP_Y)
LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0),
      "v4": (41, 0), "m5": (81, 0)}
SPACE = {"m3": 450, "m4": 500, "m5": 750}                       # nm to other nets (rules: 280 / 300, 280 / 300, 460 / 600)
MIMSP = {"m3": 0, "m4": 2600, "m5": 1200}                       # nm to FuseTop
PLATES = [
    # the supply comes from the south (route5.supply_slim5 -> the regulator's vdd bar): 10.6 mA up the trunk to the chain,
    # 1.25 mA from there to the blocks in the west; nothing north of y 69 except the router's wire to the bias block
    ("m5", -68.0, -153.4, -58.0, 15.5), ("m5", -68.0, 5.5, -42.9, 15.5), ("m5", -50.5, 8.0, -42.9, 57.0),
    # inside corners (current crowding); the capacitor's vss strap (decap_fix5.py) is clipped around them
    ("m5", -54.5, 15.2, -50.2, 18.0), ("m5", -52.4, 17.8, -50.2, 20.4), ("m5", -58.2, 1.6, -54.0, 5.8), ("m5", -58.2, -2.2, -56.0, 5.8),
    ("m5", -58.2, -143.2, -52.0, -141.4), ("m5", -58.2, -143.2, -54.2, -139.4), ("m5", -58.2, -143.2, -56.2, -137.0),
    # under the vss strap at y 57 on Metal4, then Metal5 to the west blocks (the router's wire was 0.8 um)
    ("m4", -46.6, 51.4, -43.1, 62.2), ("m5", -46.6, 59.4, -43.1, 68.4), ("m5", -73.1, 66.2, -43.1, 68.4),
    # under the bias block's vss strap: it was 0.6 um Metal4 with one via4 at each end
    ("m5", -80.0, 64.6, -76.0, 69.0), ("m5", -74.0, 65.2, -71.0, 68.4), ("m4", -80.0, 65.4, -68.5, 68.6),
    # digital branch
    ("m5", -103.0, 67.57, -96.0, 70.4), ("m5", -102.4, 61.5, -99.3, 65.4), ("m4", -103.5, 61.5, -99.3, 70.2),
    # prescaler: Metal4 strip from the VDD Metal5 above the VCO straight to the prescaler's Metal4 rail
    ("m4", -2.7, 19.0, 0.2, 33.0), ("m4", 0.0, 17.0, 1.85, 21.0),
    # VCO buffer landing B: more via4.  (Landing A's limit is the 0.22 um Metal1 neck inside the VCO cell: untouched.)
    ("m5", -25.6, 6.8, -21.2, 8.0),
    # landing A: join the routed Metal4 wire to the stack's Metal4 pad (bypasses two single via4 in series)
    ("m4", -4.63, 18.7, -3.8, 20.0),
    # strap to VTN / prescaler / VCO under the VDD_VCO Metal5, widened away from the VTUNE Metal5 (x 8.6, y 3.35)
    ("m4", 9.6, -2.5, 13.8, 14.0), ("m5", 9.6, -2.5, 13.8, 2.2), ("m5", 9.6, 10.75, 13.8, 14.0),
    # router via clusters of the digital branch (1 mA worst case each)
    ("m4", -106.0, 55.0, -101.0, 60.5), ("m5", -106.0, 55.0, -101.0, 60.5),
    ("m4", -138.0, 51.5, -133.5, 56.5), ("m5", -138.0, 51.5, -133.5, 56.5),
]
# windows for via arrays on existing + new VDD metal: (x0, y0, x1, y1, most vias per level)
VIAWIN = [(-50.6, 50.0, -42.8, 57.0, 24), (-50.6, 57.5, -42.8, 63.0, 24), (-80.1, 64.0, -75.9, 69.5, 30), (-74.1, 64.0, -68.4, 69.5, 36),
          (-104, 61, -95.5, 66.0, 16), (-104, 66.0, -95.5, 70.6, 16), (-3.0, 16.8, 2.1, 33.4, 40), (-43.4, 4.0, -40.6, 60.0, 110),
          (-25.7, 6.7, -21.1, 8.1, None), (9.5, -2.6, 13.9, 4.0, 30), (9.5, 10.0, 13.9, 14.1, 30),
          (-106.1, 54.9, -100.9, 60.6, 16), (-138.1, 51.4, -133.4, 56.6, 16)]
PITCH, VIA = 700, 260


def box(x0, y0, x1, y1):
    return db.Box(*[round(v * 200) * 5 for v in (x0, y0, x1, y1)])


def main(src, dst):
    j = json.load(open(os.path.join(HERE, "lm5", "pins_c5.json")))
    e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
    keep = pwrmetal.power_metal(src, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"]})
    flat, vddr = keep[0].top_cell(), keep[2]["VDD"]
    allm = {k: db.Region(flat.begin_shapes_rec(keep[0].layer(*LD[k]))).merged() for k in LD}
    fuse = db.Region(flat.begin_shapes_rec(keep[0].layer(75, 0))).merged()
    ly = db.Layout(); ly.read(src)
    top = ly.cell("PLL_C5")
    vdd, new = {}, {}
    for k in ("m3", "m4", "m5"):
        own = vddr[LD[k]].merged()
        other = allm[k] - own
        want = db.Region()
        for p in PLATES:
            if p[0] == k:
                want.insert(box(*p[1:]))
        free = want.merged() - other.sized(SPACE[k]) - (fuse.sized(MIMSP[k]) if MIMSP[k] else db.Region())
        free = free.sized(-400).sized(400)                      # no slivers below 0.8 um
        new[k] = (free - own).merged()
        vdd[k] = (own + free).merged()
        assert (free.sized(SPACE[k] - 10) & other).is_empty(), k
    # drop islands: every piece must end up connected (checked after the vias, by LVS and by the grid solver)
    wins = [(db.Region(box(*w[:4])), w[4]) for w in VIAWIN]
    # + every overlap of the top cell's own (routed) VDD Metal4 and Metal5: the router's 5-via clusters
    tl = {k: db.Region(top.shapes(ly.layer(*LD[k]))) & vddr[LD[k]] for k in ("m4", "m5")}
    wins.append((tl["m4"] & tl["m5"] & db.Region(box(-600.0, -200.0, 68.0, 160.0)), None))
    nv = {"v3": db.Region(), "v4": db.Region()}
    for v, a, b in (("v3", "m3", "m4"), ("v4", "m4", "m5")):
        for win, nmax in wins:
            lap = vdd[a] & vdd[b] & win
            if v == "v3":                                           # only where this script added Metal3
                lap = lap & new["m3"].sized(1)
            if lap.is_empty():
                continue
            r = via_array(lap.sized(-90), allm[v].sized(360) + fuse.sized(2600), nmax)
            nv[v] = (nv[v] + r).merged()
            allm[v] = (allm[v] + r).merged()
    for k, r in {**new, **nv}.items():
        top.shapes(ly.layer(*LD[k])).insert(r)
    ly.write(dst)
    print("added on VDD: " + ", ".join(f"{k} {r.area() / 1e6:.0f} um2" for k, r in new.items())
          + ", " + ", ".join(f"{k} {r.count()} vias" for k, r in nv.items()), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
