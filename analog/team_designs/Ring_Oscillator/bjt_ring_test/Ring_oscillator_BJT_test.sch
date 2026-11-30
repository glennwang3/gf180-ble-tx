v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -60 -70 -60 20 {lab=#net1}
N 80 -70 80 20 {lab=#net2}
N 230 -70 230 20 {lab=clk_out}
N -60 80 -60 130 {lab=#net3}
N 80 80 80 130 {lab=#net4}
N 230 80 230 130 {lab=#net5}
N -60 -170 -60 -130 {lab=#net6}
N 80 -170 80 -130 {lab=#net7}
N 230 -170 230 -130 {lab=#net8}
N 140 -100 190 -100 {lab=#net2}
N 140 -100 140 50 {lab=#net2}
N 140 50 190 50 {lab=#net2}
N 80 -20 140 -20 {lab=#net2}
N -0 -100 40 -100 {lab=#net1}
N -0 -100 0 50 {lab=#net1}
N 0 50 40 50 {lab=#net1}
N -60 -20 0 -20 {lab=#net1}
N -150 -100 -100 -100 {lab=clk_out}
N -150 -100 -150 50 {lab=clk_out}
N -150 50 -100 50 {lab=clk_out}
N 160 160 190 160 {lab=#net9}
N 160 100 160 160 {lab=#net9}
N -210 100 160 100 {lab=#net9}
N 10 160 40 160 {lab=#net9}
N 10 100 10 160 {lab=#net9}
N -130 160 -100 160 {lab=#net9}
N -130 100 -130 160 {lab=#net9}
N 190 -200 190 -150 {lab=clk_out}
N -200 -150 190 -150 {lab=clk_out}
N -130 -200 -100 -200 {lab=clk_out}
N -130 -200 -130 -150 {lab=clk_out}
N 10 -200 40 -200 {lab=clk_out}
N 10 -200 10 -150 {lab=clk_out}
N -60 190 -60 230 {lab=0}
N -60 230 230 230 {lab=0}
N 230 190 230 230 {lab=0}
N 80 190 80 230 {lab=0}
N -400 -260 -400 -10 {lab=#net10}
N -400 -260 230 -260 {lab=#net10}
N 230 -260 230 -230 {lab=#net10}
N 80 -260 80 -230 {lab=#net10}
N -60 -260 -60 -230 {lab=#net10}
N -400 50 -400 230 {lab=0}
N -400 230 -60 230 {lab=0}
N -170 -20 -150 -20 {lab=clk_out}
C {symbols/pnp_05p00x00p42.sym} -80 -100 0 0 {name=Q1
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} -80 50 0 0 {name=Q2
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 60 -100 0 0 {name=Q3
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 60 50 0 0 {name=Q4
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 210 -100 0 0 {name=Q5
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 210 50 0 0 {name=Q6
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} -80 -200 0 0 {name=Q7
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 60 -200 0 0 {name=Q8
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 210 -200 0 0 {name=Q9
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} -80 160 0 0 {name=Q10
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 60 160 0 0 {name=Q11
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 210 160 0 0 {name=Q12
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {simulator_commands.sym} -590 -370 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
* Paste into your schematic's simulator_commands value AFTER grounding all
* NPN S terminals. Existing V1 already supplies 3.3 V; do not add VSUPPLY here.
* These PNP devices have shared substrate collectors on silicon; see README.
.include \"/foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice\"
.lib \"/foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice\" bjt_typical
VBP vb_p 0 2.65
VCTRL v_ctrl 0 0.65
CLOAD clk_out 0 1f
* Single kick only; remove this source for an unassisted deterministic test.
ISEED 0 net1 PWL(0 0 10n 0 10.001n 1u 10.101n 1u 10.102n 0)
.temp 27
.options reltol=1e-4 abstol=1e-13 vntol=1e-6
.control
set num_threads=1
set noaskquit
set wr_singlescale
set wr_vecnames
set numdgt=15
tran 2p 200n 0 2p
write bjt_ring.raw
wrdata bjt_ring.dat v(net1) v(net2) v(clk_out) i(V1) i(VBP) i(VCTRL)
meas tran vmin MIN v(clk_out) FROM=160n TO=200n
meas tran vmax MAX v(clk_out) FROM=160n TO=200n
let vpp=vmax-vmin
let vmid=(vmax+vmin)/2
let five_periods=0
if vpp > 0.01
  meas tran five_periods TRIG v(clk_out) VAL=$&vmid TD=160n RISE=1 TARG v(clk_out) VAL=$&vmid TD=160n RISE=6
  if five_periods > 0
    let frequency_hz=5/five_periods
    print frequency_hz vpp
  else
    echo Frequency undefined: insufficient late crossings.
  end
else
  echo No late output swing above 10mV.
end
* Interactive Xschem use: this displays the three stage outputs.
plot v(net1) v(net2) v(clk_out)
.endc

"}
C {vsource.sym} -400 20 0 0 {name=V1 value=3.3 savecurrent=false}
C {gnd.sym} -60 230 0 0 {name=l1 lab=0}
C {lab_pin.sym} -170 -20 0 0 {name=p1 sig_type=std_logic lab=clk_out}
C {lab_pin.sym} 230 -20 0 1 {name=p2 sig_type=std_logic lab=clk_out}
C {lab_pin.sym} -200 -150 0 0 {name=p3 sig_type=std_logic lab=vb_p}
C {lab_pin.sym} -210 100 0 0 {name=p4 sig_type=std_logic lab=v_ctrl}

C {devices/lab_pin.sym} -60 50 0 0 {name=TEST_SUB_Q2 sig_type=std_logic lab=0}

C {devices/lab_pin.sym} 80 50 0 0 {name=TEST_SUB_Q4 sig_type=std_logic lab=0}

C {devices/lab_pin.sym} 230 50 0 0 {name=TEST_SUB_Q6 sig_type=std_logic lab=0}

C {devices/lab_pin.sym} -60 160 0 0 {name=TEST_SUB_Q10 sig_type=std_logic lab=0}

C {devices/lab_pin.sym} 80 160 0 0 {name=TEST_SUB_Q11 sig_type=std_logic lab=0}

C {devices/lab_pin.sym} 230 160 0 0 {name=TEST_SUB_Q12 sig_type=std_logic lab=0}

T {SIMULATION TEST COPY: NPN substrates grounded; PNP collectors are shared P-substrate on silicon.} -560 310 0 0 0.22 0.22 {}
