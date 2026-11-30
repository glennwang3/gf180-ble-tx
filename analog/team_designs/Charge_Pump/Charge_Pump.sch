v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 110 -100 170 -100 {lab=0}
N 170 -100 170 490 {lab=0}
N 70 -70 70 -40 {lab=#net1}
N 70 20 70 50 {lab=#net2}
N 110 -10 130 -10 {lab=#net3}
N 130 -10 130 80 {lab=#net3}
N 110 80 130 80 {lab=#net3}
N 130 40 230 40 {lab=#net3}
N 230 -10 230 40 {lab=#net3}
N 230 40 230 70 {lab=#net3}
N 70 110 70 190 {lab=#net3}
N 70 160 150 160 {lab=#net3}
N 150 40 150 160 {lab=#net3}
N 70 250 70 290 {lab=#net4}
N 70 350 70 400 {lab=#net5}
N 110 220 150 220 {lab=#net6}
N 110 320 150 320 {lab=#net6}
N 150 220 150 320 {lab=#net6}
N 240 220 270 220 {lab=#net6}
N 240 320 270 320 {lab=#net6}
N 240 220 240 320 {lab=#net6}
N 150 280 240 280 {lab=#net6}
N 110 430 200 430 {lab=#net7}
N 200 -180 200 430 {lab=#net7}
N -160 430 -100 430 {lab=#net7}
N -100 40 -100 430 {lab=#net7}
N -160 320 -130 320 {lab=#net6}
N -130 220 -130 320 {lab=#net6}
N -160 220 -130 220 {lab=#net6}
N -130 280 150 280 {lab=#net6}
N -200 130 -200 190 {lab=#net6}
N -200 140 -120 140 {lab=#net6}
N -120 140 -120 280 {lab=#net6}
N 310 -70 310 -40 {lab=#net8}
N 310 20 310 40 {lab=#net9}
N 310 100 310 190 {lab=Charge_Pump_Out}
N 230 -10 270 -10 {lab=#net3}
N 230 70 270 70 {lab=#net3}
N 310 250 310 290 {lab=#net10}
N 310 350 310 400 {lab=#net11}
N 20 320 70 320 {lab=0}
N 20 220 70 220 {lab=0}
N 20 430 70 430 {lab=0}
N 20 220 20 430 {lab=0}
N 310 430 360 430 {lab=0}
N 360 220 360 430 {lab=0}
N 310 220 360 220 {lab=0}
N 310 320 360 320 {lab=0}
N 170 490 360 490 {lab=0}
N 360 430 360 490 {lab=0}
N -250 490 170 490 {lab=0}
N -200 460 -200 490 {lab=0}
N -250 430 -200 430 {lab=0}
N -250 220 -250 490 {lab=0}
N -250 220 -200 220 {lab=0}
N -250 320 -200 320 {lab=0}
N 20 80 70 80 {lab=#net7}
N 20 -100 20 80 {lab=#net7}
N 20 -100 80 -100 {lab=#net7}
N 20 -10 70 -10 {lab=#net7}
N 310 70 360 70 {lab=#net7}
N 360 -100 360 70 {lab=#net7}
N 310 -100 360 -100 {lab=#net7}
N 310 -10 360 -10 {lab=#net7}
N 360 -180 360 -100 {lab=#net7}
N 10 -180 360 -180 {lab=#net7}
N 20 -180 20 -100 {lab=#net7}
N -330 -180 -330 10 {lab=#net7}
N -330 -180 10 -180 {lab=#net7}
N -330 70 -330 490 {lab=0}
N -330 490 -250 490 {lab=0}
N -100 20 -100 40 {lab=#net7}
N -200 20 -200 30 {lab=0}
N -200 90 -200 130 {lab=#net6}
N 70 460 70 490 {lab=0}
N 310 460 310 490 {lab=0}
N 310 -180 310 -130 {lab=#net7}
N 70 -180 70 -130 {lab=#net7}
N -200 250 -200 290 {lab=#net12}
N -200 350 -200 400 {lab=#net13}
N -100 -180 -100 20 {lab=#net7}
N -280 20 -200 20 {lab=0}
N -280 20 -280 490 {lab=0}
N 20 430 20 490 {lab=0}
N 250 -100 270 -100 {lab=UPB}
N 250 430 270 430 {lab=DN}
N 220 -100 250 -100 {lab=UPB}
N 220 -100 220 -80 {lab=UPB}
N 220 -20 220 490 {lab=0}
C {simulator_commands.sym} -560 -200 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=true
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
.include /foss/designs/Charge_Pump/charge_pump_testbench.inc
"}
C {symbols/nfet_03v3.sym} 90 220 0 1 {name=M1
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
C {symbols/nfet_03v3.sym} 90 320 0 1 {name=M2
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
C {symbols/nfet_03v3.sym} 90 430 0 1 {name=M3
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
C {symbols/nfet_03v3.sym} 290 220 0 0 {name=M4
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
C {symbols/nfet_03v3.sym} 290 320 0 0 {name=M5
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
C {symbols/nfet_03v3.sym} 290 430 0 0 {name=M6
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
C {symbols/nfet_03v3.sym} -180 220 0 1 {name=M7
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
C {symbols/nfet_03v3.sym} -180 320 0 1 {name=M8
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
C {symbols/nfet_03v3.sym} -180 430 0 1 {name=M9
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
C {symbols/pfet_03v3.sym} 90 80 0 1 {name=M10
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
model=pfet_03v3
spiceprefix=X
}
C {symbols/pfet_03v3.sym} 90 -10 0 1 {name=M11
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
model=pfet_03v3
spiceprefix=X
}
C {symbols/pfet_03v3.sym} 90 -100 0 1 {name=M12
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
model=pfet_03v3
spiceprefix=X
}
C {symbols/pfet_03v3.sym} 290 70 0 0 {name=M13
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
model=pfet_03v3
spiceprefix=X
}
C {symbols/pfet_03v3.sym} 290 -10 0 0 {name=M14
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
model=pfet_03v3
spiceprefix=X
}
C {symbols/pfet_03v3.sym} 290 -100 0 0 {name=M15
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
model=pfet_03v3
spiceprefix=X
}
C {vsource.sym} -330 40 0 0 {name=V1 value=3.3 savecurrent=false}
C {lab_pin.sym} 310 150 0 1 {name=p1 sig_type=std_logic lab=Charge_Pump_Out}
C {isource.sym} -200 60 0 0 {name=I0 value=5u}
C {gnd.sym} -70 490 0 0 {name=l1 lab=0}
C {lab_pin.sym} 250 430 0 0 {name=p4 sig_type=std_logic lab=DN}
C {lab_pin.sym} 250 -100 0 0 {name=p3 sig_type=std_logic lab=UPB}
C {vsource.sym} 220 -50 0 0 {name=V_up value=3.3 savecurrent=false}
C {vsource.sym} 250 460 0 0 {name=V_down value=3.3 savecurrent=false}
