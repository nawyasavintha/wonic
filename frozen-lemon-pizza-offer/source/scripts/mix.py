"""Music bed + SFX + Sinhala voiceover (with ducking) for the 45.5 s Frozen Lemon ad."""
import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

V = sys.argv[1]; OUT = sys.argv[2]
XF = float(sys.argv[3]) if len(sys.argv) > 3 else 16.0   # global time where the menu part starts
SR = 44100; D = XF + 36.0; n = int(SR * D); t = np.arange(n) / SR
rng = np.random.default_rng(5)
def flt(x, k, f, o=2): return sosfilt(butter(o, f, btype=k, fs=SR, output='sos'), x)
def ks(d): return np.arange(int(d * SR)) / SR
def mf(m): return 440 * 2 ** ((m - 69) / 12)

M = np.zeros((n, 2)); FX = np.zeros((n, 2))
def put(buf, sig, ts, g=1.0, pan=0.5):
    i = int(ts * SR)
    if i >= n: return
    sig = sig[:n - i]
    buf[i:i + len(sig), 0] += sig * g * (1 - pan) * 1.4
    buf[i:i + len(sig), 1] += sig * g * pan * 1.4

# ---- music bed: 112 bpm, chords / bass / kick / hats / arpeggio ----
beat = 60 / 112
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
bar = 0
while bar * 4 * beat < D:
    t0 = bar * 4 * beat; ch = prog[bar % 4]; k = ks(4 * beat)
    pad = sum(np.sin(2 * np.pi * mf(m) * k * d) for m in ch for d in (0.997, 1.003)) / 6
    put(M, pad * np.minimum(1, k / 0.08) * np.exp(-np.maximum(k - 4 * beat + 0.15, 0) * 20) * 0.05, t0)
    for b in range(4):
        tb = t0 + b * beat; kk = ks(0.35)
        bass = np.sign(np.sin(2 * np.pi * mf(ch[0] - 12) * kk)) * 0.5 + np.sin(2 * np.pi * mf(ch[0] - 12) * kk)
        put(M, flt(bass, 'low', 600) * np.exp(-kk * 7) * 0.10, tb)
        put(M, np.sin(2 * np.pi * (50 + 90 * np.exp(-kk * 30)) * kk) * np.exp(-kk * 10) * 0.22, tb)
        hk = ks(0.05); put(M, flt(rng.normal(0, 1, len(hk)), 'high', 7000) * np.exp(-hk * 80) * 0.05, tb + beat / 2, 1, 0.65)
        if b in (1, 3):
            sk = ks(0.18); put(M, (flt(rng.normal(0, 1, len(sk)), 'band', [1500, 6000]) * np.exp(-sk * 22) + np.sin(2 * np.pi * 190 * sk) * np.exp(-sk * 30)) * 0.08, tb)
        for j, m in enumerate(ch):
            pk = ks(0.3); put(M, np.sin(2 * np.pi * mf(m + 12) * pk) * np.exp(-pk * 12) * 0.035, tb + j * beat / 3, 1, 0.35 + 0.15 * j)
    bar += 1

