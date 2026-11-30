v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 30 -130 70 -130 {lab=#net1}
N 30 -230 30 -160 {lab=#net1}
N -50 -130 -10 -130 {lab=#net2}
N 30 90 80 90 {lab=#net3}
N -70 90 -10 90 {lab=#net2}
N 30 -100 30 60 {lab=#net4}
N -70 -130 -70 90 {lab=#net2}
N -70 -130 -50 -130 {lab=#net2}
N 30 200 80 200 {lab=#net3}
N 70 -230 70 -130 {lab=#net1}
N 30 -230 70 -230 {lab=#net1}
N 30 120 30 200 {lab=#net3}
N 80 90 80 200 {lab=#net3}
C {symbols/pfet_03v3.sym} 10 -130 0 0 {name=M10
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
C {symbols/nfet_03v3.sym} 10 90 0 0 {name=M11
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
C {iopin.sym} -70 -20 0 1 {name=p1 lab=buff_in}
C {iopin.sym} 30 -20 0 0 {name=p2 lab=buff_out}
C {iopin.sym} 30 -230 0 1 {name=p3 lab=3v3}
C {iopin.sym} 30 200 0 1 {name=p4 lab=vss}
