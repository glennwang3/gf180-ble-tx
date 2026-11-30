v {xschem version=3.4.8 file_version=1.2}
G {}
K {}
V {}
S {}
F {}
E {}
T {3.30 V VCO tracking regulator} 60 40 0 0 0.58 0.58 {}
T {GF180 3.3 V devices | 3.25 V target at SS and 125 C} 62 101 0 0 0.35 0.35 {}
T {Connect VOUT to VDD_VCO. The test bench uses 470 pF with 0.5 ohm series resistance.} 62 153 0 0 0.29 0.29 {}
T {VIN and the PLL digital supply share the same 3.30 V source.} 62 189 0 0 0.29 0.29 {}
C {ipin.sym} 1270 170 0 0 {name=p1 lab=VIN}
C {ipin.sym} 1465 170 0 0 {name=p2 lab=VCTRL}
C {opin.sym} 1660 170 0 0 {name=p3 lab=VOUT}
C {iopin.sym} 1855 170 0 0 {name=p4 lab=VSS}
T {Bias and current mirrors} 60 290 0 0 0.36 0.36 {}
C {res.sym} 164 390 0 0 {name=Rbias value=100k}
N 164 360 131 360 {lab=VIN}
C {lab_pin.sym} 131 360 0 0 {name=l18 lab=VIN}
N 164 420 131 420 {lab=BIAS}
C {lab_pin.sym} 131 420 0 0 {name=l20 lab=BIAS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 144 510 0 0 {name=Mbias model=nfet_03v3 spiceprefix=X L=1u W=4u nf=1 ad=0.72p as=0.72p pd=8.36u ps=8.36u nrd=0.045 nrs=0.045 sa=0 sb=0 sd=0 m=1}
N 164 480 130 480 {lab=BIAS}
C {lab_pin.sym} 130 480 0 0 {name=l23 lab=BIAS}
N 124 510 83 510 {lab=BIAS}
C {lab_pin.sym} 83 510 0 0 {name=l25 lab=BIAS}
N 164 540 130 540 {lab=VSS}
C {lab_pin.sym} 130 540 0 0 {name=l27 lab=VSS}
N 164 510 217 510 {lab=VSS}
C {lab_pin.sym} 217 510 0 1 {name=l29 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 144 635 0 0 {name=Mpdiode model=pfet_03v3 spiceprefix=X L=1u W=8u nf=1 ad=1.44p as=1.44p pd=16.36u ps=16.36u nrd=0.0225 nrs=0.0225 sa=0 sb=0 sd=0 m=1}
N 164 665 130 665 {lab=PBIAS}
C {lab_pin.sym} 130 665 0 0 {name=l32 lab=PBIAS}
N 124 635 83 635 {lab=PBIAS}
C {lab_pin.sym} 83 635 0 0 {name=l34 lab=PBIAS}
N 164 605 130 605 {lab=VIN}
C {lab_pin.sym} 130 605 0 0 {name=l36 lab=VIN}
N 164 635 217 635 {lab=VIN}
C {lab_pin.sym} 217 635 0 1 {name=l38 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 144 760 0 0 {name=Mpsink model=nfet_03v3 spiceprefix=X L=1u W=3u nf=1 ad=0.54p as=0.54p pd=6.36u ps=6.36u nrd=0.06 nrs=0.06 sa=0 sb=0 sd=0 m=1}
N 164 730 130 730 {lab=PBIAS}
C {lab_pin.sym} 130 730 0 0 {name=l41 lab=PBIAS}
N 124 760 83 760 {lab=BIAS}
C {lab_pin.sym} 83 760 0 0 {name=l43 lab=BIAS}
N 164 790 130 790 {lab=VSS}
C {lab_pin.sym} 130 790 0 0 {name=l45 lab=VSS}
N 164 760 217 760 {lab=VSS}
C {lab_pin.sym} 217 760 0 1 {name=l47 lab=VSS}
T {High-impedance VCTRL buffer} 393 290 0 0 0.36 0.36 {}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 496 390 0 0 {name=Mbmir model=pfet_03v3 spiceprefix=X L=1u W=8u nf=1 ad=1.44p as=1.44p pd=16.36u ps=16.36u nrd=0.0225 nrs=0.0225 sa=0 sb=0 sd=0 m=1}
N 516 420 482 420 {lab=BMIR}
C {lab_pin.sym} 482 420 0 0 {name=l51 lab=BMIR}
N 476 390 435 390 {lab=BMIR}
C {lab_pin.sym} 435 390 0 0 {name=l53 lab=BMIR}
N 516 360 482 360 {lab=VIN}
C {lab_pin.sym} 482 360 0 0 {name=l55 lab=VIN}
N 516 390 569 390 {lab=VIN}
C {lab_pin.sym} 569 390 0 1 {name=l57 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 739 390 0 0 {name=Mbpull model=pfet_03v3 spiceprefix=X L=1u W=8u nf=1 ad=1.44p as=1.44p pd=16.36u ps=16.36u nrd=0.0225 nrs=0.0225 sa=0 sb=0 sd=0 m=1}
N 759 420 725 420 {lab=BGATE}
C {lab_pin.sym} 725 420 0 0 {name=l60 lab=BGATE}
N 719 390 678 390 {lab=BMIR}
C {lab_pin.sym} 678 390 0 0 {name=l62 lab=BMIR}
N 759 360 725 360 {lab=VIN}
C {lab_pin.sym} 725 360 0 0 {name=l64 lab=VIN}
N 759 390 812 390 {lab=VIN}
C {lab_pin.sym} 812 390 0 1 {name=l66 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 985 390 0 0 {name=Mbout model=pfet_03v3 spiceprefix=X L=1u W=12u nf=1 ad=2.16p as=2.16p pd=24.36u ps=24.36u nrd=0.015 nrs=0.015 sa=0 sb=0 sd=0 m=1}
N 1005 420 971 420 {lab=BUF}
C {lab_pin.sym} 971 420 0 0 {name=l69 lab=BUF}
N 965 390 924 390 {lab=BGATE}
C {lab_pin.sym} 924 390 0 0 {name=l71 lab=BGATE}
N 1005 360 971 360 {lab=VIN}
C {lab_pin.sym} 971 360 0 0 {name=l73 lab=VIN}
N 1005 390 1058 390 {lab=VIN}
C {lab_pin.sym} 1058 390 0 1 {name=l75 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 496 545 0 0 {name=Mbminus model=nfet_03v3 spiceprefix=X L=1u W=8u nf=1 ad=1.44p as=1.44p pd=16.36u ps=16.36u nrd=0.0225 nrs=0.0225 sa=0 sb=0 sd=0 m=1}
N 516 515 482 515 {lab=BMIR}
C {lab_pin.sym} 482 515 0 0 {name=l78 lab=BMIR}
N 476 545 435 545 {lab=BUF}
C {lab_pin.sym} 435 545 0 0 {name=l80 lab=BUF}
N 516 575 482 575 {lab=BTAIL}
C {lab_pin.sym} 482 575 0 0 {name=l82 lab=BTAIL}
N 516 545 569 545 {lab=VSS}
C {lab_pin.sym} 569 545 0 1 {name=l84 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 739 545 0 0 {name=Mbplus model=nfet_03v3 spiceprefix=X L=1u W=8u nf=1 ad=1.44p as=1.44p pd=16.36u ps=16.36u nrd=0.0225 nrs=0.0225 sa=0 sb=0 sd=0 m=1}
N 759 515 725 515 {lab=BGATE}
C {lab_pin.sym} 725 515 0 0 {name=l87 lab=BGATE}
N 719 545 678 545 {lab=VCTRL}
C {lab_pin.sym} 678 545 0 0 {name=l89 lab=VCTRL}
N 759 575 725 575 {lab=BTAIL}
C {lab_pin.sym} 725 575 0 0 {name=l91 lab=BTAIL}
N 759 545 812 545 {lab=VSS}
C {lab_pin.sym} 812 545 0 1 {name=l93 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 985 545 0 0 {name=Mbsink model=nfet_03v3 spiceprefix=X L=1u W=7u nf=1 ad=1.26p as=1.26p pd=14.36u ps=14.36u nrd=0.0257143 nrs=0.0257143 sa=0 sb=0 sd=0 m=1}
N 1005 515 971 515 {lab=BUF}
C {lab_pin.sym} 971 515 0 0 {name=l96 lab=BUF}
N 965 545 924 545 {lab=BIAS}
C {lab_pin.sym} 924 545 0 0 {name=l98 lab=BIAS}
N 1005 575 971 575 {lab=VSS}
C {lab_pin.sym} 971 575 0 0 {name=l100 lab=VSS}
N 1005 545 1058 545 {lab=VSS}
C {lab_pin.sym} 1058 545 0 1 {name=l102 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 618 710 0 0 {name=Mbtail model=nfet_03v3 spiceprefix=X L=1u W=3u nf=1 ad=0.54p as=0.54p pd=6.36u ps=6.36u nrd=0.06 nrs=0.06 sa=0 sb=0 sd=0 m=1}
N 638 680 604 680 {lab=BTAIL}
C {lab_pin.sym} 604 680 0 0 {name=l105 lab=BTAIL}
N 598 710 557 710 {lab=BIAS}
C {lab_pin.sym} 557 710 0 0 {name=l107 lab=BIAS}
N 638 740 604 740 {lab=VSS}
C {lab_pin.sym} 604 740 0 0 {name=l109 lab=VSS}
N 638 710 691 710 {lab=VSS}
C {lab_pin.sym} 691 710 0 1 {name=l111 lab=VSS}
C {res.sym} 857 710 0 0 {name=Rbuf value=4.7k}
N 857 680 824 680 {lab=BGATE}
C {lab_pin.sym} 824 680 0 0 {name=l114 lab=BGATE}
N 857 740 824 740 {lab=BCOMP}
C {lab_pin.sym} 824 740 0 0 {name=l116 lab=BCOMP}
C {capa.sym} 1005 710 0 0 {name=Cbuf value=2.2p}
N 1005 680 972 680 {lab=BCOMP}
C {lab_pin.sym} 972 680 0 0 {name=l119 lab=BCOMP}
N 1005 740 972 740 {lab=BUF}
C {lab_pin.sym} 972 740 0 0 {name=l121 lab=BUF}
T {Setpoint and feedback} 60 897 0 0 0.36 0.36 {}
C {res.sym} 167 1015 0 0 {name=Rsetin value=220k}
N 167 985 134 985 {lab=BUF}
C {lab_pin.sym} 134 985 0 0 {name=l125 lab=BUF}
N 167 1045 134 1045 {lab=REF}
C {lab_pin.sym} 134 1045 0 0 {name=l127 lab=REF}
C {res.sym} 309 1015 0 0 {name=Rsethi value=51.1k}
N 309 985 276 985 {lab=VIN}
C {lab_pin.sym} 276 985 0 0 {name=l130 lab=VIN}
N 309 1045 276 1045 {lab=REF}
C {lab_pin.sym} 276 1045 0 0 {name=l132 lab=REF}
C {res.sym} 465 1015 0 0 {name=Rsetlo value=47k}
N 465 985 432 985 {lab=REF}
C {lab_pin.sym} 432 985 0 0 {name=l135 lab=REF}
N 465 1045 432 1045 {lab=VSS}
C {lab_pin.sym} 432 1045 0 0 {name=l137 lab=VSS}
C {res.sym} 167 1140 0 0 {name=Rfbhi value=50k}
N 167 1110 134 1110 {lab=VOUT}
C {lab_pin.sym} 134 1110 0 0 {name=l140 lab=VOUT}
N 167 1170 134 1170 {lab=FB}
C {lab_pin.sym} 134 1170 0 0 {name=l142 lab=FB}
C {res.sym} 309 1140 0 0 {name=Rfblo value=50k}
N 309 1110 276 1110 {lab=FB}
C {lab_pin.sym} 276 1110 0 0 {name=l145 lab=FB}
N 309 1170 276 1170 {lab=VSS}
C {lab_pin.sym} 276 1170 0 0 {name=l147 lab=VSS}
T {Error amplifier and pass device} 1250 290 0 0 0.36 0.36 {}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 1479 390 0 0 {name=Mtail model=pfet_03v3 spiceprefix=X L=1u W=16u nf=1 ad=2.88p as=2.88p pd=32.36u ps=32.36u nrd=0.01125 nrs=0.01125 sa=0 sb=0 sd=0 m=1}
N 1499 420 1465 420 {lab=TAIL}
C {lab_pin.sym} 1465 420 0 0 {name=l151 lab=TAIL}
N 1459 390 1418 390 {lab=PBIAS}
C {lab_pin.sym} 1418 390 0 0 {name=l153 lab=PBIAS}
N 1499 360 1465 360 {lab=VIN}
C {lab_pin.sym} 1465 360 0 0 {name=l155 lab=VIN}
N 1499 390 1552 390 {lab=VIN}
C {lab_pin.sym} 1552 390 0 1 {name=l157 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 1724 390 0 0 {name=Mpgate model=pfet_03v3 spiceprefix=X L=1u W=8u nf=1 ad=1.44p as=1.44p pd=16.36u ps=16.36u nrd=0.0225 nrs=0.0225 sa=0 sb=0 sd=0 m=1}
N 1744 420 1710 420 {lab=GATE}
C {lab_pin.sym} 1710 420 0 0 {name=l160 lab=GATE}
N 1704 390 1663 390 {lab=PBIAS}
C {lab_pin.sym} 1663 390 0 0 {name=l162 lab=PBIAS}
N 1744 360 1710 360 {lab=VIN}
C {lab_pin.sym} 1710 360 0 0 {name=l164 lab=VIN}
N 1744 390 1797 390 {lab=VIN}
C {lab_pin.sym} 1797 390 0 1 {name=l166 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 1969 390 0 0 {name=Mpass model=pfet_03v3 spiceprefix=X L=0.28u W=192u nf=48 ad=17.28p as=18p pd=200.64u ps=209u nrd=0.0009375 nrs=0.0009375 sa=0 sb=0 sd=0 m=1}
N 1989 420 1955 420 {lab=VOUT}
C {lab_pin.sym} 1955 420 0 0 {name=l169 lab=VOUT}
N 1949 390 1908 390 {lab=GATE}
C {lab_pin.sym} 1908 390 0 0 {name=l171 lab=GATE}
N 1989 360 1955 360 {lab=VIN}
C {lab_pin.sym} 1955 360 0 0 {name=l173 lab=VIN}
N 1989 390 2042 390 {lab=VIN}
C {lab_pin.sym} 2042 390 0 1 {name=l175 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 1356 545 0 0 {name=Mplus model=pfet_03v3 spiceprefix=X L=1.5u W=12u nf=1 ad=2.16p as=2.16p pd=24.36u ps=24.36u nrd=0.015 nrs=0.015 sa=0 sb=0 sd=0 m=1}
N 1376 575 1342 575 {lab=MIR}
C {lab_pin.sym} 1342 575 0 0 {name=l178 lab=MIR}
N 1336 545 1295 545 {lab=REF}
C {lab_pin.sym} 1295 545 0 0 {name=l180 lab=REF}
N 1376 515 1342 515 {lab=TAIL}
C {lab_pin.sym} 1342 515 0 0 {name=l182 lab=TAIL}
N 1376 545 1429 545 {lab=VIN}
C {lab_pin.sym} 1429 545 0 1 {name=l184 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/pfet_03v3.sym} 1601 545 0 0 {name=Mminus model=pfet_03v3 spiceprefix=X L=1.5u W=12u nf=1 ad=2.16p as=2.16p pd=24.36u ps=24.36u nrd=0.015 nrs=0.015 sa=0 sb=0 sd=0 m=1}
N 1621 575 1587 575 {lab=DRIVE}
C {lab_pin.sym} 1587 575 0 0 {name=l187 lab=DRIVE}
N 1581 545 1540 545 {lab=FB}
C {lab_pin.sym} 1540 545 0 0 {name=l189 lab=FB}
N 1621 515 1587 515 {lab=TAIL}
C {lab_pin.sym} 1587 515 0 0 {name=l191 lab=TAIL}
N 1621 545 1674 545 {lab=VIN}
C {lab_pin.sym} 1674 545 0 1 {name=l193 lab=VIN}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 1846 545 0 0 {name=Mngate model=nfet_03v3 spiceprefix=X L=0.6u W=24u nf=1 ad=4.32p as=4.32p pd=48.36u ps=48.36u nrd=0.0075 nrs=0.0075 sa=0 sb=0 sd=0 m=1}
N 1866 515 1832 515 {lab=GATE}
C {lab_pin.sym} 1832 515 0 0 {name=l196 lab=GATE}
N 1826 545 1785 545 {lab=DRIVE}
C {lab_pin.sym} 1785 545 0 0 {name=l198 lab=DRIVE}
N 1866 575 1832 575 {lab=VSS}
C {lab_pin.sym} 1832 575 0 0 {name=l200 lab=VSS}
N 1866 545 1919 545 {lab=VSS}
C {lab_pin.sym} 1919 545 0 1 {name=l202 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 1356 710 0 0 {name=Mmir model=nfet_03v3 spiceprefix=X L=1.5u W=12u nf=1 ad=2.16p as=2.16p pd=24.36u ps=24.36u nrd=0.015 nrs=0.015 sa=0 sb=0 sd=0 m=1}
N 1376 680 1342 680 {lab=MIR}
C {lab_pin.sym} 1342 680 0 0 {name=l205 lab=MIR}
N 1336 710 1295 710 {lab=MIR}
C {lab_pin.sym} 1295 710 0 0 {name=l207 lab=MIR}
N 1376 740 1342 740 {lab=VSS}
C {lab_pin.sym} 1342 740 0 0 {name=l209 lab=VSS}
N 1376 710 1429 710 {lab=VSS}
C {lab_pin.sym} 1429 710 0 1 {name=l211 lab=VSS}
C {/foss/pdks/gf180mcuD/libs.tech/xschem/symbols/nfet_03v3.sym} 1601 710 0 0 {name=Mpull model=nfet_03v3 spiceprefix=X L=1.5u W=12u nf=1 ad=2.16p as=2.16p pd=24.36u ps=24.36u nrd=0.015 nrs=0.015 sa=0 sb=0 sd=0 m=1}
N 1621 680 1587 680 {lab=DRIVE}
C {lab_pin.sym} 1587 680 0 0 {name=l214 lab=DRIVE}
N 1581 710 1540 710 {lab=MIR}
C {lab_pin.sym} 1540 710 0 0 {name=l216 lab=MIR}
N 1621 740 1587 740 {lab=VSS}
C {lab_pin.sym} 1587 740 0 0 {name=l218 lab=VSS}
N 1621 710 1674 710 {lab=VSS}
C {lab_pin.sym} 1674 710 0 1 {name=l220 lab=VSS}
C {res.sym} 1866 710 0 0 {name=Rzero value=2200}
N 1866 680 1833 680 {lab=DRIVE}
C {lab_pin.sym} 1833 680 0 0 {name=l223 lab=DRIVE}
N 1866 740 1833 740 {lab=COMP}
C {lab_pin.sym} 1833 740 0 0 {name=l225 lab=COMP}
C {capa.sym} 2021 710 0 0 {name=Ccomp value=15p}
N 2021 680 1988 680 {lab=COMP}
C {lab_pin.sym} 1988 680 0 0 {name=l228 lab=COMP}
N 2021 740 1988 740 {lab=GATE}
C {lab_pin.sym} 1988 740 0 0 {name=l230 lab=GATE}
