#!/bin/bash
# loop netlist of the new wiring for lock.py: wiring-only ground, pads on all six terminals, every wiring capacitance once (same steps as calfix6/prep_loop6.sh), port order as lock.py expects
main() {
  P=/foss/designs/pll_compact; S=$P/sim; F=$P/calfix8; Y=$P/calfix4/py; D=$F/wire/new_loop; export PYTHONDONTWRITEBYTECODE=1; mkdir -p $D/conly; cd $D/conly || exit 1
  cp ../magicrc_e .; printf "gds read $D/LOOP_PART.gds\nload LOOP_PART\nselect top cell\nextract all\next2spice lvs\next2spice cthresh 0\next2spice rthresh 0\next2spice -o c.spice\nquit -noprompt\n" > c.tcl; nice -n 8 magic -dnull -noconsole -rcfile magicrc_e c.tcl > magic.log 2>&1 < /dev/null; cd $D
  sub=$(python3 $Y/subtie.py LOOP_PART_rcpex.spice /dev/null | grep -o "w_n[0-9]*_n[0-9]*#\?" | sort -u | head -1); python3 $Y/rebuild.py LOOP_PART_rcpex.spice LOOP_PART.res.ext conly/c.spice k1.spice "${sub%#}=VSS" | head -2 && python3 $Y/subtie.py k1.spice k2.spice > /dev/null && python3 $S/lock/linmoscap.py k2.spice k3.spice "calfix8 pex_loop LOOP_PART, wiring-only ground" > lin2.log 2>&1 || { echo STOPPED; tail -3 lin2.log; exit 1; }
  grep -v -E "^D[^ ]* .* diode_(nd2ps|pd2nw)_06v0 " k3.spice > k4.spice; python3 $S/signoff/rreduce.py k4.spice k5.spice LOOP_PART | tail -1 && python3 $S/signoff/rreduce.py --check k4.spice k5.spice LOOP_PART | tail -1 && python3 $S/lock/mosq.py k5.spice k6.spice | tail -1
  python3 - <<'E'
import re
O = "VDD_VCO VDD VSS UPB DN CP_IBIAS TAIL_BIAS REF_1M FB_1M VCTRL CLK_8M RST_N FDBK_IN FDBK_OE FDBK_OUT PFD_FB".split(); t = re.sub(r"\n\+", " ", open("k6.spice").read()); m = re.search(r"^\.subckt LOOP_PART (.*)$", t, re.M); assert sorted(m.group(1).split()) == sorted(O), m.group(1)
t = t.replace(m.group(0), ".subckt LOOP_PART " + " ".join(O), 1); open("LOOP_lock.spice", "w").write(t)
q = re.sub(r"\n\+", " ", open("/foss/designs/pll_compact/calfix6/out_a/pex_loop/LOOP_PART_once_s_nd_red.spice").read()); n = lambda s: sum(1 for l in s.split("\n") if l[:1] in "Xx"); print("devices: submitted", n(q), "new wiring", n(t), "| C2 node", next(l.split()[1] for l in t.split("\n") if "cap_nmos" in l and "c_width=20.4u" in l))
E
}
main; exit
