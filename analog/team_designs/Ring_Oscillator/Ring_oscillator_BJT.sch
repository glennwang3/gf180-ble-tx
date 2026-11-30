v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -60 -70 -60 20 {lab=#net1}
N 80 -70 80 20 {lab=#net2}
N 230 -70 230 20 {lab=clk_out}
N -60 80 -60 130 {lab=#net3}
N 80 80 80 130 {lab=#net4}
N 230 80 230 130 {lab=#net5}
N -60 -170 -60 -130 {lab=#net6}
N 80 -170 80 -130 {lab=#net7}
N 230 -170 230 -130 {lab=#net8}
N 140 -100 190 -100 {lab=#net2}
N 140 -100 140 50 {lab=#net2}
N 140 50 190 50 {lab=#net2}
N 80 -20 140 -20 {lab=#net2}
N -0 -100 40 -100 {lab=#net1}
N -0 -100 0 50 {lab=#net1}
N 0 50 40 50 {lab=#net1}
N -60 -20 0 -20 {lab=#net1}
N -150 -100 -100 -100 {lab=clk_out}
N -150 -100 -150 50 {lab=clk_out}
N -150 50 -100 50 {lab=clk_out}
N 160 160 190 160 {lab=#net9}
N 160 100 160 160 {lab=#net9}
N -210 100 160 100 {lab=#net9}
N 10 160 40 160 {lab=#net9}
N 10 100 10 160 {lab=#net9}
N -130 160 -100 160 {lab=#net9}
N -130 100 -130 160 {lab=#net9}
N 190 -200 190 -150 {lab=clk_out}
N -200 -150 190 -150 {lab=clk_out}
N -130 -200 -100 -200 {lab=clk_out}
N -130 -200 -130 -150 {lab=clk_out}
N 10 -200 40 -200 {lab=clk_out}
N 10 -200 10 -150 {lab=clk_out}
N -60 190 -60 230 {lab=0}
N -60 230 230 230 {lab=0}
N 230 190 230 230 {lab=0}
N 80 190 80 230 {lab=0}
N -400 -260 -400 -10 {lab=#net10}
N -400 -260 230 -260 {lab=#net10}
N 230 -260 230 -230 {lab=#net10}
N 80 -260 80 -230 {lab=#net10}
N -60 -260 -60 -230 {lab=#net10}
N -400 50 -400 230 {lab=0}
N -400 230 -60 230 {lab=0}
N -170 -20 -150 -20 {lab=clk_out}
C {symbols/pnp_05p00x00p42.sym} -80 -100 0 0 {name=Q1
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} -80 50 0 0 {name=Q2
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 60 -100 0 0 {name=Q3
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 60 50 0 0 {name=Q4
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 210 -100 0 0 {name=Q5
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 210 50 0 0 {name=Q6
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} -80 -200 0 0 {name=Q7
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 60 -200 0 0 {name=Q8
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/pnp_05p00x00p42.sym} 210 -200 0 0 {name=Q9
model=pnp_05p00x00p42
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} -80 160 0 0 {name=Q10
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 60 160 0 0 {name=Q11
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {symbols/npn_00p54x02p00.sym} 210 160 0 0 {name=Q12
model=npn_00p54x02p00
spiceprefix=X
m=1}
C {simulator_commands.sym} -590 -370 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
* ngspice commands
"}
C {vsource.sym} -400 20 0 0 {name=V1 value=3.3 savecurrent=false}
C {gnd.sym} -60 230 0 0 {name=l1 lab=0}
C {lab_pin.sym} -170 -20 0 0 {name=p1 sig_type=std_logic lab=clk_out}
C {lab_pin.sym} 230 -20 0 1 {name=p2 sig_type=std_logic lab=clk_out}
C {lab_pin.sym} -200 -150 0 0 {name=p3 sig_type=std_logic lab=vb_p}
C {lab_pin.sym} -210 100 0 0 {name=p4 sig_type=std_logic lab=v_ctrl}
