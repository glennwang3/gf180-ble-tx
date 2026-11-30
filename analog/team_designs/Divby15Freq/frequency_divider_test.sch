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
N -230 180 -170 180 {lab=D}
N -230 60 -230 180 {lab=D}
N 40 100 40 150 {lab=#net4}
N -130 120 -20 120 {lab=#net2}
N -20 70 -20 120 {lab=#net2}
N -20 70 0 70 {lab=#net2}
N 40 -50 40 40 {lab=#net5}
N 40 -190 40 -110 {lab=#net3}
N 240 -190 240 -120 {lab=#net3}
N 240 -60 240 40 {lab=clk_outb}
N 240 100 240 150 {lab=#net6}
N -130 -190 -130 -70 {lab=#net3}
N -130 -190 280 -190 {lab=#net3}
N 160 -90 200 -90 {lab=#net5}
N 40 -10 160 -10 {lab=#net5}
N -310 -190 -130 -190 {lab=#net3}
N -310 290 -130 290 {lab=0}
N -40 180 0 180 {lab=clk_in}
N -40 -80 -40 180 {lab=clk_in}
N 170 180 200 180 {lab=#net5}
N 90 -190 90 -80 {lab=#net3}
N 80 70 80 180 {lab=0}
N 40 70 80 70 {lab=0}
N -130 180 -100 180 {lab=0}
N -100 180 -100 290 {lab=0}
N -230 -40 -230 60 {lab=D}
N -230 -40 -170 -40 {lab=D}
N -210 60 -170 60 {lab=clk_in}
N -210 -80 -210 60 {lab=clk_in}
N 160 -90 160 -10 {lab=#net5}
N 140 70 140 140 {lab=clk_in}
N -40 140 140 140 {lab=clk_in}
N 160 180 170 180 {lab=#net5}
N 160 -10 160 180 {lab=#net5}
N 140 70 200 70 {lab=clk_in}
N 480 -90 520 -90 {lab=#net3}
N 480 -190 480 -120 {lab=#net3}
N 400 -90 440 -90 {lab=clk_outb}
N 480 130 530 130 {lab=0}
N 480 160 480 210 {lab=0}
N 380 130 440 130 {lab=clk_outb}
N 480 -60 480 100 {lab=clk_out}
N 380 -90 380 130 {lab=clk_outb}
N 380 -90 400 -90 {lab=clk_outb}
N 280 -190 480 -190 {lab=#net3}
N 480 210 480 290 {lab=0}
N 290 290 480 290 {lab=0}
N 530 130 530 290 {lab=0}
N 480 290 530 290 {lab=0}
N 520 -190 520 -90 {lab=#net3}
N 480 -190 520 -190 {lab=#net3}
N -210 -80 0 -80 {lab=clk_in}
N -280 -80 -210 -80 {lab=clk_in}
N 240 -0 380 0 {lab=clk_outb}
N -310 50 -230 50 {lab=D}
N -320 -80 -280 -80 {lab=clk_in}
N -460 -190 -310 -190 {lab=#net3}
N -460 -190 -460 -30 {lab=#net3}
N -460 290 -310 290 {lab=0}
N -460 30 -460 290 {lab=0}
N -310 50 -310 140 {lab=D}
N -310 200 -310 280 {lab=0}
N -310 280 -310 290 {lab=0}
N -270 -80 -270 -50 {lab=clk_in}
N -270 10 -270 290 {lab=0}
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
C {symbols/pfet_03v3.sym} 460 -90 0 0 {name=M10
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
C {symbols/nfet_03v3.sym} 460 130 0 0 {name=M11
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
C {lab_pin.sym} 380 10 0 1 {name=p8 sig_type=std_logic lab=clk_outb}
C {iopin.sym} -310 50 0 1 {name=p1 lab=D}
C {iopin.sym} -320 -80 0 1 {name=p2 lab=clk_in}
C {vsource.sym} -460 0 0 0 {name=V1 value=3.3 savecurrent=false}
C {simulator_commands.sym} -200 -390 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value=".include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical

.temp 27

.control
set noaskquit
set numdgt=7

save v(clk_in) v(D) v(clk_fdbk) v(clk_out)

tran 2p 100n 0 2p

* Vertically separated clock, data, and output
let clock_trace_inv = v(clk_outb) + 8
let clock_trace = v(clk_in) + 8
let data_trace = v(D) + 4

plot clock_trace_inv clock_trace data_trace v(clk_out)

* Check for an unwanted output pulse at the 41 ns clock edge
plot v(clk_out) xlimit 40n 42n

meas tran q_hold_low_max MAX v(clk_out) FROM=40n TO=42n

.endc
"}
C {vsource.sym} -310 170 0 0 {name=V2 value="PULSE(0 3.3 3n 10p 10p 19.99n 40n)" savecurrent=false}
C {vsource.sym} -270 -20 0 0 {name=V3 value="PULSE(0 3.3 1n 10p 10p 4.99n 10n)" savecurrent=false}
C {gnd.sym} 70 290 0 0 {name=l1 lab=0}
C {lab_pin.sym} 480 10 0 1 {name=p3 sig_type=std_logic lab=clk_out}
