#!/usr/bin/env python3
"""erc2.py NETLIST [CELL]: connectivity check of a flat magic extraction (ext2spice lvs) of the tapeout cell.

Device terminals: MOS (D G S B), poly resistors (A B body), MOS / MIM capacitors (2 plates), diodes (A K).
DC edges: MOS drain-source channel, resistor body (A-B).  Drivers: vdd, vss and the input pins (pad Y outputs).
Reports
  1. every top-level pin and the device terminals on its net (0 = pin connected to nothing);
  2. undriven gates: nets that reach MOS gates or capacitor plates but no MOS drain / source, no resistor and no pin;
  3. dangling nets: one device terminal in total, not a pin;
  4. DC islands: groups of nets joined by channels / resistors that contain no supply and no pin (floating in DC:
     only capacitors or junctions set their voltage);
  5. floating bodies: MOS body (well / substrate) nets that reach no supply through a tap;
  6. devices with every terminal on one net (dummies, shorted);
  7. pad-control outputs: driven by a MOS drain / source or tied by a resistor (or straight to vdd / vss)."""
import re
import sys
from collections import defaultdict

src = sys.argv[1]
cell = sys.argv[2] if len(sys.argv) > 2 else "E03"
txt = re.sub(r"\n\+", " ", open(src).read())
ports = re.search(rf"^\.subckt {cell} (.*)$", txt, re.M).group(1).split()
SUP = {"vdd", "vss"}
INPUTS = {"clk", "Tx", "reset_n", "clk_fdbk_IN"}           # pad Y outputs into the core
ANALOG = {"v_ctrl", "ANT"}
OUTS = [p for p in ports if p not in SUP | INPUTS | ANALOG]  # pad controls driven by the core

term = defaultdict(lambda: defaultdict(int))   # net -> kind -> count
devs = []                                      # (name, model, nodes)
parent = {}


def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb


for line in txt.splitlines():
    w = line.split()
    if not w or w[0][0] not in "XD":
        continue
    toks = [x for x in w[1:] if "=" not in x]
    model, nodes = toks[-1], toks[:-1]
    devs.append((w[0], model, nodes))
    if "fet" in model:
        d, g, s, b = nodes
        term[d]["sd"] += 1; term[s]["sd"] += 1; term[g]["gate"] += 1; term[b]["body"] += 1
        union(d, s); find(g); find(b)
    elif "ppoly" in model or "npoly" in model or model.startswith("res"):
        a, b = nodes[0], nodes[1]
        term[a]["res"] += 1; term[b]["res"] += 1
        if len(nodes) > 2:
            term[nodes[2]]["body"] += 1; find(nodes[2])
        union(a, b)
    elif "diode" in model:                      # anode, cathode: no DC edge (reverse biased or a rectifier)
        for n in nodes:
            term[n]["diode"] += 1; find(n)
    elif "cap" in model:
        for n in nodes:
            term[n]["cap"] += 1; find(n)
    else:
        print("UNKNOWN DEVICE", w[0], model, nodes)
        for n in nodes:
            term[n]["other"] += 1; find(n)

nets = set(term)
print(f"{src}: {len(devs)} devices, {len(nets)} nets, {len(ports)} pins")
print("\n1. pins (device terminals on the pin's net)")
for p in ports:
    t = term.get(p, {})
    kind = "supply" if p in SUP else "input" if p in INPUTS else "analog" if p in ANALOG else "output"
    print(f"   {p:16s} {kind:7s} " + (", ".join(f"{k} {v}" for k, v in sorted(t.items())) or "NOTHING CONNECTED"))

drv = lambda n: term[n]["sd"] + term[n]["res"] > 0 or n in ports   # noqa: E731
und = sorted(n for n in nets if (term[n]["gate"] or term[n]["cap"] or term[n]["diode"]) and not drv(n)
             and not term[n]["body"])
print(f"\n2. undriven gates / capacitor-only nets: {len(und)}")
for n in und:
    print("  ", n, dict(term[n]))

dang = sorted(n for n in nets if sum(term[n].values()) == 1 and n not in ports)
print(f"\n3. dangling nets (one terminal): {len(dang)}")
for n in dang[:50]:
    print("  ", n, dict(term[n]))

groups = defaultdict(list)
for n in nets:
    groups[find(n)].append(n)
anchored = {find(p) for p in ports if p in term}
isl = [g for r, g in groups.items() if r not in anchored and any(term[n]["sd"] or term[n]["res"] for n in g)]
print(f"\n4. DC islands without supply or pin: {len(isl)}")
for g in sorted(isl, key=len, reverse=True)[:60]:
    print(f"   {len(g)} nets: " + ", ".join(f"{n} {dict(term[n])}" for n in sorted(g)[:6]))

fb = sorted(n for n in nets if term[n]["body"] and find(n) not in anchored)
print(f"\n5. floating bodies (wells / substrate not tied to a supply or pin): {len(fb)}")
for n in fb[:40]:
    print("  ", n, dict(term[n]))

same = [(nm, m, nd) for nm, m, nd in devs if len(set(nd[:3] if "fet" in m else nd[:2])) == 1]
print(f"\n6. devices with every terminal on one net: {len(same)}")
cnt = defaultdict(int)
for nm, m, nd in same:
    cnt[(m, nd[0])] += 1
for (m, n), c in sorted(cnt.items()):
    print(f"   {c} x {m} on {n}")

print("\n7. pad-control outputs")
for p in OUTS:
    t = term.get(p, {})
    ok = t.get("sd", 0) + t.get("res", 0) > 0 or find(p) in (find("vdd"), find("vss"))
    print(f"   {p:16s} {'driven' if ok else 'NOT DRIVEN'}  {dict(t)}")
