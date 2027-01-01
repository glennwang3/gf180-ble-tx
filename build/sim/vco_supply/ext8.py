#!/usr/bin/env python3
"""layout/trk/extract_trk.py with vdd and vss fed on all six Metal2 terminals of their pads (the plain version feeds one of them) the supply metal of the left-out blocks kept, and the capacitors of the regulator (REG_CAPS) included.      python3 ext8.py loop|rf OUTDIR"""
import json, os, sys
mode, O = sys.argv[1], os.path.abspath(sys.argv[2]); os.environ.update(TRK_RES3="1", TRK_DNAME="DACR4", TRK_VNAME="VTN4", TRK_OUT=O, PEX_PWR="1"); sys.argv = [sys.argv[0], mode]
sys.path[:0] = ["/foss/designs/pll_compact/layout/trk", "/foss/designs/pll_compact/layout"]
import extract_trk as E
import padpins
X = E.X; X.BT.PLACE["rcaps"] = ("", "REG_CAPS", 0, False, 0.0, 0.0); X.KEEP = tuple(X.KEEP) + (("rcaps",) if mode != "dac" else ()); X.PORTS = [((n, ld, -34.605, 74.05) if n == "D1" else (n, ld, x, y)) for n, ld, x, y in X.PORTS]
fx = json.load(open(O + "/pins_c5.json"))["frame"][0]; t = padpins.table("ev2")["pins"]; own = {n: (ld, x, y) for n, ld, x, y in X.PORTS if n in ("VDD", "VSS")}; print("plain ports:", own)
for n, p in (("VDD", "vdd"), ("VSS", "vss")):
    for _, a, b in t[p]["rects"]:
        x = round(fx + (a + b) / 2, 3)
        if abs(x - own[n][1]) > (b - a) / 2: X.PORTS.append((n, own[n][0], x, own[n][2]))
print("ports:", [(n, x, y) for n, ld, x, y in X.PORTS if n in ("VDD", "VSS")]); X.main()
