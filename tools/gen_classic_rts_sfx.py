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



def _saw(freq, dur, sweep=1.0, vib=0.0):
    """Band-limited-ish sawtooth with exponential glide (servo / rotor source)."""
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    if sweep != 1.0:
        f = freq * (sweep ** (t / max(dur, 1e-6)))
    else:
        f = np.full(n, float(freq))
    if vib:
        f = f * (1.0 + vib * np.sin(2 * np.pi * 11.0 * t))
    cycles = np.cumsum(f) / SR
    y = 2.0 * (cycles - np.floor(cycles)) - 1.0
    return _fft_filter(y, hi=6500)


def _servo(dur, f0, f1, rng=None, grind=0.25):
    """Cold mechanical servo sweep: distorted saw + resonant grinding noise."""
    rng = rng or _rng("servo")
    sweep = f1 / max(f0, 1.0)
    y = _saw(f0, dur, sweep=sweep, vib=0.01) * 0.55
    y = _soft_clip(y, 1.6)
    grind_n = _noise(dur, lo=500, hi=3800, resonant=(f0 + f1) * 0.9, q=4.0, rng=rng)
    y = y + grind * grind_n
    # sparse metallic ticks
    ticks = np.zeros(_n(dur))
    for at in (0.12, 0.45, 0.78):
        if at < dur:
            ticks += _place(ticks, _modes([2400, 3600, 5300], [0.20, 0.13, 0.08],
                                           [0.05, 0.04, 0.03], min(0.12, dur - at)), at)
    return _env(y + ticks, 0.004, dur * 0.35, 0.25, dur * 0.3)


def _gun_crack(dur=0.16, base=150, rng=None, heavy=1.0):
    """Layered firearm report (no swept sawtooth — that read as electronic buzz).

    Layers: 2-4 ms high crack, band-shaped muzzle blast, barrel/body
    resonances, sub thump, a faint gauss-coil discharge buried under the
    blast, and delayed bolt/action clicks (~45 ms / ~85 ms).
    """
    rng = rng or _rng("gun")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR

    def _exp(tau):
        return np.exp(-np.arange(n) / (tau * SR))

    # Sub-bass thump: fast pitch drop, ~50 ms body.
    f_sub = base * (0.55 + 1.35 * np.exp(-t / 0.022))
    sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * _exp(0.045 + 0.012 * heavy)

    # Muzzle blast: low/mid noise, most energy 150 Hz-2.5 kHz.
    blast = _noise(dur, lo=110, hi=2600, resonant=base * 2.4, q=2.5, rng=rng) * _exp(
        0.030 + 0.010 * heavy)

    # Low boom tail (the part that carries on small speakers / cannon shots).
    tail = _noise(dur, lo=55, hi=650, rng=rng) * _exp(min(dur * 0.45, 0.05 + 0.03 * heavy))

    # Barrel/body resonances: near-harmonic, fast-decaying modes.
    body = _modes(
        [base * r for r in (0.98, 1.97, 2.94, 3.81, 5.13)],
        [0.30, 0.22, 0.14, 0.09, 0.05],
        [0.085, 0.065, 0.048, 0.034, 0.022],
        dur, attack=0.001,
    )

    # Supersonic crack: only the first few ms are bright.
    crack_len = min(_n(0.030), n)
    crack = _noise(0.030, lo=1100, hi=7200, rng=rng)[:crack_len] * np.exp(
        -np.arange(crack_len) / (0.005 * SR))

    # Faint gauss-coil discharge buried under the blast (sci-fi, not a laser):
    # 30 ms downward chirp, an order of magnitude quieter than the report.
    f_coil = 2500.0 * (320.0 / 2500.0) ** (t / 0.045)
    ph_coil = np.cumsum(f_coil) / SR * 2 * np.pi
    coil = (np.sin(ph_coil) + 0.30 * np.sin(2 * ph_coil)) * _exp(0.016) * (t < 0.05)

    y = (0.85 * heavy * sub + 0.95 * blast + 0.45 * heavy * tail
         + 0.80 * body + 0.55 * _place(np.zeros(n), crack) + 0.10 * coil)

    # Delayed mechanical action: bolt cycling clicks after the shot.
    mech = np.zeros(n)
    for at, amp, fc in ((0.045, 0.30, 210.0), (0.085, 0.20, 160.0)):
        if at >= dur:
            continue
        seg_len = _n(0.03)
        seg = _noise(0.03, lo=1200, hi=6500, rng=rng) * np.exp(
            -np.arange(seg_len) / (0.0035 * SR))
        seg = seg + amp * 0.7 * _sine(fc, 0.03, sweep=0.6) * np.exp(
            -np.arange(seg_len) / (0.012 * SR))
        mech = _place(mech, amp * seg, at)
    y = y + mech

    y = _soft_clip(y, 1.35)
    y *= 1.0 - np.exp(-t / 0.0012)  # click-free onset, still percussive
    fade = min(n, int(0.012 * SR))
    if fade > 1:
        y[-fade:] *= np.linspace(1.0, 0.0, fade)
    return y


def _hit_impact(dur=0.16, base=130, rng=None):
    """Bullet/melee impact on a target: thud + body crunch + armour tick.

    Deliberately darker and shorter than the shot itself so launch and hit
    never sound like the same event.
    """
    rng = rng or _rng("hit")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR

    def _exp(tau):
        return np.exp(-np.arange(n) / (tau * SR))

    f_sub = base * (0.50 + 0.9 * np.exp(-t / 0.018))
    sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * _exp(0.028)
    # Body crunch lives at 200-900 Hz, not in the hiss band.
    body = _noise(dur, lo=90, hi=950, resonant=base * 2.6, q=2.5, rng=rng) * _exp(0.034)
    # Short attack transient (quieter than the muzzle crack by design).
    tick_len = min(_n(0.020), n)
    tick = _noise(0.020, lo=700, hi=3800, rng=rng)[:tick_len] * np.exp(
        -np.arange(tick_len) / (0.006 * SR))
    # Armour/metal ping + debris ticks trailing the impact.
    ping = _modes([1750.0, 2620.0, 3890.0], [0.16, 0.10, 0.06],
                  [0.040, 0.028, 0.018], dur, attack=0.001)
    y = 0.85 * sub + 0.90 * body + 0.45 * _place(np.zeros(n), tick) + 0.55 * ping
    for at, amp in ((0.028, 0.16), (0.055, 0.10)):
        if at < dur:
            seg = _noise(0.010, lo=2400, hi=7000, rng=rng) * np.exp(
                -np.arange(_n(0.010)) / (0.003 * SR))
            y = _place(y, amp * seg, at)
    y = _soft_clip(y, 1.45)
    y *= 1.0 - np.exp(-t / 0.0012)
    fade = min(n, int(0.010 * SR))
    if fade > 1:
        y[-fade:] *= np.linspace(1.0, 0.0, fade)
    return y


# ---------------------------------------------------------------------------
# Per-weapon archetypes (each unit gets launch + hit from its own archetype)
# ---------------------------------------------------------------------------

def _flame_launch(dur=0.38, rng=None):
    """Flamethrower cone: low rumble + mid hiss + stochastic crackle pops."""
    rng = rng or _rng("flame")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    rumble = _noise(dur, lo=70, hi=520, rng=rng) * np.exp(-t / (dur * 0.55))
    hiss = _noise(dur, lo=380, hi=3400, resonant=1250, q=2.5, rng=rng)
    hiss *= (1.0 - np.exp(-t / 0.012)) * np.exp(-t / (dur * 0.6))
    y = 0.75 * rumble + 0.65 * hiss
    for _ in range(7):
        at = float(rng.uniform(0.01, max(0.02, dur - 0.03)))
        seg = _noise(0.016, lo=900, hi=6000, rng=rng) * np.exp(
            -np.arange(_n(0.016)) / (0.004 * SR))
        y = _place(y, float(rng.uniform(0.12, 0.30)) * seg, at)
    return _soft_clip(y, 1.5)


def _burn_hit(dur=0.26, base=140, rng=None):
    """Flame impact: thud followed by a crackling burn tail."""
    rng = rng or _rng("burn")
    y = _hit_impact(min(dur, 0.16), base, rng=rng)
    buf = np.zeros(_n(dur))
    buf[:len(y)] += y
    tail = _noise(dur, lo=700, hi=6200, rng=rng) * np.exp(
        -np.arange(_n(dur)) / (0.09 * SR))
    buf += 0.35 * tail
    for _ in range(5):
        at = float(rng.uniform(0.02, max(0.03, dur - 0.03)))
        seg = _noise(0.012, lo=1500, hi=8000, rng=rng) * np.exp(
            -np.arange(_n(0.012)) / (0.003 * SR))
        buf = _place(buf, float(rng.uniform(0.10, 0.25)) * seg, at)
    return buf


def _missile_launch(dur=0.40, rng=None):
    """Missile/rocket ignition: thump, rising whoosh, steam hiss tail."""
    rng = rng or _rng("missile")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    whoosh = _whoosh(dur, 260, 3300, rng=rng)
    thump = _sine(95, 0.09, sweep=0.45) * np.exp(-np.arange(_n(0.09)) / (0.03 * SR))
    hiss = _noise(dur, lo=1800, hi=7500, rng=rng) * np.exp(-t / (dur * 0.5))
    kick = _noise(0.03, lo=300, hi=1800, rng=rng) * np.exp(
        -np.arange(_n(0.03)) / (0.010 * SR))
    y = 0.8 * whoosh + 0.7 * _place(np.zeros(n), thump) + 0.35 * hiss
    if len(kick) <= n:
        y = y + 0.6 * _place(np.zeros(n), kick)
    return _soft_clip(y, 1.5)


def _missile_swarm(dur=0.55, rng=None):
    """Staggered salvo (Valkyrie-style): three launches arpeggiated in time."""
    rng = rng or _rng("swarm")
    buf = np.zeros(_n(dur))
    for i, at in enumerate((0.0, 0.08, 0.16)):
        seg = _missile_launch(0.34, rng=rng)
        buf = _place(buf, (1.0 - 0.18 * i) * seg, at)
    return buf


def _charge_blast(dur=0.60, base=80, rng=None, heavy=1.5):
    """Tank / capital-ship cannon: rising coil whine, then main discharge."""
    rng = rng or _rng("charge")
    buf = np.zeros(_n(dur))
    charge = _sine(base * 6.0, 0.10, sweep=2.2) * np.linspace(0.0, 0.35, _n(0.10))
    charge += 0.12 * _sine(base * 12.0, 0.10, sweep=2.2) * np.linspace(0.0, 0.2, _n(0.10))
    buf = _place(buf, charge, 0.0)
    main = _mix(_gun_crack(min(0.42, dur - 0.10), base, rng=rng, heavy=heavy),
                0.7 * _impact(min(0.45, dur - 0.10), max(45, base - 20), metal=0.3, rng=rng))
    buf = _place(buf, main, 0.10)
    return buf


def _double_shot(dur=0.26, base=190, rng=None, heavy=0.9, gap=0.085):
    """Twin-pistol report (Reaper-style): two cracks a beat apart."""
    rng = rng or _rng("double")
    buf = np.zeros(_n(dur))
    for i, at in enumerate((0.0, gap)):
        seg = _gun_crack(min(0.16, dur - at), base, rng=rng, heavy=heavy * (1.0 - 0.15 * i))
        buf = _place(buf, seg, at)
    return buf


def _beam_launch(dur=0.45, f0=800, rng=None):
    """Sustained energy beam: near-constant-pitch FM discharge with tremolo."""
    rng = rng or _rng("beam")
    y = _plasma(dur, f0, max(120.0, f0 * 0.82), rng=rng)
    t = _t(dur)
    y = y * (0.85 + 0.15 * np.sin(2 * np.pi * 27.0 * t))
    return y


def _blade_launch(dur=0.24, lo=450, hi=3200, rng=None, glow=False):
    """Melee swing: air whoosh, optionally with a glowing energy edge."""
    rng = rng or _rng("blade")
    y = _whoosh(dur, lo, hi, rng=rng)
    if glow:
        y = y + 0.40 * _place(np.zeros(len(y)), _plasma(dur * 0.75, hi * 0.55, lo * 0.85, rng=rng))
    return y


