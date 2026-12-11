"""Synthesize the sound-effect track for the Zip download animation.

All sounds are generated from scratch (no samples), timed to the same events
as the animation timeline in ../index.html. Output: 48 kHz stereo WAV, 17.5 s.

Usage: python3 make_sfx.py typing_times.json out.wav
"""
import json
import sys
import wave

import numpy as np

SR = 48000
DUR = 17.5
rng = np.random.default_rng(7)
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)


# ---------------- DSP helpers ----------------
def t_axis(d):
    return np.arange(int(SR * d)) / SR


def onepole_lp(x, cutoff):
    """One-pole low-pass. cutoff may be a scalar or per-sample array (Hz)."""
    c = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s)
        y[i] = s
    return y


def hp(x, cutoff):
    return x - onepole_lp(x, cutoff)


def bandpass(x, lo, hi):
    return onepole_lp(hp(x, lo), hi)


def env_ad(n, attack, decay_tau):
    t = np.arange(n) / SR
    e = np.exp(-np.maximum(t - attack, 0) / decay_tau)
    if attack > 0:
        e = np.where(t < attack, t / attack, e)
    return e


def place(sig, at, gain=1.0, pan=0.0):
    """Mix a mono signal into the stereo bus at time `at` (s). pan -1..1."""
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    gl = np.cos((pan + 1) * np.pi / 4)
    gr = np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(sig)] += sig * gl
    R[i:i + len(sig)] += sig * gr


# ---------------- Sound designs ----------------
def key_click(heavy=False):
    """Mechanical keyboard key: sharp click + short body thump."""
    d = 0.09
    t = t_axis(d)
    n = rng.standard_normal(len(t))
    click = hp(n, 2500) * np.exp(-t / 0.004)
    body_f = rng.uniform(180, 260) * (0.75 if heavy else 1)
    body = np.sin(2 * np.pi * body_f * t) * np.exp(-t / (0.025 if heavy else 0.015))
    clack = bandpass(n, 900, 3500) * np.exp(-np.maximum(t - 0.018, 0) / 0.006) * (t > 0.018) * 0.35
    s = click * 0.9 + body * (0.8 if heavy else 0.45) + clack
    return s / np.max(np.abs(s))


def mouse_click():
    t = t_axis(0.07)
    n = rng.standard_normal(len(t))
    a = hp(n, 3000) * np.exp(-t / 0.003)
    b = np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.006) * 0.5
    up = np.zeros_like(t)
    k = int(0.045 * SR)
    up[k:] = hp(n[k:], 4000) * np.exp(-(t[k:] - 0.045) / 0.002) * 0.5
    s = a + b + up
    return s / np.max(np.abs(s))


def whoosh(d, f0, f1, peak=0.6):
    """Filtered noise sweep with a swelling envelope."""
    t = t_axis(d)
    n = rng.standard_normal(len(t))
    p = t / d
    cut = f0 * (f1 / f0) ** p
    s = onepole_lp(hp(n, 120), cut)
    s = onepole_lp(s, cut * 1.5)
    e = np.where(p < peak, (p / peak) ** 2, ((1 - p) / (1 - peak)) ** 1.5)
    s *= e
    return s / (np.max(np.abs(s)) + 1e-9)


def riser(d):
    t = t_axis(d)
    p = t / d
    n = rng.standard_normal(len(t))
    noise = onepole_lp(hp(n, 400), 600 + 9000 * p ** 2) * p ** 2
    f = 220 * 2 ** (2 * p)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * p ** 3
    s = noise + tone
    return s / np.max(np.abs(s))


def thump(f=55, d=0.6):
    t = t_axis(d)
    f_inst = f + 90 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f_inst) / SR) * np.exp(-t / 0.18)
    n = onepole_lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.02) * 0.6
    s = s + n
    return s / np.max(np.abs(s))


