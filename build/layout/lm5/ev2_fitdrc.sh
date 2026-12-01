#!/bin/bash
# DRC (variant D) of E03 + the pad cells above it, and of the same pad cells alone (baseline)
main() {
  cd /foss/designs/pll_compact/layout/lm5
  R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
  python3 - <<'PY'
import klayout.db as db
ly = db.Layout(); ly.read("ev2fit.gds")
t = ly.cell("EV2FIT")
for i in list(t.each_inst()):
    if i.cell.name == "E03":
        i.delete()
for c in list(ly.top_cells()):
    if c.name != "EV2FIT":
        ly.prune_cell(c.cell_index(), -1)
t.name = "EV2PADS"
ly.write("ev2pads_only.gds")
print("pads only:", [c.name for c in ly.top_cells()], t.dbbox())
PY
  rm -rf drc_fit drc_fitpads
  (python3 $R --path=ev2fit.gds --variant=D --topcell=EV2FIT --run_dir=drc_fit --thr=3 --run_mode=deep > drc_fit.log 2>&1; echo "$(date +%T) block + pads done") &
  (python3 $R --path=ev2pads_only.gds --variant=D --topcell=EV2PADS --run_dir=drc_fitpads --thr=2 --run_mode=deep > drc_fitpads.log 2>&1; echo "$(date +%T) pads alone done") &
  wait
  python3 - <<'PY'
import glob, re
from collections import Counter
import klayout.rdb as rdb
def load(d):
    f = glob.glob(d + "/*_main.lyrdb")
    if not f: return None
    r = rdb.ReportDatabase("x"); r.load(f[0])
    out = []
    for it in r.each_item():
        cat = r.category_by_id(it.category_id()).name()
        pts = [float(x) for v in it.each_value() for x in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", str(v))][:8]
        out.append((cat, str([str(v) for v in it.each_value()])[:200]))
    return out
a, b = load("drc_fit"), load("drc_fitpads")
for n, x in (("block + pads", a), ("pads alone", b)):
    print(f"{n}: " + ("NO REPORT" if x is None else f"{len(x)} items; by rule {dict(Counter(c for c, _ in x).most_common(10))}"))
if a is not None and b is not None:
    new = Counter(a); new.subtract(Counter(b))
    extra = [k for k, v in new.items() if v > 0]
    print("items that appear only with the block:", len(extra))
    for c, v in extra[:14]: print("   ", c, v[:170])
PY
  echo FITDRCDONE
}
main "$@"; exit
