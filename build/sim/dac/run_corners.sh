#!/bin/bash
# DAC corner sweep (schematic), 3 at a time max with the other jobs: run sequentially here
cd /foss/designs/pll_compact/sim/dac
for c in "d3_tt27 tt27 3.3" "d3_ff-40 ff-40 3.3" "d3_ss125 ss125 3.3" "d3_ff125 ff125 3.3"; do
  set -- $c; rm -rf $1; python3 dac_tb.py $1 $2 $3 2>&1 | tail -1
done
