#!/usr/bin/env python3
"""Electrical rule check on a flat magic-extracted netlist (tapeout_e03_tsc1/check/E03.spice):
  - nets that reach MOS gates (or MOS-cap / varactor gates) but no MOS source / drain, no resistor and no top-level pin
    that is a real pad: undriven gates (floating inputs);
  - nets that reach only one device terminal (dangling).
The pad pins are the info.yaml pins (vdd vss reset_n clk Tx ANT); every other subckt port is a label only.
    python3 erc.py NETLIST [PADPIN ...]"""
import re
import sys
from collections import defaultdict

src = sys.argv[1]
pads = set(sys.argv[2:]) or {"vdd", "vss", "reset_n", "clk", "Tx", "ANT"}
txt = re.sub(r"\n\+", " ", open(src).read())
top = re.search(r"^\.subckt E03 (.*)$", txt, re.M).group(1).split()
gate, sd, other, cnt = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int)
kinds = defaultdict(set)
for l in txt.splitlines():
    w = l.split()
    if not w or w[0][0] not in "XMRCD" or l.startswith(".") or "=" in w[1]:
        continue
    name = w[0]
    model = next((x for x in w[1:] if "=" not in x and ("fet" in x or "cap" in x or "res" in x or "diode" in x
                                                        or "ppoly" in x or "npoly" in x or "schottky" in x)), None)
    nodes = [x for x in w[1:] if "=" not in x and x != model]
    if model and "fet" in model:                       # D G S B
        d, g, s = nodes[0], nodes[1], nodes[2]
        gate[g] += 1
        sd[d] += 1
        sd[s] += 1
        kinds[g].add(model)
        for n in (d, g, s):
            cnt[n] += 1
    else:
        for n in nodes[:2]:
            other[n] += 1
            cnt[n] += 1
            kinds[n].add(model or name[0])
undriven = sorted(n for n in gate if sd[n] == 0 and n not in pads and not (other[n] and any(
    "res" in k or "ppoly" in k for k in kinds[n])))
print(f"{src}: {len(cnt)} nets; pad pins {sorted(pads)}")
print(f"MOS-gate nets without any MOS source/drain or resistor connection and no pad ({len(undriven)}):")
for n in undriven:
    print(f"   {n:28s} gates {gate[n]:4d}  caps/diodes {other[n]:3d}  {'(top-level label)' if n in top else ''}"
          f"  {sorted(k for k in kinds[n] if k)[:3]}")
dangling = sorted(n for n, c in cnt.items() if c == 1 and n not in top)
print(f"internal nets with a single device terminal ({len(dangling)}): {dangling[:15]}")
