#!/bin/bash
# glue_b r2 PFD feedback strap, loop partition pex_loop5s (TS_PFD + pump + filter + regulator + bias + glue_a + glue_b,
# post-layout RC), TT, on-chip reference (REFCHIP: clk / 8, reset_n released at 2 us), behavioral VCO / divider as
# l5_lock_tt, clk_fdbk pad modelled in lock.py (FDBK=1).  At most 3 ngspice processes on the machine.
#   s_ext_lead / s_ext_lag: pin held high through the reset release (until 2.5 us), then a 1 MHz clock 100 ns ahead of /
#     behind the reference -> the PFD must follow the pin (opposite VCTRL slopes once the 10 us precharge ends)
#   s_int: pin open (0 V) -> on-chip divider, lock run as l5_lock_tt (100 us)
cd /foss/designs/pll_compact/sim/lock
slot() { while [ $(pgrep -c -x ngspice) -ge 3 ]; do sleep 20; done; sleep 2; }
COMMON="CORNER=tt27 VCO=1.19005e9,2.442,0.611e9 RVCO=2700 REFCHIP=1 UIC=1 FBSHARP=1000 RSHUNT=1e15 TMAX=0.5n FDBK=1 LOOPNET=/foss/designs/pll_compact/layout/lm5/pex_loop5s/LOOP_PART_rcpex_lin_nd.spice"
go() { slot; echo "$(date +%T) start $1"; (env $COMMON $2 python3 lock.py $1 $3 1.60 > $1.out 2>&1; echo "$(date +%T) done $1"; python3 strap_eval.py $1) & sleep 30; }
go s_ext_lead "FDHOLD=2.5 FDCLK=3.31" 30
go s_ext_lag "FDHOLD=2.5 FDCLK=3.51" 30
go s_int "" 100
wait
echo STRAPSIMDONE
