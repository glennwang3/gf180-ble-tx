#!/usr/bin/env python3
"""Full PLL_C5 LVS of the tracking-DAC layout (layout/trk/out/PLL_C5.gds) with lvs_top.py's method: every macro's own
reference, wired by the top-level net map; the layout flattened with one label per top-level net.
Changes against lvs_top.py: DACR -> DACR2, + TRKDAC (drivers + buffer), + TRKSEN (input filter), new nets
  DAC_D<b>   glue_a dac_d[b] -> TRKDAC input (driver slot k, build/eco SLOT order)
  DAC_L<b>   TRKDAC output k -> DACR2 D<b>
  TRK_INF    TRKSEN INF -> TRKDAC INF;  TRKSEN VSEN = VDD_VCO
Output: layout/trk/out/lvs_top/."""
import json
import os
import shutil
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
OUTD = os.environ.get("TRK_OUT", os.path.join(HERE, "out"))
sys.path.insert(0, L)
sys.path.insert(0, HERE)
for _k, _v in (("FLOOR", "c2"), ("PFD_VARIANT", "ts"), ("LF_VARIANT", "c10"), ("PADFRAME", "v9")):
    os.environ.setdefault(_k, _v)
os.chdir(L)
import lvs_top as LT  # noqa: E402
import eco_trk as E  # noqa: E402
BT = LT.BT

# pins json: the 791335c one without the old DAC data landings (their M5 points no longer carry those nets)
pj = json.load(open(os.path.join(os.environ.get("TRK_BASE", os.path.join(L, "lm5", "backup_main_791335c")), "pins_c5.json")))
pj["land"] = [t for t in pj["land"] if not t[0].startswith("DAC_D")]
json.dump(pj, open(os.path.join(OUTD, BT.PINS_JSON), "w"), indent=1)
LT.DIRJ = OUTD
LT.OUT = os.path.join(OUTD, "lvs_top")
BIT = {"DT": "DT", **{f"D{i}": str(i) for i in range(8)}}
RES3 = os.environ.get("TRK_RES3", "0") == "1"           # DACR3 / VTN3 (build_res3.py, user 2026-12-04)
DNAME = os.environ.get("TRK_DNAME", "DACR3") if RES3 else "DACR2"   # TRK_DNAME / TRK_VNAME: DACR4 / VTN4 (build_res4.py)
VNAME = os.environ.get("TRK_VNAME", "VTN3")
LT.OWN_REF["dacr"] = (os.path.join(OUTD, f"{DNAME}.spice"), DNAME)
if RES3:
    LT.OWN_REF["vtn"] = (os.path.join(OUTD, f"{VNAME}.spice"), VNAME)
LT.OWN_REF["trk"] = (os.path.join(OUTD, "TRKDAC.spice"), "TRKDAC")
LT.OWN_REF["trs"] = (os.path.join(OUTD, "TRKSEN.spice"), "TRKSEN")
LT.MAP["dacr"] = {"DT": "DAC_LDT", **{f"D{i}": f"DAC_L{i}" for i in range(8)}, "M": "DAC_M", "VSS": "VSS"}
LT.MAP["trk"] = {**{f"DIN{k}": "DAC_" + ("DT" if n == "DT" else "D" + n[1]) for k, n in enumerate(E.SLOT)},
                 **{f"DOUT{k}": "DAC_L" + ("DT" if n == "DT" else n[1]) for k, n in enumerate(E.SLOT)},
                 "INF": "TRK_INF", "VDD": "VDD", "VSS": "VSS"}
LT.MAP["trs"] = {"VSEN": "VDD_VCO", "INF": "TRK_INF", "VSS": "VSS"}
# labels of the new nets (one each): the glue_a pin (Metal4 pad), the TRKDAC output pin (Metal4), TRKSEN's INF pad
rep = json.load(open(os.path.join(OUTD, "eco.json")))
for k, n in enumerate(E.SLOT):
    r = rep["routes"][n]
    LT.TOP_LABELS.append(("DAC_" + ("DT" if n == "DT" else "D" + n[1]), (46, 10), *r["glue"]))
    LT.TOP_LABELS.append(("DAC_L" + ("DT" if n == "DT" else n[1]), (46, 10), *r["out_pin"]))
LT.TOP_LABELS.append(("TRK_INF", (81, 10), *rep["trksen"]["INF"]))

if __name__ == "__main__":
    os.makedirs(LT.OUT, exist_ok=True)
    refs = LT.macro_refs()
    ref, nets = LT.reference(refs)
    open(os.path.join(LT.OUT, f"{LT.TOPN}_ref.spice"), "w").write(ref)
    f = LT.layout()
    n = LT.sh(f"bash {L}/ext.sh {f} {LT.TOPN} {LT.OUT}")
    print(f"layout: {n.strip()} devices")
    setup = "/foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl"
    LT.sh(f"cd {LT.OUT} && netgen -batch lvs '{LT.TOPN}.spice {LT.TOPN}' '{LT.TOPN}_ref.spice {LT.TOPN}' {setup} lvs.report > netgen.log 2>&1")
    print(LT.sh(f"grep -E 'Final result|Circuits match|do not match|Netlists match|Number of devices|Number of nets|roperty error' {LT.OUT}/lvs.report | tail -8"))
