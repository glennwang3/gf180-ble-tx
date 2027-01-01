"""lock.py's deck -> t_stream.sp: the same circuit and transient, but the results go to disk while it runs (ngspice -b -r wave.raw t_stream.sp)      python3 lockstream.py RUNDIR [THREADS]"""
import os, re, sys
d = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else "1"
t = open(d + "/t.sp").read(); m = re.search(r"\.control\n(.*?)\.endc\n", t, re.S); c = m.group(1)
sv = re.search(r"^save (.*)$", c, re.M).group(1).strip(); tr = re.search(r"^tran (.*)$", c, re.M).group(1).strip()
left = [l for l in c.splitlines() if l and not re.match(r"^(set noaskquit|set num_threads=1|save |tran |let frf = 2\*v\(nn\)\*v\(ff\)$|let ftgt = 2e6\*v\(nn\)$|wrdata (out|ref|pad)\.txt |quit$)", l)]
assert not left, left
open(d + "/t_stream.sp", "w").write(t[:m.start()] + f".save {sv}\n.tran {tr}\n" + t[m.end():])
open(d + "/.spiceinit", "w").write(f"set ngbehavior=hsa\nset num_threads={n}\nset filetype=binary\n"); print(d, "tran", tr, "|", len(sv.split()), "vectors | threads", n)
