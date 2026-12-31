#!/usr/bin/env python3
"""Copy of a *_lin*.spice netlist (linmoscap.py: MOS capacitors fixed at their inversion value) in which those capacitors
follow the PDK's voltage-dependent model again: a fixed capacitor in series with a voltage source (moscap_series.py,
which also says which two earlier versions must not be used).
Why: the fixed value is right only well above threshold (within 2 % from about 0.94 V).  At 0.62 V, where FF/-40 locks,
the PDK's value is 48 % of it.  linmoscap.py's comment said 0.6 V was far above threshold; that is wrong.
    python3 mosq.py IN_lin.spice OUT.spice [skip]
skip: a text; a capacitor is left fixed when its line contains it (e.g. VDD_VCO)"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moscap_series import NAME, SUBCKT

src, dst = sys.argv[1:3]
skip = sys.argv[3] if len(sys.argv) > 3 else None
txt = open(src).read()
head = re.search(r"^\.subckt cap_nmos_lin .*?^\.ends cap_nmos_lin\n", txt, re.S | re.M)
assert head, "no cap_nmos_lin in " + src
body, n = [], 0
for line in (txt[:head.start()] + txt[head.end():]).split("\n"):
    if " cap_nmos_lin " in line and not (skip and skip in line):
        line, n = line.replace(" cap_nmos_lin ", f" {NAME} "), n + 1
    body.append(line)
text = "\n".join(body)
first, rest = text.split("\n", 1) if text.startswith("*") else ("* netlist", text)
with open(dst, "w", newline="\n") as f:
    f.write(first + "\n* MOS capacitors with the PDK's C(V), fixed capacitor in series with a voltage source (mosq.py)\n" + SUBCKT +
            (head.group(0) if " cap_nmos_lin " in text else "") + rest)
print(f"{n} capacitors follow the PDK's C(V), {text.count(' cap_nmos_lin ')} left fixed; wrote {dst}")
