#!/usr/bin/env python3
"""Is TRKDAC + TRKSEN (as drawn) the circuit simulated in sim/signoff/trackbuf.py (sizes WS=4 LZ=5 NF=10 CF=22) + 9 DRVT
(trackdac.py)?  netgen with the PDK setup (parallel devices merged), both sides as one subckt ALLTRK.
Expected and harmless: the Miller MIM's plates are swapped (drawn: top plate on Z, bottom plate on VREF; the PDK model
is a plain two-terminal capacitor)."""
import os
import subprocess
import sys
sys.path.insert(0, "/foss/designs/pll_compact/sim/signoff")
os.chdir("/foss/designs/pll_compact/sim/signoff")
import trackbuf as tb  # noqa: E402
from trackdac import DRV  # noqa: E402

tb.P.update({"WS": 4.0, "LZ": 5.0, "NF": 10.0, "CF": 22.0})
OUT = "/foss/designs/pll_compact/layout/trk/out"
D = [f"DIN{i}" for i in range(9)] + [f"DOUT{i}" for i in range(9)]
ports = " ".join(D + ["VSEN", "VDD", "VSS"])
s = DRV + tb.buf() + f".subckt ALLTRK {ports}\n"
s += "".join(f"XD{i} DIN{i} DOUT{i} VDD VREF VSS DRVT\n" for i in range(9))
s += "XB VSEN VREF VREF VDD VSS TRKBUF\n.ends ALLTRK\n"
open(f"{OUT}/schem_trkdac.spice", "w").write(s)
lay = open(f"{OUT}/TRKDAC.spice").read() + open(f"{OUT}/TRKSEN.spice").read()
lay += f".subckt ALLTRK {ports}\nXA {' '.join(D)} INF VDD VSS TRKDAC\nXF VSEN INF VSS TRKSEN\n.ends ALLTRK\n"
open(f"{OUT}/lay_alltrk.spice", "w").write(lay)
setup = "/foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl"
r = subprocess.run(f"cd {OUT} && netgen -batch lvs 'lay_alltrk.spice ALLTRK' 'schem_trkdac.spice ALLTRK' {setup} "
                   f"schem_cmp.report > schem_cmp.log 2>&1; grep -E 'Final result|match uniquely|do not match|Number of devices' "
                   f"schem_cmp.report | tail -4; grep -A12 'NET mismatches' schem_cmp.report | head -30", shell=True,
                   capture_output=True, text=True)
print(r.stdout)
