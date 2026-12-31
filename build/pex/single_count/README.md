# RC netlists with every wiring capacitance counted once

Magic's `extresist` with `ext2spice extresist on` counts the capacitance between wires twice on nets that keep their name, and drops the
capacitance to the substrate on the others ([details](../../../docs/extraction_correction.md)). These scripts repair such a netlist.

1. Extract the layout as before (`X_rcpex.spice`, `X.res.ext`), and once more without resistances (`ext2spice cthresh 0`, no `extresist`):
   `c.spice`.
2. `python3 rebuild.py X_rcpex.spice X.res.ext c.spice OUT.spice` keeps the devices and resistors and takes all capacitors from `c.spice`. It
   prints the total per net before and after.
3. Optional, for the eight outputs of the VCO ring: `python3 fc_geo.py X.gds RF_PART DIR` writes the wires as 3-D conductors,
   `FasterCap vco.lst -b -a0.03` in `DIR` solves them (without `-ap`, which does not converge here), and
   `python3 fsnet.py OUT.spice FINAL.spice DIR/fc.log` puts the result into the netlist.

4. `python3 junctions.py FINAL.spice SIM.spice` replaces the VCO's varactors by transistors and adds the junction of the Schottky diodes' well. The PDK's
   two-terminal models leave both out ([why it matters](../../../docs/extraction_correction.md#2-varactors)).

The loop partition of the lock runs goes through `rebuild.py` in the same way, then through `../../sim/lock/linmoscap.py`, `../../sim/signoff/rreduce.py` and
`../../sim/lock/mosq.py` (MOS capacitors with the PDK's C(V)).

`barsv.py` is the RF test bench `build/sim/bars/bars.py` with the supply voltage as an extra setting (`VDDV`).
