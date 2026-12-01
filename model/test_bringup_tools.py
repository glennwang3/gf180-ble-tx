"""Tests of the bench tools in test/ (send_packet.py, sdr_decode.py, t10_payloads.py) against the golden model."""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test"))

from ble_adv import air_bits, frequency_trajectory  # noqa: E402
from sdr_decode import find_packets, main as sdr_main  # noqa: E402
from send_packet import bursts, main as send_main, make_pdu  # noqa: E402
from t10_payloads import check, pattern_data  # noqa: E402

SPS = 8
RATE = SPS * 1e6


def iq_packet(pdu, rng, offset=0.0, deviation=250e3, drift=0.0, snr_db=20.0, lead=700, tail=900, channel=37):
    """one GFSK packet between stretches of noise, as an SDR would record it"""
    f = frequency_trajectory(air_bits(pdu, channel), SPS, deviation) + offset + np.linspace(0, drift, len(air_bits(pdu, channel)) * SPS)
    x = np.exp(1j * (2 * np.pi * np.cumsum(f) / RATE + rng.uniform(0, 2 * np.pi)))
    x = np.concatenate([np.zeros(lead), x, np.zeros(tail)])
    noise = 10 ** (-snr_db / 20) / np.sqrt(2)
    return x + noise * (rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x)))


@pytest.mark.parametrize("pattern", ["11110000", "10101010"])
@pytest.mark.parametrize("channel", [37, 38, 39])
def test_t10_pattern_is_on_air_after_whitening(pattern, channel):
    assert len(pattern_data(pattern, channel)) == 31
    assert check(pattern, channel)


def test_send_packet_bursts_match_the_uart_protocol():
    pdu = make_pdu(name="GF180-BLE")
    b = bursts(pdu, 37)
    assert b == [b"\x00" + pdu, bytes([0x40 | 37]), b"\x81"]
    assert pdu[1] == len(pdu) - 2
    assert make_pdu(data=b"")[1] == 6
    with pytest.raises(ValueError):
        make_pdu(data=bytes(32))
    assert send_main(["--dry-run", "--pattern", "10101010"]) == 0


@pytest.mark.parametrize("length", [0, 14, 31])
def test_decoder_finds_packets_of_every_length(length):
    rng = np.random.default_rng(length)
    pdu = make_pdu(data=bytes(rng.integers(0, 256, length, dtype=np.uint8)))
    p = find_packets(iq_packet(pdu, rng), RATE)
    assert [q["pdu"] for q in p if q["crc_ok"]] == [pdu]


def test_decoder_handles_carrier_offset_drift_and_noise():
    rng = np.random.default_rng(1)
    pdu = make_pdu()
    x = np.concatenate([iq_packet(pdu, rng, offset=f, drift=20e3, snr_db=14.0) for f in (-150e3, -40e3, 0.0, 90e3, 150e3)])
    p = find_packets(x, RATE)
    assert len(p) == 5 and all(q["crc_ok"] and q["pdu"] == pdu for q in p)
    assert all(abs(q["offset_hz"] - f) < 25e3 for q, f in zip(p, (-150e3, -40e3, 0.0, 90e3, 150e3)))


def test_decoder_with_a_tuned_away_recording():
    rng = np.random.default_rng(2)
    pdu = make_pdu()
    p = find_packets(iq_packet(pdu, rng, offset=1.0e6), RATE, offset=1.0e6)
    assert len(p) == 1 and p[0]["crc_ok"] and abs(p[0]["offset_hz"] - 1.0e6) < 20e3


@pytest.mark.parametrize("deviation", [225e3, 250e3, 275e3])
def test_decoder_measures_the_deviation(deviation):
    rng = np.random.default_rng(3)
    p = find_packets(iq_packet(make_pdu(pattern="11110000"), rng, deviation=deviation, snr_db=30.0), RATE)
    assert len(p) == 1 and p[0]["crc_ok"]
    assert abs(p[0]["dev_run_hz"] / deviation - 1) < 0.05
    assert p[0]["dev_alt_hz"] < p[0]["dev_run_hz"]


def test_decoder_reports_a_corrupted_packet_as_wrong():
    rng = np.random.default_rng(4)
    bits = air_bits(make_pdu(), 37)
    bits[120] ^= 1                                                  # one wrong bit in the payload
    f = frequency_trajectory(bits, SPS)
    x = np.concatenate([np.zeros(500), np.exp(2j * np.pi * np.cumsum(f) / RATE), np.zeros(500)])
    x = x + 0.02 * (rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x)))
    p = find_packets(x, RATE)
    assert len(p) == 1 and not p[0]["crc_ok"]


def test_decoder_finds_nothing_in_noise():
    rng = np.random.default_rng(5)
    x = rng.standard_normal(200_000) + 1j * rng.standard_normal(200_000)
    assert [q for q in find_packets(x, RATE) if q["crc_ok"]] == []


def test_command_line_reads_files_and_sets_the_exit_code(tmp_path):
    rng = np.random.default_rng(6)
    pdu = make_pdu()
    x = iq_packet(pdu, rng, snr_db=25.0)
    cf32 = tmp_path / "a.cf32"
    x.astype(np.complex64).tofile(cf32)
    assert sdr_main([str(cf32), "--rate", "8e6", "--pdu", pdu.hex()]) == 0
    assert sdr_main([str(cf32), "--rate", "8e6", "--pdu", make_pdu(name="OTHER").hex()]) == 1
    cs16 = tmp_path / "a.cs16"
    (np.stack([x.real, x.imag], axis=1).ravel() * 8000).astype(np.int16).tofile(cs16)
    assert sdr_main([str(cs16), "--rate", "8e6", "--format", "cs16"]) == 0
    with pytest.raises(ValueError):
        find_packets(x, 2e6)
