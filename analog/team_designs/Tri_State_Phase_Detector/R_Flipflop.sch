v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 560 -310 560 -120 {lab=3v3}
N 10 -310 560 -310 {lab=3v3}
N 560 -90 600 -90 {lab=3v3}
N 600 -310 600 -90 {lab=3v3}
N 560 -310 600 -310 {lab=3v3}
N 560 -60 560 170 {lab=CLK_Out}
N 560 200 600 200 {lab=vss}
N 600 200 600 330 {lab=vss}
N 560 230 560 330 {lab=vss}
N 480 200 520 200 {lab=CLK_Outb}
N 480 -90 480 200 {lab=CLK_Outb}
N 480 -90 520 -90 {lab=CLK_Outb}
N -470 10 -340 10 {lab=reset}
N -450 330 -310 330 {lab=vss}
N -450 -310 -320 -310 {lab=3v3}
N -200 -180 -200 -120 {lab=#net1}
N -200 -90 -160 -90 {lab=3v3}
N -160 -310 -160 -90 {lab=3v3}
N -320 -310 -160 -310 {lab=3v3}
N -200 -210 -160 -210 {lab=3v3}
N -200 -310 -200 -240 {lab=3v3}
N -200 -60 -200 160 {lab=#net2}
N -200 190 -140 190 {lab=vss}
N -140 190 -140 330 {lab=vss}
N -200 220 -200 330 {lab=vss}
N -30 -180 -30 -120 {lab=#net3}
N -30 -90 10 -90 {lab=3v3}
N -30 -210 10 -210 {lab=3v3}
N -30 100 30 100 {lab=vss}
N -30 200 30 200 {lab=vss}
N 30 100 30 330 {lab=vss}
N -30 230 -30 330 {lab=vss}
N -30 130 -30 170 {lab=#net4}
N -200 100 -70 100 {lab=#net2}
N -30 -60 -30 70 {lab=#net5}
N -310 -90 -240 -90 {lab=CLK_In}
N -460 -210 -240 -210 {lab=D}
N -420 -210 -420 190 {lab=D}
N -420 190 -240 190 {lab=D}
N -290 -170 -290 -90 {lab=CLK_In}
N -290 -170 -100 -170 {lab=CLK_In}
N -100 -210 -100 -170 {lab=CLK_In}
N -100 -210 -70 -210 {lab=CLK_In}
N -100 -170 -100 200 {lab=CLK_In}
N -100 200 -70 200 {lab=CLK_In}
N -340 10 -90 10 {lab=reset}
N -90 -90 -90 10 {lab=reset}
N -90 -90 -70 -90 {lab=reset}
N 10 -310 10 -90 {lab=3v3}
N -160 -310 10 -310 {lab=3v3}
N -90 10 80 10 {lab=reset}
N 80 10 80 70 {lab=reset}
N 80 70 130 70 {lab=reset}
N 170 70 200 70 {lab=vss}
N 200 70 200 330 {lab=vss}
N 170 100 170 330 {lab=vss}
N -30 -0 170 -0 {lab=#net5}
N 170 0 170 40 {lab=#net5}
N 350 100 410 100 {lab=vss}
N 350 200 410 200 {lab=vss}
N 350 230 350 330 {lab=vss}
N 350 130 350 170 {lab=#net6}
N 350 -60 350 70 {lab=CLK_Outb}
N 280 200 310 200 {lab=CLK_In}
N -30 -310 -30 -240 {lab=3v3}
N 170 -0 260 0 {lab=#net5}
N 260 -190 260 0 {lab=#net5}
N 260 -190 310 -190 {lab=#net5}
N 260 0 260 100 {lab=#net5}
N 260 100 310 100 {lab=#net5}
N -290 -90 -290 -40 {lab=CLK_In}
N -290 -40 230 -40 {lab=CLK_In}
N 230 -40 230 200 {lab=CLK_In}
N 230 200 280 200 {lab=CLK_In}
N 350 -160 350 -60 {lab=CLK_Outb}
N 410 100 410 330 {lab=vss}
N 350 -310 350 -220 {lab=3v3}
N 350 -190 400 -190 {lab=3v3}
N 400 -310 400 -190 {lab=3v3}
N -310 330 600 330 {lab=vss}
N 350 -20 480 -20 {lab=CLK_Outb}
C {symbols/nfet_03v3.sym} 540 200 0 0 {name=M8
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
C {symbols/pfet_03v3.sym} 540 -90 0 0 {name=M9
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
C {iopin.sym} -460 -210 0 1 {name=p1 lab=D}
C {iopin.sym} -310 -90 0 1 {name=p2 lab=CLK_In}
C {iopin.sym} -450 -310 0 1 {name=p3 lab=3v3}
C {iopin.sym} -450 330 0 1 {name=p4 lab=vss}
C {iopin.sym} -470 10 0 1 {name=p6 lab=reset}
C {iopin.sym} 560 20 0 0 {name=p7 lab=CLK_Out}
C {iopin.sym} 480 70 0 0 {name=p8 lab=CLK_Outb}
C {symbols/pfet_03v3.sym} -220 -210 0 0 {name=M1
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
C {symbols/pfet_03v3.sym} -220 -90 0 0 {name=M2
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
C {symbols/nfet_03v3.sym} -220 190 0 0 {name=M3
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
C {symbols/pfet_03v3.sym} -50 -210 0 0 {name=M4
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
C {symbols/pfet_03v3.sym} -50 -90 0 0 {name=M5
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
C {symbols/nfet_03v3.sym} -50 100 0 0 {name=M6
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
C {symbols/nfet_03v3.sym} -50 200 0 0 {name=M7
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
C {symbols/nfet_03v3.sym} 150 70 0 0 {name=M10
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
C {symbols/nfet_03v3.sym} 330 100 0 0 {name=M11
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
C {symbols/nfet_03v3.sym} 330 200 0 0 {name=M12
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
C {symbols/pfet_03v3.sym} 330 -190 0 0 {name=M13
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
