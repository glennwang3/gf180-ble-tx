v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -330 20 -330 30 {lab=#net1}
N -330 20 -250 20 {lab=#net1}
N -370 -20 -250 -20 {lab=#net2}
N -270 150 180 150 {lab=0}
N 180 40 180 150 {lab=0}
N 150 40 180 40 {lab=0}
N 190 30 230 30 {lab=0}
N 190 30 190 40 {lab=0}
N 180 40 190 40 {lab=0}
N -330 90 -330 150 {lab=0}
N -370 -20 -370 0 {lab=#net2}
N -370 60 -370 150 {lab=0}
N 180 -90 190 -90 {lab=0}
N 190 -90 190 30 {lab=0}
N 600 30 600 150 {lab=0}
N 180 150 600 150 {lab=0}
N 570 -90 580 -90 {lab=0}
N 580 -90 580 150 {lab=0}
N 220 -30 230 -30 {lab=#net3}
N 220 -40 220 -30 {lab=#net3}
N 150 -40 220 -40 {lab=#net3}
N 180 -150 220 -150 {lab=#net3}
N 220 -150 220 -40 {lab=#net3}
N 570 -150 600 -150 {lab=#net3}
N 600 -210 600 -150 {lab=#net3}
N 230 -210 600 -210 {lab=#net3}
N 220 -210 230 -210 {lab=#net3}
N 220 -210 220 -150 {lab=#net3}
N 590 -30 600 -30 {lab=#net3}
N 590 -150 590 -30 {lab=#net3}
N -320 -210 220 -210 {lab=#net3}
N -420 -210 -420 -90 {lab=#net3}
N -420 -30 -420 150 {lab=0}
N -420 150 -370 150 {lab=0}
N 570 -110 610 -110 {lab=clk_div4}
N 50 40 150 40 {lab=0}
N 70 130 100 130 {lab=0}
N 70 130 70 150 {lab=0}
N 80 70 100 70 {lab=#net3}
N 80 -40 80 70 {lab=#net3}
N 50 -40 150 -40 {lab=#net3}
N -370 150 -270 150 {lab=0}
N -420 -210 -320 -210 {lab=#net3}
N 980 -70 1060 -70 {lab=#net3}
N 980 -210 980 -70 {lab=#net3}
N 600 -210 980 -210 {lab=#net3}
N 930 50 1060 50 {lab=0}
N 930 50 930 150 {lab=0}
N 600 150 930 150 {lab=0}
C {/foss/designs/Ring_Oscillator/Ring_Oscillator_Block.sym} -100 0 0 0 {name=x1}
C {/foss/designs/Divby2Freq/Freq1p2_Block.sym} 380 0 0 1 {name=x2}
C {/foss/designs/Divby2Freq/Freq1p2_Block.sym} 750 0 0 1 {name=x3}
C {/foss/designs/Divby2Freq/Frequency_Buffer.sym} 420 -120 0 0 {name=x4}
C {/foss/designs/Divby2Freq/Frequency_Buffer.sym} 30 -120 0 0 {name=x5}
C {simulator_commands.sym} -700 -290 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 

value=".include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical

.temp 27

* Initialize the oscillator BEFORE its new output buffer
.ic V(rf_out_raw)=0
VTEST counter_test_clk 0 PULSE(0 3.3 1n 20p 20p 4.98n 10n)
.control
set noaskquit
set numdgt=7

* Sweep the existing schematic voltage sources
foreach vc 0.8 1.2 1.6 2.0 2.4 2.8 3.3

  reset

  alter vdd dc = 3.3
  alter v_ctrl dc = $vc

  * Ideal complementary PMOS bias
  let vbp_test = 3.3 - $vc
  alter vb_p dc = $&vbp_test

  save v(rf_out_raw) v(rf_out) v(div2_raw) v(clk_div2) v(div4_raw) v(clk_div4) v(clk_40mhz) i(vdd)

  echo
  echo Vctrl = $vc V and Vbp = $&vbp_test V

  * Longer simulation to capture the slow feedback output
  * Duration 1 us, maximum timestep 2 ps
  tran 2p 1u 0 2p

  * Oscillator and prescaler clocks
  plot v(rf_out) v(clk_div2) v(clk_div4) xlimit 800n 805n title Fast_clocks_Vctrl_\{$vc\}V

  * Output of the divide-by-15 counter
  plot v(clk_40mhz) xlimit 600n 1u title Feedback_Vctrl_\{$vc\}V
  plot v(clk_div4) v(clk_40mhz) xlimit 200n 250n
  * Measure five periods after 200 ns of startup time
  let freq_hz = vector(4)*0
  let measure_index = 0

  foreach signal_node rf_out clk_div2 clk_div4 clk_40mhz

    let t5 = 0

    meas tran t5 TRIG v($signal_node) VAL=1.65 TD=200n RISE=1 TARG v($signal_node) VAL=1.65 TD=200n RISE=6

    if t5 > 0
      let freq_hz[measure_index] = 5/t5
      let freq_mhz = freq_hz[measure_index]/1e6
      echo $signal_node frequency = $&freq_mhz MHz
    else
      echo $signal_node : insufficient edges - inspect waveform or extend run.
    end

    let measure_index = measure_index + 1

  end

  * Calculate the division ratios if all measurements succeeded
  if (freq_hz[0] > 0) & (freq_hz[1] > 0) & (freq_hz[2] > 0) & (freq_hz[3] > 0)

    let stage1_ratio = freq_hz[0]/freq_hz[1]
    let stage2_ratio = freq_hz[1]/freq_hz[2]
    let counter_ratio = freq_hz[2]/freq_hz[3]
    let total_ratio = freq_hz[0]/freq_hz[3]

    echo Expected ratios: 2, 2, 15, 60
    print stage1_ratio stage2_ratio counter_ratio total_ratio

  end

  * Final output voltage swing
  meas tran feedback_vmax MAX v(clk_40mhz) FROM=200n TO=1u
  meas tran feedback_vmin MIN v(clk_40mhz) FROM=200n TO=1u

  * Optional waveform export: remove the leading star to enable
  * write chain_vctrl_\{$vc\}.raw v(rf_out_raw) v(rf_out) v(clk_div2) v(clk_div4) v(clk_40mhz)

end
.endc

"}
C {vsource.sym} -330 60 0 0 {name=v_ctrl value=3 savecurrent=false}
C {vsource.sym} -370 30 0 0 {name=vb_p value=3 savecurrent=false}
C {lab_pin.sym} 180 -110 0 1 {name=p1 sig_type=std_logic lab=clk_div2}
C {lab_pin.sym} 610 -110 0 1 {name=p2 sig_type=std_logic lab=clk_div4}
C {lab_pin.sym} 570 -130 0 1 {name=p3 sig_type=std_logic lab=div4_raw}
C {lab_pin.sym} 600 10 0 0 {name=p4 sig_type=std_logic lab=div4_raw}
C {lab_pin.sym} 600 -10 0 0 {name=p5 sig_type=std_logic lab=clk_div2}
C {lab_pin.sym} 230 10 0 0 {name=p6 sig_type=std_logic lab=div2_raw}
C {lab_pin.sym} 100 110 0 0 {name=p7 sig_type=std_logic lab=rf_out}
C {lab_pin.sym} 230 -10 0 0 {name=p8 sig_type=std_logic lab=rf_out}
C {vsource.sym} -420 -60 0 0 {name=vdd value=3.3 savecurrent=false}
C {lab_pin.sym} 180 -130 0 1 {name=p9 sig_type=std_logic lab=div2_raw}
C {gnd.sym} 180 150 0 0 {name=l1 lab=0}
C {/foss/designs/Divby2Freq/Frequency_Buffer.sym} 250 100 0 1 {name=x6}
C {lab_pin.sym} 50 0 0 1 {name=p10 sig_type=std_logic lab=rf_out_raw}
C {lab_pin.sym} 100 90 0 0 {name=p11 sig_type=std_logic lab=rf_out_raw}
C {/foss/designs/Divby15Freq/clk_15_division.sym} 1210 -10 0 1 {name=x7}
C {lab_pin.sym} 1360 -10 0 1 {name=p12 sig_type=std_logic lab=clk_div4}
C {lab_pin.sym} 1060 -10 0 0 {name=p13 sig_type=std_logic lab=clk_40MHz}
