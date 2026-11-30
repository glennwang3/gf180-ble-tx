v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -130 -10 -130 30 {lab=#net1}
N -130 90 -130 150 {lab=#net2}
N -130 210 -130 290 {lab=0}
N -130 290 240 290 {lab=0}
N 240 210 240 290 {lab=0}
N 40 200 40 290 {lab=0}
N 40 180 80 180 {lab=0}
N 80 180 80 290 {lab=0}
N 240 180 290 180 {lab=0}
N 290 180 290 290 {lab=0}
N 240 290 290 290 {lab=0}
N 240 70 290 70 {lab=0}
N 290 70 290 180 {lab=0}
N 40 -80 90 -80 {lab=#net3}
N 240 -90 280 -90 {lab=#net3}
N 280 -190 280 -90 {lab=#net3}
N -130 60 -70 60 {lab=#net3}
N -70 -190 -70 60 {lab=#net3}
N -130 -40 -70 -40 {lab=#net3}
N -230 180 -170 180 {lab=clk_out}
N -230 60 -230 180 {lab=clk_out}
N 40 100 40 150 {lab=#net4}
N -130 120 -20 120 {lab=#net2}
N -20 70 -20 120 {lab=#net2}
N -20 70 -0 70 {lab=#net2}
N 40 -50 40 40 {lab=#net5}
N 40 -190 40 -110 {lab=#net3}
N 240 -190 240 -120 {lab=#net3}
N 240 -60 240 40 {lab=clk_out}
N 240 100 240 150 {lab=#net6}
N -130 -190 -130 -70 {lab=#net3}
N -130 -190 280 -190 {lab=#net3}
N 160 -90 200 -90 {lab=#net5}
N 40 -10 160 -10 {lab=#net5}
N -310 -190 -130 -190 {lab=#net3}
N -310 -190 -310 -10 {lab=#net3}
N -310 50 -310 290 {lab=0}
N -310 290 -130 290 {lab=0}
N -250 -40 -250 -10 {lab=clk}
N -250 50 -250 290 {lab=0}
N -40 180 -0 180 {lab=clk}
N -40 -80 -40 180 {lab=clk}
N -250 -80 -250 -40 {lab=clk}
N 170 180 200 180 {lab=#net5}
N 90 -190 90 -80 {lab=#net3}
N 80 70 80 180 {lab=0}
N 40 70 80 70 {lab=0}
N -250 -80 0 -80 {lab=clk}
N -130 180 -100 180 {lab=0}
N -100 180 -100 290 {lab=0}
N -230 -40 -230 60 {lab=clk_out}
N -230 -40 -170 -40 {lab=clk_out}
N -210 60 -170 60 {lab=clk}
N -210 -80 -210 60 {lab=clk}
N 160 -90 160 -10 {lab=#net5}
N 140 70 140 140 {lab=clk}
N -40 140 140 140 {lab=clk}
N 160 180 170 180 {lab=#net5}
N 160 -10 160 180 {lab=#net5}
N 140 70 200 70 {lab=clk}
C {simulator_commands.sym} -440 -290 0 0 {name=COMMANDS1
simulator=ngspice
only_toplevel=true
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
.ic v(clk_out)=0

.control
tran 1p 100n 0 1p

meas tran tin10 trig v(clk) val=1.65 rise=1 td=20n targ v(clk) val=1.65 rise=11 td=20n
meas tran tout10 trig v(clk_out) val=1.65 rise=1 td=20n targ v(clk_out) val=1.65 rise=11 td=20n

let divide_ratio = tout10/tin10
let fout_ghz = 10/(tout10*1e9)
print divide_ratio fout_ghz

plot v(clk) v(clk_out) v(clk_buff)
.endc
"}
C {symbols/nfet_03v3.sym} 20 180 0 0 {name=M1
L=0.36u
W=0.56u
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
C {symbols/nfet_03v3.sym} -150 180 0 0 {name=M2
L=0.36u
W=0.56u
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
C {symbols/nfet_03v3.sym} 220 180 0 0 {name=M3
L=0.36u
W=0.56u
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
C {symbols/nfet_03v3.sym} 220 70 0 0 {name=M4
L=0.36u
W=0.56u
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
C {symbols/pfet_03v3.sym} -150 -40 0 0 {name=M5
L=0.36u
W=1.12u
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
C {symbols/pfet_03v3.sym} -150 60 0 0 {name=M6
L=0.36u
W=1.12u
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
C {symbols/pfet_03v3.sym} 20 -80 0 0 {name=M8
L=0.36u
W=1.12u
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
C {symbols/pfet_03v3.sym} 220 -90 0 0 {name=M9
L=0.36u
W=1.12u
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
C {vsource.sym} -310 20 0 0 {name=V1 value=3.3 savecurrent=false}
C {vsource.sym} -250 20 0 0 {name=VCLK value="PULSE(0 3.3 1n 20p 20p 188.333p 416.667p)" savecurrent=false}
C {gnd.sym} -20 290 0 0 {name=l1 lab=0}
C {lab_pin.sym} 240 -10 0 1 {name=p1 sig_type=std_logic lab=clk_out}
C {lab_pin.sym} -230 110 0 1 {name=p2 sig_type=std_logic lab=clk_out}
C {symbols/nfet_03v3.sym} 20 70 0 0 {name=M7
L=0.36u
W=0.56u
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
C {lab_pin.sym} -250 -80 0 1 {name=p3 sig_type=std_logic lab=clk}
