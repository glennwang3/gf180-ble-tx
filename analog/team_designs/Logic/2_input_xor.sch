v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -280 -180 -240 -180 {lab=3v3}
N -240 -340 -240 -180 {lab=3v3}
N -280 -260 -240 -260 {lab=3v3}
N -280 -340 -280 -290 {lab=3v3}
N -280 -340 200 -340 {lab=3v3}
N 200 -340 200 -260 {lab=3v3}
N -10 -340 -10 -260 {lab=3v3}
N -10 -230 200 -230 {lab=3v3}
N 100 -340 100 -230 {lab=3v3}
N 110 -90 150 -90 {lab=3v3}
N 150 -230 150 -90 {lab=3v3}
N 200 -200 200 -160 {lab=#net1}
N -10 -160 200 -160 {lab=#net1}
N -10 -200 -10 -160 {lab=#net1}
N 110 -160 110 -120 {lab=#net1}
N 110 -60 110 -10 {lab=out}
N 110 -10 240 -10 {lab=out}
N 80 -10 110 -10 {lab=out}
N 270 -10 270 10 {lab=out}
N 240 -10 270 -10 {lab=out}
N 50 -10 80 -10 {lab=out}
N 50 -10 50 100 {lab=out}
N 50 100 50 110 {lab=out}
N 50 140 270 140 {lab=vss}
N 230 40 270 40 {lab=vss}
N 230 40 230 140 {lab=vss}
N 270 70 270 110 {lab=#net2}
N 270 170 270 220 {lab=vss}
N -350 220 270 220 {lab=vss}
N -380 220 -350 220 {lab=vss}
N -380 170 -380 220 {lab=vss}
N -380 140 -160 140 {lab=vss}
N -270 140 -270 220 {lab=vss}
N -160 170 -160 220 {lab=vss}
N -380 -20 -380 110 {lab=#net3}
N -160 -20 -160 110 {lab=#net3}
N -160 -90 70 -90 {lab=#net3}
N -160 -90 -160 -20 {lab=#net3}
N 50 170 50 220 {lab=vss}
N -30 140 10 140 {lab=#net3}
N -30 -90 -30 140 {lab=#net3}
N -280 -230 -280 -210 {lab=#net4}
N -380 -90 -380 -20 {lab=#net3}
N -380 -90 -160 -90 {lab=#net3}
N -280 -150 -280 -90 {lab=#net3}
N -390 -260 -320 -260 {lab=in1}
N -390 -180 -320 -180 {lab=in2}
N 240 -230 310 -230 {lab=in1}
N -120 -230 -50 -230 {lab=in2}
N -380 -150 -370 -150 {lab=in2}
N -380 -180 -380 -150 {lab=in2}
N -380 -230 -370 -230 {lab=in1}
N -380 -260 -380 -230 {lab=in1}
N 230 140 230 220 {lab=vss}
C {symbols/nfet_03v3.sym} -140 140 0 1 {name=M1
L=0.36u
W=0.36u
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
C {symbols/nfet_03v3.sym} -400 140 0 0 {name=M2
L=0.36u
W=0.36u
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
C {symbols/nfet_03v3.sym} 290 140 0 1 {name=M3
L=0.36u
W=0.36u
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
C {symbols/nfet_03v3.sym} 30 140 0 0 {name=M4
L=0.36u
W=0.36u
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
C {symbols/nfet_03v3.sym} 290 40 0 1 {name=M5
L=0.36u
W=0.36u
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
C {symbols/pfet_03v3.sym} 90 -90 0 0 {name=M6
L=0.36u
W=0.72u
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
C {symbols/pfet_03v3.sym} 220 -230 0 1 {name=M7
L=0.36u
W=0.72u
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
C {symbols/pfet_03v3.sym} -30 -230 0 0 {name=M8
L=0.36u
W=0.72u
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
C {symbols/pfet_03v3.sym} -300 -260 0 0 {name=M9
L=0.36u
W=0.72u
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
C {symbols/pfet_03v3.sym} -300 -180 0 0 {name=M10
L=0.36u
W=0.72u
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
C {iopin.sym} -390 -260 0 1 {name=p1 lab=in1}
C {iopin.sym} -390 -180 0 1 {name=p2 lab=in2}
C {iopin.sym} 270 220 0 0 {name=p9 lab=vss}
C {iopin.sym} 200 -340 0 0 {name=p10 lab=3v3}
C {iopin.sym} 270 -10 0 0 {name=p11 lab=out}
C {lab_pin.sym} -370 -150 0 1 {name=p12 sig_type=std_logic lab=in2}
C {lab_pin.sym} -370 -230 0 1 {name=p13 sig_type=std_logic lab=in1}
C {lab_pin.sym} -120 -230 0 0 {name=p4 sig_type=std_logic lab=in2}
C {lab_pin.sym} 310 -230 0 1 {name=p14 sig_type=std_logic lab=in1}
C {lab_pin.sym} 310 40 0 1 {name=p3 sig_type=std_logic lab=in1}
C {lab_pin.sym} 310 140 0 1 {name=p7 sig_type=std_logic lab=in2}
C {lab_pin.sym} -120 140 0 1 {name=p8 sig_type=std_logic lab=in2}
C {lab_pin.sym} -420 140 0 0 {name=p5 sig_type=std_logic lab=in1}
