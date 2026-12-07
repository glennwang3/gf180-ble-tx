#!/bin/bash
# lvs2.sh: (1) fresh flat extraction of the tapeout GDS (plain/E03.spice) vs the repo's LVS reference
#             (build/spice/E03_lvs.spice + macros, identical to tapeout_e03_trk_res4/spice);
#          (2) the same extraction vs the netlist the pins-only simulations use (sim/chip5/chip_res4/chip_cpex.spice,
#             parasitic C removed), to prove that the simulated circuit is the taped-out one.
cd /foss/designs/pll_compact/audit_1206
SETUP=/foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl
S=/foss/designs/pll_compact/tapeout_e03_trk_res4/spice
cat $S/macros/*.spice $S/E03_lvs.spice > ref_all.spice
netgen -batch lvs "plain/E03.spice E03" "ref_all.spice E03" $SETUP lvs_ref.report > lvs_ref.log 2>&1
grep -E "Final result|do not match|Number of devices|Number of nets|pin" lvs_ref.report | tail -8
grep -v "^C" /foss/designs/pll_compact/sim/chip5/chip_res4/chip_cpex.spice > chip_cpex_noC.spice
netgen -batch lvs "plain/E03.spice E03" "chip_cpex_noC.spice PLL_C5" $SETUP lvs_sim.report > lvs_sim.log 2>&1
grep -E "Final result|do not match|Number of devices|Number of nets" lvs_sim.report | tail -6
echo LVSDONE
