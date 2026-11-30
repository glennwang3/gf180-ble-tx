#!/usr/bin/env python3
"""Per-block VDD / VSS / PA currents from the DC initial solution of a bars.py run (log.txt lists every node): the
current that leaves the extracted R network at each device terminal, summed by position.   python3 blockcur.py RUN DIR"""
import re
import sys
run, d = sys.argv[1], sys.argv[2]
BOX = {"vco": (-25.6, -9.7, 8.6, 21.0), "prescaler": (-13.4, 21.6, 19.8, 43.4), "reg": (-86.9, -149.2, 37.0, -11.7),
       "chain": (-60.6, -0.6, -28.0, 74.2), "bias": (-75.5, 76.3, -35.3, 137.1), "vtn": (8.6, -9.0, 45.0, 21.6)}
V = {}
for ln in open(f"{run}/log.txt", errors="ignore"):
    t = ln.split()
    if len(t) == 2:
        try:
            V.setdefault(t[0].lower(), float(t[1]))
        except ValueError:
            pass
xy = {}
for ln in open(f"{d}/RF_PART.res.ext"):
    m = re.match(r'rnode "([^"]+)" \S+ \S+ (-?\d+) (-?\d+)', ln)
    if m:
        xy[m.group(1)] = (int(m.group(2)) * 0.005, int(m.group(3)) * 0.005)
txt = open(f"{run}/rf.spice").read()
sub = re.search(r"^\.subckt RF_PART (.*)$", txt, re.M).group(1).split()
top = re.search(r"^Xdut (.*) RF_PART$", open(f"{run}/t.sp").read(), re.M).group(1).split()
pmap = {a.lower(): b.lower() for a, b in zip(sub, top)}


def volt(n):
    n = n.lower()
    if n in pmap:
        return 0.0 if pmap[n] == "0" else V.get(pmap[n])
    return V.get("xdut." + n)


out = {}
miss = 0
for ln in txt.splitlines():
    t = ln.split()
    if t and t[0][0] == "R" and len(t) >= 4:
        a, b = t[1], t[2]
        net = a.split(".")[0]
        if net not in ("VDD", "VSS", "PA_DRAIN"):
            continue
        va, vb = volt(a), volt(b)
        if va is None or vb is None:
            miss += 1
            continue
        i = (va - vb) / float(t[3])
        out[a] = out.get(a, 0) - i
        out[b] = out.get(b, 0) + i
print(f"{run}: {len(V)} node voltages in the log, {miss} resistors skipped")
for net, sgn in (("VDD", 1), ("VSS", -1), ("PA_DRAIN", 1)):
    tot = {}
    for n, i in out.items():
        if n.split(".")[0] == net and re.search(r"\.t\d+$", n):
            x, y = xy.get(n, (None, None))
            blk = next((k for k, (x0, y0, x1, y1) in BOX.items() if x is not None and x0 <= x <= x1 and y0 <= y <= y1), "other")
            tot[blk] = tot.get(blk, 0) + sgn * i * 1e3
    print(f"  {net}: " + ", ".join(f"{k} {v:.2f}" for k, v in sorted(tot.items(), key=lambda t: -t[1])) + f"  | total {sum(tot.values()):.2f} mA")
