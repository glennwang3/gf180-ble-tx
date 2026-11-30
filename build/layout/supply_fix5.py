#!/usr/bin/env python3
"""Post-route VDD reinforcement of PLL_C5 (2026-11-30).  The grid router carried the whole analog VDD (~7.7 mA) under
the bias block's VSS strap on a 0.6 um Metal4 wire with ONE via4 at each end, then on 0.8 um Metal5 (PDK limits, DC
average: 0.18 mA per via, 0.67 mA/um Metal1..4, 1.5 mA/um Metal5).  Sized here for 14 mA:

  * a wide Metal5 trunk from the pin band down past the bias block and the chain to the regulator; it ducks under the
    crossing Metal5 wires on Metal4 (+ Metal3 where it is free)
  * the same treatment for the old underpass, the digital branch (tx / glue_a / pump / PFD) and a direct Metal4 strip
    to the prescaler's VDD rail (kept 2.9 um wide: it runs over the prescaler)
  * via arrays wherever the VDD layers overlap in those windows and on the router's own VDD overlaps (0.70 um pitch)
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

HERE = os.path.dirname(os.path.abspath(__file__))
T = 150.82                                                     # top edge of the circuit (build_top.TOP_Y)
LD = {"m1": (34, 0), "v1": (35, 0), "m2": (36, 0), "v2": (38, 0), "m3": (42, 0), "v3": (40, 0), "m4": (46, 0),
      "v4": (41, 0), "m5": (81, 0)}
SPACE = {"m3": 450, "m4": 500, "m5": 750}                       # nm to other nets (rules: 280 / 300, 280 / 300, 460 / 600)
MIMSP = {"m3": 0, "m4": 2600, "m5": 1200}                       # nm to FuseTop
PLATES = [
    # trunk: pin band -> past the bias block -> chain -> regulator
    ("m5", -65.0, 143.0, -39.0, T + 41.0), ("m5", -65.0, 97.0, -39.0, 143.0), ("m5", -65.0, 80.0, -39.0, 97.0),
    ("m5", -66.0, 58.0, -42.0, 80.0), ("m5", -60.0, 8.0, -42.9, 57.0), ("m5", -68.0, 5.5, -42.9, 13.0),
    ("m5", -68.0, -146.0, -58.0, 12.0),
    # underpasses of the trunk (Metal5 wires at y 143, 96.5, 80 + 78.5, and the VSS strap at y 57)
    ("m4", -65.0, 138.5, -39.0, 148.0), ("m3", -65.0, 138.5, -39.0, 148.0),
    ("m4", -65.0, 93.0, -39.0, 100.5), ("m4", -65.0, 74.5, -39.0, 84.0),
    ("m4", -65.0, 50.0, -42.9, 63.0), ("m3", -65.0, 50.0, -46.0, 63.0),
    # the old single-via underpass beside the bias VSS strap
    ("m5", -80.0, 60.5, -76.0, 69.0), ("m5", -74.0, 60.5, -71.0, 68.37), ("m4", -80.0, 60.0, -71.0, 69.0),
    # digital branch
    ("m5", -103.0, 67.57, -96.0, 70.4), ("m5", -102.4, 61.5, -99.3, 65.4), ("m4", -103.5, 61.5, -96.0, 70.2),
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
# windows for via arrays on existing + new VDD metal: (x0, y0, x1, y1)
VIAWIN = [(-66, 50, -39, 150), (-81, 60, -70.5, 69.5), (-104, 61, -95.5, 70.6), (-3.0, 16.8, 2.1, 33.4),
          (-43.4, 4.0, -40.6, 60.0), (-25.7, 6.7, -21.1, 8.1), (9.5, -2.6, 13.9, 14.1),
          (-106.1, 54.9, -100.9, 60.6), (-138.1, 51.4, -133.4, 56.6)]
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
    win = db.Region()
    for w in VIAWIN:
        win.insert(box(*w))
    # + every overlap of the top cell's own (routed) VDD Metal4 and Metal5: the router's 5-via clusters
    tl = {k: db.Region(top.shapes(ly.layer(*LD[k]))) & vddr[LD[k]] for k in ("m4", "m5")}
    win += tl["m4"] & tl["m5"]
    win.merge()
    nv = {}
    for v, a, b in (("v3", "m3", "m4"), ("v4", "m4", "m5")):
        lap = vdd[a] & vdd[b] & win
        if v == "v3":                                           # only where this script added Metal3
            lap = lap & new["m3"].sized(1)
        ok = lap.sized(-90) - allm[v].sized(360) - fuse.sized(2600)
        r = db.Region()
        for p in ok.merged().each():
            bb = p.bbox()
            inside = db.Region(p)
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
        # arrays of neighbouring pieces: keep the spacing between them
        r = r.merged()
        bad = r.space_check(360).polygons()
        if not bad.is_empty():
            drop = r.interacting(bad.sized(5))
            kept = r - drop
            for p in drop.each():
                q = db.Region(p)
                if (q.sized(360) & kept).is_empty():
                    kept += q
            r = kept.merged()
        nv[v] = r
    for k, r in {**new, **nv}.items():
        top.shapes(ly.layer(*LD[k])).insert(r)
    ly.write(dst)
    print("added on VDD: " + ", ".join(f"{k} {r.area() / 1e6:.0f} um2" for k, r in new.items())
          + ", " + ", ".join(f"{k} {r.count()} vias" for k, r in nv.items()), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
