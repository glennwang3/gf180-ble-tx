"""t.sp of a bars.py run -> t_stream.sp: the same deck, but ngspice writes the output to disk while it runs (ngspice -b -r wave.raw), instead
of keeping it in memory until the end.   mkstream.py RUNDIR [STOP_ns OUTNAME]"""
import re, sys
d = sys.argv[1]
t = open(d + "/t.sp").read()
m = re.search(r"\.control\n(.*?)\.endc\n", t, re.S)
c = m.group(1)
sv = re.search(r"^save (.*)$", c, re.M).group(1).strip()
tr = re.search(r"^tran (\S+) (\S+)n 0 (\S+)$", c, re.M).groups()
left = [l for l in c.splitlines() if l and not re.match(r"^(set noaskquit|set num_threads=1|set filetype=binary|save |tran |write wave\.raw |quit$)", l)]
assert not left, left
stop = sys.argv[2] if len(sys.argv) > 2 else tr[1]
out = sys.argv[3] if len(sys.argv) > 3 else "t_stream.sp"
new = t[:m.start()] + f".save {sv}\n.tran {tr[0]} {stop}n 0 {tr[2]}\n" + t[m.end():]
open(f"{d}/{out}", "w").write(new)
if len(sys.argv) > 2:            # the same short run in the old way, for the comparison
    open(f"{d}/{out}.ctl", "w").write(t.replace(f"tran {tr[0]} {tr[1]}n 0", f"tran {tr[0]} {stop}n 0").replace("write wave.raw", "write cmp_ctl.raw"))
s = open(d + "/.spiceinit").read()
for l in ("set num_threads=1", "set filetype=binary"):
    if l not in s:
        s += l + "\n"
open(d + "/.spiceinit", "w").write(s)
print(out, "written:", tr, "->", stop, "ns,", len(sv.split()), "vectors")
