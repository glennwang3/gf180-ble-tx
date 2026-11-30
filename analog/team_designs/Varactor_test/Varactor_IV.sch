v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 0 -90 -0 -20 {lab=#net1}
N -150 -90 -0 -90 {lab=#net1}
N -150 -90 -150 -20 {lab=#net1}
N -150 40 -150 110 {lab=0}
N -150 110 -0 110 {lab=0}
N -0 40 0 110 {lab=0}
C {vsource.sym} -150 10 0 0 {name=V1 value="dc 0 ac 1" savecurrent=false}
C {gnd.sym} -80 110 0 0 {name=l1 lab=0}
C {simulator_commands.sym} -300 -160 0 0 {name=COMMANDS
simulator=ngspice
only_toplevel=false 
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice

.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice moscap_typical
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
C {symbols/cap_nmos_03v3.sym} 0 10 0 0 {name=C1
W=19e-6
L=19e-6
model=cap_nmos_03v3
spiceprefix=X
m=1}