def _blade_hit(dur=0.22, base=520, rng=None, glow=False):
    """Blade strike: metallic ring over a hard body thud."""
    rng = rng or _rng("bladehit")
    y = 0.75 * _clang(dur, base, bright=1.1, rng=rng) + 0.8 * _place(
        np.zeros(_n(dur)), _hit_impact(dur * 0.8, max(70, base // 4), rng=rng))
    if glow:
        y = y + 0.5 * _modes([base * 2.0, base * 3.7], [0.16, 0.08], [0.05, 0.03], dur, attack=0.001)
    n = max(len(y), _n(dur))
    buf = np.zeros(n)
    buf[:len(y)] += y
    return buf


def _claw_hit(dur=0.20, rng=None):
    """Rending claw/bite impact: scratch burst + wet crunch + grunt."""
    rng = rng or _rng("claw")
    scratch = _noise(dur, lo=450, hi=2600, rng=rng) * np.exp(
        -np.arange(_n(dur)) / (0.030 * SR))
    grunt = _zerg_v2(min(dur, 0.16), 150, 85, [(420, 200, 0.55), (1000, 280, 0.3)],
                     rng=rng, growl=0.5, breath=0.3)
    y = 0.7 * _place(np.zeros(len(scratch)), _hit_impact(min(dur, 0.16), 120, rng=rng)) + 0.65 * scratch
    buf = np.zeros(max(len(y), len(grunt)))
    buf[:len(y)] += y
    buf[:len(grunt)] += 0.6 * grunt
    return buf


def _bio_hit(dur=0.18, base=125, rng=None):
    """Bio-acid / organic impact: wet thud with a low guttural body."""
    rng = rng or _rng("biohit")
    grunt = _zerg_v2(min(dur, 0.17), max(70, base * 0.8), 55,
                     [(380, 190, 0.6), (950, 270, 0.32)], rng=rng, growl=0.5, breath=0.38)
    y = 0.85 * _hit_impact(min(dur, 0.16), base, rng=rng)
    buf = np.zeros(max(len(y), len(grunt)))
    buf[:len(y)] += y
    buf[:len(grunt)] += 0.55 * grunt
    return buf


def _energy_hit(dur=0.20, base=800, rng=None):
    """Energy-weapon impact: descending crystal ping over a sub cachunk."""
    rng = rng or _rng("energyhit")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    ping = _modes([base, base * 2.76, base * 5.40], [0.30, 0.17, 0.09],
                  [0.055, 0.038, 0.024], dur, attack=0.001)
    sub = _sine(base / 4.0, dur, sweep=0.5) * np.exp(-t / 0.045)
    tick = _noise(0.018, lo=1500, hi=7000, rng=rng) * np.exp(
        -np.arange(_n(0.018)) / (0.005 * SR))
    return 0.8 * ping + 0.55 * sub + 0.4 * _place(np.zeros(n), tick)


def _explosive_hit(dur=0.32, base=78, rng=None):
    """Shell/missile impact: sub boom with debris crackle."""
    rng = rng or _rng("exphit")
    y = _impact(dur, base, metal=0.35, rng=rng)
    n = _n(dur)
    deb = _noise(min(0.10, dur), lo=1200, hi=7000, rng=rng) * np.exp(
        -np.arange(min(_n(0.10), n)) / (0.025 * SR))
    buf = np.zeros(max(n, len(y)))
    buf[:len(y)] += y
    buf[:len(deb)] += 0.35 * deb
    return buf


def _spit_launch(dur=0.30, f0=190, f1=105, rng=None, thwip=False):
    """Zerg ranged spit: formant squelch, optionally a high spine thwip."""
    rng = rng or _rng("spit")
    y = _formant(dur, f0, f1, [(420, 200, 0.55), (1050, 300, 0.30), (2200, 420, 0.14)],
                 rng=rng, growl=0.5, breath=0.32)
    y = _soft_clip(y, 1.9)
    y = y + 0.55 * _place(np.zeros(len(y)), _whoosh(dur * 0.8, 700 if thwip else 450, 2800 if thwip else 2200, rng=rng))
    return _env(y, 0.008, dur * 0.3, 0.2, dur * 0.35)


def _plasma(dur=0.26, f0=1800, f1=240, rng=None, bright=1.0):
    """Cold plasma discharge: FM chirp with inharmonic sidebands + crackle."""
    rng = rng or _rng("plasma")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = f0 * (((f1 / max(f0, 1.0)) ** (t / max(dur, 1e-6))))
    ph = np.cumsum(f) / SR * 2 * np.pi
    index = 3.2 * np.exp(-t / (dur * 0.45)) + 0.4
    carrier = np.sin(ph + index * np.sin(2.99 * ph) + 0.7 * np.sin(5.40 * ph))
    saw = _saw(f0 * 0.5, dur, sweep=f1 / max(f0, 1.0)) * 0.22 * np.exp(-t / (dur * 0.5))
    crackle = _noise(dur, lo=1500 * bright, hi=9000, rng=rng) * np.exp(-t / (dur * 0.4))
    y = _soft_clip(0.75 * carrier + saw + 0.25 * crackle, 1.7)
    return _env(y, 0.002, dur * 0.28, 0.08, dur * 0.4)


def _warp_field(dur=0.65, base=330, rng=None):
    """Protoss field: sub swell + cold inharmonic FM partials + airy sweep."""
    rng = rng or _rng("warp")
    n = _n(dur)
    t = np.arange(n, dtype=np.float64) / SR
    sub = np.sin(2 * np.pi * base * 0.5 * t) * (0.35 + 0.65 * (t / max(dur, 1e-6)))
    partials = _modes([base * r for r in (1.0, 2.76, 5.40, 8.93)],
                      [0.30, 0.18, 0.10, 0.05],
                      [dur * 0.8, dur * 0.55, dur * 0.35, dur * 0.22], dur, attack=0.03)
    trem = 0.78 + 0.22 * np.sin(2 * np.pi * 3.7 * t)
    air = _whoosh(dur, 500, 3400, rng=rng) * 0.18
    return _env((sub * 0.5 + partials) * trem + air, 0.05, dur * 0.35, 0.4, dur * 0.3)


def _ui_confirm(dur=0.42, base=880):
    """Computer touchdown: two short filtered pulses + mechanical tick (no chime/horn)."""
    y = np.zeros(_n(dur))
    for i, at in enumerate((0.0, 0.13)):
        f = base * (1.0 if i == 0 else 1.498)
        seg = (np.sin(2 * np.pi * f * _t(0.10)) + 0.35 * np.sin(2 * np.pi * f * 3.0 * _t(0.10)))
        seg = _fft_filter(seg, hi=3600) * np.exp(-np.arange(len(seg)) / (0.045 * SR))
        if i == 1:
            seg *= 0.85
        y = _place(y, seg, at)
    tick = _noise(0.03, lo=2500, hi=8000, rng=_rng("uiconfirm")) * np.exp(
        -np.arange(_n(0.03)) / (0.006 * SR))
    y[:len(tick)] += 0.3 * tick
    return _env(y, 0.002, 0.06, 0.1, dur * 0.35)


def _sc_alert(dur=0.55):
    """Dissonant electronic alert stab (minor-second saws), not a horn fanfare."""
    y = np.zeros(_n(dur))
    for rep, at in enumerate((0.0, 0.19)):
        seg = np.zeros(_n(0.16))
        for f in (233.08, 246.94):
            seg += _saw(f, 0.16, sweep=0.97) * 0.4
            seg += np.sin(2 * np.pi * f * _t(0.16)) * 0.25
        seg = _soft_clip(seg, 1.5) * np.exp(-np.arange(len(seg)) / (0.07 * SR))
        y = _place(y, seg, at)
    return _env(y, 0.003, 0.08, 0.15, dur * 0.3)


def _zerg_v2(dur, f0, f1, formants, rng=None, growl=0.4, breath=0.25):
    """Low wet Zerg voice: distorted formant growl, sub thump, amplitude chatter."""
    rng = rng or _rng("zerg")
    y = _formant(dur, f0, f1, formants, rng=rng, growl=growl, breath=breath)
    y = _soft_clip(y, 2.3)
    y = _fft_filter(y, hi=3300)
    t = _t(dur)
    chatter = 0.78 + 0.22 * np.sin(2 * np.pi * (19.0 + 7.0 * t / max(dur, 1e-6)) * t)
    sub = np.sin(2 * np.pi * max(f0 * 0.5, 28.0) * t) * 0.35
    return _env(y * chatter + sub, 0.01, dur * 0.3, 0.3, dur * 0.3)



# ---------------------------------------------------------------------------
# Movement / footstep voices.
#
# The engine plays ``move`` sounds alternately (left/right footstep) via
# ``footstepnoise()[step_side]``, so every unit needs a *pair* of short
# sounds.  All move voices are original synthesis (no game samples).
# ---------------------------------------------------------------------------

def _mv_boot(rng, var):
    """Infantry boot step: low thump + short filtered tread noise."""
    p = 1.0 - 0.10 * var
    thump = _sine(105 * p, 0.12, sweep=0.5) * np.exp(-np.arange(_n(0.12)) / (0.030 * SR))
    tread = _noise(0.13, lo=90, hi=850, resonant=280 * p, q=2.0, rng=rng) * np.exp(
        -np.arange(_n(0.13)) / (0.035 * SR))
    tick = _noise(0.02, lo=1400, hi=6000, rng=rng) * np.exp(-np.arange(_n(0.02)) / (0.004 * SR))
    y = _mix(0.85 * thump, 0.80 * tread, 0.25 * _place(np.zeros(_n(0.13)), tick * (0.7 + 0.3 * var)))
    return _env(_soft_clip(y, 1.5), 0.002, 0.07, 0.0, 0.05)


def _mv_hoof(rng, var):
    """Horse / wolf hoof clop: bright double tick + body knock."""
    p = 1.0 - 0.08 * var
    body = _sine(210 * p, 0.11, sweep=0.45) * np.exp(-np.arange(_n(0.11)) / (0.028 * SR))
    y = 0.7 * body
    for at, amp in ((0.0, 0.85), (0.045 + 0.01 * var, 0.55)):
        seg = _modes([1900 * p, 2700 * p, 3900 * p], [0.30, 0.20, 0.12],
                     [0.030, 0.022, 0.015], 0.09, attack=0.001)
        seg = _place(seg, _noise(0.03, lo=1800, hi=7500, rng=rng) * np.exp(
            -np.arange(_n(0.03)) / (0.006 * SR)) * 0.5)
        y = _place(y, amp * seg, at)
    return _env(_soft_clip(y, 1.5), 0.001, 0.06, 0.0, 0.05)


def _mv_mech(rng, var):
    """Walker mech step (dragoon / stalker / hellbat): servo plant + clang."""
    seg = _servo(0.20, 500 + 160 * var, 210, rng=rng) * 0.7
    seg = seg + _clang(0.20, 620 - 90 * var, bright=0.9, rng=rng)
    thump = _sine(82 - 8 * var, 0.18, sweep=0.5) * np.exp(-np.arange(_n(0.18)) / (0.045 * SR))
    return _env(_mix(seg, thump), 0.003, 0.10, 0.05, 0.08)


def _mv_tread(rng, var):
    """Tank tread clank: rumble burst + staggered metal track links."""
    y = 0.7 * _rumble(0.24, 40, 170, rng=rng)
    for i, at in enumerate((0.0, 0.05 + 0.02 * var, 0.11 + 0.02 * var, 0.17)):
        seg = _modes([1500 + 300 * i - 120 * var, 2300, 3400], [0.18, 0.12, 0.07],
                     [0.035, 0.025, 0.018], 0.10, attack=0.001)
        seg = _place(seg, _noise(0.025, lo=1600, hi=7000, rng=rng) * np.exp(
            -np.arange(_n(0.025)) / (0.005 * SR)) * 0.45)
        y = _place(y, (0.85 - 0.12 * i) * seg, at)
    return _env(_soft_clip(y, 1.5), 0.002, 0.12, 0.1, 0.08)


def _mv_wheel(rng, var):
    """Cart / wheel vehicle: wooden knock + creaking axle groan."""
    knock = _impact(0.14, 120 - 12 * var, metal=0.08, rng=rng)
    creak = _sine(165 + 25 * var, 0.24, sweep=1.25 if var == 0 else 0.8, vib=0.05) * 0.35
    creak = _fft_filter(creak, lo=120, hi=1800)
    return _env(_mix(knock, creak), 0.003, 0.10, 0.05, 0.08)


def _mv_claw(rng, var):
    """Zerg / beast scuttle: wet claw clicks + short squelch."""
    y = np.zeros(_n(0.18))
    for i, at in enumerate((0.0, 0.055 + 0.02 * var, 0.115)):
        seg = _noise(0.030, lo=900, hi=6500, rng=rng) * np.exp(
            -np.arange(_n(0.030)) / (0.007 * SR))
        seg = _place(seg, 0.5 * _sine(340 - 40 * var + 60 * i, 0.04, sweep=0.6) * np.exp(
            -np.arange(_n(0.04)) / (0.012 * SR)))
        y = _place(y, (0.9 - 0.2 * i) * seg, at)
    squelch = _formant(0.14, 210 - 30 * var, 120, [(500, 200, 0.5), (1300, 300, 0.25)],
                       rng=rng, growl=0.45, breath=0.3) * 0.4
    return _env(_soft_clip(_mix(y, squelch), 1.6), 0.002, 0.08, 0.0, 0.06)


def _mv_heavy(rng, var):
    """Heavy walker / siege step: deep boom + debris crunch."""
    y = _impact(0.30, 62 - 6 * var, metal=0.18, rng=rng)
    crunch = _noise(0.14, lo=120, hi=1400, resonant=320, q=2.0, rng=rng) * np.exp(
        -np.arange(_n(0.14)) / (0.045 * SR))
    return _env(_mix(y, 0.6 * crunch), 0.002, 0.14, 0.05, 0.10)


def _mv_wing(rng, var):
    """Flying creature wingbeat: swelling whoosh pulse."""
    y = _whoosh(0.34, 380 + 120 * var, 2100 - 250 * var, rng=rng)
    flap = _noise(0.30, lo=250, hi=1800, resonant=620, q=2.0, rng=rng)
    t = _t(0.30)
    flap = flap * (0.35 + 0.65 * np.sin(np.pi * np.clip(t / 0.30, 0, 1)) ** 1.5)
    return _env(_soft_clip(_mix(y, flap), 1.5), 0.015, 0.16, 0.15, 0.12)


def _mv_rotor(rng, var):
    """Aircraft rotor/engine pulse: AM saw hum + banded rotor noise."""
    dur = 0.38
    hum = _saw(88 + 14 * var, dur, sweep=1.12, vib=0.02) * 0.45
    noise = _noise(dur, lo=260, hi=1900, resonant=700 + 180 * var, q=3.0, rng=rng) * 0.55
    t = _t(dur)
    am = 0.72 + 0.28 * np.sin(2 * np.pi * (11.0 + 1.5 * var) * t)
    return _env(_soft_clip((hum + noise) * am, 1.5), 0.01, 0.20, 0.35, 0.12)


def _mv_engine(rng, var):
    """Large flyer engine: deep turbine swell with servo whisper."""
    dur = 0.42
    y = _saw(54 + 9 * var, dur, sweep=1.22, vib=0.015) * 0.55
    y = y + 0.45 * _rumble(dur, 35, 160, rng=rng)
    y = _place(y, 0.30 * _servo(dur * 0.7, 700 + 220 * var, 1250, rng=rng))
    return _env(_soft_clip(y, 1.5), 0.015, 0.22, 0.35, 0.14)


def _mv_warp(rng, var):
    """Hover / warp glide step (protoss / ethereal): airy field pulse."""
    return _env(_warp_field(0.34, 430 + 70 * var, rng=rng), 0.02, 0.16, 0.25, 0.12)


def _mv_ship(rng, var):
    """Ship movement: hull creak + low water wash."""
    creak = _sine(130 + 35 * var, 0.45, sweep=0.75 if var == 0 else 1.3, vib=0.04) * 0.4
    creak = _fft_filter(creak, lo=90, hi=1500)
    wash = _noise(0.48, lo=140, hi=1300, resonant=380, q=2.5, rng=rng)
    t = _t(0.48)
    wash = wash * (0.4 + 0.6 * np.sin(np.pi * np.clip(t / 0.48, 0.001, 0.999)))
    groan = _modes([95 + 20 * var, 140, 210], [0.30, 0.20, 0.12], [0.40, 0.30, 0.20], 0.48)
    return _env(_soft_clip(_mix(creak, wash, groan), 1.5), 0.02, 0.22, 0.30, 0.16)


_MOVE_BUILDERS = {
    "boot": _mv_boot, "hoof": _mv_hoof, "mech": _mv_mech, "tread": _mv_tread,
    "wheel": _mv_wheel, "claw": _mv_claw, "heavy": _mv_heavy, "wing": _mv_wing,
    "rotor": _mv_rotor, "engine": _mv_engine, "warp": _mv_warp, "ship": _mv_ship,
}

_MOVE_KINDS_BY_ERA = {
    "starcraft1": ("boot", "mech", "tread", "wheel", "rotor", "engine", "warp", "claw", "heavy", "wing"),
    "starcraft2": ("boot", "mech", "tread", "wheel", "rotor", "engine", "warp", "claw", "heavy", "wing"),
    "warcraft1": ("boot", "hoof", "wheel", "heavy"),
    "warcraft2": ("boot", "hoof", "wheel", "ship", "wing", "engine", "heavy"),
    "warcraft3": ("boot", "hoof", "claw", "wing", "warp", "tread", "wheel", "heavy", "engine"),
}

_MOVE_PREFIX = {
    "starcraft1": "sc1", "starcraft2": "sc2",
    "warcraft1": "wc1", "warcraft2": "wc2", "warcraft3": "wc3",
}


# ---------------------------------------------------------------------------
# Gathering (exploit loop) + store/return (on_store) + building ambience.
# ``noise_when_exploiting_<deposit>`` loops on the *worker* while gathering;
# ``store_resource<N>`` is a one-shot played on the *townhall* when the
# worker returns (worker style wins, see EntityViewAudio.store_event_style).
# They must be different sounds: loop = repetitive work ticks, one-shot =
# deposit clunk / gas hiss burst at the base.
# ---------------------------------------------------------------------------

def _gather_mineral(rng, era):
    """Laser-cutter ticks on a mineral field (short, loopable)."""
    y = np.zeros(_n(0.22))
    for at, amp in ((0.0, 1.0), (0.07, 0.75), (0.13, 0.55)):
        seg = _mix(_plasma(0.07, 2100 - int(at * 3000), 700, rng=rng) * amp,
                   _clang(0.06, 1500, bright=1.2, rng=rng) * 0.35)
        y = _place(y, seg, at)
    chip = _noise(0.05, lo=2500, hi=9000, rng=rng) * np.exp(-np.arange(_n(0.05)) / (0.010 * SR))
    y = _place(y, 0.5 * chip, 0.03)
    return _env(_soft_clip(y, 1.5), 0.002, 0.09, 0.0, 0.07)


def _gather_gas(rng, era):
    """Vespene siphon loop: steady hiss pulses + regulator clicks."""
    dur = 0.30
    hiss = _noise(dur, lo=350, hi=2800, resonant=850, q=4.0, rng=rng)
    t = _t(dur)
    pulse = 0.55 + 0.45 * np.sin(2 * np.pi * 3.0 * t) ** 2
    y = hiss * pulse
    for at in (0.02, 0.16):
        y = _place(y, 0.5 * _modes([1100, 1650], [0.22, 0.14], [0.05, 0.04], 0.09, attack=0.001), at)
    return _env(_soft_clip(y, 1.5), 0.01, 0.12, 0.35, 0.12)


def _store_mineral(rng, era):
    """Hand-in one-shot: cargo clunk + crystal chime at the command centre."""
    y = _mix(
        _clang(0.32, 900, bright=1.2, rng=rng),
        _place(_impact(0.22, 150, metal=0.25, rng=rng), 0.02),
        _place(_modes([2350, 3400, 4700], [0.22, 0.14, 0.08], [0.14, 0.10, 0.07], 0.30), 0.05),
        _place(_noise(0.10, lo=2000, hi=8000, rng=rng) * np.exp(-np.arange(_n(0.10)) / (0.020 * SR)), 0.04),
    )
    return _reverb(_env(_soft_clip(y, 1.5), 0.002, 0.12, 0.0, 0.14), 0.35, 0.11, wet=0.22)


def _store_gas(rng, era):
    """Hand-in one-shot: canister hiss burst + valve clunk."""
    y = _env(_noise(0.42, lo=300, hi=3200, resonant=900, q=4.0, rng=rng), 0.01, 0.16, 0.25, 0.16)
    y = _place(y, 0.8 * _clang(0.18, 700, bright=0.9, rng=rng), 0.28)
    y = _place(y, 0.5 * _servo(0.16, 800, 300, rng=rng), 0.05)
    return _reverb(_env(_soft_clip(y, 1.5), 0.002, 0.16, 0.0, 0.16), 0.35, 0.11, wet=0.22)


def _amb_terran(rng, era):
    """Terran building ambience: low reactor rumble + distant servo ticks."""
    y = _mix(
        0.55 * _rumble(0.62, 35, 140, rng=rng),
        0.30 * _saw(52, 0.62, sweep=0.92, vib=0.02),
        0.35 * _noise(0.62, lo=400, hi=2200, resonant=750, q=3.0, rng=rng),
        _place(_servo(0.22, 900, 350, rng=rng), 0.30),
    )
    return _env(_soft_clip(y, 1.4), 0.03, 0.28, 0.35, 0.20)


def _amb_protoss(rng, era):
    """Protoss building ambience: psi-field hum folds."""
    y = _mix(
        0.60 * _warp_field(0.62, 258, rng=rng),
        0.30 * _sine(517, 0.62) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.3 * _t(0.62))),
        _place(_modes([2100, 3100], [0.12, 0.08], [0.20, 0.14], 0.40), 0.18),
    )
    return _env(_soft_clip(y, 1.4), 0.03, 0.28, 0.35, 0.20)


def _amb_zerg(rng, era):
    """Zerg building ambience: wet chitin creaks + creep squelch."""
    y = _mix(
        0.55 * _zerg_v2(0.62, 72, 52, [(330, 180, 0.55), (880, 260, 0.30), (1900, 380, 0.14)],
                         rng=rng, growl=0.4, breath=0.4),
        0.35 * _noise(0.62, lo=180, hi=1600, resonant=420, q=3.0, rng=rng),
        _place(_spit_launch(0.22, 170, 90, rng=rng), 0.34),
    )
    return _env(_soft_clip(y, 1.5), 0.03, 0.28, 0.35, 0.20)


_SC_AMBIENT_BUILDERS = {
    "gather_mineral": _gather_mineral,
    "gather_gas": _gather_gas,
    "store_mineral": _store_mineral,
    "store_gas": _store_gas,
    "amb_terran": _amb_terran,
    "amb_protoss": _amb_protoss,
    "amb_zerg": _amb_zerg,
}


# ---------------------------------------------------------------------------
# Per-mod sound catalogs (same keys as the existing style.txt bindings)
# ---------------------------------------------------------------------------

def _catalog(era: str):
    s = {}
    rng = lambda k: _rng(era + ":" + k)

    if era == "starcraft1":
        # Terran v2: distorted servo sweeps, hydraulic stacks, muzzle cracks.
        # (No horns/chimes: SC1 completion/alert sounds are electronic.)
        s["sc1_terran_idle"] = lambda: _env(
            _mix(0.50 * _rumble(0.55, 35, 150, rng=rng("ti")),
                 0.35 * _saw(58, 0.55, sweep=0.85, vib=0.02),
                 0.18 * _servo(0.30, 320, 190, rng=rng("ti2"))),
            0.06, 0.25, 0.4, 0.2)
        s["sc1_terran_select"] = lambda: _mix(
            _servo(0.20, 500, 1700, rng=rng("ts")),
            0.35 * _noise(0.05, lo=2500, hi=8000, rng=rng("ts2")) * np.exp(-np.arange(_n(0.05)) / (0.010 * SR)))
        s["sc1_terran_attack"] = lambda: _normalize(_gun_crack(0.20, 145, rng=rng("ta")))
        s["sc1_terran_hit"] = lambda: _normalize(_hit_impact(0.16, 130, rng=rng("th")))
        s["sc1_terran_die"] = lambda: _reverb(_mix(
            _impact(0.72, 68, metal=0.35, rng=rng("td")),
            _servo(0.5, 900, 120, rng=rng("td2")) * 0.6), 0.6, 0.16, wet=0.3)
        s["sc1_terran_build"] = lambda: _mix(
            _hydraulic(0.32, 150, rng=rng("tb")),
            _place(_hydraulic(0.26, 210, rng=rng("tb2")), 0.11),
            _place(_servo(0.22, 700, 260, rng=rng("tb3")), 0.20))
        # Protoss v2: cold inharmonic FM fields and plasma discharges.
        s["sc1_protoss_idle"] = lambda: _warp_field(0.65, 330, rng=rng("pi"))
        s["sc1_protoss_select"] = lambda: _plasma(0.18, 2400, 900, rng=rng("ps"))
        s["sc1_protoss_attack"] = lambda: _normalize(_plasma(0.28, 1900, 230, rng=rng("pa")))
        s["sc1_protoss_die"] = lambda: _reverb(_mix(
            _plasma(0.65, 1250, 110, rng=rng("pd")),
            _noise(0.65, lo=500, hi=4500, rng=rng("pd2")) * np.exp(-np.arange(_n(0.65)) / (0.22 * SR))),
            0.6, 0.18, wet=0.35)
        s["sc1_protoss_build"] = lambda: _mix(_warp_field(0.55, 520, rng=rng("pb")),
                                              _plasma(0.30, 1500, 600, rng=rng("pb2")) * 0.5)
        # Zerg v2: lower, wetter formant growls with chatter and sub thump.
        z_formants = [(380, 180, 0.60), (950, 260, 0.35), (2100, 400, 0.15)]
        s["sc1_zerg_idle"] = lambda: _zerg_v2(0.60, 88, 64, z_formants, rng=rng("zi"), growl=0.45, breath=0.28)
        s["sc1_zerg_select"] = lambda: _zerg_v2(0.28, 128, 92, z_formants, rng=rng("zs"), growl=0.45, breath=0.30)
        s["sc1_zerg_attack"] = lambda: _mix(
            _zerg_v2(0.30, 160, 82, z_formants, rng=rng("za"), growl=0.55, breath=0.35),
            _noise(0.16, lo=600, hi=3800, rng=rng("za2")) * np.exp(-np.arange(_n(0.16)) / (0.03 * SR)))
        s["sc1_zerg_die"] = lambda: _zerg_v2(0.55, 165, 44, z_formants, rng=rng("zd"), growl=0.6, breath=0.4)
        s["sc1_zerg_build"] = lambda: _mix(
            _zerg_v2(0.50, 102, 78, z_formants, rng=rng("zb"), growl=0.45, breath=0.3),
            _noise(0.35, lo=180, hi=1500, resonant=380, q=3, rng=rng("zb2")) * np.exp(-np.arange(_n(0.35)) / (0.12 * SR)))
        s["sc1_laser"] = lambda: _normalize(_plasma(0.24, 2200, 200, rng=rng("las")))
        s["sc1_explosion"] = lambda: _reverb(_mix(
            _impact(0.85, 60, metal=0.25, rng=rng("ex")),
            _gun_crack(0.30, 90, rng=rng("ex2"), heavy=1.3)), 0.8, 0.22, wet=0.3)
        s["sc1_alert"] = lambda: _sc_alert(0.55)
        s["sc1_complete"] = lambda: _reverb(_ui_confirm(0.45, 880), 0.45, 0.14, wet=0.22)
        s["sc1_mineral"] = lambda: _mix(
            _clang(0.24, 1180, bright=1.4, rng=rng("mn")),
            _noise(0.14, lo=3000, hi=9000, rng=rng("mn2")) * np.exp(-np.arange(_n(0.14)) / (0.03 * SR)))
        s["sc1_gas"] = lambda: _env(_mix(
            _noise(0.38, lo=300, hi=2600, resonant=720, q=5, rng=rng("gas")),
            _place(_servo(0.20, 500, 220, rng=rng("gas2")), 0.05)),
            0.03, 0.2, 0.3, 0.12)
        s["sc1_psi"] = lambda: _warp_field(1.05, 258, rng=rng("psi"))
        s["sc1_creep"] = lambda: _zerg_v2(1.0, 68, 50, z_formants, rng=rng("cr"), growl=0.4, breath=0.45)


        # ---- Per-unit weapon voices (every combat unit: own launch + hit) ----
        # Terran
        s["sc1_bunker_fire"] = lambda: _normalize(_gun_crack(0.26, 118, rng=rng("bu_f"), heavy=1.25))
        s["sc1_bunker_hit"] = lambda: _normalize(_mix(_hit_impact(0.18, 112, rng=rng("bu_h")), 0.35 * _clang(0.16, 820, rng=rng("bu_h2"))))
        s["sc1_marine_fire"] = lambda: _normalize(_gun_crack(0.20, 145, rng=rng("ma_f")))
        s["sc1_marine_hit"] = lambda: _normalize(_hit_impact(0.16, 130, rng=rng("ma_h")))
        s["sc1_firebat_mfire"] = lambda: _normalize(_flame_launch(0.42, rng=rng("fb_f")))
        s["sc1_firebat_mhit"] = lambda: _normalize(_burn_hit(0.28, 135, rng=rng("fb_h")))
        s["sc1_vulture_fire"] = lambda: _normalize(_mix(_gun_crack(0.20, 105, rng=rng("vu_f"), heavy=1.1), 0.6 * _impact(0.22, 95, metal=0.2, rng=rng("vu_f2"))))
        s["sc1_vulture_hit"] = lambda: _normalize(_explosive_hit(0.26, 88, rng=rng("vu_h")))
        s["sc1_siege_tank_mfire"] = lambda: _normalize(_charge_blast(0.65, 72, rng=rng("st_f"), heavy=1.6))
        s["sc1_siege_tank_fire"] = lambda: _normalize(_charge_blast(0.65, 72, rng=rng("st_f2"), heavy=1.6))
        s["sc1_siege_tank_mhit"] = lambda: _normalize(_explosive_hit(0.34, 68, rng=rng("st_h")))
        s["sc1_siege_tank_hit"] = lambda: _normalize(_explosive_hit(0.34, 68, rng=rng("st_h2")))
        s["sc1_goliath_fire"] = lambda: _normalize(_missile_launch(0.40, rng=rng("go_f")))
        s["sc1_goliath_mfire"] = lambda: _normalize(_gun_crack(0.22, 120, rng=rng("go_mf"), heavy=1.2))
        s["sc1_goliath_hit"] = lambda: _normalize(_explosive_hit(0.28, 85, rng=rng("go_h")))
        s["sc1_goliath_mhit"] = lambda: _normalize(_hit_impact(0.17, 115, rng=rng("go_mh")))
        s["sc1_wraith_fire"] = lambda: _normalize(_plasma(0.22, 2350, 520, rng=rng("wr_f")))
        s["sc1_wraith_hit"] = lambda: _normalize(_energy_hit(0.18, 1150, rng=rng("wr_h")))
        s["sc1_battlecruiser_fire"] = lambda: _normalize(_charge_blast(0.85, 62, rng=rng("bc_f"), heavy=1.8))
        s["sc1_battlecruiser_hit"] = lambda: _normalize(_explosive_hit(0.40, 58, rng=rng("bc_h")))
        s["sc1_ghost_fire"] = lambda: _normalize(_gun_crack(0.24, 185, rng=rng("gh_f"), heavy=0.85))
        s["sc1_ghost_hit"] = lambda: _normalize(_mix(_hit_impact(0.17, 155, rng=rng("gh_h")), 0.30 * _clang(0.18, 1450, rng=rng("gh_h2"))))
        s["sc1_valkyrie_fire"] = lambda: _normalize(_missile_swarm(0.55, rng=rng("va_f")))
        s["sc1_valkyrie_hit"] = lambda: _normalize(_explosive_hit(0.26, 95, rng=rng("va_h")))
        s["sc1_missile_turret_fire"] = lambda: _normalize(_missile_launch(0.38, rng=rng("mt_f")))
        s["sc1_missile_turret_hit"] = lambda: _normalize(_explosive_hit(0.30, 82, rng=rng("mt_h")))
        # Protoss
        s["sc1_photon_cannon_fire"] = lambda: _normalize(_plasma(0.30, 1850, 280, rng=rng("pc_f")))
        s["sc1_photon_cannon_hit"] = lambda: _normalize(_energy_hit(0.20, 880, rng=rng("pc_h")))
        s["sc1_zealot_mfire"] = lambda: _normalize(_blade_launch(0.24, 450, 3200, rng=rng("ze_f"), glow=True))
        s["sc1_zealot_mhit"] = lambda: _normalize(_blade_hit(0.22, 520, rng=rng("ze_h"), glow=True))
        s["sc1_dragoon_fire"] = lambda: _normalize(_plasma(0.34, 1450, 180, rng=rng("dr_f")))
        s["sc1_dragoon_hit"] = lambda: _normalize(_energy_hit(0.24, 680, rng=rng("dr_h")))
        s["sc1_high_templar_mfire"] = lambda: _normalize(_mix(_psi(0.30, 700), 0.5 * _plasma(0.22, 1500, 500, rng=rng("ht_f"))))
        s["sc1_high_templar_mhit"] = lambda: _normalize(_energy_hit(0.18, 600, rng=rng("ht_h")))
        s["sc1_dark_templar_mfire"] = lambda: _normalize(_blade_launch(0.28, 300, 2600, rng=rng("dt_f"), glow=True))
        s["sc1_dark_templar_mhit"] = lambda: _normalize(_blade_hit(0.26, 380, rng=rng("dt_h"), glow=True))
        s["sc1_reaver_fire"] = lambda: _normalize(_charge_blast(0.50, 90, rng=rng("re_f"), heavy=1.0))
        s["sc1_reaver_hit"] = lambda: _normalize(_explosive_hit(0.38, 70, rng=rng("re_h")))
        s["sc1_corsair_fire"] = lambda: _normalize(_plasma(0.18, 2650, 850, rng=rng("co_f")))
        s["sc1_corsair_hit"] = lambda: _normalize(_energy_hit(0.16, 1250, rng=rng("co_h")))
        s["sc1_carrier_fire"] = lambda: _normalize(_plasma(0.20, 2100, 650, rng=rng("ca_f")))
        s["sc1_carrier_hit"] = lambda: _normalize(_energy_hit(0.18, 1050, rng=rng("ca_h")))
        s["sc1_archon_mfire"] = lambda: _normalize(_mix(_plasma(0.35, 1100, 200, rng=rng("ar_f")), 0.4 * _warp_field(0.35, 180, rng=rng("ar_f2"))))
        s["sc1_archon_mhit"] = lambda: _normalize(_mix(_energy_hit(0.24, 520, rng=rng("ar_h")), 0.6 * _explosive_hit(0.24, 85, rng=rng("ar_h2"))))
        s["sc1_arbiter_fire"] = lambda: _normalize(_plasma(0.38, 1250, 190, rng=rng("ab_f")))
        s["sc1_arbiter_hit"] = lambda: _normalize(_energy_hit(0.24, 620, rng=rng("ab_h")))
        s["sc1_scout_fire"] = lambda: _normalize(_plasma(0.30, 1650, 260, rng=rng("sc_f")))
        s["sc1_scout_mfire"] = lambda: _normalize(_blade_launch(0.22, 500, 3000, rng=rng("sc_mf"), glow=True))
        s["sc1_scout_hit"] = lambda: _normalize(_energy_hit(0.22, 760, rng=rng("sc_h")))
        s["sc1_scout_mhit"] = lambda: _normalize(_blade_hit(0.20, 560, rng=rng("sc_mh"), glow=True))
        # Zerg
        s["sc1_sunken_colony_fire"] = lambda: _normalize(_spit_launch(0.30, 210, 120, rng=rng("su_f"), thwip=True))
        s["sc1_sunken_colony_hit"] = lambda: _normalize(_bio_hit(0.18, 120, rng=rng("su_h")))
        s["sc1_zergling_mfire"] = lambda: _normalize(_blade_launch(0.16, 250, 1800, rng=rng("zl_f")))
        s["sc1_zergling_mhit"] = lambda: _normalize(_claw_hit(0.18, rng=rng("zl_h")))
        s["sc1_hydralisk_fire"] = lambda: _normalize(_spit_launch(0.28, 230, 130, rng=rng("hy_f"), thwip=True))
        s["sc1_hydralisk_hit"] = lambda: _normalize(_bio_hit(0.18, 135, rng=rng("hy_h")))
        s["sc1_lurker_fire"] = lambda: _normalize(_spit_launch(0.36, 120, 70, rng=rng("lu_f")))
        s["sc1_lurker_hit"] = lambda: _normalize(_bio_hit(0.22, 100, rng=rng("lu_h")))
        s["sc1_ultralisk_mfire"] = lambda: _normalize(_blade_launch(0.32, 180, 1400, rng=rng("ul_f")))
        s["sc1_ultralisk_mhit"] = lambda: _normalize(_mix(_claw_hit(0.24, rng=rng("ul_h")), 0.6 * _impact(0.24, 60, metal=0.15, rng=rng("ul_h2"))))
        s["sc1_mutalisk_fire"] = lambda: _normalize(_spit_launch(0.26, 270, 160, rng=rng("mu_f"), thwip=True))
        s["sc1_mutalisk_hit"] = lambda: _normalize(_mix(_bio_hit(0.16, 125, rng=rng("mu_h")), 0.35 * _energy_hit(0.14, 1500, rng=rng("mu_h2"))))
        s["sc1_guardian_fire"] = lambda: _normalize(_spit_launch(0.42, 150, 85, rng=rng("gu_f")))
        s["sc1_guardian_hit"] = lambda: _normalize(_mix(_bio_hit(0.24, 110, rng=rng("gu_h")), 0.5 * _explosive_hit(0.24, 95, rng=rng("gu_h2"))))
        s["sc1_devourer_fire"] = lambda: _normalize(_spit_launch(0.34, 190, 110, rng=rng("de_f"), thwip=True))
        s["sc1_devourer_hit"] = lambda: _normalize(_bio_hit(0.20, 115, rng=rng("de_h")))
        s["sc1_queen_mfire"] = lambda: _normalize(_blade_launch(0.18, 300, 1600, rng=rng("qu_f")))
        s["sc1_queen_mhit"] = lambda: _normalize(_claw_hit(0.16, rng=rng("qu_h")))
        s["sc1_scourge_mfire"] = lambda: _normalize(_zerg_v2(0.30, 330, 190, z_formants, rng=rng("sg_f"), growl=0.55, breath=0.35))
        s["sc1_scourge_mhit"] = lambda: _normalize(_mix(_explosive_hit(0.34, 75, rng=rng("sg_h")), 0.5 * _bio_hit(0.20, 110, rng=rng("sg_h2"))))
        s["sc1_spore_colony_fire"] = lambda: _normalize(_spit_launch(0.32, 180, 105, rng=rng("sp_f"), thwip=True))
        s["sc1_spore_colony_hit"] = lambda: _normalize(_bio_hit(0.20, 118, rng=rng("sp_h")))

        # ---- Spell / research / upgrade voices (fill every style.txt ref) ----
        def _sc_confirm(key, base):
            return lambda: _normalize(_reverb(_ui_confirm(0.45, base), 0.4, 0.12, wet=0.2))

        def _sc_clang_up(key, base):
            return lambda: _normalize(_mix(
                _clang(0.35, base, bright=1.1, rng=rng(key)),
                _place(_ui_confirm(0.30, base * 2.0), 0.08)))

        s["sc1_cloaking_field"] = lambda: _normalize(_warp_field(0.70, 290, rng=rng("cf")))
        s["sc1_personal_cloaking"] = lambda: _normalize(_warp_field(0.55, 380, rng=rng("pc")))
        s["sc1_dark_swarm"] = lambda: _normalize(_reverb(_mix(
            _noise(0.85, lo=180, hi=1800, resonant=520, q=2.5, rng=rng("ds")),
            _zerg_v2(0.70, 95, 62, z_formants, rng=rng("ds2"), growl=0.5, breath=0.4)), 0.6, 0.2, wet=0.3))
        s["sc1_disruption_web"] = lambda: _normalize(_mix(
            _plasma(0.55, 1600, 240, rng=rng("dw")),
            _noise(0.50, lo=1200, hi=8500, rng=rng("dw2")) * np.exp(-np.arange(_n(0.50)) / (0.09 * SR))))
        s["sc1_emp_research"] = _sc_confirm("emp_r", 660)
        s["sc1_irradiate_research"] = _sc_confirm("irr_r", 587)
        s["sc1_emp_shockwave"] = lambda: _normalize(_reverb(_mix(
            _plasma(0.60, 900, 130, rng=rng("emp")),
            _impact(0.55, 95, metal=0.45, rng=rng("emp2"))), 0.55, 0.18, wet=0.3))
        s["sc1_ensnare"] = lambda: _normalize(_mix(
            _spit_launch(0.35, 240, 110, rng=rng("en")),
            _whoosh(0.35, 1400, 420, rng=rng("en2"))))
        s["sc1_feedback"] = lambda: _normalize(_mix(_psi(0.45, 760), _plasma(0.40, 2400, 420, rng=rng("fb"))))
        s["sc1_grooved"] = lambda: _normalize(_spit_launch(0.30, 200, 115, rng=rng("gr"), thwip=True))
        s["sc1_irradiate"] = lambda: _normalize(_mix(
            _flame_launch(0.50, rng=rng("ir")),
            _noise(0.50, lo=400, hi=2600, resonant=900, q=3, rng=rng("ir2"))))
        s["sc1_leg_enhancements"] = _sc_confirm("leg", 740)
        s["sc1_scanner_sweep"] = lambda: _normalize(_mix(
            _servo(0.45, 300, 1900, rng=rng("ss")),
            _place(_modes([2100, 2900], [0.16, 0.10], [0.10, 0.07], 0.30), 0.32)))
        s["sc1_singularity"] = _sc_confirm("sing", 523)
        s["sc1_stim_pack"] = lambda: _normalize(_mix(
            _servo(0.28, 500, 1500, rng=rng("stim")),
            _gun_crack(0.16, 160, rng=rng("stim2"), heavy=0.7)))
        s["sc1_u238"] = _sc_clang_up("u238", 520)
        s["sc1_lockdown"] = lambda: _normalize(_mix(
            _servo(0.50, 1400, 180, rng=rng("ld")),
            _clang(0.40, 300, bright=0.9, rng=rng("ld2"))))
        s["sc1_maelstrom"] = lambda: _normalize(_reverb(_mix(
            _warp_field(0.80, 205, rng=rng("ma")),
            _noise(0.70, lo=300, hi=5200, rng=rng("ma2")) * np.exp(-np.arange(_n(0.70)) / (0.25 * SR))), 0.6, 0.2, wet=0.35))
        s["sc1_mind_control"] = lambda: _normalize(_reverb(_mix(_psi(0.70, 440), _chime(0.55, 392.0, dark=True)), 0.55, 0.18, wet=0.35))
        s["sc1_nuke"] = lambda: _normalize(_reverb(_mix(
            _charge_blast(0.95, 55, rng=rng("nu"), heavy=1.9),
            _impact(1.05, 48, metal=0.2, rng=rng("nu2"))), 0.9, 0.28, wet=0.35))
        s["sc1_optical_flare"] = lambda: _normalize(_plasma(0.45, 700, 2600, rng=rng("of")))
        s["sc1_plague"] = lambda: _normalize(_mix(
            _zerg_v2(0.65, 115, 58, z_formants, rng=rng("pl"), growl=0.55, breath=0.45),
            _noise(0.60, lo=250, hi=2200, resonant=640, q=3, rng=rng("pl2"))))
        s["sc1_psi_storm"] = lambda: _normalize(_reverb(_mix(
            _noise(0.95, lo=420, hi=6500, resonant=1400, q=4, rng=rng("ps1")),
            _plasma(0.80, 1050, 170, rng=rng("ps2")) * 0.85,
            _gun_crack(0.20, 115, rng=rng("ps3")) * 0.5), 0.75, 0.22, wet=0.35))
        s["sc1_recall"] = lambda: _normalize(_warp_field(0.75, 440, rng=rng("rc")))
        s["sc1_restoration"] = lambda: _normalize(_mix(_psi(0.50, 620), _ui_confirm(0.40, 990)))
        s["sc1_spawn_broodlings"] = lambda: _normalize(_mix(
            _spit_launch(0.40, 150, 75, rng=rng("sb")),
            _zerg_v2(0.35, 210, 130, z_formants, rng=rng("sb2"), growl=0.5, breath=0.4)))
        s["sc1_stasis"] = lambda: _normalize(_reverb(_mix(
            _modes([2300, 3100, 4300], [0.18, 0.12, 0.08], [0.55, 0.42, 0.30], 0.75),
            _warp_field(0.65, 510, rng=rng("st")) * 0.6), 0.6, 0.2, wet=0.3))
        s["sc1_yamato"] = lambda: _normalize(_reverb(_mix(
            _charge_blast(0.90, 58, rng=rng("ya"), heavy=1.9),
            _plasma(0.70, 1300, 200, rng=rng("ya2")) * 0.7), 0.75, 0.24, wet=0.32))
        for _tier, _base in ((1, 840), (2, 960), (3, 1100)):
            s["sc1_infantry_armor_%d" % _tier] = _sc_clang_up("ia%d" % _tier, _base - 320)
        s["sc1_ship_weapons_1"] = lambda: _normalize(_charge_blast(0.50, 85, rng=rng("sw1"), heavy=1.2))
        s["sc1_terran_weapons_3"] = lambda: _normalize(_mix(
            _gun_crack(0.28, 100, rng=rng("tw3"), heavy=1.4), _place(_ui_confirm(0.3, 760), 0.10)))
        s["sc1_vehicle_plating_1"] = _sc_clang_up("vp1", 300)
        s["sc1_vehicle_weapons_1"] = lambda: _normalize(_charge_blast(0.55, 78, rng=rng("vw1"), heavy=1.35))

    elif era == "starcraft2":
        # SC2 v2: heavier gunfire, plasma warp fields, low wet biology.
        s["sc2_rifle"] = lambda: _normalize(_gun_crack(0.18, 170, rng=rng("rif")))
        s["sc2_rifle_hit"] = lambda: _normalize(_hit_impact(0.15, 140, rng=rng("rifh")))
        s["sc2_cannon"] = lambda: _reverb(_mix(
            _gun_crack(0.45, 95, rng=rng("can"), heavy=1.4),
            _impact(0.50, 82, metal=0.3, rng=rng("can2"))), 0.5, 0.15, wet=0.25)
        s["sc2_warp"] = lambda: _warp_field(0.65, 480, rng=rng("wa"))
        s["sc2_psi_storm"] = lambda: _reverb(_mix(
            _noise(1.0, lo=450, hi=6500, resonant=1500, q=4, rng=rng("ps")),
            _plasma(0.85, 1100, 180, rng=rng("ps2")) * 0.8,
            _gun_crack(0.22, 120, rng=rng("ps3")) * 0.5), 0.8, 0.22, wet=0.35)
        s["sc2_zealot"] = lambda: _mix(
            _whoosh(0.26, 500, 3400, rng=rng("ze")),
            _plasma(0.20, 650, 1750, rng=rng("ze2")) * 0.8)
        z_form = [(340, 190, 0.60), (900, 280, 0.32), (2000, 420, 0.16)]
        s["sc2_zergling"] = lambda: _zerg_v2(0.24, 190, 115, z_form, rng=rng("zl"), growl=0.55, breath=0.35)
        s["sc2_roach"] = lambda: _zerg_v2(0.42, 92, 60, z_form, rng=rng("ro"), growl=0.5, breath=0.4)
        s["sc2_hydralisk"] = lambda: _mix(
            _zerg_v2(0.30, 172, 105, z_form, rng=rng("hy"), growl=0.5, breath=0.35),
            _whoosh(0.20, 900, 4600, rng=rng("hy2")) * 0.7)
        s["sc2_mutalisk"] = lambda: _zerg_v2(0.40, 235, 150, z_form, rng=rng("mu"), growl=0.55, breath=0.35)
        s["sc2_ultralisk"] = lambda: _reverb(_mix(
            _impact(0.55, 52, metal=0.15, rng=rng("ul")),
            _zerg_v2(0.55, 76, 44, z_form, rng=rng("ul2"), growl=0.6, breath=0.4)), 0.5, 0.14, wet=0.25)
        s["sc2_medivac"] = lambda: _env(_mix(
            0.45 * _saw(96, 0.55, sweep=1.35, vib=0.03),
            0.30 * _noise(0.55, lo=250, hi=1800, resonant=650, q=3, rng=rng("me")),
            _place(_servo(0.25, 600, 1100, rng=rng("me2")), 0.08)), 0.04, 0.2, 0.4, 0.15)
        s["sc2_tank"] = lambda: _reverb(_mix(
            _gun_crack(0.55, 80, rng=rng("tk"), heavy=1.6),
            _impact(0.65, 56, metal=0.4, rng=rng("tk2"))), 0.6, 0.18, wet=0.3)
        s["sc2_select"] = lambda: _mix(_servo(0.14, 650, 1900, rng=rng("sel")),
                                       _plasma(0.14, 2000, 900, rng=rng("sel2")) * 0.35)
        s["sc2_die"] = lambda: _reverb(_mix(
            _impact(0.65, 72, metal=0.3, rng=rng("die")),
            _servo(0.45, 800, 110, rng=rng("die2")) * 0.55), 0.5, 0.16, wet=0.3)
        s["sc2_complete"] = lambda: _reverb(_ui_confirm(0.45, 784), 0.45, 0.14, wet=0.22)
        s["sc2_alert"] = lambda: _sc_alert(0.55)
        s["sc2_mineral"] = lambda: _mix(_clang(0.26, 1320, bright=1.4, rng=rng("mn")),
                                        _noise(0.18, lo=3200, hi=9500, rng=rng("mn2")) * np.exp(-np.arange(_n(0.18)) / (0.035 * SR)))
        s["sc2_gas"] = lambda: _env(_mix(
            _noise(0.36, lo=350, hi=3000, resonant=950, q=5, rng=rng("gas")),
            _place(_servo(0.18, 520, 240, rng=rng("gas2")), 0.04)), 0.03, 0.2, 0.3, 0.12)
        s["sc2_larva"] = lambda: _zerg_v2(0.55, 82, 56, z_form, rng=rng("la"), growl=0.45, breath=0.4)


        # ---- Per-unit weapon voices (every combat unit: own launch + hit) ----
        # Terran
        s["sc2_bunker_fire"] = lambda: _normalize(_gun_crack(0.26, 122, rng=rng("bu_f"), heavy=1.25))
        s["sc2_bunker_hit"] = lambda: _normalize(_mix(_hit_impact(0.18, 115, rng=rng("bu_h")), 0.35 * _clang(0.16, 800, rng=rng("bu_h2"))))
        s["sc2_marine_fire"] = lambda: _normalize(_gun_crack(0.18, 170, rng=rng("ma_f")))
        s["sc2_marine_hit"] = lambda: _normalize(_hit_impact(0.15, 140, rng=rng("ma_h")))
        s["sc2_marauder_fire"] = lambda: _normalize(_gun_crack(0.26, 128, rng=rng("mr_f"), heavy=1.35))
        s["sc2_marauder_hit"] = lambda: _normalize(_hit_impact(0.19, 112, rng=rng("mr_h")))
        s["sc2_hellion_fire"] = lambda: _normalize(_flame_launch(0.40, rng=rng("he_f")))
        s["sc2_hellion_hit"] = lambda: _normalize(_burn_hit(0.28, 130, rng=rng("he_h")))
        s["sc2_siege_tank_fire"] = lambda: _normalize(_charge_blast(0.70, 68, rng=rng("st_f"), heavy=1.6))
        s["sc2_siege_tank_hit"] = lambda: _normalize(_explosive_hit(0.36, 64, rng=rng("st_h")))
        s["sc2_viking_fire"] = lambda: _normalize(_double_shot(0.24, 205, rng=rng("vi_f"), heavy=0.85, gap=0.060))
        s["sc2_viking_hit"] = lambda: _normalize(_hit_impact(0.15, 150, rng=rng("vi_h")))
        s["sc2_battlecruiser_fire"] = lambda: _normalize(_mix(_charge_blast(0.80, 64, rng=rng("bc_f"), heavy=1.7), 0.5 * _plasma(0.5, 1600, 300, rng=rng("bc_f2"))))
        s["sc2_battlecruiser_hit"] = lambda: _normalize(_explosive_hit(0.38, 60, rng=rng("bc_h")))
        s["sc2_reaper_fire"] = lambda: _normalize(_double_shot(0.26, 215, rng=rng("rp_f"), heavy=0.8, gap=0.085))
        s["sc2_reaper_hit"] = lambda: _normalize(_hit_impact(0.14, 160, rng=rng("rp_h")))
        s["sc2_ghost_fire"] = lambda: _normalize(_gun_crack(0.24, 188, rng=rng("gh_f"), heavy=0.85))
        s["sc2_ghost_hit"] = lambda: _normalize(_mix(_hit_impact(0.17, 152, rng=rng("gh_h")), 0.30 * _clang(0.18, 1500, rng=rng("gh_h2"))))
        s["sc2_hellbat_mfire"] = lambda: _normalize(_flame_launch(0.44, rng=rng("hb_f")))
        s["sc2_hellbat_mhit"] = lambda: _normalize(_burn_hit(0.30, 120, rng=rng("hb_h")))
        s["sc2_widow_mine_fire"] = lambda: _normalize(_missile_launch(0.42, rng=rng("wm_f")))
        s["sc2_widow_mine_hit"] = lambda: _normalize(_explosive_hit(0.36, 66, rng=rng("wm_h")))
        s["sc2_thor_fire"] = lambda: _normalize(_mix(_charge_blast(0.75, 66, rng=rng("th_f"), heavy=1.7), 0.6 * _gun_crack(0.3, 150, rng=rng("th_f2"), heavy=1.2)))
        s["sc2_thor_hit"] = lambda: _normalize(_explosive_hit(0.38, 62, rng=rng("th_h")))
        s["sc2_cyclone_fire"] = lambda: _normalize(_double_shot(0.22, 212, rng=rng("cy_f"), heavy=0.9, gap=0.050))
        s["sc2_cyclone_hit"] = lambda: _normalize(_mix(_hit_impact(0.15, 145, rng=rng("cy_h")), 0.3 * _clang(0.14, 1700, rng=rng("cy_h2"))))
        s["sc2_banshee_fire"] = lambda: _normalize(_mix(_plasma(0.22, 1650, 320, rng=rng("ba_f")), 0.4 * _gun_crack(0.18, 160, rng=rng("ba_f2"), heavy=0.8)))
        s["sc2_banshee_hit"] = lambda: _normalize(_energy_hit(0.18, 980, rng=rng("ba_h")))
        s["sc2_liberator_fire"] = lambda: _normalize(_charge_blast(0.62, 78, rng=rng("li_f"), heavy=1.4))
        s["sc2_liberator_hit"] = lambda: _normalize(_explosive_hit(0.32, 72, rng=rng("li_h")))
        s["sc2_missile_turret_fire"] = lambda: _normalize(_missile_launch(0.38, rng=rng("mt_f")))
        s["sc2_missile_turret_hit"] = lambda: _normalize(_explosive_hit(0.30, 80, rng=rng("mt_h")))
        s["sc2_auto_turret_fire"] = lambda: _normalize(_double_shot(0.22, 200, rng=rng("at_f"), heavy=0.85, gap=0.055))
        s["sc2_auto_turret_hit"] = lambda: _normalize(_hit_impact(0.15, 148, rng=rng("at_h")))
        # Protoss
        s["sc2_photon_cannon_fire"] = lambda: _normalize(_plasma(0.32, 1750, 260, rng=rng("pc_f")))
        s["sc2_photon_cannon_hit"] = lambda: _normalize(_energy_hit(0.21, 860, rng=rng("pc_h")))
        s["sc2_zealot_mfire"] = lambda: _normalize(_blade_launch(0.24, 450, 3200, rng=rng("ze_f"), glow=True))
        s["sc2_zealot_mhit"] = lambda: _normalize(_blade_hit(0.22, 520, rng=rng("ze_h"), glow=True))
        s["sc2_stalker_fire"] = lambda: _normalize(_plasma(0.28, 1720, 250, rng=rng("sk_f")))
        s["sc2_stalker_hit"] = lambda: _normalize(_energy_hit(0.20, 660, rng=rng("sk_h")))
        s["sc2_sentry_fire"] = lambda: _normalize(_plasma(0.40, 900, 2400, rng=rng("se_f")))
        s["sc2_sentry_hit"] = lambda: _normalize(_mix(_energy_hit(0.20, 800, rng=rng("se_h")), 0.35 * _modes([1900, 2800], [0.14, 0.08], [0.04, 0.03], 0.18, attack=0.001)))
        s["sc2_immortal_fire"] = lambda: _normalize(_mix(_plasma(0.42, 1300, 180, rng=rng("im_f")), 0.6 * _impact(0.4, 75, metal=0.25, rng=rng("im_f2"))))
        s["sc2_immortal_hit"] = lambda: _normalize(_mix(_energy_hit(0.26, 540, rng=rng("im_h")), 0.6 * _explosive_hit(0.26, 82, rng=rng("im_h2"))))
        s["sc2_colossus_fire"] = lambda: _normalize(_beam_launch(0.50, 720, rng=rng("cl_f")))
        s["sc2_colossus_hit"] = lambda: _normalize(_mix(_burn_hit(0.26, 135, rng=rng("cl_h")), 0.4 * _energy_hit(0.2, 900, rng=rng("cl_h2"))))
        s["sc2_phoenix_fire"] = lambda: _normalize(_plasma(0.16, 2450, 800, rng=rng("ph_f")))
        s["sc2_phoenix_hit"] = lambda: _normalize(_energy_hit(0.15, 1280, rng=rng("ph_h")))
        s["sc2_void_ray_fire"] = lambda: _normalize(_beam_launch(0.60, 560, rng=rng("vr_f")))
        s["sc2_void_ray_hit"] = lambda: _normalize(_mix(_burn_hit(0.28, 125, rng=rng("vr_h")), 0.45 * _energy_hit(0.22, 780, rng=rng("vr_h2"))))
        s["sc2_carrier_fire"] = lambda: _normalize(_plasma(0.20, 2150, 640, rng=rng("ca_f")))
        s["sc2_carrier_hit"] = lambda: _normalize(_energy_hit(0.18, 1080, rng=rng("ca_h")))
        s["sc2_dark_templar_mfire"] = lambda: _normalize(_blade_launch(0.28, 300, 2600, rng=rng("dt_f"), glow=True))
        s["sc2_dark_templar_mhit"] = lambda: _normalize(_blade_hit(0.26, 380, rng=rng("dt_h"), glow=True))
        s["sc2_archon_mfire"] = lambda: _normalize(_mix(_plasma(0.35, 1050, 190, rng=rng("ar_f")), 0.4 * _warp_field(0.35, 170, rng=rng("ar_f2"))))
        s["sc2_archon_mhit"] = lambda: _normalize(_mix(_energy_hit(0.24, 500, rng=rng("ar_h")), 0.6 * _explosive_hit(0.24, 80, rng=rng("ar_h2"))))
        s["sc2_adept_fire"] = lambda: _normalize(_mix(_plasma(0.26, 1950, 420, rng=rng("ad_f")), 0.35 * _whoosh(0.22, 600, 2600, rng=rng("ad_f2"))))
        s["sc2_adept_hit"] = lambda: _normalize(_energy_hit(0.19, 960, rng=rng("ad_h")))
        s["sc2_oracle_fire"] = lambda: _normalize(_beam_launch(0.45, 1020, rng=rng("or_f")))
        s["sc2_oracle_hit"] = lambda: _normalize(_mix(_energy_hit(0.20, 880, rng=rng("or_h")), 0.35 * _burn_hit(0.2, 140, rng=rng("or_h2"))))
        s["sc2_tempest_fire"] = lambda: _normalize(_mix(_plasma(0.45, 1000, 160, rng=rng("te_f")), 0.5 * _charge_blast(0.5, 85, rng=rng("te_f2"), heavy=1.2)))
        s["sc2_tempest_hit"] = lambda: _normalize(_mix(_explosive_hit(0.36, 68, rng=rng("te_h")), 0.4 * _energy_hit(0.22, 640, rng=rng("te_h2"))))
        # Zerg
        s["sc2_spine_crawler_fire"] = lambda: _normalize(_spit_launch(0.32, 205, 118, rng=rng("sp_f"), thwip=True))
        s["sc2_spine_crawler_hit"] = lambda: _normalize(_bio_hit(0.19, 122, rng=rng("sp_h")))
        s["sc2_spore_crawler_fire"] = lambda: _normalize(_spit_launch(0.34, 175, 100, rng=rng("spo_f"), thwip=True))
        s["sc2_spore_crawler_hit"] = lambda: _normalize(_bio_hit(0.20, 116, rng=rng("spo_h")))
        s["sc2_zergling_mfire"] = lambda: _normalize(_blade_launch(0.15, 260, 1750, rng=rng("zl_f")))
        s["sc2_zergling_mhit"] = lambda: _normalize(_claw_hit(0.17, rng=rng("zl_h")))
        s["sc2_baneling_mfire"] = lambda: _normalize(_zerg_v2(0.26, 310, 175, z_form, rng=rng("bn_f"), growl=0.55, breath=0.35))
        s["sc2_baneling_mhit"] = lambda: _normalize(_mix(_explosive_hit(0.30, 82, rng=rng("bn_h")), 0.55 * _bio_hit(0.2, 115, rng=rng("bn_h2"))))
        s["sc2_roach_fire"] = lambda: _normalize(_spit_launch(0.32, 145, 82, rng=rng("ro_f")))
        s["sc2_roach_hit"] = lambda: _normalize(_bio_hit(0.19, 122, rng=rng("ro_h")))
        s["sc2_hydralisk_fire"] = lambda: _normalize(_spit_launch(0.28, 235, 132, rng=rng("hy_f"), thwip=True))
        s["sc2_hydralisk_hit"] = lambda: _normalize(_bio_hit(0.18, 132, rng=rng("hy_h")))
        s["sc2_mutalisk_fire"] = lambda: _normalize(_spit_launch(0.26, 275, 162, rng=rng("mu_f"), thwip=True))
        s["sc2_mutalisk_hit"] = lambda: _normalize(_mix(_bio_hit(0.16, 128, rng=rng("mu_h")), 0.35 * _energy_hit(0.14, 1520, rng=rng("mu_h2"))))
        s["sc2_corrupter_fire"] = lambda: _normalize(_spit_launch(0.34, 200, 112, rng=rng("cr_f"), thwip=True))
        s["sc2_corrupter_hit"] = lambda: _normalize(_bio_hit(0.20, 118, rng=rng("cr_h")))
        s["sc2_queen_fire"] = lambda: _normalize(_mix(_spit_launch(0.30, 215, 122, rng=rng("qu_f"), thwip=True), 0.3 * _whoosh(0.24, 500, 2400, rng=rng("qu_f2"))))
        s["sc2_queen_hit"] = lambda: _normalize(_bio_hit(0.18, 128, rng=rng("qu_h")))
        s["sc2_ultralisk_mfire"] = lambda: _normalize(_blade_launch(0.32, 175, 1350, rng=rng("ul_f")))
        s["sc2_ultralisk_mhit"] = lambda: _normalize(_mix(_claw_hit(0.24, rng=rng("ul_h")), 0.6 * _impact(0.24, 58, metal=0.15, rng=rng("ul_h2"))))
        s["sc2_ravager_fire"] = lambda: _normalize(_spit_launch(0.40, 125, 72, rng=rng("ra_f")))
        s["sc2_ravager_hit"] = lambda: _normalize(_mix(_explosive_hit(0.26, 88, rng=rng("ra_h")), 0.5 * _bio_hit(0.2, 108, rng=rng("ra_h2"))))
        s["sc2_lurker_fire"] = lambda: _normalize(_spit_launch(0.36, 118, 68, rng=rng("lu_f")))
        s["sc2_lurker_hit"] = lambda: _normalize(_bio_hit(0.22, 102, rng=rng("lu_h")))
        s["sc2_brood_lord_fire"] = lambda: _normalize(_mix(_missile_launch(0.42, rng=rng("bl_f")), 0.5 * _spit_launch(0.3, 170, 100, rng=rng("bl_f2"))))
        s["sc2_brood_lord_hit"] = lambda: _normalize(_mix(_bio_hit(0.22, 112, rng=rng("bl_h")), 0.45 * _explosive_hit(0.24, 92, rng=rng("bl_h2"))))
        s["sc2_locust_mfire"] = lambda: _normalize(_blade_launch(0.16, 240, 1700, rng=rng("lo_f")))
        s["sc2_locust_mhit"] = lambda: _normalize(_claw_hit(0.17, rng=rng("lo_h")))

        # ---- Spell / research / upgrade voices (fill every style.txt ref) ----
        def _sc2_confirm(key, base):
            return lambda: _normalize(_reverb(_ui_confirm(0.45, base), 0.4, 0.12, wet=0.2))

        def _sc2_up(key, base):
            return lambda: _normalize(_mix(
                _clang(0.35, base, bright=1.1, rng=rng(key)),
                _place(_ui_confirm(0.30, base * 2.0), 0.08)))

        s["sc2_abduct"] = lambda: _normalize(_mix(
            _warp_field(0.65, 240, rng=rng("ab")),
            _servo(0.45, 900, 220, rng=rng("ab2")) * 0.6))
        s["sc2_blinding_cloud"] = lambda: _normalize(_mix(
            _noise(0.75, lo=200, hi=2200, resonant=600, q=2, rng=rng("bc")),
            _env(_noise(0.70, lo=500, hi=4000, rng=rng("bc2")) * np.linspace(0.2, 1.0, _n(0.70)), 0.08, 0.30, 0.35, 0.25)))
        s["sc2_blink"] = lambda: _normalize(_mix(_warp_field(0.35, 760, rng=rng("bl")), _whoosh(0.30, 1800, 500, rng=rng("bl2"))))
        s["sc2_chronoboost"] = lambda: _normalize(_mix(_psi(0.55, 880), _place(_sine(1320, 0.35, sweep=1.5), 0.10)))
        s["sc2_cloaking_field"] = lambda: _normalize(_warp_field(0.70, 300, rng=rng("cf")))
        s["sc2_corrosive_bile"] = lambda: _normalize(_mix(
            _spit_launch(0.45, 135, 65, rng=rng("cb")),
            _impact(0.40, 75, metal=0.2, rng=rng("cb2"))))
        s["sc2_corruption"] = lambda: _normalize(_mix(
            _zerg_v2(0.60, 140, 70, z_form, rng=rng("co"), growl=0.5, breath=0.4),
            _noise(0.55, lo=350, hi=2600, resonant=800, q=3, rng=rng("co2"))))
        s["sc2_emp_round"] = lambda: _normalize(_reverb(_mix(
            _plasma(0.55, 980, 140, rng=rng("emp")),
            _impact(0.50, 90, metal=0.5, rng=rng("emp2"))), 0.55, 0.18, wet=0.3))
        s["sc2_feedback"] = lambda: _normalize(_mix(_psi(0.45, 840), _plasma(0.40, 2600, 430, rng=rng("fb"))))
        s["sc2_force_field"] = lambda: _normalize(_mix(
            _warp_field(0.55, 620, rng=rng("ff")),
            _modes([1450, 2170], [0.16, 0.10], [0.30, 0.20], 0.50)))
        s["sc2_fungal_growth"] = lambda: _normalize(_mix(
            _zerg_v2(0.60, 125, 62, z_form, rng=rng("fg"), growl=0.55, breath=0.45),
            _noise(0.55, lo=300, hi=2000, rng=rng("fg2"))))
        s["sc2_guardian_shield"] = lambda: _normalize(_mix(
            _warp_field(0.60, 520, rng=rng("gs")),
            _clang(0.45, 700, bright=0.8, rng=rng("gs2")) * 0.5))
        s["sc2_lock_on"] = lambda: _normalize(_mix(
            _servo(0.55, 400, 2400, rng=rng("lo")),
            _place(_modes([2600, 3400], [0.14, 0.09], [0.12, 0.08], 0.35), 0.40)))
        s["sc2_neural_parasite"] = lambda: _normalize(_reverb(_mix(_psi(0.70, 380), _zerg_v2(0.60, 150, 85, z_form, rng=rng("np"), growl=0.45, breath=0.3)), 0.55, 0.18, wet=0.35))
        s["sc2_oracle_pulsar"] = lambda: _normalize(_beam_launch(0.55, 1150, rng=rng("op")))
        s["sc2_oracle_revelation"] = lambda: _normalize(_mix(
            _plasma(0.50, 650, 2300, rng=rng("orev")),
            _modes([2800, 3900], [0.13, 0.09], [0.35, 0.25], 0.55)))
        s["sc2_parasitic_bomb"] = lambda: _normalize(_reverb(_mix(
            _charge_blast(0.70, 70, rng=rng("pb"), heavy=1.5),
            _zerg_v2(0.55, 180, 90, z_form, rng=rng("pb2"), growl=0.5, breath=0.35)), 0.65, 0.2, wet=0.3))
        s["sc2_psionic_storm"] = lambda: _normalize(_reverb(_mix(
            _noise(0.95, lo=440, hi=6600, resonant=1500, q=4, rng=rng("ps")),
            _plasma(0.85, 1100, 170, rng=rng("ps2")),
            _gun_crack(0.20, 120, rng=rng("ps3")) * 0.5), 0.75, 0.22, wet=0.35))
        s["sc2_purification_nova"] = lambda: _normalize(_reverb(_mix(
            _charge_blast(0.85, 58, rng=rng("pn"), heavy=1.8),
            _plasma(0.70, 1200, 180, rng=rng("pn2"))), 0.75, 0.24, wet=0.32))
        s["sc2_scan"] = lambda: _normalize(_mix(
            _servo(0.45, 350, 2100, rng=rng("scn")),
            _place(_modes([2300, 3100], [0.15, 0.10], [0.10, 0.07], 0.30), 0.34)))
        s["sc2_seeker_missile"] = lambda: _normalize(_missile_launch(0.55, rng=rng("sm")))
        s["sc2_spawn_larva"] = lambda: _normalize(_zerg_v2(0.55, 85, 58, z_form, rng=rng("sl"), growl=0.45, breath=0.45))
        s["sc2_spawn_locusts"] = lambda: _normalize(_mix(
            _zerg_v2(0.45, 165, 105, z_form, rng=rng("slo"), growl=0.5, breath=0.4),
            _whoosh(0.35, 800, 3200, rng=rng("slo2"))))
        s["sc2_steady_targeting"] = lambda: _normalize(_mix(
            _servo(0.50, 500, 1700, rng=rng("st")),
            _place(_ui_confirm(0.30, 1100), 0.38)))
        s["sc2_stimpack"] = lambda: _normalize(_mix(
            _servo(0.28, 550, 1650, rng=rng("stimp")),
            _gun_crack(0.16, 165, rng=rng("stimp2"), heavy=0.7)))
        s["sc2_tempest_disruption"] = lambda: _normalize(_mix(
            _plasma(0.60, 900, 170, rng=rng("td")),
            _warp_field(0.55, 210, rng=rng("td2")) * 0.7))
        s["sc2_time_warp"] = lambda: _normalize(_reverb(_mix(
            _warp_field(0.80, 190, rng=rng("tw")),
            _modes([1150, 1720, 2580], [0.16, 0.11, 0.07], [0.55, 0.42, 0.30], 0.80)), 0.6, 0.2, wet=0.32))
        s["sc2_transfuse"] = lambda: _normalize(_mix(_psi(0.60, 540), _zerg_v2(0.50, 110, 78, z_form, rng=rng("tr"), growl=0.35, breath=0.3)))
        s["sc2_yamato"] = lambda: _normalize(_reverb(_mix(
            _charge_blast(0.90, 58, rng=rng("ya"), heavy=1.9),
            _plasma(0.70, 1250, 190, rng=rng("ya2"))), 0.75, 0.24, wet=0.32))
        s["sc2_auto_turret"] = lambda: _normalize(_double_shot(0.26, 195, rng=rng("at"), heavy=0.9, gap=0.060))
        s["sc2_baneling_speed"] = _sc2_confirm("bns", 500)
        s["sc2_metabolic_boost"] = _sc2_confirm("met", 620)
        s["sc2_muscular_augments"] = _sc2_confirm("mus", 560)
        s["sc2_warp_research"] = _sc2_confirm("warp_r", 720)
        for _tier, _base in ((1, 520), (2, 640), (3, 770)):
            s["sc2_infantry_armor_%d" % _tier] = _sc2_up("ia%d" % _tier, _base - 180)
            s["sc2_infantry_weapons_%d" % _tier] = lambda b=_base, t=_tier: _normalize(_mix(
                _gun_crack(0.24, 150 - 12 * t, rng=rng("iw%d" % t), heavy=0.9 + 0.1 * t),
                _place(_ui_confirm(0.28, b), 0.09)))
        s["sc2_air_armor_1"] = _sc2_up("aa1", 380)
        s["sc2_air_weapons_1"] = lambda: _normalize(_mix(_charge_blast(0.45, 88, rng=rng("aw1"), heavy=1.15), _place(_ui_confirm(0.28, 880), 0.08)))
        s["sc2_flyer_attacks_1"] = lambda: _normalize(_mix(_charge_blast(0.45, 88, rng=rng("fa1"), heavy=1.15), _place(_ui_confirm(0.28, 840), 0.08)))
        s["sc2_ship_weapons_1"] = lambda: _normalize(_charge_blast(0.50, 82, rng=rng("sw1"), heavy=1.25))
        s["sc2_ground_armor_1"] = _sc2_up("ga1", 330)
        s["sc2_ground_weapons_1"] = lambda: _normalize(_mix(_charge_blast(0.50, 80, rng=rng("gw1"), heavy=1.25), _place(_ui_confirm(0.28, 700), 0.08)))
        s["sc2_carapace_1"] = _sc2_up("car1", 290)
        s["sc2_melee_1"] = lambda: _normalize(_mix(
            _blade_launch(0.26, 220, 1900, rng=rng("me1")),
            _place(_ui_confirm(0.28, 660), 0.09)))
        s["sc2_missile_1"] = lambda: _normalize(_mix(_missile_launch(0.42, rng=rng("mi1")), _place(_ui_confirm(0.28, 760), 0.10)))
        s["sc2_shields_1"] = _sc2_up("sh1", 610)
        s["sc2_vehicle_plating_1"] = _sc2_up("vp1", 310)
        s["sc2_vehicle_weapons_1"] = lambda: _normalize(_mix(_charge_blast(0.55, 76, rng=rng("vw1"), heavy=1.35), _place(_ui_confirm(0.28, 720), 0.08)))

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
        # ---- Spell / upgrade voices (fill every style.txt ref) ----
        def _wc1_up(key, base):
            return lambda: _normalize(_mix(
                _clang(0.35, base, bright=0.95, rng=rng(key)),
                _place(_fanfare(0.45, (196.0, 246.94), dark=True), 0.08)))
        s["wc1_armor_1"] = _wc1_up("arm1", 360)
        s["wc1_weapons_1"] = lambda: _normalize(_mix(_clang(0.35, 520, bright=1.0, rng=rng("w1")), _whoosh(0.22, 500, 3200, rng=rng("w1b"))))
        s["wc1_weapons_2"] = lambda: _normalize(_mix(_clang(0.40, 620, bright=1.1, rng=rng("w2")), _whoosh(0.22, 600, 3600, rng=rng("w2b"))))
        s["wc1_fireball"] = lambda: _normalize(_reverb(_mix(
            _rumble(0.60, 45, 300, rng=rng("fb")),
            _noise(0.60, lo=180, hi=3200, resonant=460, q=2, rng=rng("fb2")),
            _impact(0.38, 82, metal=0.15, rng=rng("fb3"))), 0.55, 0.18, wet=0.3))
        s["wc1_heal"] = lambda: _normalize(_reverb(_mix(_chime(0.65, 587.33), _psi(0.55, 440)), 0.55, 0.18, wet=0.3))
        s["wc1_holy_light"] = lambda: _normalize(_reverb(_mix(_chime(0.80, 659.25), _chime(0.65, 987.77)), 0.65, 0.2, wet=0.35))
        s["wc1_death_spell"] = lambda: _normalize(_reverb(_mix(
            _formant(0.65, 105, 48, [(320, 170, 0.5), (860, 240, 0.28)], rng=rng("ds"), growl=0.45, breath=0.3),
            _chime(0.55, 311.13, dark=True)), 0.6, 0.2, wet=0.35))
        s["wc1_paralyze"] = lambda: _normalize(_mix(
            _psi(0.50, 290, dark=True),
            _noise(0.45, lo=700, hi=6000, rng=rng("pa")) * np.exp(-np.arange(_n(0.45)) / (0.12 * SR))))
        s["wc1_invisibility"] = lambda: _normalize(_reverb(_mix(
            _warp_field(0.60, 340, rng=rng("inv")),
            _chime(0.50, 1046.5, dark=True) * 0.6), 0.5, 0.16, wet=0.3))
        s["wc1_raise_dead"] = lambda: _normalize(_reverb(_mix(
            _formant(0.70, 95, 50, [(300, 170, 0.5), (800, 240, 0.28)], rng=rng("rd"), growl=0.5, breath=0.35),
            _rumble(0.60, 35, 160, rng=rng("rd2"))), 0.6, 0.2, wet=0.35))
        s["wc1_scry_detect"] = lambda: _normalize(_mix(
            _psi(0.55, 740),
            _place(_modes([2400, 3300], [0.14, 0.09], [0.25, 0.18], 0.40), 0.15)))
        s["wc1_summon_daemon"] = lambda: _normalize(_reverb(_mix(
            _formant(0.85, 85, 42, [(280, 170, 0.55), (750, 230, 0.3)], rng=rng("sd"), growl=0.6, breath=0.35),
            _rumble(0.75, 30, 140, rng=rng("sd2")),
            _noise(0.70, lo=250, hi=2400, rng=rng("sd3"))), 0.7, 0.22, wet=0.35))
        s["wc1_summon_elemental"] = lambda: _normalize(_reverb(_mix(
            _noise(0.75, lo=300, hi=3800, resonant=700, q=3, rng=rng("se")),
            _impact(0.55, 75, metal=0.2, rng=rng("se2")),
            _whoosh(0.60, 400, 3400, rng=rng("se3"))), 0.65, 0.2, wet=0.3))
        s["wc1_improved_lumber"] = lambda: _normalize(_mix(
            _impact(0.20, 115, metal=0.1, rng=rng("il")),
            _place(_impact(0.20, 130, metal=0.1, rng=rng("il2")), 0.13),
            _place(_clang(0.25, 800, bright=0.9, rng=rng("il3")), 0.24)))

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
        # ---- Spell / upgrade voices (fill every style.txt ref) ----
        def _wc2_up(key, base):
            return lambda: _normalize(_mix(
                _clang(0.38, base, bright=0.95, rng=rng(key)),
                _place(_fanfare(0.50, (196.0, 261.63), dark=True), 0.08)))
        s["wc2_armor_1"] = _wc2_up("arm1", 380)
        s["wc2_weapons_1"] = lambda: _normalize(_mix(_clang(0.36, 560, bright=1.05, rng=rng("w1")), _whoosh(0.22, 550, 3400, rng=rng("w1b"))))
        s["wc2_weapons_2"] = lambda: _normalize(_mix(_clang(0.42, 660, bright=1.15, rng=rng("w2")), _whoosh(0.22, 650, 3800, rng=rng("w2b"))))
        s["wc2_blizzard"] = lambda: _normalize(_reverb(_mix(
            _noise(0.95, lo=600, hi=8000, resonant=2400, q=3, rng=rng("blz")),
            _whoosh(0.85, 900, 5200, rng=rng("blz2")),
            _impact(0.60, 90, metal=0.25, rng=rng("blz3"))), 0.8, 0.24, wet=0.32))
        s["wc2_bloodlust"] = lambda: _normalize(_reverb(_mix(
            _horn(0.70, 146.83, dark=True),
            _formant(0.60, 130, 85, [(380, 180, 0.5), (980, 250, 0.28)], rng=rng("bl"), growl=0.45, breath=0.3),
            _chime(0.55, 523.25, dark=True) * 0.6), 0.65, 0.2, wet=0.32))
        s["wc2_death_coil"] = lambda: _normalize(_reverb(_mix(
            _formant(0.65, 108, 52, [(340, 170, 0.5), (900, 240, 0.28)], rng=rng("dc"), growl=0.45, breath=0.3),
            _chime(0.55, 311.13, dark=True)), 0.6, 0.2, wet=0.35))
        s["wc2_eye_of_kilrogg"] = lambda: _normalize(_mix(
            _psi(0.60, 690),
            _place(_modes([2600, 3500], [0.13, 0.09], [0.30, 0.20], 0.45), 0.18)))
        s["wc2_haste"] = lambda: _normalize(_mix(
            _whoosh(0.55, 500, 4200, rng=rng("ha")),
            _horn(0.50, 220.0, dark=True) * 0.7))
        s["wc2_heal"] = lambda: _normalize(_reverb(_mix(_chime(0.70, 587.33), _psi(0.60, 466.16)), 0.6, 0.2, wet=0.3))
        s["wc2_holy_light"] = lambda: _normalize(_reverb(_mix(_chime(0.85, 659.25), _chime(0.70, 987.77), _psi(0.70, 523.25)), 0.7, 0.22, wet=0.35))
        s["wc2_invisibility"] = lambda: _normalize(_reverb(_mix(
            _warp_field(0.65, 350, rng=rng("inv")),
            _chime(0.55, 1046.5, dark=True) * 0.6), 0.55, 0.18, wet=0.3))
        s["wc2_polymorph"] = lambda: _normalize(_mix(
            _psi(0.60, 520, dark=True),
            _sine(880, 0.45, sweep=0.45) * 0.6,
            _whoosh(0.40, 1200, 2400, rng=rng("po"))))
        s["wc2_raise_dead"] = lambda: _normalize(_reverb(_mix(
            _formant(0.75, 92, 48, [(295, 170, 0.5), (790, 240, 0.28)], rng=rng("rd"), growl=0.55, breath=0.35),
            _rumble(0.65, 35, 150, rng=rng("rd2"))), 0.65, 0.22, wet=0.35))
        s["wc2_scryer_detect"] = lambda: _normalize(_mix(
            _psi(0.55, 760),
            _place(_modes([2500, 3400], [0.14, 0.09], [0.28, 0.20], 0.42), 0.15)))
        s["wc2_slow"] = lambda: _normalize(_mix(
            _sine(520, 0.60, sweep=0.45),
            _noise(0.55, lo=500, hi=3200, rng=rng("sl")) * np.exp(-np.arange(_n(0.55)) / (0.20 * SR))))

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
        # ---- Spell / upgrade voices (fill every style.txt ref) ----
        def _wc3_up(key, base):
            return lambda: _normalize(_mix(
                _clang(0.40, base, bright=1.0, rng=rng(key)),
                _place(_fanfare(0.55, (196.0, 261.63, 329.63), dark=True), 0.08)))

        def _wc3_death(key):
            return lambda: _normalize(_reverb(_mix(
                _formant(0.65, 105, 50, [(335, 170, 0.5), (890, 240, 0.28)], rng=rng(key), growl=0.45, breath=0.3),
                _chime(0.55, 311.13, dark=True)), 0.6, 0.2, wet=0.35))

        s["wc3_armor_1"] = _wc3_up("arm1", 400)
        s["wc3_weapons_1"] = lambda: _normalize(_mix(_clang(0.38, 580, bright=1.05, rng=rng("w1")), _whoosh(0.22, 560, 3600, rng=rng("w1b"))))
        s["wc3_weapons_2"] = lambda: _normalize(_mix(_clang(0.44, 690, bright=1.15, rng=rng("w2")), _whoosh(0.22, 660, 4000, rng=rng("w2b"))))
        s["wc3_amplify_magic"] = lambda: _normalize(_mix(_psi(0.60, 720), _place(_modes([2100, 3000], [0.15, 0.10], [0.30, 0.20], 0.45), 0.15)))
        s["wc3_ancestral_spirit"] = lambda: _normalize(_reverb(_mix(_chime(0.80, 523.25), _chime(0.70, 783.99), _psi(0.65, 392.0)), 0.7, 0.22, wet=0.35))
        s["wc3_avatar"] = lambda: _normalize(_reverb(_mix(
            _horn(0.85, 130.81, dark=True),
            _impact(0.70, 65, metal=0.3, rng=rng("av")),
            _clang(0.55, 340, bright=0.85, rng=rng("av2"))), 0.7, 0.22, wet=0.3))
        s["wc3_blizzard"] = lambda: _normalize(_reverb(_mix(
            _noise(1.0, lo=600, hi=8200, resonant=2500, q=3, rng=rng("blz")),
            _whoosh(0.90, 900, 5400, rng=rng("blz2")),
            _impact(0.65, 88, metal=0.25, rng=rng("blz3"))), 0.85, 0.25, wet=0.32))
        s["wc3_brilliance"] = lambda: _normalize(_reverb(_mix(_chime(0.75, 659.25), _chime(0.65, 1046.5), _psi(0.60, 523.25)), 0.7, 0.22, wet=0.35))
        s["wc3_chain_lightning"] = lambda: _normalize(_reverb(_mix(
            _noise(0.55, lo=900, hi=10000, rng=rng("cl")) * np.exp(-np.arange(_n(0.55)) / (0.11 * SR)),
            _place(_noise(0.35, lo=1000, hi=9000, rng=rng("cl2")) * np.exp(-np.arange(_n(0.35)) / (0.08 * SR)), 0.22),
            _impact(0.50, 92, metal=0.55, rng=rng("cl3"))), 0.6, 0.2, wet=0.3))
        s["wc3_cripple"] = lambda: _normalize(_mix(
            _formant(0.60, 140, 70, [(400, 180, 0.5), (1000, 250, 0.28)], rng=rng("cr"), growl=0.45, breath=0.3),
            _sine(330, 0.50, sweep=0.5) * 0.5))
        s["wc3_curse"] = lambda: _normalize(_reverb(_mix(_chime(0.65, 293.66, dark=True), _formant(0.60, 120, 62, [(360, 170, 0.5), (940, 240, 0.28)], rng=rng("cu"), growl=0.4, breath=0.3)), 0.6, 0.2, wet=0.35))
        s["wc3_cyclone"] = lambda: _normalize(_mix(
            _noise(0.85, lo=250, hi=4200, resonant=650, q=2.5, rng=rng("cy")),
            _whoosh(0.80, 300, 3800, rng=rng("cy2"))))
        s["wc3_dark_ritual"] = lambda: _normalize(_reverb(_mix(
            _formant(0.75, 98, 52, [(310, 170, 0.5), (830, 240, 0.28)], rng=rng("dr"), growl=0.5, breath=0.35),
            _chime(0.65, 261.63, dark=True)), 0.65, 0.22, wet=0.35))
        s["wc3_death_coil"] = _wc3_death("dc")
        s["wc3_raise_dead"] = lambda: _normalize(_reverb(_mix(
            _formant(0.80, 90, 48, [(290, 170, 0.5), (780, 240, 0.28)], rng=rng("rd"), growl=0.55, breath=0.35),
            _rumble(0.70, 35, 150, rng=rng("rd2"))), 0.7, 0.24, wet=0.35))
        s["wc3_death_pact"] = lambda: _normalize(_mix(_necrotic := _formant(0.65, 112, 58, [(345, 170, 0.5), (915, 240, 0.28)], rng=rng("dp"), growl=0.45, breath=0.3), _place(_chime(0.55, 440.0, dark=True), 0.18)))
        s["wc3_dis_enchant"] = lambda: _normalize(_mix(
            _plasma(0.55, 1500, 300, rng=rng("de")),
            _noise(0.45, lo=1200, hi=8000, rng=rng("de2")) * np.exp(-np.arange(_n(0.45)) / (0.10 * SR))))
        s["wc3_dispel"] = lambda: _normalize(_mix(_chime(0.65, 783.99), _psi(0.55, 587.33)))
        s["wc3_divine_shield"] = lambda: _normalize(_reverb(_mix(
            _chime(0.85, 659.25), _chime(0.75, 987.77),
            _clang(0.60, 900, bright=1.0, rng=rng("dsh"))), 0.75, 0.24, wet=0.35))
        s["wc3_entangling_roots"] = lambda: _normalize(_mix(
            _noise(0.70, lo=200, hi=2000, resonant=450, q=3, rng=rng("er")),
            _whoosh(0.60, 350, 2400, rng=rng("er2"))))
        s["wc3_faerie_fire"] = lambda: _normalize(_mix(
            _plasma(0.50, 900, 2400, rng=rng("ff")),
            _modes([2900, 4100], [0.14, 0.09], [0.35, 0.25], 0.55)))
        s["wc3_farseye"] = lambda: _normalize(_mix(_psi(0.60, 700), _place(_modes([2500, 3400], [0.14, 0.09], [0.28, 0.20], 0.42), 0.16)))
        s["wc3_force_of_nature"] = lambda: _normalize(_reverb(_mix(
            _formant(0.80, 85, 50, [(270, 170, 0.5), (720, 230, 0.28)], rng=rng("fon"), growl=0.5, breath=0.35),
            _noise(0.70, lo=180, hi=1800, resonant=380, q=3, rng=rng("fon2"))), 0.7, 0.22, wet=0.32))
        s["wc3_frost_armor"] = lambda: _normalize(_mix(
            _modes([2400, 3300, 4700], [0.18, 0.12, 0.08], [0.45, 0.35, 0.25], 0.65),
            _noise(0.55, lo=1200, hi=8500, resonant=3200, q=4, rng=rng("fa"))))
        s["wc3_frost_nova"] = lambda: _normalize(_reverb(_mix(
            _modes([2200, 3000, 4200, 5800], [0.19, 0.15, 0.10, 0.06], [0.50, 0.40, 0.28, 0.18], 0.75),
            _impact(0.60, 95, metal=0.35, rng=rng("fn")),
            _noise(0.65, lo=900, hi=7000, resonant=2800, q=3, rng=rng("fn2"))), 0.7, 0.22, wet=0.3))
        s["wc3_healing_ward"] = lambda: _normalize(_reverb(_mix(_chime(0.75, 587.33), _psi(0.65, 466.16), _place(_chime(0.60, 880.0), 0.18)), 0.65, 0.22, wet=0.32))
        s["wc3_lightning_bolt"] = lambda: _normalize(_mix(
            _noise(0.40, lo=1000, hi=10000, rng=rng("lb")) * np.exp(-np.arange(_n(0.40)) / (0.09 * SR)),
            _impact(0.45, 95, metal=0.55, rng=rng("lb2"))))
        s["wc3_lightning_shield"] = lambda: _normalize(_mix(
            _noise(0.65, lo=800, hi=9000, rng=rng("ls")) * np.exp(-np.arange(_n(0.65)) / (0.22 * SR)),
            _warp_field(0.55, 480, rng=rng("ls2")) * 0.6))
        s["wc3_mana_burn"] = lambda: _normalize(_mix(_plasma(0.55, 1100, 200, rng=rng("mb")), _psi(0.50, 380, dark=True)))
        s["wc3_roar"] = lambda: _normalize(_reverb(_mix(
            _formant(0.80, 82, 52, [(265, 165, 0.55), (700, 230, 0.30)], rng=rng("ro"), growl=0.6, breath=0.3),
            _horn(0.70, 98.0, dark=True) * 0.7), 0.7, 0.22, wet=0.3))
        s["wc3_scout"] = lambda: _normalize(_mix(_psi(0.55, 740), _place(_modes([2600, 3600], [0.13, 0.09], [0.30, 0.20], 0.42), 0.15)))
        s["wc3_siphon_mana"] = lambda: _normalize(_mix(_psi(0.60, 620), _place(_sine(990, 0.45, sweep=1.4), 0.12)))
        s["wc3_slow"] = lambda: _normalize(_mix(_sine(540, 0.60, sweep=0.45), _noise(0.55, lo=520, hi=3300, rng=rng("sl")) * np.exp(-np.arange(_n(0.55)) / (0.20 * SR))))
        s["wc3_spell_steal"] = lambda: _normalize(_mix(_plasma(0.55, 1600, 350, rng=rng("ss")), _place(_chime(0.50, 1046.5), 0.16)))
        s["wc3_starfall"] = lambda: _normalize(_reverb(_mix(
            _noise(0.95, lo=500, hi=7000, resonant=1800, q=3, rng=rng("sf")),
            _whoosh(0.85, 700, 4800, rng=rng("sf2")),
            _impact(0.65, 85, metal=0.3, rng=rng("sf3"))), 0.8, 0.25, wet=0.32))
        s["wc3_stasis_trap"] = lambda: _normalize(_reverb(_mix(
            _modes([2300, 3200, 4600], [0.17, 0.12, 0.08], [0.60, 0.45, 0.32], 0.80),
            _warp_field(0.65, 520, rng=rng("st")) * 0.6), 0.65, 0.22, wet=0.3))
        s["wc3_storm_bolt"] = lambda: _normalize(_reverb(_mix(
            _noise(0.45, lo=900, hi=9000, rng=rng("sb")) * np.exp(-np.arange(_n(0.45)) / (0.10 * SR)),
            _impact(0.55, 90, metal=0.5, rng=rng("sb2")),
            _whoosh(0.40, 800, 4200, rng=rng("sb3"))), 0.6, 0.2, wet=0.3))
        s["wc3_summon_water_elemental"] = lambda: _normalize(_reverb(_mix(
            _noise(0.85, lo=300, hi=3600, resonant=750, q=3, rng=rng("swe")),
            _whoosh(0.75, 450, 3300, rng=rng("swe2")),
            _impact(0.55, 78, metal=0.15, rng=rng("swe3"))), 0.75, 0.24, wet=0.32))
        s["wc3_thunder_clap"] = lambda: _normalize(_reverb(_mix(
            _impact(0.80, 62, metal=0.35, rng=rng("tc")),
            _noise(0.70, lo=150, hi=3000, resonant=420, q=2, rng=rng("tc2")),
            _horn(0.65, 87.31, dark=True) * 0.7), 0.75, 0.26, wet=0.33))
        s["wc3_wind_walk"] = lambda: _normalize(_mix(
            _whoosh(0.65, 500, 3800, rng=rng("ww")),
            _warp_field(0.55, 390, rng=rng("ww2")) * 0.6))
    else:
        raise ValueError(era)

    # ---- Movement pairs: every bound unit needs <prefix>_move_<kind>_{0,1} ----
    _prefix = _MOVE_PREFIX[era]
    for _kind in _MOVE_KINDS_BY_ERA[era]:
        _builder = _MOVE_BUILDERS[_kind]
        for _var in (0, 1):
            def _make(builder=_builder, var=_var, kind=_kind, era_name=era):
                return lambda: _normalize(builder(_rng(era_name + ":mv_" + kind + "_" + str(var)), var))
            s["%s_move_%s_%d" % (_prefix, _kind, _var)] = _make()

    # ---- SC gathering / store / building ambience (SC1 & SC2 only) ----
    if era in ("starcraft1", "starcraft2"):
        for _kind, _builder in _SC_AMBIENT_BUILDERS.items():
            def _make_amb(builder=_builder, kind=_kind, era_name=era):
                return lambda: _normalize(builder(_rng(era_name + ":amb_" + kind), era_name))
            s["%s_%s" % (_prefix, _kind)] = _make_amb()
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