def pluck(freq, d=0.45, bright=1.0):
    """Glassy bell-ish pluck from a few inharmonic partials."""
    t = t_axis(d)
    s = np.zeros_like(t)
    for ratio, amp, tau in [(1, 1, 0.25), (2.01, 0.45 * bright, 0.12), (3.98, 0.2 * bright, 0.06), (5.4, 0.08 * bright, 0.03)]:
        s += amp * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-t / tau)
    s *= np.minimum(t / 0.002, 1)
    return s / np.max(np.abs(s))


def pop(f0=900, f1=300, d=0.14):
    """Bubbly UI pop: fast downward pitch blip."""
    t = t_axis(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.025)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.04)
    s *= np.minimum(t / 0.001, 1)
    return s / np.max(np.abs(s))


def blip(f, d=0.12):
    t = t_axis(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) * np.minimum(t / 0.003, 1)
    return s


def shimmer(d=0.8):
    t = t_axis(d)
    s = np.zeros_like(t)
    for k, f in enumerate([2093, 2637, 3136, 3951, 4699]):
        st = k * d / 9
        m = t >= st
        tt = t[m] - st
        s[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.18) * 0.5
    n = onepole_lp(hp(rng.standard_normal(len(t)), 5000), 12000) * np.sin(np.pi * t / d) * 0.25
    s += n
    return s / np.max(np.abs(s))


def progress_tone(d):
    """Rising 'filling up' tone with a soft tremolo, for the download bar."""
    t = t_axis(d)
    p = t / d
    f = 330 * 2 ** (1.6 * p ** 1.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.2 + np.sin(3 * ph) * 0.08
    s *= 0.65 + 0.35 * np.sin(2 * np.pi * (8 + 10 * p) * t)
    s *= np.minimum(p / 0.08, 1) * np.minimum((1 - p) / 0.06, 1)
    return s / np.max(np.abs(s))


def success_chime():
    """Major arpeggio C-E-G-C plus a sparkle tail."""
    out = np.zeros(int(SR * 1.8))
    for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        s = pluck(f, 1.4, 0.9)
        i = int(k * 0.075 * SR)
        out[i:i + len(s)] += s[: len(out) - i] * (0.8 if k < 3 else 1.0)
    sp = shimmer(0.9)
    i = int(0.25 * SR)
    out[i:i + len(sp)] += sp * 0.35
    return out / np.max(np.abs(out))


def party_pop():
    """Confetti popper: burst + crackle of paper bits."""
    d = 1.4
    t = t_axis(d)
    n = rng.standard_normal(len(t))
    burst = onepole_lp(hp(n, 300), 6000) * np.exp(-t / 0.03)
    crackle = np.zeros_like(t)
    for _ in range(70):
        at = rng.exponential(0.25)
        i = int(at * SR)
        if i >= len(t) - 400:
            continue
        g = rng.uniform(0.1, 0.5) * np.exp(-at / 0.5)
        tt = np.arange(300) / SR
        crackle[i:i + 300] += hp(rng.standard_normal(300), 3000) * np.exp(-tt / 0.0015) * g
    s = burst + crackle
    return s / np.max(np.abs(s))


def pad(d):
    """Soft ambient pad: Cmaj9-ish chord, slow swell, gently detuned."""
    t = t_axis(d)
    s = np.zeros_like(t)
    for f in [130.81, 196.0, 246.94, 293.66, 329.63]:
        for det in (-0.6, 0.6):
            s += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6.28))
    s = onepole_lp(s, 900)
    s *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.15 * t)
    fade = np.minimum(t / 1.5, 1) * np.minimum((d - t) / 1.2, 1)
    s *= fade
    return s / np.max(np.abs(s))


def soft_kick():
    t = t_axis(0.35)
    f = 48 + 110 * np.exp(-t / 0.025)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
    return s


