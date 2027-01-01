"""The two packet sources of a deck behind a 50 ps filter and ideal buffers (same waveforms, but no corners that the solver has to restart from).   python3 smooth.py t_stream.sp"""
import re, sys
f = sys.argv[1]; L = []
for l in open(f).read().splitlines():
    if l.startswith("+") and L: L[-1] += " " + l[1:].strip()
    else: L.append(l)
out = []; n = 0
for l in L:
    m = re.match(r"(Vdacm)\s+(\S+)\s+(\S+)\s+PWL\s*\((.*)\)\s*$", l, re.I) or re.match(r"(Idig)\s+(\S+)\s+(\S+)\s+PWL\s*\((.*)\)\s*$", l, re.I)
    if not m: out.append(l); continue
    n += 1; nm, a, b, p = m.groups(); w = p.split(); rows = [" ".join(w[i:i + 12]) for i in range(0, len(w), 12)]; t = nm.lower()
    sc = 1e3 if t == "idig" else 1.0       # current as mV-sized signal: 1 mA = 1 V inside the filter
    if sc != 1: rows = [" ".join(x if i % 2 == 0 else f"{float(x) * sc:.5e}" for i, x in enumerate(r.split())) for r in rows]
    out += [f"V{t}s {t}_s 0 PWL("] + ["+ " + r for r in rows] + ["+ )", f"R{t}s {t}_s {t}_f 1k", f"C{t}s {t}_f 0 0.05p"]; out.append(f"E{t} {a} {b} {t}_f 0 1" if t == "vdacm" else f"G{t} {a} {b} {t}_f 0 1m")
assert n == 2, n; open(f, "w").write("\n".join(out) + "\n"); print(f, "sources smoothed")
