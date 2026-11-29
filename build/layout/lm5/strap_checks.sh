#!/bin/bash
# glue_b r2 (PFD feedback strap): export E03 + its LVS check, DRC / antenna on E03.gds, metal diff vs the pushed E03,
# loop partition with glue_b + pad ports (pex_loop5s), full-chip extraction for the pins-only DC points.
cd /foss/designs/pll_compact/layout
export FLOOR=c2 PFD_VARIANT=ts LF_VARIANT=c10
R=$PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py
S=/foss/designs/Diff_VCO_Second_Layout/vco_xor_layout/lyrdb_summary.py
T=/foss/designs/pll_compact/tapeout_e03_c5
echo "$(date +%T) export"
python3 export_e03.py > lm5/export_strap.log 2>&1; tail -3 lm5/export_strap.log
python3 export_e03.py check > lm5/export_strap_check.log 2>&1; grep -E "Final result|Number of devices" lm5/export_strap_check.log | tail -2
(cd $T && rm -rf drc drc_ant && python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc --thr=4 --run_mode=deep > drc.log 2>&1;
 echo "$(date +%T) E03 DRC: $(python3 $S drc/*_main.lyrdb | grep TOTAL)") &
(cd $T && python3 $R --path=gds/E03.gds --variant=D --topcell=E03 --run_dir=drc_ant --thr=2 --run_mode=deep --antenna_only > drc_ant.log 2>&1;
 echo "$(date +%T) E03 antenna: $(ls drc_ant/*.lyrdb | xargs -I{} python3 $S {} | grep TOTAL)") &
(python3 /foss/designs/pll_compact/sim/pincheck/xor_e03.py /foss/designs/pll_compact/tapeout_e03_c5_pre_strap/gds/E03.gds $T/gds/E03.gds > lm5/xor_strap.txt 2>&1; echo "$(date +%T) xor done") &
(PEX_LOOP=1 PEX_FDBK=1 PEX_OUT=pex_loop5s PEX_KEEP=tspfd,pump,lf,reg,bias,glue_a,glue_b PEX_CELL=LOOP_PART python3 extract_rf.py > lm5/pex_loop5s.log 2>&1
 cd lm5/pex_loop5s && python3 /foss/designs/pll_compact/sim/lock/linmoscap.py LOOP_PART_rcpex.spice LOOP_PART_rcpex_lin.spice "pex_loop5s LOOP_PART" &&
 grep -v -E "^D[^ ]* .* diode_(nd2ps|pd2nw)_06v0 " LOOP_PART_rcpex_lin.spice > LOOP_PART_rcpex_lin_nd.spice &&
 sed -i "1i * simulation copy: LibreLane antenna diodes (diode_nd2ps_06v0 / diode_pd2nw_06v0, reverse biased) removed" LOOP_PART_rcpex_lin_nd.spice
 echo "$(date +%T) loop pex: $(tail -2 ../pex_loop5s.log | tr '\n' ' ')") &
(cd /foss/designs/pll_compact/sim/chip5 && bash ext_chip.sh > ext_chip_strap.log 2>&1; echo "$(date +%T) chip ext: $(cat ext_chip_strap.log | tr '\n' ' ' | cut -c1-200)") &
wait
echo STRAPCHECKSDONE
