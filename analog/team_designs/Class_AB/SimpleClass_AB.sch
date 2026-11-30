v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 50 -90 50 -30 {lab=amp_out}
N -180 -190 -180 -110 {lab=vdd}
N -180 -190 50 -190 {lab=vdd}
N 50 -190 50 -150 {lab=vdd}
N 50 -120 80 -120 {lab=vdd}
N 80 -190 80 -120 {lab=vdd}
N 50 -190 80 -190 {lab=vdd}
N -180 -50 -180 100 {lab=0}
N -180 100 50 100 {lab=0}
N 50 30 50 100 {lab=0}
N 50 -0 90 -0 {lab=0}
N 90 -0 90 100 {lab=0}
N 50 100 90 100 {lab=0}
N -50 70 -50 100 {lab=0}
N -50 0 -50 10 {lab=amp_in}
N -50 0 10 -0 {lab=amp_in}
N -50 -120 -50 -0 {lab=amp_in}
N -50 -120 10 -120 {lab=amp_in}
C {symbols/nfet_03v3.sym} 30 0 0 0 {name=M1
L=0.36u
W=0.5u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=nfet_03v3
spiceprefix=X
}
C {symbols/pfet_03v3.sym} 30 -120 0 0 {name=M2
L=0.36u
W=1u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=pfet_03v3
spiceprefix=X
}
C {vsource.sym} -180 -80 0 0 {name=V1 value=3.3 savecurrent=false}
C {vsource.sym} -50 40 0 0 {name=V2 value="DC 1.5 AC 1 SIN(1.5 5m 2.4G)" savecurrent=false}
C {gnd.sym} -50 100 0 0 {name=l1 lab=0}
C {lab_pin.sym} 50 -60 0 1 {name=p1 sig_type=std_logic lab=amp_out}
C {simulator_commands.sym} -380 -220 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
* Example output load: replace with the actual next-stage load.
CLOAD amp_out 0 10f

.control
save all

* --- DC transfer curve and automatic bias selection ---
dc V2 0 3 1m
plot v(amp_out)

meas dc vbias FIND v(amp_in) WHEN v(amp_out)=1.5 FALL=1

alter V2 dc = $&vbias
alter @V2[sin] [ $&vbias 5m 2.4G ]

* --- Check operating point and static supply power ---
op
let p_dc = -v(vdd)*i(V1)
print v(amp_in) v(amp_out) p_dc

* --- Small-signal gain and phase: 1 MHz to 20 GHz ---
ac dec 100 1Meg 20G

let av = v(amp_out)/v(amp_in)
let gain_db = db(av)
let phase_deg = 180/PI*cph(av)

plot gain_db
plot phase_deg

meas ac gain_2p4g FIND gain_db AT=2.4G

* --- 2.4 GHz transient, maximum timestep = 1 ps ---
tran 1p 20n 0 1p
plot v(amp_in) v(amp_out) xlimit 18n 20n

meas tran vin_pp  PP v(amp_in)  FROM=10n TO=20n
meas tran vout_pp PP v(amp_out) FROM=10n TO=20n

let gain_tran = vout_pp/vin_pp
print gain_tran

* Average power drawn from the 3 V supply
let p_supply = -v(vdd)*i(V1)
meas tran p_avg AVG p_supply FROM=10n TO=20n

.endc
"}
C {lab_pin.sym} -50 -60 0 0 {name=p2 sig_type=std_logic lab=amp_in}
C {lab_pin.sym} -180 -190 0 0 {name=p3 sig_type=std_logic lab=vdd}
