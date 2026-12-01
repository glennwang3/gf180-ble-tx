#!/usr/bin/env python3
"""Post-route placement of DECAP_100P (build_decap.py: ~102 pF MIM over MOS, vdd - vss) below the regulator, and its wiring.
Runs after power_fix5.py and supply_fix5.py (lm5/iter5.sh).  Only the capacitor cell and metal / vias on VDD and VSS are
added; every plate is clipped to clear other nets' metal (flat connectivity, pwrmetal.py), so no routed wire moves.

  VDD  the regulator's Metal5 vdd bar (y -148.6), made taller: the chip's supply comes through it (route5.supply_slim5).
       A 3.2 um Metal3 header over the capacitor's strips and one 25 um wide tie up to the bar (up to 170 via3 / via4)
  VSS  Metal5 landing on the cell's top plates; a 6.2 um Metal5 strap in the gap between the vdd trunk and the regulator's
       MIMs (x -57.4 .. -51.2, next to the trunk: low loop inductance), under the vdd bar on Metal4, up to the ground of
       the PA driver chain; plus a Metal4 link to the regulator's vss strap, under the reset_n Metal5
    python3 decap_fix5.py IN.gds OUT.gds
"""
import json
import os
import sys
import klayout.db as db
import pwrmetal
from power_fix5 import LD, METS, VIAS, SPACE, CLOSE, MIMSP, rbox, via_array

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = "DECAP_100P"
X0, Y0 = -80.0, -281.5                                        # cell origin (PLL frame)
# one wide tie from the capacitor's Metal3 (strip 2, next to the vdd trunk) to the vdd bar: with several ties the dc supply
# current also ran through the narrow Metal3 joints inside the cell
FX, FW = (-31.0,), 12.5
PLATES = [
    # ------------------------------------------------------------------------------------------------ VSS
    ("VSS", "m5", -76.0, -163.5, -46.0, -154.3),             # landing on the capacitor's top plates (they are joined inside)
    ("VSS", "m4", -61.6, -159.2, -46.0, -149.8), ("VSS", "m4", -61.6, -150.0, -53.0, -141.6),      # under the vdd bar
    ("VSS", "m4", -56.8, -142.0, -53.5, -129.6),
    ("VSS", "m5", -57.4, -142.3, -51.2, 4.9),                 # strap next to the vdd trunk
    ("VSS", "m5", -57.4, -12.4, -24.1, 4.9),                  # ... to the chain's ground
    ("VSS", "m4", -29.1, -1.2, -26.4, 8.4),
    ("VSS", "m4", -75.9, -158.4, -70.0, -143.0),              # link to the regulator's vss strap
    # ------------------------------------------------------------------------------------------------ VDD
    # the regulator's 5.6 um bar made 9 - 10 um tall (14 mA); one Metal3 finger per capacitor strip, strip 1 through strip 2
    ("VDD", "m5", -44.1, -153.6, 84.0, -147.5), ("VDD", "m5", -66.0, -153.6, -44.0, -148.4),
    *[("VDD", l, round(x - FW, 3), y0, round(x + FW, 3), -149.6) for x in FX for l, y0 in (("m3", -160.6), ("m4", -153.6))],
    ("VDD", "m3", -79.3, -160.6, 106.5, -157.4),              # header over the six strips
]
VIAWIN = [
    ("VSS", "v4", -61.7, -159.3, -45.9, -154.2, 110), ("VSS", "v4", -57.5, -142.2, -51.1, -129.5, 60),
    ("VSS", "v4", -29.2, -1.3, -26.3, 5.0, 40), ("VSS", "v4", -75.3, -149.4, -73.0, -142.9, 12),
    ("VSS", "v4", -76.0, -158.5, -69.9, -154.2, 20),
    *[("VDD", "v3 v4", x - FW - 0.1, -153.7, x + FW + 0.1, -149.5, 170) for x in FX],
]