# ---------------- Timeline ----------------
def build(type_times, type_chars):
    # Ambient bed + light pulse for energy (kept quiet under the SFX)
    place(pad(DUR), 0.0, 0.10)
    for beat in np.arange(2.0, 16.6, 0.5):
        place(soft_kick(), beat, 0.10 if (beat * 2) % 2 == 0 else 0.05)

    # Intro: riser into the title, word plucks climbing a pentatonic scale
    place(riser(0.9), 0.0, 0.22)
    scale = [523.25, 587.33, 659.25, 783.99, 880.0]
    for i in range(17):
        oct_ = 2 ** (i // 5 * 0.5)
        place(pluck(scale[i % 5] * oct_, 0.35, 0.6), 0.15 + i * 0.07, 0.07, pan=-0.5 + i / 16)
    place(shimmer(0.7), 1.5, 0.18)                       # underline sweep

    # Chat window rises in
    place(whoosh(0.9, 200, 2500, 0.65), 0.85, 0.45)
    place(thump(52, 0.7), 1.65, 0.38)

    # Step chips appear
    place(whoosh(0.35, 800, 5000, 0.5), 1.4, 0.12)

    # Mouse clicks (input, send, download)
    for c, pan in [(2.55, 0.0), (8.35, 0.35), (12.75, 0.25)]:
        place(mouse_click(), c - 0.02, 0.55, pan)

    # Step chip activations
    for at, f in [(2.5, 880.0), (8.35, 987.77), (11.5, 1174.66), (14.2, 1318.5)]:
        place(blip(f, 0.15), at + 0.03, 0.10)

    # Typing: one key per Sinhala grapheme, spaces use a heavier spacebar
    for tm, ch in zip(type_times, type_chars):
        heavy = ch == ' '
        place(key_click(heavy), tm - 0.005, 0.50 if heavy else rng.uniform(0.36, 0.46), pan=rng.uniform(-0.25, 0.25))

    # Send: upward swoosh, bubble pop
    place(whoosh(0.45, 600, 7000, 0.35), 8.36, 0.35, pan=0.3)
    place(pop(700, 1300, 0.12), 8.55, 0.30, pan=0.3)

    # AI thinking: soft blips in sync with the dots
    for k, at in enumerate(np.arange(9.0, 9.95, 0.35)):
        place(blip([660, 740, 830][k % 3], 0.1), at, 0.07, -0.2)

    # Reply streams in: tiny ticks per word
    words = 12  # words in the AI reply
    for k in range(words):
        at = 10.0 + k * (1.4 / words)
        place(blip(rng.uniform(1900, 2300), 0.04), at, 0.05, -0.2)

    # File card pops + shine
    place(pop(450, 1100, 0.18), 11.5, 0.45)
    place(pop(300, 700, 0.12), 11.58, 0.2)
    place(shimmer(0.8), 11.9, 0.22)

    # Download: progress tone + zip icon flies up to the browser tray
    place(progress_tone(1.4), 12.8, 0.12)
    place(whoosh(1.2, 300, 6000, 0.55), 12.85, 0.35, pan=0.4)
    place(pop(1200, 600, 0.12), 14.0, 0.30, pan=0.7)    # lands in tray

    # Success
    place(success_chime(), 14.2, 0.45)
    place(party_pop(), 14.2, 0.35)
    place(whoosh(0.4, 900, 6000, 0.4), 14.28, 0.22, pan=0.6)   # toast slides in

    # Outro
    place(whoosh(0.8, 4000, 300, 0.3), 16.7, 0.18)


def main():
    data = json.load(open(sys.argv[1]))
    build(data['times'], data['chars'])
    mix = np.stack([L, R], axis=1)
    # gentle limiter + global fade-out for a clean loop
    peak = np.max(np.abs(mix))
    mix = mix / peak * 0.89
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    t = np.arange(N) / SR
    mix *= np.minimum((DUR - t) / 0.5, 1)[:, None]
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(sys.argv[2], 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    main()
