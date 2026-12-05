#!/bin/bash
# extractions of the DAC-fix layout (out_res4): DAC partition (RC), RF partition at the pins (RC), pad-to-pad part 1 (C)
cd /foss/designs/pll_compact/layout/trk
export TRK_RES3=1 TRK_DNAME=DACR4 TRK_VNAME=VTN4 TRK_OUT=/foss/designs/pll_compact/layout/trk/out_res4
(python3 extract_trk.py dac > out_res4/extract_dac.log 2>&1; echo "$(date +%T) dac: $(tail -2 out_res4/extract_dac.log | tr "\n" " ")") &
(python3 extract_trk.py rf > out_res4/extract_rf.log 2>&1; echo "$(date +%T) rf: $(tail -2 out_res4/extract_rf.log | tr "\n" " ")") &
(python3 extract_p2p.py > out_res4/extract_p2p.log 2>&1; echo "$(date +%T) p2p: $(tail -3 out_res4/extract_p2p.log | tr "\n" " ")") &
wait
echo EXTRACTRES4DONE
