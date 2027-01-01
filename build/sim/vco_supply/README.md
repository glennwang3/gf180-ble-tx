# Simulations of the VCO's supply

Supply current of the DAC and the logic on the chip's own wires, and noise of the VCO supply regulator ([results](../../../docs/vco_supply.md)). The scripts use paths on the build
machine, like the others in `build/sim/`.

| Script | What it does |
|---|---|
| **Extraction** | |
| `ext8.py`, `prep8b.sh` | Loop and RF partitions with `vdd` and `vss` fed on all six pad terminals, the supply metal of the blocks that are left out, and the ground as wiring only |
| `txprep8.sh`, `prep_lock8.sh` | RF and loop netlists with every wiring capacitance once ([why](../../pex/single_count/README.md)) |
| `rt.py`, `capcmp.py` | Shared supply resistances between the blocks; capacitance of every net in two layouts |
| **Supply current** | |
| `dacsplit.py`, `mkdigi7.py` | Supply current of the DAC and of the logic during a packet |
| `psrr.py`, `dignoise.py`, `digeval.py` | How the regulator passes changes of `vdd` on, and the frequency error and lines this gives |
| `noise8.py`, `noise9.py`, `noise7ev.py` | The same in the time domain with the real packet current: old regulator, new regulator, evaluation |
| `digrx.py`, `digrx7.py` | What a receiver sees: wrong bits and decision margin |
| `mkbarsd.py`, `smooth.py`, `slots.py`, `cmpant.py` | Transistor-level run up to the antenna with the supply current, and its comparison with the model. The packet's current goes through a 50 ps filter: with sharp corners three runs stopped at the same point |
| **Regulator noise** | |
| `regn3.py` | Noise of the regulator, with plain resistors instead of the PDK's (those make no noise in ngspice) |
| `regfix.py`, `rf5.py`, `rf6.py` | Changes of the regulator: noise, loop, supply rejection, supply jumps |
| `regpex.py`, `regstep.py`, `regpup.py` | The regulator as extracted from the layout: noise, supply rejection, steps, power-up |
| `regdc.py` | Output range against `VCTRL` at 3.0, 3.3 and 3.6 V |
| `vconoise.py` | Noise of the VCO's ring: 1/f noise from the frequency change per gate offset, thermal noise from the impulse sensitivity |
| `ber.py` | Bit and packet errors of a simple receiver for a given noise density |
| `pllpm.py` | Phase margin of the PLL |
| **Chip** | |
| `rf8.sh`, `lock8.sh`, `pup8.sh` | RF output, PLL lock and power-up on this layout |
| `endstate.py`, `lockR.sh` | Continue a lock run from the state at its end |
| `lockeval8.py`, `pupeval8.py` | Evaluation of the lock and power-up runs ([results](../../../docs/vco_supply.md#tests-on-this-file)) |
