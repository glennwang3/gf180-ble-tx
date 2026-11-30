v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 390 150 420 150 {lab=vss}
N 420 60 420 150 {lab=vss}
N 390 60 420 60 {lab=vss}
N -110 -80 110 -80 {lab=3v3}
N 110 -150 110 -110 {lab=3v3}
N -110 -150 110 -150 {lab=3v3}
N -110 -150 -110 -110 {lab=3v3}
N -0 -150 -0 -80 {lab=3v3}
N -110 -50 -110 -10 {lab=#net1}
N -110 -10 110 -10 {lab=#net1}
N 110 -50 110 -10 {lab=#net1}
N 390 90 390 120 {lab=#net2}
N 420 150 420 220 {lab=vss}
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
N 390 270 390 300 {lab=#net3}
N -10 720 30 720 {lab=vss}
N 30 720 60 720 {lab=vss}
N 390 240 420 240 {lab=vss}
N 420 220 420 300 {lab=vss}
N 390 180 390 210 {lab=#net4}
N -190 -60 -180 -60 {lab=in1}
N -180 -80 -180 -60 {lab=in1}
N 180 -40 190 -40 {lab=in2}
N 180 -80 180 -40 {lab=in2}
N 420 -50 430 -50 {lab=in3}
N 420 -80 420 -50 {lab=in3}
N 350 -10 560 -10 {lab=#net1}
N 1160 90 1160 160 {lab=#net1}
N 1160 90 1440 90 {lab=#net1}
N 1160 160 1160 330 {lab=#net1}
N 1160 330 1440 330 {lab=#net1}
N 1480 120 1480 300 {lab=and_out}
N 1480 90 1510 90 {lab=3v3}
N 350 -150 660 -150 {lab=3v3}
N 1480 330 1520 330 {lab=vss}
N 60 720 1040 720 {lab=vss}
N 390 360 390 390 {lab=#net5}
N 420 300 420 720 {lab=vss}
N 390 420 420 420 {lab=vss}
N 390 330 420 330 {lab=vss}
N 690 -80 910 -80 {lab=3v3}
N 950 -80 1000 -80 {lab=in5}
N 600 -80 650 -80 {lab=in4}
N 610 -60 620 -60 {lab=in4}
N 620 -80 620 -60 {lab=in4}
N 980 -40 990 -40 {lab=in5}
N 980 -80 980 -40 {lab=in5}
N 560 -10 690 -10 {lab=#net1}
N 690 -50 690 -10 {lab=#net1}
N 660 -150 910 -150 {lab=3v3}
N 910 -150 910 -110 {lab=3v3}
N 810 -150 810 -80 {lab=3v3}
N 690 -150 690 -110 {lab=3v3}
N 910 -50 910 -10 {lab=#net1}
N 690 -10 910 -10 {lab=#net1}
N 390 -10 390 30 {lab=#net1}
N 390 450 390 470 {lab=#net6}
N 1110 10 1110 200 {lab=#net1}
N 1110 200 1160 200 {lab=#net1}
N 1480 360 1480 720 {lab=vss}
N 1520 330 1520 720 {lab=vss}
N 1040 720 1520 720 {lab=vss}
N 1510 -150 1510 90 {lab=3v3}
N 910 -150 1260 -150 {lab=3v3}
N 1480 0 1480 60 {lab=3v3}
N 1480 0 1510 0 {lab=3v3}
N 1110 -80 1160 -80 {lab=in6}
N 1120 -40 1130 -40 {lab=in6}
N 1130 -80 1130 -40 {lab=in6}
N 1200 -50 1200 -10 {lab=#net1}
N 1200 -80 1420 -80 {lab=3v3}
N 390 500 420 500 {lab=vss}
N 390 630 390 720 {lab=vss}
N 1200 -150 1200 -110 {lab=3v3}
N 910 -10 1200 -10 {lab=#net1}
N 390 10 1110 10 {lab=#net1}
N 390 530 390 570 {lab=#net7}
N 390 600 420 600 {lab=vss}
N 1320 -150 1320 -80 {lab=3v3}
N 1260 -150 1320 -150 {lab=3v3}
N 1320 -150 1510 -150 {lab=3v3}
N 1420 -150 1420 -110 {lab=3v3}
N 1470 -40 1480 -40 {lab=in6}
N 1470 -80 1470 -40 {lab=in6}
N 1460 -80 1490 -80 {lab=in6}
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
C {symbols/nfet_03v3.sym} 370 60 0 0 {name=M3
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
C {symbols/nfet_03v3.sym} 370 150 0 0 {name=M4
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
C {iopin.sym} -10 720 0 1 {name=p5 lab=vss}
C {iopin.sym} -110 -150 0 1 {name=p6 lab=3v3}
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
C {symbols/nfet_03v3.sym} 370 240 0 0 {name=M6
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
C {lab_pin.sym} 350 60 0 0 {name=p4 sig_type=std_logic lab=in1}
C {lab_pin.sym} 350 150 0 0 {name=p9 sig_type=std_logic lab=in2}
C {lab_pin.sym} 350 240 0 0 {name=p10 sig_type=std_logic lab=in3}
C {lab_pin.sym} 190 -40 0 1 {name=p11 sig_type=std_logic lab=in2}
C {lab_pin.sym} 430 -50 0 1 {name=p12 sig_type=std_logic lab=in3}
C {symbols/pfet_03v3.sym} 1460 90 0 0 {name=M7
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
C {symbols/nfet_03v3.sym} 1460 330 0 0 {name=M8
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
C {iopin.sym} 1480 190 0 0 {name=p7 lab=and_out}
C {symbols/nfet_03v3.sym} 370 330 0 0 {name=M9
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
C {symbols/nfet_03v3.sym} 370 420 0 0 {name=M10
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
C {lab_pin.sym} 350 330 0 0 {name=p13 sig_type=std_logic lab=in4}
C {lab_pin.sym} 350 420 0 0 {name=p14 sig_type=std_logic lab=in5}
C {symbols/pfet_03v3.sym} 670 -80 0 0 {name=M11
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
C {symbols/pfet_03v3.sym} 930 -80 0 1 {name=M12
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
C {iopin.sym} 600 -80 0 1 {name=p15 lab=in4}
C {iopin.sym} 1000 -80 0 0 {name=p16 lab=in5}
C {lab_pin.sym} 610 -60 0 0 {name=p17 sig_type=std_logic lab=in4}
C {lab_pin.sym} 990 -40 0 1 {name=p18 sig_type=std_logic lab=in5}
C {symbols/pfet_03v3.sym} 1180 -80 0 0 {name=M13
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
C {iopin.sym} 1110 -80 0 1 {name=p19 lab=in6}
C {lab_pin.sym} 1120 -40 0 0 {name=p20 sig_type=std_logic lab=in6}
C {symbols/nfet_03v3.sym} 370 500 0 0 {name=M14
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
C {lab_pin.sym} 350 500 0 0 {name=p21 sig_type=std_logic lab=in6}
C {symbols/nfet_03v3.sym} 370 600 0 0 {name=M15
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
C {lab_pin.sym} 350 600 0 0 {name=p22 sig_type=std_logic lab=in7}
C {symbols/pfet_03v3.sym} 1440 -80 0 1 {name=M16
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
C {iopin.sym} 1490 -80 0 0 {name=p23 lab=in7}
C {lab_pin.sym} 1480 -40 0 1 {name=p24 sig_type=std_logic lab=in7}
