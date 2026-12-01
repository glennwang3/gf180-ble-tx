#!/bin/bash
# route PLL_C5 + DRC (variant D); optional LVS with ITER_LVS=1.  Log: iter5.log
cd /foss/designs/pll_compact/layout
export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
echo "$(date +%T) route"
python3 route5.py > lm5/route5.log 2>&1
grep -E "wrote|routing failed|Traceback" lm5/route5.log | tail -2
# post-route reinforcement: ANT, VSS, the PA's wiring (power_fix5.py), then VDD (supply_fix5.py); VDDFIX=0: routed layout as is
if [ "${VDDFIX:-1}" = "1" ]; then
  cp lm5/PLL_C5.gds lm5/PLL_C5_routed.gds
  IN=lm5/PLL_C5_routed.gds
  if [ "${SLIM:-1}" = "1" ]; then                # vdd wires the new supply makes unnecessary (slim_cut5.py)
    python3 slim_cut5.py lm5/PLL_C5_routed.gds lm5/PLL_C5_cut.gds > lm5/slim_cut5.log 2>&1 || { echo "slim_cut5 FAILED"; tail -5 lm5/slim_cut5.log; exit 1; }
    grep -E "^cut|VDD " lm5/slim_cut5.log; IN=lm5/PLL_C5_cut.gds
  fi
  python3 power_fix5.py $IN lm5/PLL_C5_pwr.gds > lm5/power_fix5.log 2>&1 || { echo "power_fix5 FAILED"; tail -5 lm5/power_fix5.log; exit 1; }
  grep "added on" lm5/power_fix5.log
  python3 supply_fix5.py lm5/PLL_C5_pwr.gds lm5/PLL_C5.gds > lm5/supply_fix5.log 2>&1 || { echo "supply_fix5 FAILED"; tail -5 lm5/supply_fix5.log; exit 1; }
  grep "added on VDD" lm5/supply_fix5.log
  # vdd - vss decoupling capacitor (build_decap.py -> lm5/DECAP_100P.gds) below the regulator; DECAP_CELL=0: without it
  if [ "${DECAP_CELL:-1}" = "1" ]; then
    cp lm5/PLL_C5.gds lm5/PLL_C5_nodecap.gds
    python3 decap_fix5.py lm5/PLL_C5_nodecap.gds lm5/PLL_C5.gds > lm5/decap_fix5.log 2>&1 || { echo "decap_fix5 FAILED"; tail -5 lm5/decap_fix5.log; exit 1; }
    grep -E "added on|DECAP_100P at" lm5/decap_fix5.log
  fi
fi
cd lm5
rm -rf drc_c5
python3 $R --path=PLL_C5.gds --variant=D --topcell=PLL_C5 --run_dir=drc_c5 --thr=4 --run_mode=deep > drc_c5.log 2>&1
python3 /foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py drc_c5/*_main.lyrdb > drc_c5.out 2>&1
echo "$(date +%T) DRC: $(grep TOTAL drc_c5.out)"
if [ "$ITER_LVS" = "1" ]; then
  (cd .. && python3 lvs_top.py > lm5/lvs_c5.log 2>&1)
  echo "$(date +%T) LVS: $(grep -E 'Final result' lvs_c5.log | tail -1)"
fi
echo ITERDONE
