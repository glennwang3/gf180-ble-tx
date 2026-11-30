v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
F {}
E {}
T {VCO supply regulator} 45 40 0 0 0.55 0.55 {}
T {GF180 5 V feedback amplifier and PMOS pass device} 48 81 0 0 0.32 0.32 {}
T {VIN = 3.60 V in the hot-corner bench} 48 433 0 0 0.25 0.25 {}
T {The command source models the scale and clamp circuit.} 48 465 0 0 0.25 0.25 {}
T {Cout is a 10 nF external capacitor.} 48 491 0 0 0.25 0.25 {}
C {ipin.sym} 70 134 0 0 {name=p1 lab=VIN}
C {ipin.sym} 70 160 0 0 {name=p2 lab=VCTRL}
C {opin.sym} 70 186 0 0 {name=p3 lab=VOUT}
C {iopin.sym} 70 212 0 0 {name=p4 lab=VSS}
T {Command and 75 kHz filter} 45 249 0 0 0.3 0.3 {}
C {bsource.sym} 89 330 0 0 {name=Bcmd VAR=V FUNC="0.5*min(max(3.22+0.20*(V(VCTRL,VSS)-1.65),2.90),3.285)" m=1}
N 89 300 64 300 {lab=CMD}
C {lab_pin.sym} 64 300 0 0 {name=l19 lab=CMD}
N 89 360 64 360 {lab=VSS}
C {lab_pin.sym} 64 360 0 0 {name=l21 lab=VSS}
C {res.sym} 440 330 0 0 {name=Rcmd value=1k}
N 440 300 415 300 {lab=CMD}
C {lab_pin.sym} 415 300 0 0 {name=l24 lab=CMD}
N 440 360 415 360 {lab=REF}
C {lab_pin.sym} 415 360 0 0 {name=l26 lab=REF}
C {capa.sym} 548 330 0 0 {name=Ccmd value=2.12207n}
N 548 300 523 300 {lab=REF}
C {lab_pin.sym} 523 300 0 0 {name=l29 lab=REF}
N 548 360 523 360 {lab=VSS}
C {lab_pin.sym} 523 360 0 0 {name=l31 lab=VSS}
T {Tail bias} 660 150 0 0 0.3 0.3 {}
C {res.sym} 690 244 0 0 {name=Rb value=56k}
N 690 214 665 214 {lab=VIN}
C {lab_pin.sym} 665 214 0 0 {name=l35 lab=VIN}
N 690 274 665 274 {lab=BIAS}
C {lab_pin.sym} 665 274 0 0 {name=l37 lab=BIAS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_05v0.sym} 672 394 0 0 {name=Mbias model=nfet_05v0 spiceprefix=X W=10u L=2u nf=1 m=1 ad=0p as=0p pd=0u ps=0u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 692 364 662 364 {lab=BIAS}
C {lab_pin.sym} 662 364 0 0 {name=l40 lab=BIAS}
N 652 394 617 394 {lab=BIAS}
C {lab_pin.sym} 617 394 0 0 {name=l42 lab=BIAS}
N 692 424 662 424 {lab=VSS}
C {lab_pin.sym} 662 424 0 0 {name=l44 lab=VSS}
N 692 394 727 394 {lab=VSS}
C {lab_pin.sym} 727 394 0 1 {name=l46 lab=VSS}
T {Differential error amplifier} 845 150 0 0 0.3 0.3 {}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_05v0.sym} 920 244 0 0 {name=Mmir model=pfet_05v0 spiceprefix=X W=24u L=3u nf=1 m=1 ad=0p as=0p pd=0u ps=0u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 940 274 910 274 {lab=MIR}
C {lab_pin.sym} 910 274 0 0 {name=l50 lab=MIR}
N 900 244 865 244 {lab=MIR}
C {lab_pin.sym} 865 244 0 0 {name=l52 lab=MIR}
N 940 214 910 214 {lab=VIN}
C {lab_pin.sym} 910 214 0 0 {name=l54 lab=VIN}
N 940 244 975 244 {lab=VIN}
C {lab_pin.sym} 975 244 0 1 {name=l56 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_05v0.sym} 1170 244 0 0 {name=Mpull model=pfet_05v0 spiceprefix=X W=24u L=3u nf=1 m=1 ad=0p as=0p pd=0u ps=0u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1190 274 1160 274 {lab=GATE}
C {lab_pin.sym} 1160 274 0 0 {name=l59 lab=GATE}
N 1150 244 1115 244 {lab=MIR}
C {lab_pin.sym} 1115 244 0 0 {name=l61 lab=MIR}
N 1190 214 1160 214 {lab=VIN}
C {lab_pin.sym} 1160 214 0 0 {name=l63 lab=VIN}
N 1190 244 1225 244 {lab=VIN}
C {lab_pin.sym} 1225 244 0 1 {name=l65 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_05v0.sym} 920 394 0 0 {name=Min_fb model=nfet_05v0 spiceprefix=X W=24u L=2u nf=1 m=1 ad=0p as=0p pd=0u ps=0u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 940 364 910 364 {lab=MIR}
C {lab_pin.sym} 910 364 0 0 {name=l68 lab=MIR}
N 900 394 865 394 {lab=FB}
C {lab_pin.sym} 865 394 0 0 {name=l70 lab=FB}
N 940 424 910 424 {lab=TAIL}
C {lab_pin.sym} 910 424 0 0 {name=l72 lab=TAIL}
N 940 394 975 394 {lab=VSS}
C {lab_pin.sym} 975 394 0 1 {name=l74 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_05v0.sym} 1170 394 0 0 {name=Min_ref model=nfet_05v0 spiceprefix=X W=24u L=2u nf=1 m=1 ad=0p as=0p pd=0u ps=0u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1190 364 1160 364 {lab=GATE}
C {lab_pin.sym} 1160 364 0 0 {name=l77 lab=GATE}
N 1150 394 1115 394 {lab=REF}
C {lab_pin.sym} 1115 394 0 0 {name=l79 lab=REF}
N 1190 424 1160 424 {lab=TAIL}
C {lab_pin.sym} 1160 424 0 0 {name=l81 lab=TAIL}
N 1190 394 1225 394 {lab=VSS}
C {lab_pin.sym} 1225 394 0 1 {name=l83 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_05v0.sym} 1045 535 0 0 {name=Mtail model=nfet_05v0 spiceprefix=X W=20u L=2u nf=1 m=1 ad=0p as=0p pd=0u ps=0u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1065 505 1035 505 {lab=TAIL}
C {lab_pin.sym} 1035 505 0 0 {name=l86 lab=TAIL}
N 1025 535 990 535 {lab=BIAS}
C {lab_pin.sym} 990 535 0 0 {name=l88 lab=BIAS}
N 1065 565 1035 565 {lab=VSS}
C {lab_pin.sym} 1035 565 0 0 {name=l90 lab=VSS}
N 1065 535 1100 535 {lab=VSS}
C {lab_pin.sym} 1100 535 0 1 {name=l92 lab=VSS}
C {res.sym} 1292 394 0 0 {name=Rzero value=180}
N 1292 364 1267 364 {lab=GATE}
C {lab_pin.sym} 1267 364 0 0 {name=l95 lab=GATE}
N 1292 424 1267 424 {lab=COMP}
C {lab_pin.sym} 1267 424 0 0 {name=l97 lab=COMP}
C {capa.sym} 1292 515 0 0 {name=Ccomp value=47p}
N 1292 485 1267 485 {lab=COMP}
C {lab_pin.sym} 1267 485 0 0 {name=l100 lab=COMP}
N 1292 545 1267 545 {lab=VOUT}
C {lab_pin.sym} 1267 545 0 0 {name=l102 lab=VOUT}
T {Pass device and output sense} 1445 150 0 0 0.3 0.3 {}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_05v0.sym} 1540 244 0 0 {name=Mpass model=pfet_05v0 spiceprefix=X W=960u L=0.5u nf=160 m=1 ad=86.4p as=87.48p pd=988.8u ps=1001.16u nrd=0 nrs=0 sa=0 sb=0 sd=0}
N 1560 274 1530 274 {lab=VOUT}
C {lab_pin.sym} 1530 274 0 0 {name=l106 lab=VOUT}
N 1520 244 1485 244 {lab=GATE}
C {lab_pin.sym} 1485 244 0 0 {name=l108 lab=GATE}
N 1560 214 1530 214 {lab=VIN}
C {lab_pin.sym} 1530 214 0 0 {name=l110 lab=VIN}
N 1560 244 1595 244 {lab=VIN}
C {lab_pin.sym} 1595 244 0 1 {name=l112 lab=VIN}
C {res.sym} 1535 387 0 0 {name=Rtop value=50k}
N 1535 357 1510 357 {lab=VOUT}
C {lab_pin.sym} 1510 357 0 0 {name=l115 lab=VOUT}
N 1535 417 1510 417 {lab=FB}
C {lab_pin.sym} 1510 417 0 0 {name=l117 lab=FB}
C {res.sym} 1535 518 0 0 {name=Rbot value=50k}
N 1535 488 1510 488 {lab=FB}
C {lab_pin.sym} 1510 488 0 0 {name=l120 lab=FB}
N 1535 548 1510 548 {lab=VSS}
C {lab_pin.sym} 1510 548 0 0 {name=l122 lab=VSS}
C {res.sym} 1718 388 0 0 {name=Resr value=0.5}
N 1718 358 1693 358 {lab=VOUT}
C {lab_pin.sym} 1693 358 0 0 {name=l125 lab=VOUT}
N 1718 418 1693 418 {lab=DECOUPLE}
C {lab_pin.sym} 1693 418 0 0 {name=l127 lab=DECOUPLE}
C {capa.sym} 1718 518 0 0 {name=Cout value=10n}
N 1718 488 1693 488 {lab=DECOUPLE}
C {lab_pin.sym} 1693 488 0 0 {name=l130 lab=DECOUPLE}
N 1718 548 1693 548 {lab=VSS}
C {lab_pin.sym} 1693 548 0 0 {name=l132 lab=VSS}
