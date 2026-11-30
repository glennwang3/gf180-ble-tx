v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 0 70 0 100 {lab=#net1}
N -100 -80 -100 0 {lab=nand_out}
N -100 0 0 0 {lab=nand_out}
N 0 0 0 10 {lab=nand_out}
N 0 0 120 0 {lab=nand_out}
N 120 -80 120 0 {lab=nand_out}
N 0 40 30 40 {lab=vss}
N 30 40 30 130 {lab=vss}
N 0 130 30 130 {lab=vss}
N -100 -110 120 -110 {lab=3v3}
N -100 -200 -100 -140 {lab=3v3}
N -100 -200 120 -200 {lab=3v3}
N 120 -200 120 -140 {lab=3v3}
N 0 -200 0 -110 {lab=3v3}
N 30 130 30 190 {lab=vss}
N 0 160 0 190 {lab=#net2}
N -160 -110 -140 -110 {lab=in1}
N -70 40 -40 40 {lab=in1}
N 160 -110 190 -110 {lab=in2}
N -70 130 -40 130 {lab=in2}
N -10 -230 0 -230 {lab=3v3}
N 0 -230 0 -200 {lab=3v3}
N 340 -200 340 -140 {lab=3v3}
N 120 -200 340 -200 {lab=3v3}
N 270 -110 340 -110 {lab=3v3}
N 270 -200 270 -110 {lab=3v3}
N 340 -80 340 0 {lab=nand_out}
N 120 0 340 0 {lab=nand_out}
N 380 -110 420 -110 {lab=in3}
N -50 280 0 280 {lab=vss}
N -0 260 -0 280 {lab=vss}
N -0 190 -0 200 {lab=#net2}
N 30 190 30 230 {lab=vss}
N -0 230 30 230 {lab=vss}
N 30 230 30 280 {lab=vss}
N 0 280 30 280 {lab=vss}
N -70 230 -40 230 {lab=in3}
N -70 280 -50 280 {lab=vss}
N -160 -70 -150 -70 {lab=in1}
N -160 -110 -160 -70 {lab=in1}
N 170 -70 190 -70 {lab=in2}
N 170 -110 170 -70 {lab=in2}
N 400 -80 410 -80 {lab=in3}
N 400 -110 400 -80 {lab=in3}
C {symbols/nfet_03v3.sym} -20 40 0 0 {name=M1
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
C {symbols/nfet_03v3.sym} -20 130 0 0 {name=M2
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
C {symbols/pfet_03v3.sym} -120 -110 0 0 {name=M3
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
C {symbols/pfet_03v3.sym} 140 -110 0 1 {name=M4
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
C {iopin.sym} 340 0 0 0 {name=p1 lab=nand_out}
C {iopin.sym} -160 -110 0 1 {name=p2 lab=in1}
C {iopin.sym} 190 -110 0 0 {name=p4 lab=in2}
C {iopin.sym} -70 280 0 1 {name=p6 lab=vss}
C {iopin.sym} -10 -230 0 1 {name=p7 lab=3v3}
C {symbols/pfet_03v3.sym} 360 -110 0 1 {name=M5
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
C {iopin.sym} 420 -110 0 0 {name=p8 lab=in3}
C {symbols/nfet_03v3.sym} -20 230 0 0 {name=M6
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
C {lab_pin.sym} -150 -70 0 1 {name=p16 sig_type=std_logic lab=in1}
C {lab_pin.sym} 190 -70 0 1 {name=p3 sig_type=std_logic lab=in2}
C {lab_pin.sym} 410 -80 0 1 {name=p5 sig_type=std_logic lab=in3}
C {lab_pin.sym} -70 40 0 0 {name=p9 sig_type=std_logic lab=in1}
C {lab_pin.sym} -70 130 0 0 {name=p10 sig_type=std_logic lab=in2}
C {lab_pin.sym} -70 230 0 0 {name=p11 sig_type=std_logic lab=in3}
