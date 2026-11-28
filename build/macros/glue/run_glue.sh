#!/bin/bash
# Harden the two E03 glue macros with LibreLane (gf180mcuD, local PDK).  Log: glue/run_glue.log
cd /foss/designs/pll_compact/glue
for g in ${GLUES:-glue_a glue_b}; do
  echo "$(date +%T) start $g"
  (cd $g && librelane --manual-pdk --pdk-root $PDK_ROOT --pdk gf180mcuD --run-tag r1 --overwrite config.json > librelane.log 2>&1)
  echo "$(date +%T) done $g rc=$? : $(tail -n 3 $g/librelane.log | tr '\n' ' ' | cut -c1-300)"
done
