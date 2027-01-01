# Plots of the chip

**The simulation plots were made from the file of 2026-12-31** (89f8fb5, md5 `518dbb59…`) with the [right capacitances](../extraction_correction.md) at FF/−40 °C, TT/27 °C, TT/50 °C and SS/50 °C.
The current file has other supply wires and a quieter regulator for the VCO ([what changed](../vco_supply.md)); the blocks in these plots are the same. The data transmission and cold start runs have
ideal supplies and no device noise, so a real chip scatters more. The numbers and limits are in the [test results](../extraction_correction.md#tests-on-89f8fb5). The prescaler, VCO, phase detector and
charge pump plots come from runs of these blocks alone. Every plot is here as a PNG and as a PDF, the chip layout only as a PNG.

- [Data transmission](#data-transmission)
- [Prescaler and divider: input and output](#prescaler-and-divider-input-and-output)
- [Prescaler and divider: modulus control](#prescaler-and-divider-modulus-control)
- [VCO: tuning](#vco-tuning)
- [VCO: start-up and doubled output](#vco-start-up-and-doubled-output)
- [Phase detector and charge pump](#phase-detector-and-charge-pump)
- [Charge pump current at small phase errors](#charge-pump-current-at-small-phase-errors)
- [PLL cold start](#pll-cold-start)
- [DAC: modulation index](#dac-modulation-index)
- [DAC: transmitted data, side by side](#dac-transmitted-data-side-by-side)
- [DAC: output steps](#dac-output-steps)
- [DAC mismatch: modulation index](#dac-mismatch-modulation-index)
- [DAC mismatch: gain](#dac-mismatch-gain)
- [DAC mismatch: gain and linearity](#dac-mismatch-gain-and-linearity)
- [DAC reference buffer](#dac-reference-buffer)
- [Earlier GLayout VCO designs](#earlier-glayout-vco-designs)
- [Chip layout](#chip-layout)

## Data transmission

The extracted DAC drives the extracted RF part with the bits 01010011 at 1 Mb/s. Each dot is the output frequency in one 125 ns slot, relative to the carrier.
`VCTRL` is held in these runs, so the carriers are 2 – 13 MHz above channel 37 (2402 MHz). In the chip the PLL sets the carrier. [PDF](ch37_data_transmission.pdf)

![Channel 37 GFSK data transmission](ch37_data_transmission.png)

## Prescaler and divider: input and output

The 32/33 prescaler and the integer-N divider alone, extracted: 1.201 GHz in, 1 MHz out, a division by exactly 1201 at every corner. The input is a sine with the swing that the
clock has in the whole RF part. [PDF](divider_input_output.pdf)

![1.2 GHz prescaler input and 1 MHz divider output](divider_input_output.png)

## Prescaler and divider: modulus control

The same runs. The divider switches the prescaler between 32 and 33 well before the prescaler's next edge: 11.7 ns (FF/−40) to 9.5 ns (SS/50). [PDF](divider_waveforms.pdf)

![Divider waveforms at all four corners](divider_waveforms.png)

## VCO: tuning

The VCO cell alone, extracted, with ideal supplies: the doubled output frequency, the tuning gain and the current over the VCO supply, and the frequency over `VTUNE`. Stars:
channel 37. [PDF](vco_tuning.pdf)

![VCO tuning at all four corners](vco_tuning.png)

## VCO: start-up and doubled output

The ring starts from the supply ramp alone. Right: the spectrum of the doubled output, with the level of the line at half the output frequency. [PDF](vco_startup_waveforms.pdf)

![VCO start-up and doubled output](vco_startup_waveforms.png)

## Phase detector and charge pump

The three-state phase detector and the charge pump with the on-chip bias, extracted. The control voltage is held at about its value in lock. [PDF](pfdcp_characterisation.pdf)

![Phase detector and charge pump at all four corners](pfdcp_characterisation.png)

## Charge pump current at small phase errors

The pump's output current with the feedback 10 ns early, on time and 10 ns late. Peaks above 1.6 µA are cut off. [PDF](pfdcp_pulses.pdf)

![Charge pump current at small phase errors](pfdcp_pulses.png)

## PLL cold start

The output frequency from power-up until the PLL has locked on channel 37 (2402 MHz). Nothing is preset; `reset_n` goes high at 12 µs. The VCO and the divide-by-1201 are a
model made from the prescaler runs, the rest of the loop is the extracted layout ([details](../extraction_correction.md#pll-lock)). [PDF](ch37_cold_start_lock.pdf)

![Channel 37 PLL cold start and lock](ch37_cold_start_lock.png)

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

## Earlier GLayout VCO designs

Not the submitted layout: the 353 runs of the GLayout layout search of November 2026 (TT/27, nearly all with a 3.0 V ring supply), repeated with the right capacitances. Each dot is
one run: the level of the output's line at the ring frequency against the difference between alternate output pulses. Stars: the VCO in the chip, on channel 37. One layout, the green
dot at −28.9 dBc, gets cleaner than the chip's VCO at this 3.2 GHz test point. On channel 37 the two are about equal (−19.2 to −23.6 dBc against −18.5 to −23.5 dBc). Below: the
output of the run circled in red. [PDF](glayout_vco_dots.pdf)

![GLayout VCO doubled output quality](glayout_vco_dots.png)

## Chip layout

The current file (md5 `1e0ba2cf…`), drawn with KLayout without the frame layer (0/0) and without labels. The background is transparent.

![Chip layout](chip_layout_transparent.png)
