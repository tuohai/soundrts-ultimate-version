"""Procedural, original cinematic sound-effect generator for the five classic-RTS mods.

No proprietary samples are used.  Instead of bare square-wave / MIDI-style
oscillators, this generator builds layered, physically-inspired sound design
with:

* FFT-shaped broadband noise (band-pass / low-pass / resonant filtering),
* inharmonic metallic modal banks (clangs, blades, shields, machinery),
* formant-filtered growls and roars (Zerg / Orc / undead creatures),
* pitch-enveloped engine rotors, hydraulic servos, and turbine whine,
* reverberation convolution tails, subtle saturation and stereo-free room ambience,
* consonant-rich horn / chime fanfares instead of 8-bit note sequences.

All assets are deterministic (seeded by sound name) and written as 44.1 kHz
mono OGG Vorbis via soundfile; pygame-ce decodes OGG natively.

Usage:
    python tools/gen_classic_rts_sfx.py

Output: ``mods/<mod>/ui/effects/<name>.ogg`` (same keys as ``ui/style.txt``).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SR = 44100
MODS = ("starcraft1", "starcraft2", "warcraft1", "warcraft2", "warcraft3")


# ---------------------------------------------------------------------------
# Low-level DSP building blocks (pure numpy, no scipy needed)
# ---------------------------------------------------------------------------

def _rng(name: str):
    seed = int(hashlib.sha256(name.encode("utf-8")).hexdigest()[:8], 16)
    return np.random.default_rng(seed)


def _n(dur: float) -> int:
    return max(1, int(dur * SR))


def _t(dur: float) -> np.ndarray:
    return np.arange(_n(dur), dtype=np.float64) / SR


def _adsr(n: int, attack=0.004, decay=0.12, sustain=0.0, release=0.08):
    out = np.zeros(n, dtype=np.float64)
    a = min(n, max(1, int(attack * SR)))
    d = min(n - a, max(1, int(decay * SR)))
    r = min(n, max(1, int(release * SR)))
    out[:a] = np.linspace(0.0, 1.0, a) ** 0.7
    if d > 0:
        out[a:a + d] = 1.0 - (1.0 - sustain) * np.linspace(0.0, 1.0, d) ** 0.8
    out[a + d:] = sustain
    rs = max(0, n - r)
    out[rs:] *= np.linspace(1.0, 0.0, n - rs) ** 1.4
    return out


def _env(y: np.ndarray, attack=0.004, decay=0.12, sustain=0.0, release=0.08):
    return y * _adsr(len(y), attack, decay, sustain, release)


def _place(buf: np.ndarray, y, at=0.0):
    if np.isscalar(y):
        y = np.asarray([y], dtype=np.float64)
    i = int(at * SR)
    if i >= len(buf):
        return buf
    j = min(len(buf), i + len(y))
    buf[i:j] += y[:j - i]
    return buf


def _mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n, dtype=np.float64)
    for p in parts:
        out[:len(p)] += p
    return out


def _soft_clip(y: np.ndarray, drive=1.4):
    return np.tanh(y * drive) / np.tanh(drive)


def _normalize(y: np.ndarray, peak=0.78):
    m = float(np.max(np.abs(y)))
    if m > 1e-8:
        y = y * (peak / m)
    return np.clip(y, -0.96, 0.96)


def _fft_filter(x: np.ndarray, lo=None, hi=None, resonant=None, q=6.0):
    """Zero-phase FFT band-pass / low-pass / high-pass with optional resonance."""
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spec = np.fft.rfft(x)
    h = np.ones_like(freqs)
    if lo is not None:
        h *= 1.0 / np.sqrt(1.0 + (lo / np.maximum(freqs, 1.0)) ** 4)
    if hi is not None:
        h *= 1.0 / np.sqrt(1.0 + (freqs / max(hi, 1.0)) ** 4)
    if resonant is not None:
        # Smooth resonance bump around a center frequency.
        h *= 1.0 + q * np.exp(-0.5 * ((freqs - resonant) / max(resonant * 0.12, 25.0)) ** 2)
    return np.fft.irfft(spec * h, n=n)


def _noise(dur: float, lo=None, hi=None, resonant=None, q=6.0, rng=None):
    n = _n(dur)
    x = (rng or _rng("noise")).standard_normal(n)
    return _fft_filter(x, lo, hi, resonant, q)


def _sine(freq, dur, sweep=1.0, vib=0.0, vib_hz=5.5, phase=0.0):
    """Instantaneous-frequency sine with optional exponential glide / vibrato."""
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    if sweep != 1.0:
        f = freq * (sweep ** (t / max(dur, 1e-6)))
        ph = 2 * np.pi * np.cumsum(f) / SR + phase
    else:
        ph = 2 * np.pi * freq * t + phase
    if vib:
        ph += vib * np.sin(2 * np.pi * vib_hz * t)
    return np.sin(ph)


def _modes(freqs, amps, decays, dur, attack=0.002):
    """Sum of exponentially decaying resonant modes (metal, crystal, stone)."""
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    for f, a, d in zip(freqs, amps, decays):
        out += a * np.sin(2 * np.pi * f * t + 0.3 * f) * np.exp(-t / max(d, 0.005))
    if attack > 0:
        a_n = min(n, max(1, int(attack * SR)))
        out[:a_n] *= np.linspace(0.0, 1.0, a_n)
    return out


def _formant(dur, f0, f0_end, formants, rng=None, growl=0.25, breath=0.16):
    """Creature voice: pitched glottal source with buzzing sub-harmonics and formants."""
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = f0 * ((f0_end / max(f0, 1.0)) ** (t / max(dur, 1e-6)))
    f *= 1.0 + growl * np.sin(2 * np.pi * (14.0 + 6.0 * t / dur) * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    # Rich buzzy source: fundamental + sub + several harmonics with jitter.
    src = (0.7 * np.sin(ph) + 0.45 * np.sin(0.5 * ph)
           + 0.35 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph)
           + 0.14 * np.sin(5 * ph))
    src = _soft_clip(src, 1.8)
    breath_n = _noise(dur, lo=250, hi=4200, rng=rng)
    src = src + breath * breath_n
    out = np.zeros(n, dtype=np.float64)
    for fc, bw, amp in formants:
        # Resonant band around each formant, overlapping additively.
        out += amp * _fft_filter(src, lo=max(40, fc - bw), hi=fc + bw)
    return out


def _reverb(y: np.ndarray, dur=0.45, decay=0.09, rng=None, wet=0.22):
    """Short diffuse room/cavern tail via filtered exponentially decaying noise IR."""
    rng = rng or _rng("verb")
    n_ir = max(1, int(dur * SR))
    t = np.arange(n_ir, dtype=np.float64) / SR
    ir = rng.standard_normal(n_ir) * np.exp(-t / decay)
    ir = _fft_filter(ir, lo=120, hi=5200)
    ir /= (np.linalg.norm(ir) + 1e-9)
    n = len(y) + n_ir - 1
    nfft = 1 << (n - 1).bit_length()
    tail = np.fft.irfft(np.fft.rfft(y, nfft) * np.fft.rfft(ir, nfft), nfft)[:n]
    out = np.zeros(n, dtype=np.float64)
    out[:len(y)] += y
    out[:len(tail)] += wet * tail
    return out


def _rumble(dur, lo=35, hi=130, rng=None):
    return _noise(dur, lo=lo, hi=hi, rng=rng)


def _impact(dur=0.45, base=95, metal=0.4, rng=None):
    """Layered explosion/impact: sub-bass thump + body + debris noise + metal ring."""
    rng = rng or _rng("impact")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    sub = np.sin(2 * np.pi * np.cumsum(base * (0.35 + 1.6 * np.exp(-t / 0.07))) / SR)
    sub *= np.exp(-t / (dur * 0.35))
    body = _noise(dur, lo=55, hi=900, resonant=base * 4, q=3, rng=rng)
    body *= np.exp(-t / (dur * 0.38))
    crack = _noise(min(0.09, dur), lo=600, hi=6000, rng=rng)
    crack *= np.exp(-np.arange(len(crack)) / (0.012 * SR))
    y = 0.7 * sub + 0.55 * body + 0.35 * _place(np.zeros(n, dtype=np.float64), crack)
    if metal:
        y += metal * _modes(
            [base * k for k in (5.1, 7.8, 11.3, 15.7)],
            [0.16, 0.11, 0.07, 0.04], [0.18, 0.13, 0.09, 0.06], dur,
        )
    return _env(y, 0.002, dur * 0.25, 0.05, dur * 0.35)


def _clang(dur=0.35, base=420, bright=1.0, rng=None):
    """Metallic weapon clang: inharmonic modal bank + transient scrape."""
    rng = rng or _rng("clang")
    ratios = (1.0, 1.71, 2.46, 3.19, 4.37, 5.93)
    amps = (0.35, 0.28, 0.22, 0.15, 0.10, 0.06)
    decays = (dur * 0.55, dur * 0.42, dur * 0.32, dur * 0.24, dur * 0.16, dur * 0.11)
    y = _modes([base * r for r in ratios], amps, decays, dur)
    scrape = _noise(min(0.08, dur), lo=1400 * bright, hi=8500, rng=rng)
    scrape *= np.exp(-np.arange(len(scrape)) / (0.018 * SR))
    y += 0.28 * _place(np.zeros_like(y), scrape)
    return _env(y, 0.001, dur * 0.2, 0.03, dur * 0.3)


def _whoosh(dur=0.22, f_lo=250, f_hi=2600, rng=None):
    """ air-cut / blade-swing noise with sweeping resonant band."""
    rng = rng or _rng("whoosh")
    n = _n(dur)
    x = rng.standard_normal(n)
    # Time-varying band via overlapped short frames.
    out = np.zeros(n, dtype=np.float64)
    hop = 256
    win = 1024
    frame_win = np.hanning(win)
    for i in range(0, n, hop):
        p = i / max(n - 1, 1)
        fc = f_lo * ((f_hi / f_lo) ** p)
        seg = np.zeros(win)
        seg[:min(win, n - i)] = x[i:min(n, i + win)]
        out[i:min(n, i + win)] += _fft_filter(seg * frame_win, lo=fc * 0.65, hi=fc * 1.45)[:min(win, n - i)]
    return _env(out, dur * 0.25, dur * 0.35, 0.0, dur * 0.35)


def _horn(dur=0.7, base=146.8, dark=True):
    """Warm brass/war-horn swell: odd/even harmonics with slow attack and breath."""
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = base * (1.0 + 0.014 * (1.0 - np.exp(-t / 0.14)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    partials = (1, 2, 3, 4, 5, 6, 7) if dark else (1, 2, 3, 4, 5, 6, 8)
    amps = (0.42, 0.34, 0.26, 0.18, 0.12, 0.08, 0.05)
    y = np.zeros(n, dtype=np.float64)
    for k, a in zip(partials, amps):
        y += a * np.sin(k * ph + 0.2 * k)
    y = _soft_clip(y, 1.25)
    breath = _noise(dur, lo=300, hi=2600, rng=_rng("horn")) * 0.05
    return _env(y + breath, 0.09, dur * 0.25, 0.72, dur * 0.28)


def _chime(dur=1.0, root=523.25, dark=False):
    """Celestial / arcane chord with shimmering bell overtones."""
    ratios = (1.0, 1.5, 2.0, 2.5, 3.0) if not dark else (1.0, 1.19, 1.5, 2.0, 2.4)
    return _modes(
        [root * r for r in ratios],
        [0.28, 0.20, 0.16, 0.10, 0.07],
        [dur * 0.75, dur * 0.6, dur * 0.45, dur * 0.35, dur * 0.25],
        dur, attack=0.015,
    )


def _hydraulic(dur=0.3, base=180, rng=None):
    """Pneumatic/hydraulic servo: filtered steam hiss + low piston thud."""
    rng = rng or _rng("hydro")
    hiss = _noise(dur, lo=900, hi=4800, resonant=2200, q=2.5, rng=rng)
    hiss *= _adsr(len(hiss), 0.004, dur * 0.35, 0.35, dur * 0.3)
    piston = _sine(base, dur * 0.6, sweep=0.5) * np.exp(-np.arange(_n(dur * 0.6)) / (0.055 * SR))
    return _mix(0.45 * hiss, 0.65 * _place(np.zeros(_n(dur)), piston, 0.01))


def _laser(dur=0.24, f0=1800, f1=220, rng=None):
    """Tight sci-fi energy discharge: FM chirp + electric crackle."""
    rng = rng or _rng("laser")
    t = np.arange(_n(dur), dtype=np.float64) / SR
    f = f0 * ((f1 / f0) ** (t / dur))
    ph = 2 * np.pi * np.cumsum(f) / SR
    carrier = np.sin(ph + 2.2 * np.sin(0.5 * ph))
    crackle = _noise(dur, lo=1200, hi=7500, rng=rng) * np.exp(-t / (dur * 0.35))
    return _env(0.7 * carrier + 0.3 * crackle, 0.002, dur * 0.3, 0.1, dur * 0.35)


def _psi(dur=0.7, base=420, dark=False):
    """Ethereal psionic shimmer: detuned beating partials + filtered air."""
    t = np.arange(_n(dur), dtype=np.float64) / SR
    ratios = (1.0, 1.498, 2.003, 2.996, 4.01) if not dark else (1.0, 1.19, 1.73, 2.41, 3.12)
    y = np.zeros_like(t)
    for i, r in enumerate(ratios):
        y += (0.24 / (i + 1)) * np.sin(2 * np.pi * base * r * t + 0.7 * i)
    y *= 0.7 + 0.3 * np.sin(2 * np.pi * 4.5 * t)
    air = _noise(dur, lo=800, hi=5000, resonant=base * 3, q=3, rng=_rng("psi"))
    return _reverb(_env(y + 0.10 * air, 0.06, dur * 0.3, 0.45, dur * 0.35), 0.4, 0.12, wet=0.3)


def _fanfare(dur=0.8, notes=(196.0, 246.94, 293.66), dark=False):
    """Cinematic horn chord/swell rather than a sequence of beeps."""
    y = np.zeros(_n(dur), dtype=np.float64)
    for i, f in enumerate(notes):
        part = _horn(dur * (0.75 + 0.08 * i), f / 2 if dark else f, dark=dark)
        y = _place(y, part, i * 0.06)
    return _reverb(y, 0.5, 0.13, wet=0.25)


# ---------------------------------------------------------------------------
# Per-mod sound catalogs (same keys as the existing style.txt bindings)
# ---------------------------------------------------------------------------

def _catalog(era: str):
    s = {}
    rng = lambda k: _rng(era + ":" + k)

    if era == "starcraft1":
        # Terran: heavy servos, hydraulic pistons, turbine rumble, gunfire.
        s["sc1_terran_idle"] = lambda: _env(
            _mix(0.45 * _rumble(0.55, 40, 180, rng=rng("ti")),
                 0.25 * _sine(72, 0.55, sweep=0.85, vib=0.4),
                 0.12 * _noise(0.55, lo=400, hi=1800, resonant=620, q=3, rng=rng("ti2"))),
            0.08, 0.25, 0.4, 0.2)
        s["sc1_terran_select"] = lambda: _env(
            _mix(0.6 * _hydraulic(0.22, 190, rng=rng("ts")),
                 0.3 * _clang(0.18, 260, bright=0.8, rng=rng("ts2"))),
            0.002, 0.08, 0.15, 0.08)
        s["sc1_terran_attack"] = lambda: _normalize(_mix(
            _impact(0.22, 130, metal=0.3, rng=rng("ta")),
            _noise(0.16, lo=800, hi=6000, rng=rng("ta2")) * np.exp(-np.arange(_n(0.16)) / (0.025 * SR))))
        s["sc1_terran_die"] = lambda: _reverb(_impact(0.72, 70, metal=0.55, rng=rng("td")), 0.6, 0.16, wet=0.3)
        s["sc1_terran_build"] = lambda: _mix(
            _hydraulic(0.35, 150, rng=rng("tb")),
            _place(_hydraulic(0.28, 220, rng=rng("tb2")), 0.12),
            _clang(0.3, 310, bright=0.7, rng=rng("tb3")))
        # Protoss: crystalline resonances, warp harmonics, energy blade hum.
        s["sc1_protoss_idle"] = lambda: _psi(0.65, 330)
        s["sc1_protoss_select"] = lambda: _mix(_chime(0.35, 660), 0.2 * _psi(0.3, 880))
        s["sc1_protoss_attack"] = lambda: _mix(_laser(0.28, 1500, 350, rng=rng("pa")), _chime(0.28, 880))
        s["sc1_protoss_die"] = lambda: _reverb(_mix(
            _chime(0.7, 440, dark=True),
            _noise(0.7, lo=400, hi=4000, rng=rng("pd")) * np.exp(-np.arange(_n(0.7)) / (0.25 * SR))),
            0.6, 0.18, wet=0.35)
        s["sc1_protoss_build"] = lambda: _mix(_psi(0.55, 520), _chime(0.5, 784))
        # Zerg: guttural formant growls, wet chitin snaps, fleshy impacts.
        z_formants = [(520, 220, 0.55), (1150, 300, 0.35), (2400, 450, 0.18)]
        s["sc1_zerg_idle"] = lambda: _env(_formant(0.6, 95, 72, z_formants, rng=rng("zi")), 0.08, 0.25, 0.35, 0.2)
        s["sc1_zerg_select"] = lambda: _env(_formant(0.28, 140, 105, z_formants, rng=rng("zs")), 0.015, 0.1, 0.2, 0.1)
        s["sc1_zerg_attack"] = lambda: _mix(
            _env(_formant(0.3, 175, 90, z_formants, rng=rng("za"), growl=0.4), 0.01, 0.1, 0.1, 0.12),
            _noise(0.16, lo=500, hi=3500, rng=rng("za2")) * np.exp(-np.arange(_n(0.16)) / (0.03 * SR)))
        s["sc1_zerg_die"] = lambda: _env(_formant(0.55, 180, 48, z_formants, rng=rng("zd"), growl=0.5, breath=0.3),
                                         0.01, 0.2, 0.1, 0.25)
        s["sc1_zerg_build"] = lambda: _mix(
            _env(_formant(0.5, 110, 85, z_formants, rng=rng("zb")), 0.05, 0.2, 0.3, 0.15),
            _noise(0.35, lo=180, hi=1400, resonant=420, q=3, rng=rng("zb2")) * np.exp(-np.arange(_n(0.35)) / (0.12 * SR)))
        s["sc1_laser"] = lambda: _laser(0.22, 2100, 260, rng=rng("las"))
        s["sc1_explosion"] = lambda: _reverb(_impact(0.85, 62, metal=0.35, rng=rng("ex")), 0.8, 0.22, wet=0.3)
        s["sc1_alert"] = lambda: _fanfare(0.7, (196.0, 233.08), dark=True)
        s["sc1_complete"] = lambda: _reverb(_mix(_horn(0.9, 196.0, dark=False),
                                                 _place(_horn(0.75, 293.66, dark=False), 0.12),
                                                 _chime(1.0, 587.33)), 0.7, 0.2, wet=0.3)
        s["sc1_mineral"] = lambda: _mix(
            _clang(0.24, 720, bright=1.2, rng=rng("mn")),
            _noise(0.18, lo=1800, hi=7000, rng=rng("mn2")) * np.exp(-np.arange(_n(0.18)) / (0.04 * SR)))
        s["sc1_gas"] = lambda: _env(_noise(0.38, lo=350, hi=2800, resonant=900, q=3, rng=rng("gas")),
                                    0.04, 0.2, 0.3, 0.12)
        s["sc1_psi"] = lambda: _psi(1.1, 260)
        s["sc1_creep"] = lambda: _env(_formant(1.0, 75, 55, z_formants, rng=rng("cr"), growl=0.3, breath=0.35),
                                      0.12, 0.4, 0.35, 0.3)

    elif era == "starcraft2":
        # SC2: crisp cinematic gunfire, artillery, thick alien biology, warp.
        s["sc2_rifle"] = lambda: _normalize(_mix(
            _impact(0.14, 180, metal=0.15, rng=rng("rif")),
            _noise(0.12, lo=1400, hi=9000, rng=rng("rif2")) * np.exp(-np.arange(_n(0.12)) / (0.018 * SR))))
        s["sc2_cannon"] = lambda: _reverb(_impact(0.55, 85, metal=0.4, rng=rng("can")), 0.5, 0.15, wet=0.25)
        s["sc2_warp"] = lambda: _mix(_psi(0.65, 480), _chime(0.6, 784))
        s["sc2_psi_storm"] = lambda: _reverb(_mix(
            _noise(1.0, lo=500, hi=6000, resonant=1600, q=4, rng=rng("ps")),
            _psi(0.9, 310, dark=True)), 0.8, 0.22, wet=0.35)
        s["sc2_zealot"] = lambda: _mix(_whoosh(0.3, 400, 3200, rng=rng("ze")), _clang(0.32, 540, bright=1.2, rng=rng("ze2")))
        z_form = [(480, 220, 0.55), (1300, 320, 0.3), (2700, 500, 0.16)]
        s["sc2_zergling"] = lambda: _env(_formant(0.24, 210, 130, z_form, rng=rng("zl"), growl=0.45), 0.01, 0.08, 0.1, 0.1)
        s["sc2_roach"] = lambda: _env(_formant(0.42, 105, 70, z_form, rng=rng("ro"), breath=0.3), 0.02, 0.15, 0.35, 0.15)
        s["sc2_hydralisk"] = lambda: _mix(
            _env(_formant(0.3, 190, 120, z_form, rng=rng("hy"), growl=0.4), 0.008, 0.1, 0.1, 0.12),
            _whoosh(0.22, 800, 4500, rng=rng("hy2")))
        s["sc2_mutalisk"] = lambda: _env(_formant(0.4, 260, 170, z_form, rng=rng("mu"), growl=0.5), 0.01, 0.14, 0.2, 0.16)
        s["sc2_ultralisk"] = lambda: _reverb(_mix(
            _impact(0.55, 55, metal=0.2, rng=rng("ul")),
            _formant(0.55, 85, 50, z_form, rng=rng("ul2"), growl=0.5)), 0.5, 0.14, wet=0.25)
        s["sc2_medivac"] = lambda: _env(
            _mix(0.4 * _sine(210, 0.5, sweep=1.25), 0.3 * _noise(0.5, lo=200, hi=1600, resonant=700, q=3, rng=rng("me"))),
            0.05, 0.2, 0.4, 0.15)
        s["sc2_tank"] = lambda: _reverb(_impact(0.7, 58, metal=0.5, rng=rng("tk")), 0.6, 0.18, wet=0.3)
        s["sc2_select"] = lambda: _mix(_hydraulic(0.14, 240, rng=rng("sel")), 0.3 * _chime(0.14, 880))
        s["sc2_die"] = lambda: _reverb(_impact(0.65, 75, metal=0.4, rng=rng("die")), 0.5, 0.16, wet=0.3)
        s["sc2_complete"] = lambda: _reverb(_mix(_horn(0.9, 174.61, dark=False),
                                                 _place(_horn(0.8, 261.63, dark=False), 0.1),
                                                 _chime(1.0, 698.46)), 0.7, 0.2, wet=0.3)
        s["sc2_alert"] = lambda: _fanfare(0.65, (164.81, 207.65), dark=True)
        s["sc2_mineral"] = lambda: _mix(_clang(0.26, 860, bright=1.2, rng=rng("mn")),
                                        _noise(0.2, lo=2200, hi=8000, rng=rng("mn2")) * np.exp(-np.arange(_n(0.2)) / (0.04 * SR)))
        s["sc2_gas"] = lambda: _env(_noise(0.36, lo=400, hi=3200, resonant=1100, q=3, rng=rng("gas")),
                                    0.04, 0.2, 0.3, 0.12)
        s["sc2_larva"] = lambda: _env(_formant(0.55, 90, 62, z_form, rng=rng("la"), breath=0.3), 0.08, 0.25, 0.3, 0.18)

    elif era == "warcraft1":
        # Warcraft 1: period-appropriate dark fantasy — steel, wood, leather,
        # bowstrings, war horns. Warm sampled-instrument feel, zero square waves.
        s["wc1_peasant"] = lambda: _env(_formant(0.26, 135, 115, [(480, 200, 0.5), (1200, 280, 0.28)], rng=rng("pe")),
                                        0.015, 0.1, 0.2, 0.1)
        s["wc1_footman"] = lambda: _mix(_clang(0.3, 340, bright=0.9, rng=rng("ft")), 0.3 * _whoosh(0.2, 300, 2200, rng=rng("ft2")))
        s["wc1_archer"] = lambda: _mix(
            _env(_sine(210, 0.12, sweep=0.7) + 0.4 * _noise(0.12, lo=700, hi=3500, rng=rng("ar")),
                 0.002, 0.07, 0.0, 0.05),
            _whoosh(0.18, 600, 3600, rng=rng("ar2")))
        s["wc1_knight"] = lambda: _mix(_clang(0.45, 260, bright=0.8, rng=rng("kn")),
                                       0.4 * _rumble(0.45, 50, 220, rng=rng("kn2")))
        s["wc1_attack"] = lambda: _mix(_whoosh(0.18, 350, 3000, rng=rng("at")), _clang(0.24, 420, bright=1.0, rng=rng("at2")))
        s["wc1_bow"] = lambda: _env(
            _mix(_sine(180, 0.14, sweep=0.55),
                 _noise(0.14, lo=900, hi=5500, rng=rng("bw")) * np.exp(-np.arange(_n(0.14)) / (0.025 * SR))),
            0.001, 0.09, 0.0, 0.05)
        s["wc1_die"] = lambda: _env(
            _formant(0.45, 160, 55, [(430, 180, 0.5), (1050, 250, 0.25)], rng=rng("di"), growl=0.35, breath=0.2),
            0.01, 0.18, 0.1, 0.2)
        s["wc1_build"] = lambda: _mix(
            _impact(0.18, 110, metal=0.1, rng=rng("bd")),
            _place(_impact(0.18, 125, metal=0.1, rng=rng("bd2")), 0.14),
            _noise(0.16, lo=250, hi=1400, rng=rng("bd3")) * np.exp(-np.arange(_n(0.16)) / (0.05 * SR)))
        s["wc1_select"] = lambda: _mix(_clang(0.22, 480, bright=0.9, rng=rng("sel")), 0.2 * _horn(0.22, 196))
        s["wc1_complete"] = lambda: _reverb(_fanfare(0.95, (146.83, 220.0, 293.66), dark=False), 0.7, 0.2, wet=0.3)
        s["wc1_alert"] = lambda: _horn(0.7, 130.81, dark=True)
        s["wc1_gold"] = lambda: _mix(_modes([1380, 2110, 3180, 4700], [0.35, 0.22, 0.14, 0.08],
                                            [0.12, 0.09, 0.06, 0.04], 0.3),
                                     _noise(0.12, lo=2500, hi=9000, rng=rng("gd")) * np.exp(-np.arange(_n(0.12)) / (0.02 * SR)))
        s["wc1_wood"] = lambda: _env(_mix(_noise(0.18, lo=120, hi=1600, resonant=380, q=3, rng=rng("wd")),
                                          0.3 * _sine(160, 0.12, sweep=0.45)),
                                     0.002, 0.1, 0.0, 0.06)
        s["wc1_spell"] = lambda: _reverb(_mix(_psi(0.55, 380, dark=True), _chime(0.45, 520, dark=True)), 0.5, 0.15, wet=0.3)

    elif era == "warcraft2":
        # Warcraft 2: weighty medieval steel, siege, naval creaks, elemental magic.
        s["wc2_sword"] = lambda: _mix(_whoosh(0.2, 500, 3800, rng=rng("sw")), _clang(0.4, 520, bright=1.1, rng=rng("sw2")))
        s["wc2_axe"] = lambda: _mix(_whoosh(0.22, 250, 2200, rng=rng("ax")), _clang(0.38, 290, bright=0.8, rng=rng("ax2")))
        s["wc2_bow"] = lambda: _mix(_sine(190, 0.14, sweep=0.5),
                                    _noise(0.16, lo=1000, hi=6500, rng=rng("bw")) * np.exp(-np.arange(_n(0.16)) / (0.025 * SR)))
        s["wc2_fireball"] = lambda: _reverb(_mix(
            _rumble(0.65, 45, 320, rng=rng("fb")),
            _noise(0.65, lo=200, hi=3400, resonant=480, q=2, rng=rng("fb2")),
            _impact(0.4, 80, metal=0.15, rng=rng("fb3"))), 0.6, 0.18, wet=0.3)
        s["wc2_lightning"] = lambda: _mix(
            _noise(0.4, lo=900, hi=10000, rng=rng("lt")) * np.exp(-np.arange(_n(0.4)) / (0.09 * SR)),
            _impact(0.45, 95, metal=0.6, rng=rng("lt2")))
        s["wc2_die"] = lambda: _env(_formant(0.5, 155, 52, [(410, 180, 0.5), (980, 260, 0.25)], rng=rng("di"), growl=0.35),
                                    0.01, 0.2, 0.1, 0.22)
        s["wc2_build"] = lambda: _mix(
            _impact(0.22, 100, metal=0.15, rng=rng("bd")),
            _place(_impact(0.22, 115, metal=0.15, rng=rng("bd2")), 0.16),
            _clang(0.3, 350, bright=0.7, rng=rng("bd3")))
        s["wc2_select"] = lambda: _mix(_clang(0.25, 430, bright=0.9, rng=rng("sel")), 0.25 * _horn(0.25, 174.61))
        s["wc2_complete"] = lambda: _reverb(_fanfare(1.0, (146.83, 220.0, 293.66), dark=False), 0.7, 0.2, wet=0.3)
        s["wc2_alert"] = lambda: _horn(0.75, 123.47, dark=True)
        s["wc2_gold"] = lambda: _mix(_modes([1420, 2180, 3300, 4900], [0.35, 0.22, 0.14, 0.08],
                                            [0.12, 0.09, 0.06, 0.04], 0.3),
                                     _noise(0.12, lo=2500, hi=9000, rng=rng("gd")) * np.exp(-np.arange(_n(0.12)) / (0.02 * SR)))
        s["wc2_wood"] = lambda: _env(_mix(_noise(0.2, lo=110, hi=1500, resonant=340, q=3, rng=rng("wd")),
                                          0.3 * _sine(150, 0.13, sweep=0.45)),
                                     0.002, 0.12, 0.0, 0.06)
        s["wc2_oil"] = lambda: _env(_noise(0.35, lo=180, hi=1800, resonant=520, q=3, rng=rng("oil")),
                                    0.04, 0.2, 0.3, 0.1)
        s["wc2_ship"] = lambda: _env(
            _mix(0.6 * _rumble(0.75, 40, 260, rng=rng("sh")),
                 0.25 * _noise(0.75, lo=200, hi=1400, resonant=310, q=4, rng=rng("sh2")),
                 0.2 * _modes([130, 175, 240], [0.3, 0.2, 0.12], [0.5, 0.4, 0.3], 0.75)),
            0.1, 0.3, 0.5, 0.25)

    elif era == "warcraft3":
        # Warcraft 3: dark orchestral fantasy — blades, frost, holy light, necromancy.
        s["wc3_blade"] = lambda: _mix(_whoosh(0.22, 550, 4200, rng=rng("bl")), _clang(0.36, 580, bright=1.15, rng=rng("bl2")))
        s["wc3_bow"] = lambda: _env(_sine(195, 0.14, sweep=0.55)
                                    + _noise(0.14, lo=1100, hi=7000, rng=rng("bw")) * np.exp(-np.arange(_n(0.14)) / (0.022 * SR)),
                                    0.001, 0.09, 0.0, 0.05)
        s["wc3_holy_light"] = lambda: _reverb(_mix(_chime(0.85, 659.25), _chime(0.7, 987.77),
                                                   _psi(0.7, 523.25)), 0.7, 0.2, wet=0.35)
        s["wc3_frost_bolt"] = lambda: _reverb(_mix(
            _modes([2400, 3180, 4400, 6100], [0.2, 0.16, 0.11, 0.07], [0.28, 0.22, 0.16, 0.11], 0.55),
            _noise(0.55, lo=1200, hi=9000, resonant=3400, q=4, rng=rng("fr")),
            _whoosh(0.4, 900, 5000, rng=rng("fr2"))), 0.6, 0.18, wet=0.3)
        s["wc3_fireball"] = lambda: _reverb(_mix(
            _rumble(0.7, 40, 300, rng=rng("fb")),
            _noise(0.7, lo=180, hi=3200, resonant=420, q=2, rng=rng("fb2")),
            _impact(0.45, 75, metal=0.2, rng=rng("fb3"))), 0.65, 0.2, wet=0.3)
        s["wc3_coil"] = lambda: _reverb(_mix(
            _formant(0.6, 110, 55, [(350, 160, 0.5), (920, 240, 0.28)], rng=rng("co"), growl=0.4, breath=0.3),
            _chime(0.55, 311.13, dark=True)), 0.6, 0.18, wet=0.35)
        s["wc3_level_up"] = lambda: _reverb(_mix(
            _fanfare(1.1, (146.83, 220.0, 293.66), dark=False),
            _place(_chime(1.0, 587.33), 0.2), _place(_chime(0.9, 880.0), 0.35)), 0.8, 0.22, wet=0.3)
        s["wc3_die"] = lambda: _env(
            _formant(0.6, 150, 45, [(390, 170, 0.5), (940, 240, 0.25)], rng=rng("di"), growl=0.4, breath=0.25),
            0.01, 0.22, 0.1, 0.28)
        s["wc3_build"] = lambda: _mix(
            _impact(0.22, 100, metal=0.2, rng=rng("bd")),
            _place(_impact(0.22, 115, metal=0.15, rng=rng("bd2")), 0.15),
            _clang(0.3, 380, bright=0.8, rng=rng("bd3")))
        s["wc3_select"] = lambda: _mix(_clang(0.28, 500, bright=1.0, rng=rng("sel")), 0.25 * _horn(0.28, 196.0))
        s["wc3_complete"] = lambda: _reverb(_fanfare(1.0, (146.83, 220.0, 293.66), dark=False), 0.75, 0.22, wet=0.3)
        s["wc3_alert"] = lambda: _horn(0.8, 116.54, dark=True)
        s["wc3_gold"] = lambda: _mix(_modes([1460, 2240, 3400, 5000], [0.35, 0.22, 0.14, 0.08],
                                            [0.12, 0.09, 0.06, 0.04], 0.3),
                                     _noise(0.12, lo=2500, hi=9000, rng=rng("gd")) * np.exp(-np.arange(_n(0.12)) / (0.02 * SR)))
        s["wc3_lumber"] = lambda: _env(_mix(_noise(0.2, lo=110, hi=1600, resonant=350, q=3, rng=rng("wd")),
                                            0.3 * _sine(155, 0.13, sweep=0.45)),
                                       0.002, 0.12, 0.0, 0.06)
        s["wc3_upkeep"] = lambda: _horn(0.55, 98.0, dark=True)
    else:
        raise ValueError(era)
    return s


def main():
    total = 0
    for mod in MODS:
        out = ROOT / "mods" / mod / "ui" / "effects"
        catalog = _catalog(mod)
        for key, fn in catalog.items():
            y = _normalize(fn())
            sf.write(str(out / (key + ".ogg")), y.astype(np.float32), SR, format="OGG", subtype="VORBIS")
            total += 1
        print("%-12s %3d sounds -> %s" % (mod, len(catalog), out))
    print("generated %d original cinematic sound effects" % total)


if __name__ == "__main__":
    main()
