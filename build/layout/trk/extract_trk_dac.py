#!/usr/bin/env python3
"""RC extraction of the tracking-DAC partition of layout/trk/out/PLL_C5.gds with extract_rf.py (PEX_DAC=1): glue_a's
drivers, TRKDAC (VREF drivers + buffer), TRKSEN (input filter), DACR2, VTN and all top-level routing.
Ports as pex_sl_dac (FINE_CODE[0..7], CLK_8M, RST_N, VDD, VSS, DAC_M, VTUNE) + VDD_VCO (on the strap where TRKSEN's
sense link starts) + VDD / VSS also at TRKDAC's supply pins.  Writes layout/trk/out/pex_dac/DAC_PART_rcpex.spice."""
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
OUTD = os.environ.get("TRK_OUT", os.path.join(HERE, "out"))
RES3 = os.environ.get("TRK_RES3", "0") == "1"           # DACR3 / VTN3 (build_res3.py, user 2026-12-04)
DNAME = os.environ.get("TRK_DNAME", "DACR3") if RES3 else "DACR2"   # TRK_DNAME / TRK_VNAME: DACR4 / VTN4 (build_res4.py)
VNAME = os.environ.get("TRK_VNAME", "VTN3")
sys.path.insert(0, L)
for _k, _v in (("FLOOR", "c2"), ("PFD_VARIANT", "ts"), ("LF_VARIANT", "c10"), ("PADFRAME", "v9"),
               ("PEX_DAC", "1"), ("PEX_DECAP", "0"), ("PEX_CELL", "DAC_PART"), ("PEX_KEEP", "glue_a,dacr,vtn,trk,trs")):
    os.environ.setdefault(_k, _v)
os.environ["PEX_GDS"] = os.path.join(OUTD, "PLL_C5.gds")
os.environ["PEX_OUT"] = os.path.join(OUTD, os.environ.get("TRK_PEX_OUT", "pex_dac"))
os.chdir(L)
import build_top as BT  # noqa: E402
BT.PLACE["dacr"] = (os.path.join(OUTD, f"{DNAME}.gds"), DNAME) + tuple(BT.PLACE["dacr"][2:])
if RES3:
    BT.PLACE["vtn"] = (os.path.join(OUTD, f"{VNAME}.gds"), VNAME) + tuple(BT.PLACE["vtn"][2:])
BT.PLACE["trk"] = (os.path.join(OUTD, "TRKDAC.gds"), "TRKDAC", 0, False, -242.0, 110.5)
BT.PLACE["trs"] = (os.path.join(OUTD, "TRKSEN.gds"), "TRKSEN", 0, False, 39.6, 14.6)
import extract_rf as X  # noqa: E402
tj = json.load(open(os.path.join(OUTD, "TRKDAC.json")))["land"]
X.PORTS = X.PORTS + [("VDD_VCO", (81, 10), 35.0, 2.0),
                     ("VDD", (81, 10), round(-242.0 + tj["VDD"][0], 3), round(110.5 + tj["VDD"][1], 3)),
                     ("VSS", (81, 10), round(-242.0 + tj["VSS"][0], 3), round(110.5 + tj["VSS"][1], 3))]
print("ports:", [p[0] for p in X.PORTS])
if __name__ == "__main__":
    X.main()
