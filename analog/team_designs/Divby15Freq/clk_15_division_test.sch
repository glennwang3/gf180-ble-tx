v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -560 40 -540 40 {lab=#net1}
N -540 40 -540 50 {lab=#net1}
N -540 50 -510 50 {lab=#net1}
N 210 20 250 20 {lab=Q0}
N -530 70 -510 70 {lab=Q0}
N -210 60 -140 60 {lab=#net2}
N 280 80 300 80 {lab=Q1}
N 600 60 640 60 {lab=#net3}
N 1350 60 1390 60 {lab=#net4}
N 1020 50 1050 50 {lab=Q1}
N 1020 70 1050 70 {lab=Q0}
N 2090 -0 2140 -0 {lab=Q2}
N 1370 20 1390 20 {lab=Q2}
N 1690 40 1740 40 {lab=#net5}
N 2950 50 3010 50 {lab=#net6}
N 2140 10 2260 10 {lab=Q2}
N 2140 0 2140 10 {lab=Q2}
N 2560 30 2650 30 {lab=#net7}
N 3360 10 3410 10 {lab=Q3}
N -940 40 -860 40 {lab=Q2}
N -940 60 -860 60 {lab=Q3}
N -1030 -110 2980 -110 {lab=#net8}
N 2980 -110 2980 10 {lab=#net8}
N 2980 10 3010 10 {lab=#net8}
N 2950 -50 2980 -50 {lab=#net8}
N 2560 -50 2610 -50 {lab=#net8}
N 2610 -110 2610 -50 {lab=#net8}
N 1710 0 1740 -0 {lab=#net8}
N 1710 -60 1710 -0 {lab=#net8}
N 1690 -60 1710 -60 {lab=#net8}
N 1710 -110 1710 -60 {lab=#net8}
N 1350 -0 1360 -0 {lab=#net8}
N 1360 -110 1360 -0 {lab=#net8}
N 620 20 640 20 {lab=#net8}
N 620 -40 620 20 {lab=#net8}
N 600 -40 620 -40 {lab=#net8}
N 620 -110 620 -40 {lab=#net8}
N -180 20 -140 20 {lab=#net8}
N -180 -0 -180 20 {lab=#net8}
N -210 -0 -180 -0 {lab=#net8}
N -180 -110 -180 0 {lab=#net8}
N -560 -40 -540 -40 {lab=#net8}
N -540 -110 -540 -40 {lab=#net8}
N -550 340 3380 340 {lab=0}
N 3380 100 3380 340 {lab=0}
N 3360 100 3380 100 {lab=0}
N 2950 150 2980 150 {lab=0}
N 2980 150 2980 340 {lab=0}
N 2560 110 2580 110 {lab=0}
N 2580 110 2580 340 {lab=0}
N 2090 90 2110 90 {lab=0}
N 2110 90 2110 340 {lab=0}
N 1690 140 1720 140 {lab=0}
N 1720 140 1720 340 {lab=0}
N 1350 120 1370 120 {lab=0}
N 1370 120 1370 340 {lab=0}
N 990 110 1010 110 {lab=0}
N 1010 110 1010 340 {lab=0}
N 600 160 620 160 {lab=0}
N 620 160 620 340 {lab=0}
N 210 110 230 110 {lab=0}
N 230 110 230 340 {lab=0}
N -210 120 -190 120 {lab=0}
N -190 120 -190 340 {lab=0}
N -560 120 -550 120 {lab=0}
N -550 120 -550 340 {lab=0}
N -940 20 -860 20 {lab=Q1}
N 280 40 300 40 {lab=Q0}
N 2170 30 2260 30 {lab=Q1}
N 2170 50 2260 50 {lab=Q0}
N 2620 70 2650 70 {lab=Q3}
N 2140 -10 2140 -0 {lab=Q2}
N 990 20 1010 20 {lab=Q1}
N 250 40 280 40 {lab=Q0}
N 250 20 250 40 {lab=Q0}
N 1010 50 1020 50 {lab=Q1}
N 1010 20 1010 50 {lab=Q1}
N 3400 40 3410 40 {lab=Q3}
N 3400 10 3400 40 {lab=Q3}
N -150 140 -140 140 {lab=clk_in}
N -150 100 -150 140 {lab=clk_in}
N -150 100 -140 100 {lab=clk_in}
N -1060 -110 -1060 30 {lab=#net8}
N -1060 -110 -1030 -110 {lab=#net8}
N -1060 90 -1060 340 {lab=0}
N -1060 340 -550 340 {lab=0}
N -880 180 -880 210 {lab=clk_in}
N -880 180 -850 180 {lab=clk_in}
N -880 270 -880 340 {lab=0}
C {/foss/designs/Logic/2_input_and.sym} 1200 60 0 0 {name=x1}
C {/foss/designs/Divby15Freq/Division_flipflop.sym} 60 70 0 0 {name=x2}
C {/foss/designs/Logic/3_input_nand.sym} -710 40 0 0 {name=x3}
C {/foss/designs/Logic/2_input_nand.sym} -360 60 0 0 {name=x4}
C {/foss/designs/Divby15Freq/Division_flipflop.sym} 840 70 0 0 {name=x5}
C {/foss/designs/Divby15Freq/Division_flipflop.sym} 1940 50 0 0 {name=x6}
C {/foss/designs/Divby15Freq/Division_flipflop.sym} 3210 60 0 0 {name=x7}
C {/foss/designs/Logic/2_input_xor.sym} 450 60 0 0 {name=x8}
C {/foss/designs/Logic/2_input_xor.sym} 1540 40 0 0 {name=x9}
C {/foss/designs/Logic/2_input_xor.sym} 2800 50 0 0 {name=x10}
C {/foss/designs/Logic/3_input_and.sym} 2410 30 0 0 {name=x11}
C {lab_pin.sym} 3410 10 0 1 {name=p1 sig_type=std_logic lab=Q3}
C {lab_pin.sym} 2140 0 0 1 {name=p2 sig_type=std_logic lab=Q2}
C {lab_pin.sym} 1010 20 0 1 {name=p3 sig_type=std_logic lab=Q1}
C {lab_pin.sym} 250 20 0 1 {name=p4 sig_type=std_logic lab=Q0}
C {lab_pin.sym} -530 70 0 0 {name=p5 sig_type=std_logic lab=Q0}
C {lab_pin.sym} -940 20 0 0 {name=p6 sig_type=std_logic lab=Q1}
C {lab_pin.sym} -940 40 0 0 {name=p7 sig_type=std_logic lab=Q2}
C {lab_pin.sym} -940 60 0 0 {name=p8 sig_type=std_logic lab=Q3}
C {lab_pin.sym} 280 80 0 0 {name=p9 sig_type=std_logic lab=Q1}
C {lab_pin.sym} 1020 70 0 0 {name=p11 sig_type=std_logic lab=Q0}
C {lab_pin.sym} 1370 20 0 0 {name=p12 sig_type=std_logic lab=Q2}
C {lab_pin.sym} 2170 30 0 0 {name=p13 sig_type=std_logic lab=Q1}
C {lab_pin.sym} 2170 50 0 0 {name=p14 sig_type=std_logic lab=Q0}
C {lab_pin.sym} 2620 70 0 0 {name=p15 sig_type=std_logic lab=Q3}
C {iopin.sym} -150 100 0 1 {name=p10 lab=clk_in}
C {iopin.sym} 3410 40 0 0 {name=p19 lab=Q3}
C {lab_pin.sym} -140 140 0 1 {name=p22 sig_type=std_logic lab=clk_in}
C {lab_pin.sym} 640 100 0 0 {name=p23 sig_type=std_logic lab=clk_in}
C {lab_pin.sym} 1740 80 0 0 {name=p16 sig_type=std_logic lab=clk_in}
C {lab_pin.sym} 3010 90 0 0 {name=p17 sig_type=std_logic lab=clk_in}
C {gnd.sym} 620 340 0 0 {name=l1 lab=0}
C {vsource.sym} -1060 60 0 0 {name=V1 value=3.3 savecurrent=false}
C {simulator_commands.sym} 860 -350 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical

.temp 27

* Simulation-only initial counter state
.ic v(Q0)=0 v(Q1)=0 v(Q2)=0 v(Q3)=0

.control
set noaskquit
set numdgt=7

save v(clk_in) v(Q0) v(Q1) v(Q2) v(Q3)

* Run 200 ns with a maximum timestep of 1 ps
tran 5p 3u 0 5p

* Entire Q3 waveform, including startup
plot v(Q3) title Q3_startup

* Compare input clock and Q3 after startup
plot v(clk_in) v(Q3) xlimit 150n 175n title Clock_and_Q3
plot v(clk_in) v(Q2)
plot v(clk_in) v(Q1)
plot v(clk_in) v(Q0)
* Measure ten periods of each signal after 50 ns
let clk_t10 = 0
let q3_t10 = 0

meas tran clk_t10 TRIG v(clk_in) VAL=1.65 TD=50n RISE=1 TARG v(clk_in) VAL=1.65 TD=50n RISE=11

meas tran q3_t10 TRIG v(Q3) VAL=1.65 TD=50n RISE=1 TARG v(Q3) VAL=1.65 TD=50n RISE=11

if (clk_t10 > 0) & (q3_t10 > 0)
  let fin_mhz = 10/(clk_t10*1e6)
  let fq3_mhz = 10/(q3_t10*1e6)
  let tq3_ns = (q3_t10/10)*1e9
  let division_ratio = q3_t10/clk_t10

  print fin_mhz fq3_mhz tq3_ns division_ratio
else
  echo Insufficient clock or Q3 edges. Inspect the waveforms.
end

* Check output voltage range after startup
meas tran q3_vmax MAX v(Q3) FROM=50n TO=200n
meas tran q3_vmin MIN v(Q3) FROM=50n TO=200n

.endc
"}
C {lab_pin.sym} -850 180 0 1 {name=p18 sig_type=std_logic lab=clk_in}
C {vsource.sym} -880 240 0 0 {name=V2 value="PULSE(0 3.3 1n 10p 10p 4.99n 10n)" savecurrent=false}
