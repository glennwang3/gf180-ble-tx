#!/bin/bash
# 5LM DRC (variant D) + LVS of the E03 analog DAC cells (layout/lm5/dac)
cd /foss/designs/pll_compact/layout/lm5/dac
for c in DACR VTN VCR; do
  bash ../drc5.sh dac_cells.gds $c drc_$c > drc_$c.out 2>&1
  echo "$c DRC: $(grep -E 'TOTAL|6LM' drc_$c.out | tr '\n' ' ')"
  python3 ../../lvs_cell.py dac_cells.gds $c dac_cells.spice lvs_$c > lvs_$c.out 2>&1
  echo "$c LVS: $(grep -E "match uniquely|do not match|Property errors" lvs_$c.out | tail -2 | tr '\n' ' ')"
done
