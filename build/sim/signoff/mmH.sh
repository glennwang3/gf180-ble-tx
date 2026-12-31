#!/bin/bash
# DAC mismatch Monte Carlo on the submitted layout (main 89f8fb5): the DAC netlists of the data runs txH_<c>, dacmm.py unchanged except the VCO supply.
#   mmH.sh prep            folder with netlist + nominal DAC waveform per corner, script copy with the new channel-37 supplies
#   mmH.sh run CORNER SEED ...      (results sim/signoff/dacmm/ar6_H/<corner>)
main() {
P=/foss/designs/pll_compact; G=$P/sim/signoff; B=$P/sim/bars; W=$G/dacmm_H; cd $G
case $1 in
prep) mkdir -p $W
  for c in ff-40 tt27 tt50 ss50; do mkdir -p $W/$c; for f in dac_part_s.spice dac.raw; do cp $B/txH_$c/$f $W/$c/$f; done; done
  python3 - <<'PY'
import json, re
G = "/foss/designs/pll_compact/sim/signoff"
s = open(f"{G}/dacmm.py").read()
old = 'vco = json.load(open(f"{S}/signoff/tune_{c}.json"))["VDD_VCO"]'
assert s.count(old) == 1
v = {c: json.load(open(f"{G}/../bars/txH_{c}/meta.json"))["VDD_VCO_dac_step"] for c in ("ff-40", "tt27", "tt50", "ss50")}
open(f"{G}/dacmm_H/dacmm_H.py", "w").write(s.replace(old, f"vco = {v}[c]          # channel 37 on this layout (txH_<c>)"))
print("VDD_VCO", v)
PY
  ;;
run) shift; TRKPEX_DIR=$W TAG=_H AR=6 python3 $W/dacmm_H.py "$@" ;;
esac
}
main "$@"; exit
