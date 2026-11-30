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
N 0 190 -0 230 {lab=vss}
N -0 230 30 230 {lab=vss}
N 30 160 30 230 {lab=vss}
N 150 -80 200 -80 {lab=in2}
N -200 -80 -150 -80 {lab=in1}
N -110 70 -40 70 {lab=in1}
N -90 160 -40 160 {lab=in2}
N -100 160 -90 160 {lab=in2}
N -190 -50 -180 -50 {lab=in1}
N -190 -80 -190 -50 {lab=in1}
N 170 -60 180 -60 {lab=in2}
N 170 -80 170 -60 {lab=in2}
N 350 20 350 120 {lab=3v3}
N 240 -10 310 -10 {lab=#net1}
N 240 -10 240 150 {lab=#net1}
N 240 150 310 150 {lab=#net1}
N 110 -10 240 -10 {lab=#net1}
N 350 150 380 150 {lab=vss}
N 380 150 380 220 {lab=vss}
N 380 220 380 230 {lab=vss}
N 30 230 380 230 {lab=vss}
N 350 180 350 230 {lab=vss}
N 350 -10 390 -10 {lab=3v3}
N 390 -150 390 -10 {lab=3v3}
N 110 -150 390 -150 {lab=3v3}
N 350 -150 350 -40 {lab=3v3}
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
C {iopin.sym} 0 230 0 1 {name=p5 lab=vss}
C {iopin.sym} 390 -150 0 0 {name=p6 lab=3v3}
C {lab_pin.sym} -180 -50 0 1 {name=p13 sig_type=std_logic lab=in1}
C {lab_pin.sym} -110 70 0 0 {name=p8 sig_type=std_logic lab=in1}
C {lab_pin.sym} 180 -60 0 1 {name=p3 sig_type=std_logic lab=in2}
C {lab_pin.sym} -100 160 0 0 {name=p9 sig_type=std_logic lab=in2}
C {symbols/pfet_03v3.sym} 330 -10 0 0 {name=M5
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
C {symbols/nfet_03v3.sym} 330 150 0 0 {name=M6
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
C {iopin.sym} 350 70 0 0 {name=p4 lab=and_out}
