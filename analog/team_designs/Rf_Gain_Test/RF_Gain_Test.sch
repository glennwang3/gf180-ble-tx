v {xschem version=3.4.8RC file_version=1.3
* Copyright 2022 GlobalFoundries PDK Authors
*
* Licensed under the Apache License, Version 2.0 (the "License");
* you may not use this file except in compliance with the License.
* You may obtain a copy of the License at
*
*     https://www.apache.org/licenses/LICENSE-2.0
*
* Unless required by applicable law or agreed to in writing, software
* distributed under the License is distributed on an "AS IS" BASIS,
* WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
* See the License for the specific language governing permissions and
* limitations under the License.

}
G {}
K {}
V {}
S {}
F {}
E {}
N 570 -580 670 -580 {lab=#net1}
N 570 -580 570 -560 {lab=#net1}
N 570 -500 570 -450 {lab=0}
N 570 -450 710 -450 {lab=0}
N 710 -550 710 -450 {lab=0}
N 710 -580 750 -580 {lab=0}
N 750 -580 750 -450 {lab=0}
N 710 -450 750 -450 {lab=0}
N 480 -450 570 -450 {lab=0}
N 480 -500 480 -450 {lab=0}
N 480 -680 590 -680 {lab=#net2}
N 480 -680 480 -560 {lab=#net2}
N 710 -680 710 -610 {lab=#net2}
N 590 -680 710 -680 {lab=#net2}
C {symbols/nfet_03v3.sym} 690 -580 0 0 {name=M1
L=0.28u
W=0.22u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=nfet_03v3
spiceprefix=X
}
C {vsource.sym} 570 -530 0 0 {name=V1 value="DC 1.2 AC 1" savecurrent=false}
C {vsource.sym} 480 -530 0 0 {name=V2 value="DC 3.3 AC 0" savecurrent=false}
C {gnd.sym} 570 -450 0 0 {name=l1 lab=0}
C {simulator_commands.sym} 270 -730 0 0 {simulator=ngspice
only_toplevel=false 
value="
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical

.control
save all

op
let id_dc = -i(v2)
print v(gate) v(drain) id_dc
show all

ac dec 200 1Meg 100G

let id_ac = -i(v2)
let ig_ac = -i(v1)
let h21 = id_ac/ig_ac
let h21_db = db(h21)
settype decibel h21_db

meas ac ft_hz when h21_db=0 fall=1
meas ac h21_2g4_db find h21_db at=2.4G

plot h21_db xlog ylabel 'Current gain (dB)'
.endc
"}
