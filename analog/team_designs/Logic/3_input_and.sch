v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -0 160 30 160 {lab=vss}
N 30 70 30 160 {lab=vss}
N 0 70 30 70 {lab=vss}
N -110 -80 110 -80 {lab=3v3}
N 110 -150 110 -110 {lab=3v3}
N -110 -150 110 -150 {lab=3v3}
N -110 -150 -110 -110 {lab=3v3}
N -0 -150 -0 -80 {lab=3v3}
N -110 -50 -110 -10 {lab=#net1}
N -110 -10 110 -10 {lab=#net1}
N 110 -50 110 -10 {lab=#net1}
N 0 -10 0 40 {lab=#net1}
N 0 100 0 130 {lab=#net2}
N 30 160 30 230 {lab=vss}
N 150 -80 200 -80 {lab=in2}
N -200 -80 -150 -80 {lab=in1}
N 390 -80 440 -80 {lab=in3}
N 310 -80 350 -80 {lab=3v3}
N 310 -150 310 -80 {lab=3v3}
N 110 -150 310 -150 {lab=3v3}
N 350 -150 350 -110 {lab=3v3}
N 310 -150 350 -150 {lab=3v3}
N 350 -50 350 -10 {lab=#net1}
N 110 -10 350 -10 {lab=#net1}
N -0 280 0 310 {lab=vss}
N -40 310 0 310 {lab=vss}
N -0 310 30 310 {lab=vss}
N -0 250 30 250 {lab=vss}
N 30 230 30 310 {lab=vss}
N -0 190 -0 220 {lab=#net3}
N -190 -60 -180 -60 {lab=in1}
N -180 -80 -180 -60 {lab=in1}
N 180 -40 190 -40 {lab=in2}
N 180 -80 180 -40 {lab=in2}
N 420 -50 430 -50 {lab=in3}
N 420 -80 420 -50 {lab=in3}
N 350 -10 560 -10 {lab=#net1}
N 560 -80 560 -10 {lab=#net1}
N 560 -80 590 -80 {lab=#net1}
N 560 -10 560 160 {lab=#net1}
N 560 160 590 160 {lab=#net1}
N 630 -50 630 130 {lab=3v3}
N 630 -80 660 -80 {lab=3v3}
N 660 -150 660 -80 {lab=3v3}
N 350 -150 660 -150 {lab=3v3}
N 630 -150 630 -110 {lab=3v3}
N 630 160 670 160 {lab=vss}
N 670 160 670 310 {lab=vss}
N 30 310 670 310 {lab=vss}
N 630 190 630 310 {lab=vss}
C {symbols/pfet_03v3.sym} -130 -80 0 0 {name=M1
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
C {symbols/pfet_03v3.sym} 130 -80 0 1 {name=M2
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
C {symbols/nfet_03v3.sym} -20 70 0 0 {name=M3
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
C {symbols/nfet_03v3.sym} -20 160 0 0 {name=M4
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
C {iopin.sym} -200 -80 0 1 {name=p1 lab=in1}
C {iopin.sym} 200 -80 0 0 {name=p2 lab=in2}
C {iopin.sym} -40 310 0 1 {name=p5 lab=vss}
C {iopin.sym} 660 -150 0 0 {name=p6 lab=3v3}
C {symbols/pfet_03v3.sym} 370 -80 0 1 {name=M5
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
C {iopin.sym} 440 -80 0 0 {name=p8 lab=in3}
C {symbols/nfet_03v3.sym} -20 250 0 0 {name=M6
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
C {lab_pin.sym} -190 -60 0 0 {name=p3 sig_type=std_logic lab=in1}
C {lab_pin.sym} -40 70 0 0 {name=p4 sig_type=std_logic lab=in1}
C {lab_pin.sym} -40 160 0 0 {name=p9 sig_type=std_logic lab=in2}
C {lab_pin.sym} -40 250 0 0 {name=p10 sig_type=std_logic lab=in3}
C {lab_pin.sym} 190 -40 0 1 {name=p11 sig_type=std_logic lab=in2}
C {lab_pin.sym} 430 -50 0 1 {name=p12 sig_type=std_logic lab=in3}
C {symbols/pfet_03v3.sym} 610 -80 0 0 {name=M7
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
C {symbols/nfet_03v3.sym} 610 160 0 0 {name=M8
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
C {iopin.sym} 630 20 0 0 {name=p7 lab=and_out}
