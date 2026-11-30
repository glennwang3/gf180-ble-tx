v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -180 -90 -140 -90 {lab=#net1}
N -140 -210 -140 -90 {lab=#net1}
N -180 -210 -140 -210 {lab=#net1}
N -180 -180 -180 -120 {lab=#net2}
N -180 -310 -180 -240 {lab=3v3}
N -180 -310 170 -310 {lab=3v3}
N 170 -310 170 -250 {lab=3v3}
N 170 -220 210 -220 {lab=3v3}
N 210 -220 210 -100 {lab=3v3}
N 170 -100 210 -100 {lab=3v3}
N 210 -310 210 -220 {lab=3v3}
N 170 -310 210 -310 {lab=3v3}
N 170 -190 170 -130 {lab=#net3}
N 170 110 210 110 {lab=0}
N 210 110 210 330 {lab=0}
N -180 330 210 330 {lab=0}
N -180 260 -180 330 {lab=0}
N -180 230 -140 230 {lab=0}
N -180 120 -140 120 {lab=0}
N -140 120 -140 330 {lab=0}
N -180 150 -180 200 {lab=#net4}
N 170 140 170 200 {lab=#net5}
N 170 260 170 330 {lab=0}
N 170 230 210 230 {lab=0}
N 410 120 460 120 {lab=0}
N 460 120 460 330 {lab=0}
N 210 330 460 330 {lab=0}
N 410 150 410 330 {lab=0}
N 590 240 590 330 {lab=0}
N 460 330 590 330 {lab=0}
N 510 210 550 210 {lab=#net6}
N 510 -100 510 210 {lab=#net6}
N 510 -100 550 -100 {lab=#net6}
N 590 -70 590 30 {lab=CLK_Outb}
N 590 90 590 180 {lab=#net7}
N 590 60 630 60 {lab=0}
N 630 60 630 330 {lab=0}
N 590 330 630 330 {lab=0}
N 590 210 630 210 {lab=0}
N 590 -100 630 -100 {lab=3v3}
N 630 -310 630 -100 {lab=3v3}
N 210 -310 630 -310 {lab=3v3}
N 590 -310 590 -130 {lab=3v3}
N 770 -310 770 -120 {lab=3v3}
N 630 -310 770 -310 {lab=3v3}
N 770 -90 810 -90 {lab=3v3}
N 810 -310 810 -90 {lab=3v3}
N 770 -310 810 -310 {lab=3v3}
N 770 -60 770 170 {lab=CLK_Out}
N 770 200 810 200 {lab=0}
N 810 200 810 330 {lab=0}
N 630 330 810 330 {lab=0}
N 770 230 770 330 {lab=0}
N 690 200 730 200 {lab=CLK_Outb}
N 690 -90 690 200 {lab=CLK_Outb}
N 690 -90 730 -90 {lab=CLK_Outb}
N 590 -20 690 -20 {lab=CLK_Outb}
N 170 -70 170 80 {lab=#net6}
N 170 -0 510 0 {lab=#net6}
N 410 0 410 90 {lab=#net6}
N -0 -130 40 -130 {lab=3v3}
N 40 -310 40 -130 {lab=3v3}
N 0 -310 -0 -160 {lab=3v3}
N -0 -100 0 110 {lab=#net8}
N 0 110 130 110 {lab=#net8}
N -180 -60 -180 90 {lab=#net8}
N -180 0 0 0 {lab=#net8}
N -330 -210 -220 -210 {lab=D}
N -270 230 -220 230 {lab=D}
N -270 -210 -270 230 {lab=D}
N -310 -90 -220 -90 {lab=CLK_In}
N -290 -90 -290 380 {lab=CLK_In}
N -290 380 520 380 {lab=CLK_In}
N 520 60 520 380 {lab=CLK_In}
N 520 60 550 60 {lab=CLK_In}
N 120 -220 120 380 {lab=CLK_In}
N 120 230 130 230 {lab=CLK_In}
N 120 -220 130 -220 {lab=CLK_In}
N -320 -310 -180 -310 {lab=3v3}
N -310 330 -180 330 {lab=0}
N -320 -150 -70 -150 {lab=CLK_In}
N -70 -150 -70 -130 {lab=CLK_In}
N -70 -130 -40 -130 {lab=CLK_In}
N -310 -150 -310 120 {lab=CLK_In}
N -310 120 -220 120 {lab=CLK_In}
N -320 180 340 180 {lab=#net9}
N 340 120 340 180 {lab=#net9}
N 340 120 370 120 {lab=#net9}
N 90 -100 90 180 {lab=#net9}
N 90 -100 130 -100 {lab=#net9}
N -450 150 -450 220 {lab=#net9}
N -450 180 -320 180 {lab=#net9}
N -530 120 -490 120 {lab=reset}
N -530 120 -530 250 {lab=reset}
N -530 250 -490 250 {lab=reset}
N -450 280 -450 330 {lab=0}
N -450 330 -310 330 {lab=0}
N -450 -310 -450 90 {lab=3v3}
N -450 -310 -320 -310 {lab=3v3}
N -450 250 -420 250 {lab=0}
N -420 250 -420 330 {lab=0}
N -450 120 -420 120 {lab=3v3}
N -420 -310 -420 120 {lab=3v3}
C {symbols/nfet_03v3.sym} -200 120 0 0 {name=M1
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
C {symbols/nfet_03v3.sym} -200 230 0 0 {name=M2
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
C {symbols/nfet_03v3.sym} 150 110 0 0 {name=M3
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
C {symbols/nfet_03v3.sym} 150 230 0 0 {name=M4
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
C {symbols/nfet_03v3.sym} 390 120 0 0 {name=M5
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
C {symbols/nfet_03v3.sym} 570 60 0 0 {name=M6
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
C {symbols/nfet_03v3.sym} 570 210 0 0 {name=M7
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
C {symbols/nfet_03v3.sym} 750 200 0 0 {name=M8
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
C {symbols/pfet_03v3.sym} 750 -90 0 0 {name=M9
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
C {symbols/pfet_03v3.sym} 570 -100 0 0 {name=M10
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
C {symbols/pfet_03v3.sym} 150 -100 0 0 {name=M11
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
C {symbols/pfet_03v3.sym} 150 -220 0 0 {name=M12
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
C {symbols/pfet_03v3.sym} -200 -90 0 0 {name=M13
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
C {symbols/pfet_03v3.sym} -200 -210 0 0 {name=M14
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
C {symbols/pfet_03v3.sym} -20 -130 0 0 {name=M15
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
C {gnd.sym} 300 330 0 0 {name=l1 lab=0}
C {iopin.sym} -330 -210 0 1 {name=p1 lab=D}
C {iopin.sym} -310 -90 0 1 {name=p2 lab=CLK_In}
C {iopin.sym} -450 -310 0 1 {name=p3 lab=3v3}
C {iopin.sym} -450 330 0 1 {name=p4 lab=vss}
C {iopin.sym} -320 -150 0 1 {name=p5 lab=set}
C {iopin.sym} -530 180 0 1 {name=p6 lab=resetb}
C {iopin.sym} 770 20 0 0 {name=p7 lab=CLK_Out}
C {iopin.sym} 690 70 0 0 {name=p8 lab=CLK_Outb}
C {symbols/nfet_03v3.sym} -470 250 0 0 {name=M16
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
C {symbols/pfet_03v3.sym} -470 120 0 0 {name=M17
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
