#!/bin/bash
cd /foss/designs/pll_compact/sim/dac
export RM="2|2" RC="18.8,18.8,18.8" R1=6.65 R2=4.0 CT=1.0
for c in "d4_tt27 tt27 3.3" "d4_ff-40 ff-40 3.3" "d4_ss125 ss125 3.3" "d4_ff125 ff125 3.3" "d4_ss-40 ss-40 3.3"; do
  set -- $c; rm -rf $1; python3 dac_tb.py $1 $2 $3 2>&1 | tail -1
done
