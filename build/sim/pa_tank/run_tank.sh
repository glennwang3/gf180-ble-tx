#!/bin/bash
# RF checks of an off-chip tank with the real PA (bars_tank.py = bars.py with TANK_L / TANK_CS / TANK_RL), same deck,
# layout (EV2 res4, out_res4) and operating point as the sign-off rfR_<corner> runs; PRIO=1 in slotrun.sh, max 3 slots.
#   run_tank.sh TAG L C R corner...      e.g. run_tank.sh tkT 1.2n 1.8p 50 ff-40 tt50
S=/foss/designs/pll_compact/sim; G=$S/signoff; T=/foss/designs/pll_compact/layout/trk/out_res4
declare -A DACM=([tt27]=0.0736 [ff-40]=0.0683 [tt50]=0.0743 [ss50]=0.0813)
tag=$1 L=$2 C=$3 R=$4; shift 4
v() { SO_SET=R python3 $G/tvT.py $1 $2; }
cd $S/bars
for c in "$@"; do
  ( PRIO=1 TANK_L=$L TANK_CS=$C TANK_RL=$R NET_PADS=$T/pex_rf TFIRST=0.4 IPRE=$(v $c IPRE) ICS=$(v $c ICS) BOARD=1 \
      bash $G/slotrun.sh python3 bars_tank.py ${tag}_$c bond $c ${DACM[$c]} $(v $c VCTRL) > ${tag}_$c.out 2>&1
    echo "$(date "+%m-%d %T") done ${tag}_$c" ) &
  sleep 2
done
wait
for c in "$@"; do
  echo "== ${tag}_$c (L $L, C $C, R $R)  vs  rfR_$c (sign-off board)"
  paste <(grep -E "^  (f_RF_GHz|P_out_dBm|H2_dBc|H3_dBc|I_PA_mA|I_3V3_mA|Vd_max_V|VDD_VCO|presc )" ${tag}_$c.out) \
        <(grep -E "^  (f_RF_GHz|P_out_dBm|H2_dBc|H3_dBc|I_PA_mA|I_3V3_mA|Vd_max_V|VDD_VCO|presc )" rfR_$c.out | awk "{print \$2}")
done
