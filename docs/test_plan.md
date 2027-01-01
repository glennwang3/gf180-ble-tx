# E03 test plan

BLE 4.0 transmitter, SSCS Chipathon 2026, team E03 (Brown University Group 3), GF180MCU (gf180mcuD).

**Status: ready for team review.** The tests and tools are complete. What is still needed, from the team and the
organizers, is in [section 9](#9-still-to-do). Items marked **TBD** need information from the organizers.

The expected values come from simulations. The values in T6 and the modulation index in T10 are from the
[data runs of 2026-12-31](extraction_correction.md#data-transmission), and `v_ctrl` in T3 is from a DC simulation of
the same layout. The lock times in T5 are from [lock simulations of the same layout](extraction_correction.md#pll-lock). The noise and the lines at ±16 MHz are from the
[simulations of the submitted file](vco_supply.md). Some other values are from
earlier layouts. Use them as estimates, not guaranteed limits. Details are in [`build/README.md`](../build/README.md).

## 1. What we want to show

| Level | Goal | Tests |
|---|---|---|
| 1 | The chip powers up safely and its bias is right | T1–T3 |
| 2 | The PLL locks to the 8 MHz clock | T4, T5 |
| 3 | A 2402 MHz carrier comes out of `ANT` | T6, T7 |
| 4 | The chip sends a packet that a receiver can decode | T8, T9 |
| 5 | The signal meets the BLE limits over supply and temperature | T10, T11 |

Run the tests in this order. If a test fails, use section 8 to find the cause before moving on. Each level is a useful
result on its own.

## 2. The chip

The chip transmits only, on **BLE advertising channel 37 (2402 MHz)**. The RF channel is fixed on the chip.

| Pin | Type | What it does |
|---|---|---|
| `vdd` | power | 3.3 V supply |
| `vss` | ground | Ground, including the return path for the RF output |
| `clk` | input, Schmitt | 8 MHz clock, 3.3 V CMOS |
| `reset_n` | input, pull-up | Reset, active low. **Hold low and release after every power-up** |
| `Tx` | input, pull-up | UART data **into** the chip: 1 Mbaud, 8N1, idle high |
| `clk_fdbk` | bidirectional | Read as `reset_n` rises to select one of the two modes below |
| `v_ctrl` | analog | Monitor for the internal tuning voltage `VTUNE`, through 100 kΩ. **This is not the PLL's loop voltage.** Pad N11 |
| `ANT` | analog | Open-drain RF output. It needs an external choke to 1.5 V |

Package and pin numbers: **TBD** (organizers).

**`clk_fdbk` modes:**

| `clk_fdbk` as `reset_n` rises | Mode | `clk_fdbk` after reset |
|---|---|---|
| Low or open | Normal: the PLL uses the on-chip divider | Output: divider clock, 1 MHz when the PLL is locked |
| High | Test: `clk_fdbk` drives the phase detector | Input |

**Frequencies:** the reference is `clk` / 8 = 1 MHz. The PLL multiplies it by 2402:

- RF frequency = 300.25 × `clk` (2402 MHz at 8 MHz)
- Divider clock on `clk_fdbk` = RF frequency / 2402

**`ANT` current:** the pad of `ANT` is rated for **10 mA** average. On channel 37 the PA is expected to draw 7.2–8.4 mA from the
1.5 V supply. When the VCO is not running it can draw 12–13 mA, so **turn off 1.5 V if the current stays above 10 mA
for more than 10 seconds**.

**The carrier is always on.** There is no PA enable, so the chip can transmit whenever `vdd` and the 1.5 V `ANT` supply
are on, even between packets or in reset. Connect `ANT` to test equipment by cable, through an attenuator. Radiated
tests are only in a shielded box or under the local rules for 2.4 GHz.

## 3. Equipment

| Item | Minimum |
|---|---|
| Bench supply, 2 channels | 3.3 V and 1.5 V, with adjustable current limits (1 mA steps) and current readout |
| Multimeter | ≥ 10 MΩ input resistance |
| Function generator or 8 MHz clock module | 3.3 V CMOS. ±20 ppm or better for T10 (that alone is ±48 kHz at 2402 MHz) |
| Second function generator | 1 MHz, 3.3 V, with its frequency settable to 1 Hz (T9) |
| Oscilloscope | ≥ 200 MHz, 2 channels, 10 MΩ probes |
| Frequency counter | 1 MHz to ±1 Hz, using the same reference as the `clk` source if possible |
| Spectrum analyzer | 10 MHz to ≥ 7.5 GHz (covers the third harmonic), phase noise at 1 MHz offset |
| SDR | 2.4 GHz, ≥ 8 MS/s of IQ data |
| BLE sniffer and a phone | nRF52840 dongle or similar, and a phone with a BLE scanner app |
| USB-serial adapter | 3.3 V logic, 1 Mbaud |
| Computer | Python 3 with `numpy` and `pyserial`, for the scripts in [`test/`](../test/README.md) |
| Attenuators | 10, 20 and 30 dB, rated for 2.4 GHz |
| Temperature chamber | −40 to +50 °C |

## 4. Test board

A test board has not been designed yet. It needs:

- **3.3 V for `vdd`:** a **low-noise linear regulator** on the board (50 nV/√Hz or less from 10 kHz to 1 MHz), not a switching or bench supply alone. The VCO turns 1 mV of noise on `vdd` into
  0.4–0.8 MHz. Also a jumper for measuring current, and 0.1 µF + 10 µF close to the pin.
- **Short connections to `vss`:** use several ground vias, and several bond wires if the package allows it. In
  simulation, bond wires lowered the output power by several dB.
- **`ANT`:** the simulations used 1.7 nH to 1.5 V, about 0.1 pF to ground, a 20 pF series capacitor and a 100 Ω load.
  The board also needs a match to 50 Ω and a **low-pass filter**. Leave pads for tuning both.
- **1.5 V for `ANT`:** a separate supply with its own current jumper. Do not exceed 1.5 V.
- **`clk`, `reset_n` and `Tx`:** series resistors (about 100 Ω), test points, and a reset button. Keep all signals
  between 0 and 3.3 V, and do not drive any of them while `vdd` is off.
- **`clk_fdbk`:** a test point, a jumper to a 10 kΩ pull-up to 3.3 V, and a 1 kΩ resistor in series with any external
  source. **In normal mode the chip drives this pin.** Never drive it from a low-impedance source.
- **`v_ctrl`:** a short trace to a test point.

## 5. Handling

- Use ESD protection at all times.
- **Power on:** hold `reset_n` low. Turn on 3.3 V, then start `clk`, then turn on 1.5 V if the test uses it. Release
  `reset_n` after at least 1 ms. Wait another 5 ms before sending data: a slow chip may need more than 1.1 ms to lock.
- **Power off:** turn off 1.5 V first, then stop `clk` and the other inputs, then turn off 3.3 V.
- Give every chip a number, and record it with every result.

## 6. Tests

### Level 1: power and bias

**T1. Before power-up.** With the board unpowered, measure the resistance between `vdd` and `vss` in both directions.
Use the multimeter's diode mode to check each pin against `vdd` and `vss`.
*Pass:* no shorts. All chips give similar readings.

**T2. Supply current.** Leave 1.5 V off and hold `reset_n` low. Set the 3.3 V current limit to 30 mA. Raise `vdd` from 0
to 3.3 V in 0.3 V steps and record the current at each step. At 3.3 V, start `clk` and record the current in reset and
after releasing it.
*Expected:* about 6–14 mA at 3.3 V. **Stop if the current passes 25 mA or rises suddenly.**

**T3. Bias.** With `vdd` at 3.3 V, 1.5 V off, `clk` running and reset released, measure `v_ctrl`.
*Expected:* 1.74 V (1.731–1.742 V in simulation). A 10 MΩ meter reads about 1 % low because of the 100 kΩ resistor, so
the reading should be about 1.72 V.
*Pass:* 1.60–1.85 V, steady to 10 mV. The limits are wide because of chip-to-chip variation.

### Level 2: PLL

**T4. Mode selection.** Keep 1.5 V off and run `clk` at 8 MHz.

1. Leave `clk_fdbk` open. Hold `reset_n` low: `clk_fdbk` should be below 0.4 V (internal pull-down).
2. Release reset. `clk_fdbk` should start to output a 0–3.3 V clock.
3. Connect the 10 kΩ pull-up and reset the chip again. `clk_fdbk` should stay above 2.5 V after reset is released, and
   the chip should not drive it.

*Pass:* the chip enters the right mode in all 10 trials of each setting, and the pin is an input in every reset.

**T5. PLL lock.** Use normal mode (pull-up removed). Measure `clk_fdbk` with the frequency counter.

1. Run `clk` at 8 MHz. Measure the frequency of `clk_fdbk` and compare it with `clk` / 8.
2. Trigger the oscilloscope on the rising edge of `reset_n` and record `clk_fdbk` for 5 ms. Plot its frequency against
   time to find how long the PLL takes to lock. Repeat right after a power-up.
3. Change `clk` in 10 kHz steps from 7.95 to 8.05 MHz (2387–2417 MHz RF), and wait 5 ms after each step. Reset and
   repeat at each end of the range.

*Expected:* the lock time depends on the chip. In simulations, a fast, cold chip (FF/−40) locks about 220 µs after
reset, a typical one after about 590 µs and a slow, warm one (SS/50) after about 1.1 ms.
*Pass:* `clk_fdbk` equals `clk` / 8 within 10 Hz, averaged over 1 s, at every step, with no missing pulses in the last
1 ms of each 5 ms capture. Record the actual lock time.

### Level 3: carrier

**T6. Carrier.** Connect `ANT` to the spectrum analyzer through a 20 dB attenuator. Set the 1.5 V current limit to
15 mA, and keep to the 10 mA rule in section 2. Follow the power-on order in section 5, use normal mode, and wait 5 ms after reset. Do not send data. Correct all
power readings for the attenuator, cable, matching network and filter.

Measure:

- the carrier frequency and power, and the 1.5 V and 3.3 V currents
- the second and third harmonics (4804 and 7206 MHz), with and without the filter
- the **half-carrier line at 1201 MHz**
- the 1 MHz reference spurs, the lines at ±8 and ±16 MHz (while a packet is sent), and phase noise at 1 MHz offset

*Expected:*

| | Simulated |
|---|---|
| Carrier power (100 Ω load, before matching and filtering) | about −0.5 dBm (slow, hot) to +3.4 dBm (fast, cold) |
| 1.5 V supply current | about 7.2–8.4 mA (highest when cold and fast) |
| Second / third harmonic, without a filter | −21 to −36 / −31 to −51 dBc |
| Half-carrier line | −28 to −34 dBc (about −15 dBc at the slow, hot corner) |
| Phase noise at 1 MHz offset | about −92 dBc/Hz |
| Lines at ±16 MHz during a packet | −32 dBc (fast, cold) to −43 dBc |

*Pass:* the carrier is at 300.25 × `clk` within 1 kHz, at −10 dBm or more, and is the strongest line. Harmonics and the
half-carrier line meet the local limits with the filter fitted.

**T7. Startup.** Some simulations of earlier layouts showed the output stage oscillating when the VCO was not running.
In the [power-up simulations](extraction_correction.md#power-up) of the submitted layout, the strongest line is at
1.5–2.3 GHz for up to 1.9 µs before the output follows the VCO.
Use the fastest zero-span and max-hold sweeps from 10 MHz to 3 GHz. Record the output:

1. during power-up, 20 times, with `vdd` ramps of 1 ms and 100 ms
2. while `reset_n` is low
3. for 5 ms after reset is released

*Pass:* the carrier settles at 2402 MHz after every power-up. Record any other signal: its frequency, level and
duration. **Any unwanted line that remains 5 ms after reset is a failure.**

### Level 4: data

**T8. Packets.** `test/send_packet.py` sends BLE advertising packets to `Tx` over the USB-serial adapter:

```sh
python test/send_packet.py --port COM5 --count 1000                     # named "GF180-BLE"
python test/send_packet.py --port COM5 --count 1000 --data=              # no advertising data
python test/send_packet.py --port COM5 --count 1000 --pattern 10101010  # 31 bytes
```

It prints the PDU it sends. First check `test/sdr_decode.py` on a recording of a known BLE transmitter.

1. Record the packets with the SDR through an attenuator, at 8 MS/s and centred near 2402 MHz. Then run
   `python test/sdr_decode.py capture.cf32 --rate 8e6 --pdu <PDU>`. It finds the packets, checks their contents and
   CRC, and prints the percentage that are right. If packets were missed, compare the count with the number sent.
2. Receive the same packets with the BLE sniffer by cable, through enough attenuation to protect it.
3. Receive them with a phone in a shielded box. "GF180-BLE" should appear in the scanner app.
4. Repeat steps 1 and 2 with no advertising data and with 31 bytes (the second and third commands above).

*Pass:* out of 1000 packets sent, the SDR recording at a strong signal level has at least 900 with the right contents
and CRC, for each packet length. (The VCO's noise alone is expected to cost 2–8 % of the short packets on a typical chip, more on a fast, cold one and for long packets.) The sniffer decodes the packet, and the phone lists "GF180-BLE".

**T9. Phase detector test mode.** This test checks the phase detector, charge pump, loop filter and VCO without the
on-chip divider.

1. Set `clk_fdbk` high with the 10 kΩ pull-up, then release reset.
2. Turn off the generator's output and connect it to `clk_fdbk` through 1 kΩ. Set it to a 0–3.3 V square wave, then turn
   it on at `clk` / 8 + 1 kHz. The RF frequency should **fall** to its lower limit. Record the direction and the limit.
3. Reset the chip in the same mode and repeat at `clk` / 8 − 1 kHz. The RF frequency should **rise** to its upper limit.

Turn the generator's output off before each reset, and reset again to return to normal mode.
*Pass:* the RF frequency moves in the right direction in both cases. The final frequencies are the VCO's tuning limits,
so record both. At the upper limit the output stage may stop following the VCO (see section 8).

### Level 5: BLE limits, supply and temperature

**T10. BLE signal quality.** Use packets with a `11110000` pattern and with a `10101010` pattern. The chip whitens the
data, so the advertising data must give these patterns **after** whitening. For channel 37 use:

| Pattern on air | Advertising data (31 bytes, hex) |
|---|---|
| `11110000` | `7a3e1e479978f7ec49e6a4df915c3cd7b597072bc434f37eacfb5a67c0a616` |
| `10101010` | `2064441dc322adb613bcfe85cb06668defcd5d719e6ea924f6a1003d9afc4c` |

`test/t10_payloads.py` makes these and checks them with `air_bits`: all 248 data bits of each are right.
`test/send_packet.py --pattern 11110000` (or `10101010`) sends them. Measure the data part of each packet, not the
header, address or CRC. `test/sdr_decode.py` gives the carrier offset, deviation and drift as a quick check; use a
BLE analyzer for the limits below. Measure at least 100 packets of each at 3.3 V and 25 °C.

| Measurement | Limit for BLE LE 1M |
|---|---|
| Output power (after matching and filtering) | −20 to +10 dBm |
| Carrier frequency error | ≤ ±150 kHz |
| Frequency drift in a packet | ≤ 50 kHz |
| Average deviation, `11110000` pattern (Δf1avg) | 225–275 kHz |
| Maximum deviation of each bit, `10101010` pattern (Δf2max) | ≥ 185 kHz for at least 99.9 % of bits |
| Δf2avg / Δf1avg | ≥ 0.8 |
| In-band emissions, 2 MHz away | ≤ −20 dBm in 1 MHz |
| In-band emissions, 3 MHz or more away | ≤ −30 dBm in 1 MHz |

Check these limits against the current Bluetooth RF PHY test specification before testing.

**Deviation may miss its limit on some chips.** It changes with the manufacturing process, and the chip has no pin to
adjust it. In simulation the modulation index is 0.49 at the slow, hot corner (SS, 50 °C) and 0.51 at the other three corners
(limits 0.45–0.55). Small differences between the DAC's resistors spread it by about 2.4 % from chip to chip (standard deviation in simulation).
A chip outside the limit can still pass T8.

**T11. Supply and temperature.** At 3.3 V, repeat T2, T3 and T5–T8 at −40, 25 and 50 °C. At 25 °C, also repeat them at
3.0, 3.15, 3.45 and 3.6 V. Wait until the chip's temperature is steady before each measurement.
*Pass:* T5, T6 and T8 pass at 3.3 V at all three temperatures. Record the other supply results as characterization.

The chip was not simulated above 50 °C, except for earlier runs at 85 and 125 °C on older layouts.

## 7. Samples and records

| Chips | Tests |
|---|---|
| All | T1–T3 |
| At least 5 | T4–T8 |
| At least 3 | T9–T11 |

The number of chips depends on the number delivered (**TBD**). For each test, save the chip number, date, board,
equipment, settings, supply voltages and currents, temperature, raw data and pass/fail result. Put the data in
`test/results/<chip>/<test>_<date>/` as CSV, plus the IQ files. Keep a summary table in `test/results/README.md`.

## 8. If a test fails

| What you see | Check first |
|---|---|
| `vdd` current too high (T2) | Turn the power off. Check for shorts, supply polarity, and inputs driven above `vdd` |
| `v_ctrl` far from 1.74 V (T3) | Meter input resistance and probe loading. Then compare with the other chips |
| No clock on `clk_fdbk` (T4, T5) | `clk` level and frequency, whether `reset_n` was low after power-up, and whether `clk_fdbk` was low as reset was released |
| `clk_fdbk` is not `clk` / 8 (T5) | Lock: wait longer, reset again, and change `clk` by ±10 kHz. Then run T9 |
| T9 works but T5 fails | The fault is probably in the prescaler or divider |
| T9 gives no frequency change | The fault is probably in the phase detector, charge pump, loop filter, regulator or VCO |
| PLL locked, but no carrier (T6) | The 1.5 V supply and its current, the matching network, and the cable and attenuator |
| A strong line at 1201 MHz, or the output does not follow the VCO (T6, T9) | The output stage is at its speed limit. Lower `clk` by 1 % and compare. Try more ground connections and a lower temperature |
| Output at other frequencies (T7) | Ground and `vdd` connections near the chip, the capacitors, and the length of the bond wires |
| Carrier present, but packets are not decoded (T8) | Noise on `vdd` (compare with a battery and a linear regulator) and phase noise. Then UART speed, idle level and the gaps between commands. Then use the SDR data to check the frequency error, deviation and bit rate |
| Wrong deviation (T10) | The result is probably process variation. Compare several chips |

## 9. Still to do

Done:

- [x] Packet sender (`test/send_packet.py`), tested in `--dry-run` mode against the UART protocol
- [x] SDR decoder (`test/sdr_decode.py`), tested on signals made with `model/ble_adv.py`: every packet length, carrier
  offsets up to ±150 kHz, drift, noise, wrong bits and pure noise
- [x] T10 advertising data, checked with `air_bits` on channels 37, 38 and 39

Team:

- [ ] Review this plan
- [ ] Design and review the test board, including the matching network and low-pass filter
- [ ] Assign test owners and dates, and check that the equipment is available
- [ ] Try `sdr_decode.py` on a real recording of a known BLE transmitter
- [ ] Update the expected values when the sign-off simulations finish

Organizers:

- [ ] Package, pin numbers, and the number of chips
