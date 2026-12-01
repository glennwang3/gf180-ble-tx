#!/bin/bash
# checks of the v9 build (frame CV7) against the last CV7 layout (main 28af651): fit tests that must fail, routing changes, CUP.3
# locations, current paths (solve5.py), RF extraction and channel-37 runs (VDD_VCO held, 15 ns, bond wires + board capacitors)
main() {
  P=/foss/designs/pll_compact; L=$P/layout; B=$L/lm5/backup_main_28af651; G=$P/tapeout_e03_c5/gds/E03.gds
  cd $L && export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10 PADFRAME=v9
  echo "E03.gds $(md5sum < $G | cut -c1-32), PLL_C5.gds $(md5sum < lm5/PLL_C5.gds | cut -c1-32)"
  echo "=== fit tests that must fail"
  PADFIT_TEST=shift python3 padfit.py $G | tail -1
  PADFIT_TEST=short python3 padfit.py $G | grep -E "shorted|PADFIT:" | cut -c1-200 | tail -2
  echo "=== routing below the pin band, 28af651 -> v9 (routed layouts)"
  python3 - <<'PY'
import klayout.db as db
def load(p):
    ly = db.Layout(); ly.read(p); return ly, ly.cell("PLL_C5")
(a, ta), (b, tb) = load("lm5/backup_main_28af651/PLL_C5_routed.gds"), load("lm5/PLL_C5_routed.gds")
tot = {}
for n, l in (("M1", 34), ("M2", 36), ("M3", 42), ("M4", 46), ("M5", 81), ("Poly", 30), ("COMP", 22), ("FuseTop", 75)):
    d = db.Region(ta.begin_shapes_rec(a.layer(l, 0))) ^ db.Region(tb.begin_shapes_rec(b.layer(l, 0)))
    c = (d & db.Region(db.Box(-700000, -400000, 400000, 150220))).merged() - db.Region(db.Box(-10500, 122300, 34500, 151000))
    tot[n] = round(c.area() / 1e6, 3)
print("changed area below the band outside glue_b (um2):", tot)
PY
  echo "=== CUP.3 locations (block + pads)"
  python3 - <<'PY'
import glob, re
from collections import Counter
import klayout.rdb as rdb
r = rdb.ReportDatabase("x"); r.load(glob.glob("lm5/drc_fit/*_main.lyrdb")[0])
cat, low = Counter(), 0
for it in r.each_item():
    c = r.category_by_id(it.category_id()).name(); cell = r.cell_by_id(it.cell_id()).name()
    cat[(c, cell)] += 1
    if cell == "PADFIT":
        for v in it.each_value():
            q = [float(x) for x in re.findall(r"-?\d+\.?\d*", str(v).split(":", 1)[1])]
            low += min(q[1::2]) < 2860
print(dict(cat)); print("items in the top cell below y 2860 (block edge 2585):", low)
PY
  echo "=== paths"
  cd $P/sim/bars
  for n in VSS VDD ANT; do
    python3 solve5.py $n $L/lm5/PLL_C5.gds > paths_v9_$n.txt 2>&1
    for w in old v9; do echo "$n $w: $(grep -E 'IR drop|ohm to the pin' paths_${w}_$n.txt | sed 's/.*highest/highest/; s/^ *PA contacts: //' | tr '\n' ' ' | cut -c1-120) | over limit: $(grep -E 'via[1-4]:' paths_${w}_$n.txt | sed -E 's/ *(via[1-4]):.*0.18 mA: ([0-9]+).*/\1 \2/' | tr '\n' ' ') $(grep 'regions over' paths_${w}_$n.txt | sed -E 's/ *(M[1-5]): ([0-9]+).*/\1 \2/' | tr '\n' ' ')"; done
    grep "land on" paths_v9_$n.txt
  done
  echo "=== metal over its limit on the VSS / VDD pad connection (x < -480 or x > 25, y > 225)"
  for n in VSS VDD; do grep -E "^ +M[1-5] \(limit" paths_v9_$n.txt | grep -E "\(-?[0-9.]+,22[5-9]|\(-?[0-9.]+,230" | sed "s/^/$n/"; done
  echo "=== RF extraction"
  cd $L && rm -rf lm5/pex_v9_rf
  PEX_OUT=pex_v9_rf PEX_PADS=1 python3 extract_rf.py > lm5/pex_v9_rf.log 2>&1; grep devices lm5/pex_v9_rf.log
  python3 - <<'PY'
import re
from collections import defaultdict
def tot(p):
    d = defaultdict(float)
    for ln in re.sub("[" + chr(10) + "][+]", " ", open(p).read()).splitlines():
        t = ln.split()
        if t and t[0][0] == "C" and len(t) >= 4:
            m = re.match(r"([0-9.eE+-]+)([a-z]?)", t[3])
            v = float(m.group(1)) * {"f": 1, "p": 1e3, "a": 1e-3, "": 1e15}[m.group(2)]
            for n in {x.split(".")[0] for x in t[1:3]}: d[n] += v
    return d
a, b = tot("lm5/pex_so_rf/RF_PART_rcpex.spice"), tot("lm5/pex_v9_rf/RF_PART_rcpex.spice")
print("capacitance change 28af651 -> v9 (fF):", {n: round(b[n] - a[n], 3) for n in ("PA_DRAIN", "D1", "RF_DRV1", "CORE_CLK", "VTUNE", "TAIL_BIAS", "VDD_VCO", "O1P", "O2P", "DOUBLER_K", "PRESCALED", "VCTRL", "DAC_M", "CP_IBIAS", "VDD", "VSS")}, "PA_DRAIN total", round(b["PA_DRAIN"], 2))
PY
  cd $P/sim/bars
  export NET_PADS=$L/lm5/pex_v9_rf BOARD=1 TFIRST=0.015 LVSS=0.54
  for c in "v_tt27 tt27 0.0511 1.00 2.34" "v_ff-40 ff-40 0.0549 0.60 1.82" "v_tt50 tt50 0.0510 1.10 2.42" "v_ss50 ss50 0.0500 1.90 2.93"; do set -- $c
    ( rm -rf $1; VCOCLAMP=$5 bash ../signoff/slotrun.sh python3 bars.py $1 bond $2 $3 $4 > $1.out 2>&1; echo "$(python3 quickres.py $1 | sed 's/per 2 ns: ripple/ripple/; s/, output [0-9 ]* mV; PA ground/; PA ground/')" ) &
    sleep 1
  done
  wait
  echo "=== same VDD_VCO: 28af651 (f_*) and v9 (v_*)"
  for p in "f_tt27_2.34 v_tt27" "f_ff-40_1.82 v_ff-40" "f_tt50_2.42 v_tt50" "f_ss50_2.93 v_ss50"; do python3 speccmp.py $p; done
  echo V9CHECKSDONE
}
main "$@"; exit
