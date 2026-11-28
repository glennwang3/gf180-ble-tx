#!/usr/bin/env python3
"""ref_mcud.py: the VCO's LVS reference netlist from the gf180mcuD 5LM extraction (2026-11-28).

build_vco_5lm.py writes lm5/vco/ref_5lm_seed.spice: the connectivity of the user's delivered VCO (extracted earlier in
the user's 6-metal flow) with the 5LM MIM-B device.  This script
  1. runs lvs_cell.py on lm5/vco/Differential_VCO_LC.gds against that seed: magic extraction with the gf180mcuD 5LM
     tech (lm.TECH) + netgen; it must match uniquely,
  2. writes lm5/vco/ref_5lm.spice = that gf180mcuD extraction, with the seed's port order (the E03 top netlist
     instantiates the cell by position).
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAY = os.path.dirname(HERE)
sys.path.insert(0, LAY)
import lm  # noqa: E402

D = os.path.join(lm.OUT, "vco")
GDS = os.path.join(D, "Differential_VCO_LC.gds")
SEED = os.path.join(D, "ref_5lm_seed.spice")
REF = os.path.join(D, "ref_5lm.spice")
OUTD = os.path.join(D, "lvs_mcud")
CELL = "Differential_VCO_LC"


def ports(text):
    m = re.search(rf"^\.subckt {CELL} (.*?)\n(?!\+)", re.sub(r"\n\+", " ", text), re.M | re.S)
    return m.group(1).split()


def main():
    subprocess.run([sys.executable, os.path.join(LAY, "lvs_cell.py"), GDS, CELL, SEED, OUTD], check=True)
    rep = open(os.path.join(OUTD, "lvs.report")).read()
    assert "Circuits match uniquely" in rep, "VCO: gf180mcuD extraction does not match the seed"
    ext = open(os.path.join(OUTD, f"{CELL}_lvs.spice")).read()
    assert "technology: gf180mcuD" in ext, "extraction tech is not gf180mcuD"
    want, got = ports(open(SEED).read()), ports(ext)
    assert sorted(want) == sorted(got), (want, got)
    body = re.sub(r"\n\+", " ", ext)
    body = re.sub(rf"^\.subckt {CELL} .*$", f".subckt {CELL} " + " ".join(want), body, count=1, flags=re.M)
    body = "\n".join(ln for ln in body.splitlines() if not ln.startswith("* NGSPICE file created"))
    hdr = ("* ref_5lm.spice: Differential_VCO_LC (5LM, MIM-B) extracted with the gf180mcuD 5LM magic tech\n"
           f"* ({os.path.basename(lm.TECH)}, vco_cc/ref_mcud.py); netgen: matches the build_vco_5lm.py seed uniquely\n"
           "* technology: gf180mcuD\n")
    open(REF, "w", newline="\n").write(hdr + body.lstrip("\n") + "\n")
    n = sum(1 for ln in body.splitlines() if ln[:1] in "XDCRM")
    print("wrote", REF, "devices", n, "ports", len(want))


if __name__ == "__main__":
    main()
