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
N 140 -70 170 -70 {lab=#net2}
N 174.134026936207 -180 174.134026936207 -70 {lab=#net1}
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
C {/foss/designs/Differential_VCO/Differential_Stage.sym} -450 0 0 0 {name=x1}
C {/foss/designs/Differential_VCO/Differential_Stage.sym} -10 0 0 0 {name=x2}
C {/foss/designs/Differential_VCO/Differential_Stage.sym} 450 0 0 0 {name=x3}
C {/foss/designs/Differential_VCO/Differential_Stage.sym} 890 0 0 0 {name=x4}
C {lab_pin.sym} -300 -40 0 1 {name=p1 sig_type=std_logic lab="Out+1"}
C {lab_pin.sym} -300 40 0 1 {name=p2 sig_type=std_logic lab="Out-1"}
C {lab_pin.sym} 140 -40 0 1 {name=p3 sig_type=std_logic lab="Out+2"}
C {lab_pin.sym} 140 40 0 1 {name=p4 sig_type=std_logic lab="Out-2"}
C {lab_pin.sym} 600 -40 0 1 {name=p5 sig_type=std_logic lab="Out+3"}
C {lab_pin.sym} 600 40 0 1 {name=p6 sig_type=std_logic lab="Out-3"}
C {lab_pin.sym} 1040 -40 0 1 {name=p7 sig_type=std_logic lab="Out+4"}
C {lab_pin.sym} 1040 40 0 1 {name=p8 sig_type=std_logic lab="Out-4"}
C {vsource.sym} -770 0 0 0 {name=V1 value=3 savecurrent=false}
C {gnd.sym} -270 170 0 0 {name=l1 lab=0}
C {lab_pin.sym} -160 50 0 0 {name=p9 sig_type=std_logic lab="Out+1"}
C {lab_pin.sym} -160 30 0 0 {name=p10 sig_type=std_logic lab="Out-1"}
C {lab_pin.sym} 300 50 0 0 {name=p11 sig_type=std_logic lab="Out+2"}
C {lab_pin.sym} 300 30 0 0 {name=p12 sig_type=std_logic lab="Out-2"}
C {lab_pin.sym} 740 30 0 0 {name=p13 sig_type=std_logic lab="Out-3"}
C {lab_pin.sym} 740 50 0 0 {name=p14 sig_type=std_logic lab="Out+3"}
C {lab_pin.sym} -600 -30 0 0 {name=p15 sig_type=std_logic lab="Out+3"}
C {lab_pin.sym} -160 -30 0 0 {name=p16 sig_type=std_logic lab="Out+4"}
C {lab_pin.sym} -600 30 0 0 {name=p17 sig_type=std_logic lab="Out+4"}
C {lab_pin.sym} -600 50 0 0 {name=p18 sig_type=std_logic lab="Out-4"}
C {lab_pin.sym} -160 -50 0 0 {name=p19 sig_type=std_logic lab="Out-4"}
C {lab_pin.sym} -600 -50 0 0 {name=p20 sig_type=std_logic lab="Out-3"}
C {lab_pin.sym} 300 -50 0 0 {name=p21 sig_type=std_logic lab="Out+1"}
C {lab_pin.sym} 300 -30 0 0 {name=p22 sig_type=std_logic lab="Out-1"}
C {lab_pin.sym} 740 -50 0 0 {name=p23 sig_type=std_logic lab="Out+2"}
C {lab_pin.sym} 740 -30 0 0 {name=p24 sig_type=std_logic lab="Out-2"}
C {simulator_commands.sym} -720 -350 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice diode_typical

.temp 27
.options reltol=1e-4 abstol=1e-12 vntol=1e-6

* Provisional output DC return and capacitive load.
RTEST_DOUBLE Double_Out 0 100k
CTEST_DOUBLE Double_Out 0 3f

* Initial startup perturbation.
.ic V(Out+1)=1.510 V(Out-1)=1.490
.ic V(Out+2)=1.497 V(Out-2)=1.503
.ic V(Out+3)=1.505 V(Out-3)=1.495
.ic V(Out+4)=1.499 V(Out-4)=1.501

.control
set noaskquit
set num_threads=1
set numdgt=12
set wr_singlescale
set wr_vecnames

tran 1p 100n 0 1p uic

* Literal aliases avoid problems with + and - node names.
set plainlet
let o1p = v(out+1)
let o1n = v(out-1)
let o2p = v(out+2)
let o2n = v(out-2)
let o3p = v(out+3)
let o3n = v(out-3)
let o4p = v(out+4)
let o4n = v(out-4)
let dout = v(double_out)
unset plainlet

let vd1 = o1p-o1n
let vd2 = o2p-o2n
let vd3 = o3p-o3n
let vd4 = o4p-o4n
let cm1 = (o1p+o1n)/2
let supply_power = -3.0*i(V1)

let vco_pp = -1
let doubled_pp = -1
let doubled_dc = 0
let input_ten_periods = 0
let output_ten_periods = 0

* Steady-state measurements.
meas tran vco_pp PP vd1 FROM=90n TO=100n
meas tran common_mode_pp PP cm1 FROM=90n TO=100n
meas tran doubled_pp PP dout FROM=90n TO=100n
meas tran doubled_dc AVG dout FROM=80n TO=100n
meas tran average_power AVG supply_power FROM=80n TO=100n

* Remove output DC before measuring its crossing rate.
let dout_ac = dout-doubled_dc

if vco_pp < 0
  echo MEASUREMENT FAILED: check node labels and netlist.
else
  if vco_pp > 0.1
    meas tran input_ten_periods TRIG vd1 VAL=0 TD=80n RISE=1 TARG vd1 VAL=0 TD=80n RISE=11

    if input_ten_periods > 0
      let vco_ghz = 10/input_ten_periods/1e9
      print vco_ghz

      if doubled_pp > 0.001
        meas tran output_ten_periods TRIG dout_ac VAL=0 TD=80n RISE=1 TARG dout_ac VAL=0 TD=80n RISE=11

        if output_ten_periods > 0
          let doubled_ghz = 10/output_ten_periods/1e9
          let frequency_ratio = input_ten_periods/output_ten_periods
          print doubled_ghz frequency_ratio
        else
          echo Output frequency unavailable: insufficient late crossings.
        end
      else
        echo DOUBLER OUTPUT HAS INSUFFICIENT AC SWING.
      end
    else
      echo VCO frequency unavailable: insufficient late crossings.
    end
  else
    echo DIFFERENTIAL OSCILLATION LOST.
    echo Inspect both VCO outputs and common mode.
    echo Output ripple alone does not establish frequency doubling.
  end
end

plot o1p o1n
plot vd1 vd2 vd3 vd4
plot cm1
plot dout
plot dout_ac

wrdata schottky_waveform.dat o1p o1n vd1 cm1 dout dout_ac supply_power
write schottky_doubler.raw o1p o1n vd1 vd2 vd3 vd4 cm1 dout dout_ac supply_power

.endc
"}
C {/foss/designs/Frequency_Doubler/Schottky_Doubler.sym} 1310 0 0 0 {name=x5}
C {lab_pin.sym} 1160 -20 0 0 {name=p25 sig_type=std_logic lab="Out+1"}
C {lab_pin.sym} 1160 20 0 0 {name=p26 sig_type=std_logic lab="Out-1"}
C {lab_pin.sym} 1460 0 0 1 {name=p27 sig_type=std_logic lab="Double_Out"}
