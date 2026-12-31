#!/usr/bin/env python3
"""Tuning voltage VTUNE up from 1.20 V: two kinds of resistor strips in VTN4 get shorter.

Why: the varactors are plain NMOS structures (gate on VTUNE, n+ on the ring, bulk = substrate).  The PDK's capacitor model cap_nmos_03v3, which the
netlists used, holds only while n+ and bulk are at the same voltage.  With the transistor model the tuning sensitivity at 1.20 V changes a lot over the
corners (the threshold moves), and is too low at SS/50.  At the higher voltage the varactors switch in the middle of the ring's swing, and it is nearly
the same at every corner.

    RVT_1       VDD -> VTUNE      6.65 um -> L1      raises VTUNE
    RVT_2 .. 6  DAC_M -> VTUNE    11.23 um -> L2     keeps the DAC gain at VTUNE
The high-ohmic body of a strip ends earlier; the rest becomes ordinary P+ poly with silicide.  No wire, contact or device moves.
    python3 tunebias.py IN.gds OUT.gds [L1 L2]"""
import sys
import klayout.db as db
CELL, X0, W = "VTN4", 19400, 1000
ROWS = {"RVT_1": ([3200], 6650), "RVT_2..6": ([5800, 8400, 11000, 13600, 16200], 11230)}
L1, L2 = 3.25, 8.3


def strips(l1, l2):
    return [(y, old, round(new * 200) * 5) for (ys, old), new in zip(ROWS.values(), (l1, l2)) for y in ys]


def tunebias(ly, l1=L1, l2=L2, verbose=True):
    c = ly.cell(CELL); assert c is not None and abs(ly.dbu - 0.001) < 1e-9
    for y, l, k in strips(l1, l2):
        assert 1000 <= k < l
        for (la, dt), old, new in (((110, 5), (X0, y, X0 + l, y + W), (X0, y, X0 + k, y + W)),
                                   ((49, 0), (X0 - 100, y - 280, X0 + l + 100, y + W + 280), (X0 - 100, y - 280, X0 + k + 100, y + W + 280)),
                                   ((31, 0), (X0 + l, y - 180, X0 + l + 820, y + W + 180), (X0 + k, y - 180, X0 + l + 820, y + W + 180))):
            sh = c.shapes(ly.layer(la, dt)); hit = [s for s in sh.each() if s.is_box() and s.box == db.Box(*old)]
            assert len(hit) == 1, (la, dt, old, len(hit)); sh.erase(hit[0]); sh.insert(db.Box(*new))
    if verbose: print(f"  VTUNE network: RVT_1 6.65 -> {l1:g} um, RVT_2..6 11.23 -> {l2:g} um")


def spice(text, l1=L1, l2=L2):
    """the same change in the schematic of VTN4"""
    n = 0; out = []
    for x in text.split("\n"):
        k = x.split()
        if k and k[0] in ("XRVT_1", "XRVT_2", "XRVT_3", "XRVT_4", "XRVT_5", "XRVT_6"):
            a, b = ("6.65u", l1) if k[0] == "XRVT_1" else ("11.23u", l2); assert x.count("r_length=" + a) == 1, x
            x = x.replace("r_length=" + a, f"r_length={b:g}u"); n += 1
        out.append(x)
    assert n == 6, n; return "\n".join(out)


if __name__ == "__main__":
    ly = db.Layout(); ly.read(sys.argv[1]); tunebias(ly, *[float(v) for v in sys.argv[3:5]]); ly.write(sys.argv[2]); print("wrote", sys.argv[2])
