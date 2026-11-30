v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 10 -80 10 30 {lab=out}
N 10 -110 50 -110 {lab=#net1}
N 50 -190 50 -110 {lab=#net1}
N 10 -190 50 -190 {lab=#net1}
N 10 -190 10 -140 {lab=#net1}
N 10 60 50 60 {lab=#net2}
N 50 60 50 140 {lab=#net2}
N 10 140 50 140 {lab=#net2}
N 10 90 10 140 {lab=#net2}
N -60 60 -30 60 {lab=in}
N -60 -110 -60 60 {lab=in}
N -60 -110 -30 -110 {lab=in}
C {symbols/pfet_03v3.sym} -10 -110 0 0 {name=M1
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
C {symbols/nfet_03v3.sym} -10 60 0 0 {name=M2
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
C {iopin.sym} -60 -30 0 1 {name=p1 lab=in}
C {iopin.sym} 10 -30 0 0 {name=p2 lab=out}
C {iopin.sym} 10 -190 0 1 {name=p3 lab=3v3}
C {iopin.sym} 10 140 0 1 {name=p4 lab=vss}
