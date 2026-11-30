v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 240 30 270 30 {lab=#net1}
N 270 30 270 130 {lab=#net1}
N 270 130 350 130 {lab=#net1}
N 130 130 270 130 {lab=#net1}
N 130 160 130 310 {lab=#net2}
N 130 310 350 310 {lab=#net2}
N 350 160 350 310 {lab=#net2}
N -130 310 130 310 {lab=#net2}
N -130 260 -130 310 {lab=#net2}
N -130 230 -100 230 {lab=#net2}
N -100 90 -100 310 {lab=#net2}
N -130 90 -100 90 {lab=#net2}
N -130 120 -130 200 {lab=#net3}
N 130 80 130 100 {lab=#net4}
N 130 80 350 80 {lab=#net4}
N 350 80 350 100 {lab=#net4}
N 240 60 240 80 {lab=#net4}
N 400 -80 400 -20 {lab=#net5}
N 240 -20 400 -20 {lab=#net5}
N 240 -20 240 -0 {lab=#net5}
N 230 -120 230 -20 {lab=#net5}
N 230 -20 240 -20 {lab=#net5}
N 140 30 200 30 {lab=#net6}
N 140 -150 140 30 {lab=#net6}
N 140 -150 190 -150 {lab=#net6}
N -130 0 140 -0 {lab=#net6}
N -130 0 -130 60 {lab=#net6}
N -130 -90 -130 -0 {lab=#net6}
N -250 -90 -130 -90 {lab=#net6}
N -250 -130 -250 -90 {lab=#net6}
N -130 -90 -40 -90 {lab=#net6}
N -40 -130 -40 -90 {lab=#net6}
N -250 -160 -40 -160 {lab=3v3}
N -250 -250 -250 -190 {lab=3v3}
N -250 -250 -40 -250 {lab=3v3}
N -40 -250 -40 -190 {lab=3v3}
N -130 -250 -130 -160 {lab=3v3}
N 330 -110 400 -110 {lab=#net7}
N 330 -210 330 -110 {lab=#net7}
N 330 -210 400 -210 {lab=#net7}
N 230 -150 330 -150 {lab=#net7}
N 230 -340 230 -180 {lab=3v3}
N 230 -340 400 -340 {lab=3v3}
N 400 -340 400 -240 {lab=3v3}
N -130 -340 230 -340 {lab=3v3}
N -130 -340 -130 -250 {lab=3v3}
N -370 -160 -290 -160 {lab=in1}
N 0 -160 80 -160 {lab=in2}
N 50 -130 60 -130 {lab=in2}
N 60 -160 60 -130 {lab=in2}
N -330 -120 -320 -120 {lab=in1}
N -320 -160 -320 -120 {lab=in1}
N -220 230 -170 230 {lab=in1}
N -220 90 -170 90 {lab=in2}
N 60 130 90 130 {lab=in1}
N 390 130 450 130 {lab=in2}
N 440 -110 480 -110 {lab=in2}
N 440 -210 480 -210 {lab=in1}
C {symbols/nfet_03v3.sym} -150 90 0 0 {name=M1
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
C {symbols/nfet_03v3.sym} -150 230 0 0 {name=M2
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
C {symbols/nfet_03v3.sym} 110 130 0 0 {name=M3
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
C {symbols/nfet_03v3.sym} 370 130 0 1 {name=M4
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
C {symbols/nfet_03v3.sym} 220 30 0 0 {name=M5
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
C {symbols/pfet_03v3.sym} 210 -150 0 0 {name=M6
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
C {symbols/pfet_03v3.sym} 420 -210 0 1 {name=M7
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
C {symbols/pfet_03v3.sym} 420 -110 0 1 {name=M8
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
C {symbols/pfet_03v3.sym} -270 -160 0 0 {name=M9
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
C {symbols/pfet_03v3.sym} -20 -160 0 1 {name=M10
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
C {iopin.sym} -130 -340 0 1 {name=p1 lab=3v3}
C {iopin.sym} -370 -160 0 1 {name=p2 lab=in1}
C {iopin.sym} 80 -160 0 0 {name=p3 lab=in2}
C {lab_pin.sym} 50 -130 0 0 {name=p4 sig_type=std_logic lab=in2}
C {lab_pin.sym} -330 -120 0 0 {name=p5 sig_type=std_logic lab=in1}
C {lab_pin.sym} -220 230 0 0 {name=p6 sig_type=std_logic lab=in1}
C {lab_pin.sym} -220 90 0 0 {name=p7 sig_type=std_logic lab=in2}
C {lab_pin.sym} 60 130 0 0 {name=p8 sig_type=std_logic lab=in1}
C {lab_pin.sym} 450 130 0 1 {name=p9 sig_type=std_logic lab=in2}
C {lab_pin.sym} 480 -110 0 1 {name=p10 sig_type=std_logic lab=in2}
C {lab_pin.sym} 480 -210 0 1 {name=p11 sig_type=std_logic lab=in1}
C {iopin.sym} -130 310 0 1 {name=p12 lab=vss}
C {iopin.sym} 400 -20 0 0 {name=p13 lab=out}
