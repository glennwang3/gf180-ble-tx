#!/bin/bash
# check_cell.sh <cell> : DRC (variant D) + LVS of layout/trk/out/<cell>.gds against <cell>.spice
cd /foss/designs/pll_compact/layout/trk/out
c=$1
bash ../../lm5/drc5.sh $c.gds $c drc_$c > drc_$c.out 2>&1
echo "$c DRC: $(grep -E 'TOTAL|6LM' drc_$c.out | tr '\n' ' ')"
grep -vE "TOTAL|^\s*$" drc_$c.out | head -20
python3 ../../lvs_cell.py $c.gds $c $c.spice lvs_$c > lvs_$c.out 2>&1
echo "$c LVS: $(grep -E "match uniquely|do not match|Property errors|Netlists do not" lvs_$c.out | tail -3 | tr '\n' ' ')"
