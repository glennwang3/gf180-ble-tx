v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 100 -90 100 -20 {lab=#net1}
N -50 -90 100 -90 {lab=#net1}
N -50 -90 -50 -20 {lab=#net1}
N -50 40 -50 110 {lab=0}
N -50 110 100 110 {lab=0}
N 100 40 100 110 {lab=0}
N 60 10 80 10 {lab=0}
N 60 10 60 110 {lab=0}
C {gnd.sym} 20 110 0 0 {name=l1 lab=0}
C {vsource.sym} -50 10 0 0 {name=V1 value=3 savecurrent=false}
C {symbols/ppolyf_u_2k.sym} 100 10 0 0 {name=R1
W=1e-6
L=20.65e-6
model=ppolyf_u_2k
spiceprefix=X
m=1}
C {simulator_commands.sym} -210 -200 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice res_typical

.temp 27

.control
set noaskquit
set numdgt=10
set wr_singlescale
set wr_vecnames

* Measure resistance using 100 mV across the resistor.
alter V1 dc = 0.1
op

let I_R = -i(V1)
let R_ohm = 0.1 / I_R
let R_kohm = R_ohm / 1000

print I_R R_ohm R_kohm

* Check resistance versus applied voltage.
* Start above zero to avoid division by zero.
dc V1 0.05 3.3 0.05

let test_voltage = v(RTEST)
let R_kohm = -test_voltage / i(V1) / 1000

print test_voltage R_kohm
setscale test_voltage
wrdata poly_resistance_vs_voltage.txt R_kohm
plot R_kohm vs test_voltage
.endc
"}
