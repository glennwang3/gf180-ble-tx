# device-terminal currents (DC solution of a bars.py run) as {net: {block: [[x, y, mA], ...]}} -> terms.json (solve5.py)
import json, re, sys
exec(open("blockcur.py").read().split('print(f"{run}: {len(V)}')[0])
res = {}
for net, sgn in (("VDD", 1), ("VSS", -1)):
    d = res.setdefault(net, {})
    for n, i in out.items():
        if n.split(".")[0] == net and re.search(r"\.t\d+$", n) and n in xy:
            x, y = xy[n]
            blk = next((k for k, (x0, y0, x1, y1) in BOX.items() if x0 <= x <= x1 and y0 <= y <= y1), None)
            if blk and blk != "chain" and sgn * i > 1e-7:
                d.setdefault(blk, []).append([round(x, 3), round(y, 3), sgn * i * 1e3])
json.dump(res, open("terms.json", "w"))
print({n: {b: (len(v), round(sum(t[2] for t in v), 2)) for b, v in d.items()} for n, d in res.items()})
