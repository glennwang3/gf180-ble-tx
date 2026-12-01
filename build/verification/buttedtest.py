#!/usr/bin/env python3
"""control layouts for buttedchk.py: each case has a known answer"""
import os
import subprocess
import sys
import tempfile
import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
GDS = os.path.join(tempfile.mkdtemp(), "b.gds")
LD = {"comp": (22, 0), "poly": (30, 0), "nplus": (32, 0), "pplus": (31, 0), "sab": (49, 0), "contact": (33, 0), "m1": (34, 0)}


def build(path, case):
    ly = db.Layout(); ly.dbu = 0.001
    t = ly.create_cell("T"); sub = ly.create_cell("SUB")
    R = lambda k, x0, y0, x1, y1: sub.shapes(ly.layer(*LD[k])).insert(db.Box(*[round(v * 1000) for v in (x0, y0, x1, y1)]))  # noqa: E731
    gap = 0.4 if case == "apart" else 0.0
    R("comp", 0, 0, 2, 1); R("comp", 2 + gap, 0, 4 + gap, 1)
    R("nplus", -0.2, -0.2, 2, 1.2); R("pplus", 2 + gap, -0.2, 4.2 + gap, 1.2)
    if case == "gate":                                   # a gate beside an n+ node without a contact
        R("poly", 0.5, -0.3, 0.8, 1.3)
    if case == "sab":
        R("sab", 1.5, -0.2, 2.5, 1.2)
    if case != "gate":
        R("contact", 0.9, 0.4, 1.12, 0.62)
    R("contact", 2.9 + gap, 0.4, 3.12 + gap, 0.62)
    if case == "same":
        R("m1", 0.8, 0.3, 3.3, 0.7)                      # one metal over both contacts
    else:
        R("m1", 0.8, 0.3, 1.3, 0.7); R("m1", 2.8 + gap, 0.3, 3.3 + gap, 0.7)
    if case == "gate":
        R("contact", 0.1, 0.4, 0.32, 0.62); R("m1", 0.05, 0.3, 0.4, 0.7)
    t.insert(db.CellInstArray(sub.cell_index(), db.Trans(5000, 7000)))
    ly.write(path)


want = {"short": "DIFFERENT NETS", "same": "same net", "sab": "none", "apart": "none", "gate": "NO CONTACT, beside a gate"}
ok = True
for c, w in want.items():
    build(GDS, c)
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "buttedchk.py"), GDS, "T"], capture_output=True, text=True)
    line = next((q for q in r.stdout.splitlines() if q.startswith("touching")), r.stderr[-300:])
    good = w in line
    ok &= good
    print(f"{c:6s} expected '{w}': {'right' if good else 'WRONG'}   ({line})")
print("CONTROLS:", "all right" if ok else "FAILED")
