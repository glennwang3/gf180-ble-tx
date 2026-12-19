#!/usr/bin/env python3
"""layout/trk/extract_trk.py for the Calibre-fix layout (TRK_OUT = calfix/out_cal): the only change is the D1 probe port, which
follows the PA's gate bar to its new place.      python3 extract_cal.py rf | dac"""
import os
import sys
os.environ.update(TRK_RES3="1", TRK_DNAME="DACR4", TRK_VNAME="VTN4", TRK_OUT="/foss/designs/pll_compact/calfix/out_cal")
sys.path.insert(0, "/foss/designs/pll_compact/layout/trk")
import extract_trk as E  # noqa: E402
X = E.X
X.PORTS = [((n, ld, -34.605, 74.05) if n == "D1" else (n, ld, x, y)) for n, ld, x, y in X.PORTS]
X.main()
