v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 1040 -70 1070 -70 {lab=#net1}
N 1070 -180 1070 -70 {lab=#net1}
N -270 -180 1070 -180 {lab=#net1}
N -270 -180 -270 -70 {lab=#net1}
N -300 -70 -270 -70 {lab=#net1}
N 140 -70 170 -70 {lab=#net1}
N 170 -180 170 -70 {lab=#net1}
N 600 -70 630 -70 {lab=#net1}
N 630 -180 630 -70 {lab=#net1}
N 1040 70 1070 70 {lab=0}
N 1070 70 1070 170 {lab=0}
N 170 170 1070 170 {lab=0}
N 170 70 170 170 {lab=0}
N 140 70 170 70 {lab=0}
N 600 70 630 70 {lab=0}
N 630 70 630 170 {lab=0}
N -270 170 170 170 {lab=0}
N -270 70 -270 170 {lab=0}
N -300 70 -270 70 {lab=0}
N -770 -180 -770 -30 {lab=#net1}
N -770 -180 -270 -180 {lab=#net1}
N -770 170 -270 170 {lab=0}
N -770 30 -770 170 {lab=0}
C {/foss/designs/Differential_VCO/differential_oscillator_test/speed_study/selective_3x/Differential_Stage.sym} -450 0 0 0 {name=x1}
C {/foss/designs/Differential_VCO/differential_oscillator_test/speed_study/selective_3x/Differential_Stage.sym} -10 0 0 0 {name=x2}
C {/foss/designs/Differential_VCO/differential_oscillator_test/speed_study/selective_3x/Differential_Stage.sym} 450 0 0 0 {name=x3}
C {/foss/designs/Differential_VCO/differential_oscillator_test/speed_study/selective_3x/Differential_Stage.sym} 890 0 0 0 {name=x4}
C {lab_pin.sym} -300 -40 0 1 {name=p1 sig_type=std_logic lab=Out+1}
C {lab_pin.sym} -300 40 0 1 {name=p2 sig_type=std_logic lab=Out-1}
C {lab_pin.sym} 140 -40 0 1 {name=p3 sig_type=std_logic lab=Out+2}
C {lab_pin.sym} 140 40 0 1 {name=p4 sig_type=std_logic lab=Out-2}
C {lab_pin.sym} 600 -40 0 1 {name=p5 sig_type=std_logic lab=Out+3}
C {lab_pin.sym} 600 40 0 1 {name=p6 sig_type=std_logic lab=Out-3}
C {lab_pin.sym} 1040 -40 0 1 {name=p7 sig_type=std_logic lab=Out+4}
C {lab_pin.sym} 1040 40 0 1 {name=p8 sig_type=std_logic lab=Out-4}
C {vsource.sym} -770 0 0 0 {name=V1 value=3 savecurrent=false}
C {gnd.sym} -270 170 0 0 {name=l1 lab=0}
C {lab_pin.sym} -160 50 0 0 {name=p9 sig_type=std_logic lab=Out+1}
C {lab_pin.sym} -160 30 0 0 {name=p10 sig_type=std_logic lab=Out-1}
C {lab_pin.sym} 300 50 0 0 {name=p11 sig_type=std_logic lab=Out+2}
C {lab_pin.sym} 300 30 0 0 {name=p12 sig_type=std_logic lab=Out-2}
C {lab_pin.sym} 740 30 0 0 {name=p13 sig_type=std_logic lab=Out-3}
C {lab_pin.sym} 740 50 0 0 {name=p14 sig_type=std_logic lab=Out+3}
C {lab_pin.sym} -600 -50 0 0 {name=p15 sig_type=std_logic lab=Out-3}
C {lab_pin.sym} -160 -50 0 0 {name=p16 sig_type=std_logic lab=Out-4}
C {lab_pin.sym} -600 50 0 0 {name=p17 sig_type=std_logic lab=Out-4}
C {lab_pin.sym} -600 30 0 0 {name=p18 sig_type=std_logic lab=Out+4}
C {lab_pin.sym} -160 -30 0 0 {name=p19 sig_type=std_logic lab=Out+4}
C {lab_pin.sym} -600 -30 0 0 {name=p20 sig_type=std_logic lab=Out+3}
C {lab_pin.sym} 300 -50 0 0 {name=p21 sig_type=std_logic lab=Out+1}
C {lab_pin.sym} 300 -30 0 0 {name=p22 sig_type=std_logic lab=Out-1}
C {lab_pin.sym} 740 -50 0 0 {name=p23 sig_type=std_logic lab=Out+2}
C {lab_pin.sym} 740 -30 0 0 {name=p24 sig_type=std_logic lab=Out-2}
C {simulator_commands.sym} -720 -350 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
* ngspice commands
"}

C {code_shown.sym} -700 -550 0 0 {name=DIFF_TEST only_toplevel=true value=".include /foss/designs/Differential_VCO/differential_oscillator_test/commands_xschem.spice"}
