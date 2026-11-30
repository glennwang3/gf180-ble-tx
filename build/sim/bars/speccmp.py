# output spectrum against 2 x CORE_CLK (both from long FFT / phase fits over the last 14 ns), and the next-strongest lines
import sys
import numpy as np
sys.path.insert(0, "/foss/designs/pll_compact/sim")
from rawread import read_raw
def phase_f(x, dt, lo, hi):
    X = np.fft.fft(x - x.mean()); f = np.fft.fftfreq(len(x), dt); X[(f < lo) | (f > hi)] = 0
    z = np.fft.ifft(X); m = slice(len(z) // 6, -len(z) // 6); ph = np.unwrap(np.angle(z[m]))
    return np.polyfit(np.arange(len(ph)) * dt, ph, 1)[0] / 2 / np.pi
for run in sys.argv[1:]:
    r = read_raw(run + "/wave.raw"); w = r[0] if isinstance(r, tuple) else r
    t = np.real(w["time"]); V = lambda n: np.real(w[n]); dt = 5e-12
    tg = np.arange(t[-1] - 14e-9, t[-1], dt); G = lambda n: np.interp(tg, t, V(n))
    cc = G("v(core_clk)") - G("v(gpre)"); out = G("v(out)")
    fc = 2 * phase_f(cc, dt, 0.6e9, 1.7e9); fo = phase_f(out, dt, 1.2e9, 3.4e9)
    h = np.hanning(len(tg)); S = np.abs(np.fft.rfft((out - out.mean()) * h, 1 << 17)) * 2 / h.sum(); f = np.fft.rfftfreq(1 << 17, dt) / 1e9
    main = S[(f > fc / 1e9 - 0.15) & (f < fc / 1e9 + 0.15)].max()
    T = S.copy()
    for k in (1, 2, 3, 4, 5): T[np.abs(f - k * fc / 1e9) < 0.2] = 0          # carrier and harmonics
    T[f < 0.15] = 0; i = int(T.argmax())
    print(f"{run}: 2 x CORE_CLK {fc / 1e9:.4f} GHz, output {fo / 1e9:.4f} GHz (difference {(fo - fc) / 1e6:+.1f} MHz), carrier {main * 1e3:.0f} mV; "
          f"strongest other line {T[i] * 1e3:.1f} mV at {f[i]:.2f} GHz ({20 * np.log10(T[i] / main):.0f} dB)")
