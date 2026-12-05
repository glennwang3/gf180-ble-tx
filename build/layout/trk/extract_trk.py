#!/usr/bin/env python3
"""RC extractions of the tracking-DAC layout (layout/trk/out/PLL_C5.gds) for a new sign-off, with extract_rf.py and the
same options as lm5/extract_sl.sh (the 791335c sign-off):
    python3 extract_trk.py rf     RF partition at the pins, 100 pF capacitor        -> out/pex_rf    (RF_PART)
    python3 extract_trk.py loop   loop partition (+ glue_a / glue_b) at the pins     -> out/pex_loop  (LOOP_PART)
    python3 extract_trk.py dac    DAC partition (glue_a, DACR2, TRKDAC, TRKSEN, VTN) -> out/pex_dac   (DAC_PART)
TRKSEN (the buffer's input filter) hangs on VDD_VCO, so it is kept in the RF and loop partitions too."""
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
MODE = sys.argv[1]
ENV = {"rf": {"PEX_PADS": "1", "PEX_KEEP": "vco,chain,prescaler,reg,bias,vtn,trs", "PEX_OUT": "pex_rf"},
       "loop": {"PEX_PWR": "1", "PEX_LOOP": "1", "PEX_FDBK": "1", "PEX_PADS": "1", "PEX_DECAP": "0", "PEX_OUT": "pex_loop",
                "PEX_KEEP": "tspfd,pump,lf,reg,bias,glue_a,glue_b,trs", "PEX_CELL": "LOOP_PART"},
       "dac": {"PEX_DAC": "1", "PEX_DECAP": "0", "PEX_CELL": "DAC_PART", "PEX_KEEP": "glue_a,dacr,vtn,trk,trs", "PEX_OUT": "pex_dac"}}[MODE]
for _k, _v in list({"FLOOR": "c2", "PFD_VARIANT": "ts", "LF_VARIANT": "c10", "PADFRAME": "v9"}.items()) + list(ENV.items()):
    os.environ[_k] = _v
os.environ["PEX_GDS"] = os.path.join(OUTD, "PLL_C5.gds")
os.environ["PEX_OUT"] = os.path.join(OUTD, ENV["PEX_OUT"])
os.chdir(L)
import build_top as BT  # noqa: E402
BT.PLACE["dacr"] = (os.path.join(OUTD, f"{DNAME}.gds"), DNAME) + tuple(BT.PLACE["dacr"][2:])
if RES3:
    BT.PLACE["vtn"] = (os.path.join(OUTD, f"{VNAME}.gds"), VNAME) + tuple(BT.PLACE["vtn"][2:])
BT.PLACE["trk"] = (os.path.join(OUTD, "TRKDAC.gds"), "TRKDAC", 0, False, -242.0, 110.5)
BT.PLACE["trs"] = (os.path.join(OUTD, "TRKSEN.gds"), "TRKSEN", 0, False, 39.6, 14.6)
import extract_rf as X  # noqa: E402
if MODE == "dac":
    tj = json.load(open(os.path.join(OUTD, "TRKDAC.json")))["land"]
    X.PORTS = X.PORTS + [("VDD_VCO", (81, 10), 35.0, 2.0),
                         ("VDD", (81, 10), round(-242.0 + tj["VDD"][0], 3), round(110.5 + tj["VDD"][1], 3)),
                         ("VSS", (81, 10), round(-242.0 + tj["VSS"][0], 3), round(110.5 + tj["VSS"][1], 3))]
print(MODE, "keep", X.KEEP, "ports:", [p[0] for p in X.PORTS], flush=True)
if __name__ == "__main__":
    X.main()