def main(src, dst):
    j = json.load(open(os.path.join(HERE, "lm5", "pins_c5.json")))
    e = {n: (l, x, y) for n, l, x, y in j["p8_labels"]}
    info = json.load(open(os.path.join(HERE, "lm5", CELL + ".json")))
    # ---- the capacitor
    ly = db.Layout(); ly.read(src)
    top = ly.cell("PLL_C5")
    ly.read(os.path.join(HERE, "lm5", CELL + ".gds"))
    cap = ly.cell(CELL)
    assert cap is not None and not [c for c in ly.top_cells() if c.name not in ("PLL_C5", CELL)], [c.name for c in ly.top_cells()]
    tr = db.Trans(round(X0 * 1000), round(Y0 * 1000))
    area = cap.bbox().transformed(tr)
    occ = db.Region()
    for li in ly.layer_indexes():
        if ly.get_info(li).datatype != 10 and (ly.get_info(li).layer, ly.get_info(li).datatype) != (0, 0):
            occ += db.Region(top.begin_shapes_rec_touching(li, area.enlarged(3000, 3000)))
    assert (occ & db.Region(area.enlarged(3000, 3000))).is_empty(), "the capacitor's area is not empty"
    top.insert(db.CellInstArray(cap.cell_index(), tr))
    tmp = dst + ".tmp.gds"
    ly.write(tmp)
    # ---- nets: VDD / VSS of the chip and (not yet connected) of the capacitor
    a, b = info["strips"][0]
    pr = {"VDD": e["vdd"], "VSS": e["vss"], "CVDD": ("m3", X0 + a + 2.0, Y0 + 1.0), "CVSS": ("m5", X0 + info["xl"], Y0 + info["Hb"] / 2)}
    keep = pwrmetal.power_metal(tmp, "PLL_C5", pr)
    os.remove(tmp)
    fly, nets = keep[0], keep[2]
    flat = fly.top_cell()
    allm = {k: db.Region(flat.begin_shapes_rec(fly.layer(*LD[k]))).merged() for k in LD}
    fuse = db.Region(flat.begin_shapes_rec(fly.layer(75, 0))).merged()
    own = {n: {k: (nets[n][LD[k]] + nets["C" + n][LD[k]]).merged() for k in LD} for n in ("VDD", "VSS")}
    add = {n: {k: db.Region() for k in LD} for n in own}
    old_fuse = fuse - db.Region(area)
    for n in ("VSS", "VDD"):
        for k in METS:
            want = db.Region()
            for p in PLATES:
                if p[0] == n and p[1] == k:
                    want.insert(rbox(*p[2:6]))
            if want.is_empty():
                continue
            other = allm[k] - own[n][k]
            block = other.sized(SPACE[k])
            if k in MIMSP:
                # existing MIMs: the usual distances (the strap beside the regulator's MIMs: Metal5 0.6 um, checked by the
                # net spacing above); the new capacitor: Metal5 is its own top plate net
                block += (old_fuse.sized(MIMSP[k]) if k == "m4" else db.Region())
            free = (want.merged() - block.merged()).sized(-250).sized(250)
            assert (free.sized(290) & other).is_empty(), ("plate spacing", n, k)
            new = (free - own[n][k]).merged()
            own[n][k] = (own[n][k] + free).merged()
            gap = (own[n][k].sized(CLOSE[k]).sized(-CLOSE[k]) - own[n][k]).interacting(new.sized(10)) - block
            own[n][k] = (own[n][k] + gap).merged()
            add[n][k] = (add[n][k] + new + gap).merged()
            allm[k] = (allm[k] + free + gap).merged()
    for n in ("VSS", "VDD"):
        for v, lo, hi in VIAS:
            for w in VIAWIN:
                if w[0] != n or v not in w[1].split():
                    continue
                lap = (own[n][lo] & own[n][hi] & db.Region(rbox(*w[2:6]))).sized(-70)
                r = via_array(lap, allm[v].sized(360) + (fuse.sized(2600) if v == "v4" else fuse.sized(1300)), w[6])
                add[n][v] = (add[n][v] + r).merged()
                own[n][v] = (own[n][v] + r).merged()
                allm[v] = (allm[v] + r).merged()
    for n in add:
        for k, r in add[n].items():
            if not r.is_empty():
                top.shapes(ly.layer(*LD[k])).insert(r)
        print(f"added on {n}: " + ", ".join((f"{k} {r.area() / 1e6:.0f} um2" if k in METS else f"{k} {r.count()} vias")
                                            for k, r in add[n].items() if not r.is_empty()), flush=True)
    ly.write(dst)
    # ---- the capacitor's nets must now be VDD and VSS
    k2 = pwrmetal.power_metal(dst, "PLL_C5", {"VDD": e["vdd"], "VSS": e["vss"]})
    for n, p in (("VDD", pr["CVDD"]), ("VSS", pr["CVSS"])):
        pt = db.Region(db.Box(round(p[1] * 1000) - 50, round(p[2] * 1000) - 50, round(p[1] * 1000) + 50, round(p[2] * 1000) + 50))
        assert not (k2[2][n][LD[p[0]]] & pt).is_empty(), f"the capacitor's {n} is not connected"
    print(f"{CELL} at ({X0}, {Y0}): box {area.left / 1e3:.1f},{area.bottom / 1e3:.1f} .. {area.right / 1e3:.1f},{area.top / 1e3:.1f}; "
          "both plates connected", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
