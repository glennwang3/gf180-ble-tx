#!/usr/bin/env python3
"""E03 export of the tracking-DAC layout with export_e03.py's method, into tapeout_e03_trk/ (the pushed export in
tapeout_e03_c5/ is not touched): source layout/trk/out/PLL_C5.gds, reference = lvs_trk.py's top reference with the
DACR2 / TRKDAC / TRKSEN subckts.    python3 export_trk.py [check]   (run lvs_trk.py first)"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.dirname(HERE)
OUTD = os.environ.get("TRK_OUT", os.path.join(HERE, "out"))
sys.path.insert(0, L)
for _k, _v in (("FLOOR", "c2"), ("PFD_VARIANT", "ts"), ("LF_VARIANT", "c10"), ("PADFRAME", "v9")):
    os.environ.setdefault(_k, _v)
os.chdir(L)
import lvs_top as LT  # noqa: E402
LT.DIRJ = OUTD                                     # PLL_C5.gds + pins json of the tracking-DAC layout
LT.OUT = os.path.join(OUTD, "lvs_top")             # lvs_trk.py's output (macro self-extractions, top reference)
import export_e03 as X  # noqa: E402

X.OUT = os.environ.get("TRK_TAPEOUT", os.path.join(L, "..", "tapeout_e03_trk"))
X.SRC_REF = os.path.join(LT.OUT, f"{X.SRC_TOP}_ref.spice")
RES3 = os.environ.get("TRK_RES3", "0") == "1"           # DACR3 / VTN3 (build_res3.py, user 2026-12-04)
DNAME = os.environ.get("TRK_DNAME", "DACR3") if RES3 else "DACR2"   # TRK_DNAME / TRK_VNAME: DACR4 / VTN4 (build_res4.py)
VNAME = os.environ.get("TRK_VNAME", "VTN3")
X.REFS = [r for r in X.REFS if r[2] != "DACR" and not (RES3 and r[2] == "VTN")] + (
    [(os.path.join(OUTD, f"{VNAME}.spice"), VNAME, VNAME)] if RES3 else []) + [(os.path.join(OUTD, f"{DNAME}.spice"), DNAME, DNAME),
                                                   (os.path.join(OUTD, "TRKDAC.spice"), "TRKDAC", "TRKDAC"),
                                                   (os.path.join(OUTD, "TRKSEN.spice"), "TRKSEN", "TRKSEN")]
for f, n, c in X.REFS:
    assert os.path.exists(f), f
if __name__ == "__main__":
    X.export_gds()
    files, ftop = X.export_spice()
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        X.check(files, ftop)
