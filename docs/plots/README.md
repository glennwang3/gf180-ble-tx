# Plots of the submitted layout

These plots show the submitted file ([`build/gds/A01_topcell.gds`](../../build/gds/A01_topcell.gds), md5 `518dbb59f015861bb6866dd4e9014026`), simulated with the
[right capacitances](../extraction_correction.md) at FF/−40 °C, TT/27 °C, TT/50 °C and SS/50 °C. The numbers and limits are in the
[test results](../extraction_correction.md#tests-on-this-file). Every plot is here as a PNG and as a PDF, the chip layout only as a PNG.

- [Data transmission](#data-transmission)
- [DAC: modulation index](#dac-modulation-index)
- [DAC: transmitted data, side by side](#dac-transmitted-data-side-by-side)
- [DAC: output steps](#dac-output-steps)
- [DAC mismatch: modulation index](#dac-mismatch-modulation-index)
- [DAC mismatch: gain](#dac-mismatch-gain)
- [DAC mismatch: gain and linearity](#dac-mismatch-gain-and-linearity)
- [DAC reference buffer](#dac-reference-buffer)
- [Chip layout](#chip-layout)

## Data transmission

The extracted DAC drives the extracted RF part with the bits 01010011 at 1 Mb/s. Each dot is the output frequency in one 125 ns slot, relative to the carrier.
`VCTRL` is held in these runs, so the carriers are 2 – 13 MHz above channel 37 (2402 MHz). In the chip the PLL sets the carrier. [PDF](ch37_data_transmission.pdf)

![Channel 37 GFSK data transmission](ch37_data_transmission.png)

## DAC: modulation index

Dots: the data runs above. Bars: from the lowest to the highest chip of the [mismatch test](../extraction_correction.md#dac-mismatch), over both bit patterns.
[PDF](dac_index_summary.pdf)

![DAC modulation index at every corner](dac_index_summary.png)

## DAC: transmitted data, side by side

The same data runs, drawn two by two. [PDF](dac_data_runs.pdf)

![Transmitted data at all four corners](dac_data_runs.png)

## DAC: output steps

The output of the extracted DAC in the data runs, as a voltage and as output frequency. The DAC's reference follows the VCO supply, so a step is 208 µV per code at FF/−40 and
312 µV at SS/50, but 2.03 – 2.13 kHz per code at every corner. [PDF](dac_postlayout.pdf)

![DAC output at all four corners](dac_postlayout.png)

## DAC mismatch: modulation index

The modulation index of all 190 simulated chips, for two bit patterns. [PDF](dac_mismatch_index.pdf)

![DAC mismatch Monte Carlo](dac_mismatch_index.png)

## DAC mismatch: gain

The gain change of every chip. Shaded: the range that keeps the modulation index within 0.45 – 0.55. [PDF](dac_mismatch_gain.pdf)

![DAC gain mismatch at every corner](dac_mismatch_gain.png)

## DAC mismatch: gain and linearity

The gain change, the largest DNL and the largest INL of every chip. [PDF](dac_mismatch_gain_linearity.pdf)

![DAC mismatch: gain and linearity](dac_mismatch_gain_linearity.png)

## DAC reference buffer

The buffer that makes the DAC's reference follow the VCO supply. This is the only simulation here from the schematic ([`trackbuf.py`](../../build/sim/signoff/trackbuf.py), 2026-12-01).
The buffer in the chip has the same sizes. [PDF](dac_buffer_checks.pdf)

![DAC reference buffer checks](dac_buffer_checks.png)

## Chip layout

The submitted file, drawn with KLayout without the frame layer (0/0) and without labels. The background is transparent.

![Chip layout](chip_layout_transparent.png)
