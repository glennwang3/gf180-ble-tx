# E03 test plan

BLE 4.0 transmitter, SSCS Chipathon 2026, team E03 (Brown University Group 3), GF180MCU (gf180mcuD).

**Status: draft.** Items marked **TBD** need information from the organizers or the team.

The expected values come from simulations, some of them on earlier layouts. Most RF runs are only 15–30 ns long, and the
settled PLL lock has not been simulated. Use them as estimates, not guaranteed limits. Details are in
[`build/README.md`](../build/README.md).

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
| `v_ctrl` | analog | Monitor for the internal tuning voltage `VTUNE`, through 100 kΩ. **This is not the PLL's loop voltage.** Its pad (N06) is connected by a strap drawn by hand during integration |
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
| Attenuators | 10, 20 and 30 dB, rated for 2.4 GHz |
| Temperature chamber | −40 to +50 °C |

## 4. Test board

A test board has not been designed yet. It needs:

- **3.3 V for `vdd`:** a low-noise supply, a jumper for measuring current, and 0.1 µF + 10 µF close to the pin.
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
  `reset_n` after at least 1 ms.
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
*Expected:* 1.20 V (1.195–1.214 V in simulation). A 10 MΩ meter reads about 1 % low because of the 100 kΩ resistor, so
the reading should be about 1.19 V.
*Pass:* 1.10–1.30 V, steady to 10 mV. The limits are wide because of chip-to-chip variation.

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

*Expected:* lock in less than 1 ms. This is an estimate from shorter simulations.
*Pass:* `clk_fdbk` equals `clk` / 8 within 10 Hz, averaged over 1 s, at every step, with no missing pulses in the last
1 ms of each 5 ms capture. Record the actual lock time.

### Level 3: carrier

**T6. Carrier.** Connect `ANT` to the spectrum analyzer through a 20 dB attenuator. Set the 1.5 V current limit to
20 mA. Follow the power-on order in section 5, use normal mode, and wait 5 ms after reset. Do not send data. Correct all
power readings for the attenuator, cable, matching network and filter.

Measure:

- the carrier frequency and power, and the 1.5 V and 3.3 V currents
- the second and third harmonics (4804 and 7206 MHz), with and without the filter
- the **half-carrier line at 1201 MHz**
- the 1 MHz reference spurs, and phase noise at 1 MHz offset

*Expected:*

| | Simulated |
|---|---|
| Carrier power (100 Ω load, before matching and filtering) | about −2 to +2 dBm |
| 1.5 V supply current | about 4–13 mA |
| Second / third harmonic, without a filter | about −25 / −29 dBc |
| Half-carrier line | −26 dBc typical (about −14 dBc at the slow corner) |

*Pass:* the carrier is at 300.25 × `clk` within 1 kHz, at −10 dBm or more, and is the strongest line. Harmonics and the
half-carrier line meet the local limits with the filter fitted.

**T7. Startup.** Some simulations of earlier layouts showed the output stage oscillating when the VCO was not running.
Use the fastest zero-span and max-hold sweeps from 10 MHz to 3 GHz. Record the output:

1. during power-up, 20 times, with `vdd` ramps of 1 ms and 100 ms
2. while `reset_n` is low
3. for 5 ms after reset is released

*Pass:* the carrier settles at 2402 MHz after every power-up. Record any other signal: its frequency, level and
duration. **Any unwanted line that remains 5 ms after reset is a failure.**

### Level 4: data

**T8. Packets.** Run this from the repository root. It sends a BLE advertising packet named "GF180-BLE":

```python
import sys, time, serial
sys.path.insert(0, "model")
from ble_adv import adv_nonconn_pdu, complete_local_name

PORT = "COM5"                    # the USB-serial adapter wired to the chip's Tx pin
pdu = adv_nonconn_pdu(bytes.fromhex("C0FFEE000001"),
                      bytes([2, 1, 6]) + complete_local_name("GF180-BLE"))
with serial.Serial(PORT, 1_000_000) as s:
    for _ in range(1000):
        for burst in (bytes([0x00]) + pdu,   # write the packet, starting at address 0
                      bytes([0x40 | 37]),    # channel 37
                      bytes([0x81])):        # send
            s.write(burst)
            s.flush()
            time.sleep(0.002)                # at least 20 us of idle line between commands
        time.sleep(0.1)
```

1. Record the packets with the SDR through an attenuator. Find each preamble, recover the bits, and pass the 240 bits of
   this packet to `decode(bits, 37)` from [`model/ble_adv.py`](../model/ble_adv.py). It checks the CRC and returns the
   packet to compare with `pdu`.
2. Receive the same packets with the BLE sniffer by cable, through enough attenuation to protect it.
3. Receive them with a phone in a shielded box. "GF180-BLE" should appear in the scanner app.
4. Repeat steps 1 and 2 with packets with 0 and 31 bytes of advertising data.

*Pass:* at least 99 % of 1000 packets recorded by the SDR at a strong signal level have the right contents and CRC, for
each packet length. The sniffer decodes the packet, and the phone lists "GF180-BLE".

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
data, so choose payloads that give these patterns **after** whitening. Check them first with `air_bits(pdu, 37)` from
`model/ble_adv.py`. Measure at least 100 packets of each at 3.3 V and 25 °C.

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
adjust it. In simulations of an earlier layout, the modulation index was 0.49 at the typical corner (within the 0.45–0.55
limit), 0.67 at the fast, cold corner and 0.36 at the slow, hot corner (SS, 85 °C). Those runs were not at channel 37.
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
| `v_ctrl` far from 1.20 V (T3) | Meter input resistance and probe loading. Then compare with the other chips |
| No clock on `clk_fdbk` (T4, T5) | `clk` level and frequency, whether `reset_n` was low after power-up, and whether `clk_fdbk` was low as reset was released |
| `clk_fdbk` is not `clk` / 8 (T5) | Lock: wait longer, reset again, and change `clk` by ±10 kHz. Then run T9 |
| T9 works but T5 fails | The fault is probably in the prescaler or divider |
| T9 gives no frequency change | The fault is probably in the phase detector, charge pump, loop filter, regulator or VCO |
| PLL locked, but no carrier (T6) | The 1.5 V supply and its current, the matching network, and the cable and attenuator |
| A strong line at 1201 MHz, or the output does not follow the VCO (T6, T9) | The output stage is at its speed limit. Lower `clk` by 1 % and compare. Try more ground connections and a lower temperature |
| Output at other frequencies (T7) | Ground and `vdd` connections near the chip, the capacitors, and the length of the bond wires |
| Carrier present, but packets are not decoded (T8) | UART speed, idle level and the gaps between commands. Then use the SDR data to check the frequency error, deviation and bit rate |
| Wrong deviation (T10) | The result is probably process variation. Compare several chips |

## 9. Still to do

- [ ] Package, pin numbers, and the number of chips (organizers)
- [ ] Design and review the test board, including the matching network and low-pass filter
- [ ] Assign test owners and dates, and check that the equipment is available
- [ ] Write the SDR demodulation script and try it on a signal generated from `model/ble_adv.py`
- [ ] Find the T10 payloads and check them with `air_bits`
- [ ] Update the expected values when the sign-off simulations finish
