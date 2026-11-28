#!/usr/bin/env python3
"""5LM magic tech with the user's VCO-flow Schottky import fixes (2026-11-28).

The 6LM tech used so far (/foss/designs/pll_integration_repo/build/tech/gf180mcuE.tech, provenance.json:
"schottky_import_fixes": true) differs from upstream open_pdks 7b70722 in four Schottky-related places; without them
the stock tech splits the user's doubler Schottky diodes into floating-anode fragments (LVS: 6 sc_diode vs 2).
This applies the same four edits to the stock 5LM gf180mcuD.tech (same open_pdks revision 1.0.575-2-g7b70722):
  1. templayer bad_dnwell: 'bloat-all alldifflv dnwell' -> explicit LV device list (no schottky)
  2. layer schottky SCHOTTKY: drop 'or sccathode / grow 140 / shrink 140 / and-not sccathode'
  3. layer nsd DIFF (the nsdexpand block): + 'and-not SCHOTTKY'
  4. device pdiode sc_diode: cathode *nsd -> allnwell,dnwell
Writes layout/lm5/tech/gf180mcuD_sk.tech."""
import os

SRC = "/foss/pdks/gf180mcuD/libs.tech/magic/gf180mcuD.tech"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tech", "gf180mcuD_sk.tech")
s = open(SRC).read()
n0 = s


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


rep(" templayer bad_dnwell\n bloat-all alldifflv dnwell\n",
    " templayer bad_dnwell\n bloat-all *ndif,*ndiode,*nndiode,ndiffres,nfet,nnfet,ncap,*sramndiff,sramnfet,*pdif,"
    "*pdiode,pdiffres,pfet,pcap,*srampdiff,srampfet dnwell\n")
rep(" layer schottky SCHOTTKY\n and DIFF\n and-not NPLUS\n and-not PPLUS\n or sccathode\n grow 140\n shrink 140\n"
    " and-not sccathode\n",
    " layer schottky SCHOTTKY\n and DIFF\n and-not NPLUS\n and-not PPLUS\n")
rep(" layer nsd DIFF\n and-not PPLUS\n and-not NPLUS\n and-not POLY\n and nwelldef\n and-not DUALGATE\n and nsdexpand\n",
    " layer nsd DIFF\n and-not PPLUS\n and-not NPLUS\n and-not POLY\n and nwelldef\n and-not DUALGATE\n"
    " and-not SCHOTTKY\n and nsdexpand\n")
rep(" device pdiode sc_diode\t\t    *schottky *nsd a=area p=pj",
    " device pdiode sc_diode\t\t    *schottky allnwell,dnwell a=area p=pj")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(s)
print("wrote", OUT, len(n0), "->", len(s))
