#!/usr/bin/env python3
"""Adds what the PDK's two-terminal models of the VCO's varactors and Schottky diodes leave out.      python3 junctions.py IN.spice OUT.spice

  varactors   the eight 1 x 1 um cap_nmos_03v3 between VTUNE and the ring become nfet_03v3 (gate on VTUNE, source and drain on the ring, bulk on the
              substrate node of the cross-coupled NMOS next to it): junction, overlap and the threshold's shift with ring voltage, corner and temperature
  well        the cathode of the two Schottky diodes is a deep n-well: diode_dw2ps, 23.7 um2 and 20.1 um edge, from the substrate to DOUBLER_K
Works on the RF_PART netlists (rebuild.py, fsnet.py).  Sizes from build/gds/A01_topcell.gds."""
import re
import sys


def base(n):
    return re.sub(r"\.[nt]\d+$", "", n)


def junctions(text):
    lines, bulk, n = re.sub(r"\n\+", " ", text).split("\n"), {}, 0
    for l in lines:
        k = l.split()
        if l[:1] in "Xx" and " nfet_03v3 " in l and "w=0.77u" in l:
            for d in (k[1], k[3]):
                if re.match(r"O\d[PN]$", base(d)):
                    bulk.setdefault(base(d), k[4])
    for i, l in enumerate(lines):
        if re.match(r"^X\S+ VTUNE\S* O\d[PN]\S* cap_nmos_\w+ .*c_width=1u", l):
            k = l.split()
            lines[i] = f"XVM{n} {k[2]} {k[1]} {k[2]} {bulk[base(k[2])]} nfet_03v3 w=1u l=1u ad=0.44p as=0.44p pd=2.88u ps=2.88u"
            n += 1
    assert n == 8, ("varactors found", n)
    sub = [l.split()[3] for l in lines if l[:1] in "Xx" and " ppolyf_u " in l and "DOUBLER_K" in l][0]
    end = [i for i, l in enumerate(lines) if l.lower().startswith(".ends")][0]
    lines.insert(end, f"DDW {sub} DOUBLER_K diode_dw2ps area=23.7p pj=20.1u")
    return "\n".join(lines)


if __name__ == "__main__":
    open(sys.argv[2], "w").write(junctions(open(sys.argv[1]).read()))
