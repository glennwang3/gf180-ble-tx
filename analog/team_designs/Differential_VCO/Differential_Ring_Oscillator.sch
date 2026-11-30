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
N 140 -70 180 -70 {lab=#net1}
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
N 1900 -30 1940 -30 {lab=#net2}
N 1940 -180 1940 -30 {lab=#net2}
N 1900 30 1940 30 {lab=0}
N 1940 30 1940 170 {lab=0}
N 1070 170 1940 170 {lab=0}
N 1540 -180 1540 20 {lab=#net2}
N 1540 -180 1940 -180 {lab=#net2}
N 1540 80 1540 170 {lab=0}
N 1900 0 1970 0 {lab=#net3}
N 1940 -180 2310 -180 {lab=#net2}
N 2310 -180 2310 -30 {lab=#net2}
N 2270 -30 2310 -30 {lab=#net2}
N 2270 30 2310 30 {lab=0}
N 2310 30 2310 170 {lab=0}
N 1940 170 2310 170 {lab=0}
N 1460 -0 1470 -0 {lab=#net4}
N 1530 0 1600 0 {lab=#net5}
N 1760 50 1760 60 {lab=0}
N 1760 50 1860 50 {lab=0}
N 1860 50 1860 170 {lab=0}
N 1790 80 1930 80 {lab=#net3}
N 1930 0 1930 80 {lab=#net3}
N 1590 80 1730 80 {lab=#net5}
N 1590 0 1590 80 {lab=#net5}
N 2270 0 2400 -0 {lab=#net6}
N 2700 -30 2740 -30 {lab=#net2}
N 2740 -180 2740 -30 {lab=#net2}
N 2310 -180 2740 -180 {lab=#net2}
N 2310 170 2740 170 {lab=0}
N 2700 30 2740 30 {lab=0}
N 2740 30 2740 170 {lab=0}
N 1480 110 1500 110 {lab=0}
N 1500 110 1500 170 {lab=0}
N 1460 0 1460 80 {lab=#net4}
N 1460 140 1460 170 {lab=0}
N 1470 -230 1510 -230 {lab=0}
N 1510 -230 1510 170 {lab=0}
N 1470 -290 1550 -290 {lab=#net2}
N 1550 -290 1550 -180 {lab=#net2}
N 1480 270 1570 270 {lab=#net2}
N 1570 -180 1570 270 {lab=#net2}
N 1480 330 1620 330 {lab=0}
N 1620 170 1620 330 {lab=0}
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
C {vsource.sym} -770 0 0 0 {name=V1 value=1.5 savecurrent=false}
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
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice res_typical
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice mimcap_typical
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice cap_mim

.temp 27
.options reltol=1e-4 abstol=1e-12 vntol=1e-6

* Physical resistors and coupling capacitor are already in the schematic.
* Provisional load at the final buffered output.
CTEST_DOUBLE Double_Out 0 3f

* Small differential startup perturbations.
.ic V(Out+1)=0.707 V(Out-1)=0.687
.ic V(Out+2)=0.694 V(Out-2)=0.700
.ic V(Out+3)=0.702 V(Out-3)=0.692
.ic V(Out+4)=0.696 V(Out-4)=0.698

.control

set noaskquit
set num_threads=1
set numdgt=12
set wr_singlescale
set wr_vecnames

tran 1p 100n 0 1p uic

* Literal node aliases handle the + and - characters correctly.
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

* Differential outputs and stage-1 common mode.
let vd1 = o1p-o1n
let vd2 = o2p-o2n
let vd3 = o3p-o3n
let vd4 = o4p-o4n
let cm1 = (o1p+o1n)/2

* Supply power in watts.
* V1 powers the VCO; V2 powers the inverter chain.
* Read the configured DC voltages directly from the sources.
let p_vco = -@v1[dc]*i(V1)
let p_inverters = -@v2[dc]*i(V2)
let p_total = p_vco+p_inverters
let supply_power = p_total

* Initialize measurements so failed measurements are detectable.
let vco_pp = -1
let doubled_pp = -1
let doubled_dc = 0
let input_ten_periods = 0
let output_ten_periods = 0

* Steady-state voltage measurements.
meas tran vco_pp PP vd1 FROM=90n TO=100n
meas tran common_mode_pp PP cm1 FROM=90n TO=100n
meas tran doubled_pp PP dout FROM=90n TO=100n
meas tran buffer_min MIN dout FROM=90n TO=100n
meas tran buffer_max MAX dout FROM=90n TO=100n
meas tran doubled_dc AVG dout FROM=80n TO=100n

* Average supply power in watts.
meas tran average_vco_power AVG p_vco FROM=80n TO=100n
meas tran average_inverter_power AVG p_inverters FROM=80n TO=100n
meas tran average_power AVG p_total FROM=80n TO=100n

* Convert power results to milliwatts.
let vco_power_mw = 1000*average_vco_power
let inverter_power_mw = 1000*average_inverter_power
let total_power_mw = 1000*average_power

echo
echo POWER RESULTS IN MILLIWATTS
print vco_power_mw
print inverter_power_mw
print total_power_mw
echo

* Remove output DC for frequency measurement.
let dout_ac = dout-doubled_dc

if vco_pp < 0
  echo MEASUREMENT FAILED: check the VCO node labels.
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
          print doubled_ghz
          print frequency_ratio
        else
          echo Output frequency unavailable: insufficient crossings.
        end

      else
        echo BUFFER OUTPUT HAS INSUFFICIENT AC SWING.
      end

    else
      echo VCO frequency unavailable: insufficient crossings.
    end

  else
    echo DIFFERENTIAL OSCILLATION LOST.
    echo Output ripple alone does not establish frequency doubling.
  end
end

* Voltage waveforms.
plot o1p o1n xlimit 99n 100n
plot vd1 vd2 vd3 vd4 xlimit 99n 100n
plot cm1 xlimit 99n 100n
plot dout xlimit 99n 100n
plot dout_ac xlimit 99n 100n

* Instantaneous power waveforms in milliwatts.
let instantaneous_vco_mw = 1000*p_vco
let instantaneous_inverter_mw = 1000*p_inverters
let instantaneous_total_mw = 1000*p_total

plot instantaneous_vco_mw instantaneous_inverter_mw instantaneous_total_mw xlimit 99n 100n

* Export voltage and power waveforms.
* Exported p_* vectors are in watts.
wrdata schottky_waveform.dat o1p o1n vd1 cm1 dout dout_ac p_vco p_inverters p_total
write schottky_doubler.raw o1p o1n vd1 vd2 vd3 vd4 cm1 dout dout_ac p_vco p_inverters p_total

.endc
"}
C {/foss/designs/Frequency_Doubler/Schottky_Doubler.sym} 1310 0 0 0 {name=x5}
C {lab_pin.sym} 1160 -20 0 0 {name=p25 sig_type=std_logic lab="Out+1"}
C {lab_pin.sym} 1160 20 0 0 {name=p26 sig_type=std_logic lab="Out-1"}
C {lab_pin.sym} 2700 0 0 1 {name=p27 sig_type=std_logic lab="Double_Out"}
C {/foss/designs/Differential_VCO/Freq_Buffer_Inverter.sym} 1750 0 0 0 {name=x6}
C {vsource.sym} 1540 50 0 0 {name=V2 value=3.3 savecurrent=false}
C {/foss/designs/Differential_VCO/Freq_Buffer_Inverter.sym} 2120 0 0 0 {name=x7}
C {symbols/cap_mim_2f0fF.sym} 1500 0 1 0 {name=C1
W=5e-6
L=5e-6
model=cap_mim_2f0fF
spiceprefix=X
m=1}
C {/foss/designs/Differential_VCO/Freq_Buffer_Inverter.sym} 2550 0 0 0 {name=x8}
C {symbols/ppolyf_u_1k.sym} 1460 110 0 1 {name=R3
W=1e-6
L=30e-6
model=ppolyf_u_1k
spiceprefix=X
m=1}
C {symbols/ppolyf_u_1k.sym} 1760 80 1 0 {name=R1
W=1e-6
L=30e-6
model=ppolyf_u_1k
spiceprefix=X
m=1}
C {lab_pin.sym} 1170 -260 0 0 {name=p28 sig_type=std_logic lab="Out+1"}
C {lab_pin.sym} 1180 300 0 0 {name=p29 sig_type=std_logic lab="Out-1"}
C {/foss/designs/Differential_VCO/Freq_Buffer_Inverter.sym} 1320 -260 0 0 {name=x9}
C {/foss/designs/Differential_VCO/Freq_Buffer_Inverter.sym} 1330 300 0 0 {name=x10}
C {lab_pin.sym} 1470 -260 0 1 {name=p30 sig_type=std_logic lab="Out+1_Buff"}
C {lab_pin.sym} 1480 300 0 1 {name=p31 sig_type=std_logic lab="Out-1_Buff"}
