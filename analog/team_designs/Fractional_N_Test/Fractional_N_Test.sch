v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 380 -150 500 -150 {lab=mc}
N -420 10 -390 10 {lab=mc}
N -90 -40 -70 -40 {lab=#net1}
N -70 -120 -70 -40 {lab=#net1}
N -560 -120 -70 -120 {lab=#net1}
N -560 -120 -560 -20 {lab=#net1}
N -20 50 20 50 {lab=#net1}
N -20 -70 -20 50 {lab=#net1}
N -70 -70 -20 -70 {lab=#net1}
N -20 90 20 90 {lab=0}
N -20 90 -20 180 {lab=0}
N -560 180 -20 180 {lab=0}
N -560 -20 -560 40 {lab=#net1}
N -560 100 -560 180 {lab=0}
N -90 40 -70 40 {lab=0}
N -70 40 -70 180 {lab=0}
N -500 -10 -500 40 {lab=rf_clk}
N -500 -10 -390 -10 {lab=rf_clk}
N -500 100 -500 180 {lab=0}
N -90 -20 -30 -20 {lab=clk_presc}
N -30 -150 -30 -20 {lab=clk_presc}
N -30 -150 20 -150 {lab=clk_presc}
N 380 -110 500 -110 {lab=feedback_tick}
N 380 -30 510 -30 {lab=running}
N 380 10 440 10 {lab=fault}
N -10 -110 20 -110 {lab=rst}
N -10 -70 20 -70 {lab=load}
N -10 -30 20 -30 {lab=n_int[11:0]}
N -10 10 20 10 {lab=frac[19:0]}
N 440 10 500 10 {lab=fault}
C {/foss/designs/32_33_Prescaler/32_33_Prescaler_Block.sym} -240 0 0 0 {name=x1}
C {lab_pin.sym} -420 10 0 0 {name=p2 sig_type=std_logic lab=mc}
C {vsource.sym} -560 70 0 0 {name=V1 value=3.3 savecurrent=false}
C {gnd.sym} -280 180 0 0 {name=l1 lab=0}
C {vsource.sym} -500 70 0 0 {name=V2 value="PULSE(0 3.3 1n 20p 20p \{0.5/FIN-20p\} \{1/FIN\})" savecurrent=false}
C {simulator_commands.sym} -430 -300 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="

.temp 27

.control
set noaskquit
set numdgt=10
set wr_singlescale
set wr_vecnames

setplot const
let bias_V = vector(67) * 0.05
let C_1MHz_fF = 0 * vector(67)
let C_2440MHz_fF = 0 * vector(67)
let idx = 0

while idx < 67
  let vb = bias_V[idx]
  alter V1 dc = $&vb

  ac lin 1 1Meg 1Meg
  let const.C_1MHz_fF[$&idx] = -imag(i(V1)) / (2 * pi * real(frequency)) * 1e15
  destroy $curplot
  setplot const

  ac lin 1 2.44G 2.44G
  let const.C_2440MHz_fF[$&idx] = -imag(i(V1)) / (2 * pi * real(frequency)) * 1e15
  destroy $curplot
  setplot const

  let idx = idx + 1
end

setscale bias_V
print bias_V C_1MHz_fF C_2440MHz_fF
wrdata varactor_cv.txt C_1MHz_fF C_2440MHz_fF
plot C_1MHz_fF C_2440MHz_fF vs bias_V
.endc
"}
C {lab_pin.sym} -500 -10 0 0 {name=p3 sig_type=std_logic lab=rf_clk}
C {lab_pin.sym} -30 -150 0 0 {name=p4 sig_type=std_logic lab=clk_presc}
C {iopin.sym} 500 10 0 0 {name=p12 lab=fault}
C {iopin.sym} 510 -30 0 0 {name=p1 lab=running
}
C {iopin.sym} 500 -110 0 0 {name=p9 lab=feedback_tick
}
C {lab_pin.sym} 500 -150 0 1 {name=p10 sig_type=std_logic lab=mc}
C {iopin.sym} -10 10 0 1 {name=p5 lab=frac[19:0]}
C {iopin.sym} -10 -30 0 1 {name=p6 lab=n_int[11:0]}
C {iopin.sym} -10 -70 0 1 {name=p7 lab=load}
C {iopin.sym} -10 -110 0 1 {name=p8 lab=rst}
C {/headless/Desktop/gf180_mash_sr/build/xschem/fractional_32_33.sym} 200 -190 0 0 {name=x2}