# ---- sound effects ----
def whoosh(d=0.5, lo=300, hi=3000): k = ks(d); return flt(rng.normal(0, 1, len(k)), 'band', [lo, hi]) * np.sin(np.pi * k / d) ** 2
def pop(f=900): k = ks(0.12); return np.sin(2 * np.pi * f * (1 + 2 * np.exp(-k * 40)) * k) * np.exp(-k * 30)
def boom(): k = ks(1.0); return np.sin(2 * np.pi * (40 + 60 * np.exp(-k * 8)) * k) * np.exp(-k * 4) + flt(rng.normal(0, 1, len(k)), 'low', 300) * np.exp(-k * 10) * 0.6
def ching(): k = ks(1.2); return sum(np.sin(2 * np.pi * f * k) * np.exp(-k * (3 + i)) for i, f in enumerate([2637, 3136, 3951, 5274])) * 0.6 + flt(rng.normal(0, 1, len(k)), 'band', [2000, 8000]) * np.exp(-k * 60)
def thud(): k = ks(0.4); return np.sin(2 * np.pi * (70 + 40 * np.exp(-k * 20)) * k) * np.exp(-k * 12) + flt(rng.normal(0, 1, len(k)), 'band', [200, 2000]) * np.exp(-k * 40) * 0.6
def slash(): k = ks(0.3); return flt(rng.normal(0, 1, len(k)), 'band', [2500, 9000]) * np.exp(-k * 14)
def ping(): k = ks(0.8); return np.sin(2 * np.pi * 1568 * k) * np.exp(-k * 6) + np.sin(2 * np.pi * 2093 * k) * np.exp(-k * 7) * 0.7
def chime(): k = ks(1.0); return sum(np.sin(2 * np.pi * f * k) * np.exp(-k * (4 + i)) for i, f in enumerate([1760, 2217, 2637]))
def boing(): k = ks(0.35); f = 180 + 120 * np.exp(-k * 6) * np.cos(2 * np.pi * 9 * k); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 7)

# offer scene (global time = offer time)
for ts, s, g in [(0.3, pop(700), .25), (0.5, whoosh(.5, 500, 4000), .15), (0.75, whoosh(.35), .18), (1.0, boom(), .45),
                 (1.4, whoosh(.8, 200, 2500), .28), (1.65, whoosh(.8, 200, 2500), .28), (2.4, pop(1100), .28),
                 (3.6, slash(), .2), (4.25, ching(), .28), (4.95, thud(), .4), (5.78, chime(), .2), (7.0, whoosh(.6, 250, 2500), .22), (7.45, ping(), .25)]:
    put(FX, s, ts, g)
# menu part starts at global 16.0
O = XF
for ts, s, g in [(0, whoosh(.5), .25), (0.45, boom(), .4)] + [(0.9 + i * 0.2, pop(650 + 60 * i), .13) for i in range(7)] + \
    [(2.6, ching(), .2), (9.6, whoosh(.6, 250, 3500), .28), (10.2, boom(), .32)] + [(10.75 + i * 0.17, pop(650 + 50 * i), .12) for i in range(10)] + \
    [(15.9, whoosh(.5), .25), (16.4, boom(), .3), (16.75, boom(), .42), (17.15, boom(), .32)] + [(d, boing(), .12) for d in (16.3, 16.45, 16.6, 16.9, 17.05, 17.2)] + \
    [(19.7, whoosh(.6), .28), (20.0, pop(800), .22), (20.2, ching(), .18), (20.5, boom(), .35), (20.85, pop(1200), .25), (20.95, ping(), .22)]:
    put(FX, s, O + ts, g)

# ---- voiceover ----
VO = np.zeros(n)
places = [(1, 0.7)] + [(i, XF + d) for i, d in ((2, 0.6), (3, 10.2), (4, 16.2), (5, 20.3), (6, 30.2))]
for i, ts in places:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{V}/vo/vo{i}.mp3', '-af', 'atempo=1.06,highpass=f=80',
                          '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).astype(float)
    a = a / (np.abs(a).max() + 1e-9) * 0.9
    j = int(ts * SR); a = a[:n - j]; VO[j:j + len(a)] += a
    print(f'vo{i}: {ts:.2f}s -> {ts + len(a) / SR:.2f}s')

# ducking: music/fx drop to ~28% while the voice speaks (smooth envelope)
env = np.convolve(np.abs(VO), np.ones(int(0.05 * SR)) / int(0.05 * SR), 'same')
active = (env > 0.02).astype(float)
k = int(0.25 * SR); active = np.convolve(active, np.ones(k) / k, 'same')
duck = 1 - 0.72 * np.clip(active * 1.5, 0, 1)
bed = (M + FX * 0.8) * duck[:, None]
mix = bed / (np.abs(bed).max() + 1e-9) * 0.55 + VO[:, None] * 0.95
mix *= np.minimum(1, (D - t) / 1.0)[:, None] * np.minimum(1, t / 0.05)[:, None]
mix = mix / np.abs(mix).max() * 0.89
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16)); print('ok', D)
