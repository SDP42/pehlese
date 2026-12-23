"""Original score and sound effects, made from maths only: plucked strings, pads, bells, hand drum, rain, coins, shutter. Mixes them under the voice."""
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
SR = 48000; T = json.load(open('audio/timing.json')); D = T['duration']; N = int(D * SR) + SR; K = T['shift']; R = np.random.default_rng(4)
mus, fx = np.zeros((N, 2)), np.zeros((N, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12); tt = lambda d: np.arange(int(d * SR)) / SR
def add(bus, x, at, g=1., pan=0.):
    a = int(at * SR)
    if a < 0 or a >= N: return
    x = x[:N - a]; bus[a:a + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.41; bus[a:a + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.41
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def low(x, f): return sosfilt(butter(2, f, fs=SR, output='sos'), x)
_c = {}
def pluck(m, d=2.2, bright=.5):                                      # Karplus-Strong string, close to a santoor
    k = (m, d, bright)
    if k not in _c:
        p = SR / hz(m); n = int(p); x = np.zeros(int(d * SR)); x[:n] = low(R.uniform(-1, 1, n), 2500 + 7000 * bright); a = np.zeros(n + 2); a[0] = 1; a[n] = -.4985; a[n + 1] = -.4985; y = lfilter([1], a, x); _c[k] = y / (np.abs(y).max() + 1e-9) * np.exp(-tt(d) * 1.1)[:len(y)]
    return _c[k]
def bell(m, d=2.5): t = tt(d); f = hz(m); return sum(a * np.sin(6.2832 * f * r * t) * np.exp(-t * q) for r, a, q in [(1, 1, 1.8), (2.76, .35, 4), (5.4, .15, 7)]) * np.minimum(1, t * 400)
def pad(ms, d, br=900):
    t = tt(d); y = sum(np.sin(6.2832 * hz(m) * h * (1 + e) * t + R.uniform(0, 6)) / h ** 1.5 for m in ms for h in (1, 2, 3, 4) for e in (-.0022, .0019)); env = np.minimum(1, t / 1.1) * np.minimum(1, (d - t) / 1.1); return low(y, br) * env / len(ms) * .5
def bass(m, d): t = tt(d); return np.tanh(1.6 * np.sin(6.2832 * hz(m) * t)) * np.minimum(1, t * 60) * np.exp(-t * 1.5) * np.minimum(1, (d - t) * 30)
def dha(): t = tt(.5); return np.sin(6.2832 * (72 * t + 5 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9) + .25 * band(R.normal(0, 1, len(t)), 800, 3000) * np.exp(-t * 70)
def tin(): t = tt(.22); return (np.sin(6.2832 * 392 * t) + .5 * np.sin(6.2832 * 790 * t)) * np.exp(-t * 26) * .6
def shk(): t = tt(.09); return band(R.normal(0, 1, len(t)), 5000, 11000) * np.exp(-t * 55)
B = 60 / 88; CH = {'D': (50, 57, 62, 66, 69), 'A': (45, 57, 61, 64, 69), 'b': (47, 54, 62, 66, 71), 'G': (43, 55, 59, 62, 67), 'e': (40, 55, 59, 64, 67), 'F': (42, 54, 61, 66, 69)}
def part(a, b, prog, arp=0, drum=0, bs=0, pd=.1, mel=None, br=900, oct=12):
    bar = 4 * B; n = 0; t = a
    while t < b - .3:
        c = CH[prog[n % len(prog)]]; d = min(bar, b - t); add(mus, pad(c[1:], d + 1.0, br), t, pd)
        if bs: add(mus, bass(c[0] - 12 if c[0] > 44 else c[0], min(1.8, d)), t, bs)
        for j in range(8):
            q = t + j * B / 2
            if q >= b: break
            if arp: add(mus, pluck(c[1:][[0, 2, 1, 3, 2, 1, 3, 2][j]] + oct, 2., .45), q, arp * (.8 + .3 * R.random()), -.35 + .1 * j)
            if drum:
                if j in (0, 3, 6): add(mus, dha(), q, drum)
                if j in (2, 5, 7): add(mus, tin(), q, drum * .5, .2)
                add(mus, shk(), q, drum * .22, -.3)
        if mel:
            for j, m in enumerate(mel[n % len(mel)]):
                if m: add(mus, bell(m, 2.4), t + j * B, .055, .25)
        t += bar; n += 1
X = lambda t: t + K                                                   # times after the twin shot move with it
part(.2, 14.6, ['D', 'G', 'D', 'A'], arp=.15, drum=.10, pd=.13, mel=[[78, 0, 81, 0], [79, 0, 0, 0], [78, 0, 74, 0], [76, 0, 0, 0]])
part(14.8, 27.6, ['b', 'b', 'e', 'F'], pd=.2, bs=.16, br=420)
for i in range(18): add(mus, dha(), 15.2 + i * B, .1 + .006 * i)
part(27.9, 36.9, ['G', 'D', 'e', 'A'], arp=.11, drum=.14, bs=.13, pd=.09); part(37, 47, ['b', 'G', 'D', 'A'], arp=.14, drum=.19, bs=.16, pd=.11)
part(47.7, 62, ['D', 'A', 'b', 'G'], arp=.15, drum=.17, bs=.17, pd=.17, br=1300, mel=[[81, 0, 78, 79], [76, 0, 81, 0], [78, 0, 74, 76], [79, 0, 78, 0]])
add(mus, pad((50, 57, 62, 66, 69, 74), 3.2, 2200), 61.9, .34)
part(64.4, 67.4, ['b'], pd=.13, br=500, mel=[[74, 0, 73, 0]])
part(70.0, 76.2, ['b', 'G', 'e'], arp=.07, bs=.13, pd=.13, br=700); part(76.2, 81.4, ['D', 'A', 'G'], arp=.1, pd=.17, mel=[[78, 0, 76, 0], [73, 0, 76, 0]])
part(81.7, X(94.5), ['D', 'A', 'b', 'G'], arp=.16, drum=.21, bs=.19, pd=.12, br=1300); part(X(94.6), X(101), ['e', 'G', 'A'], arp=.13, drum=.17, bs=.17, pd=.14, br=1200)
part(X(101.1), X(105.9), ['G', 'D', 'A'], arp=.1, pd=.2, br=1000, mel=[[79, 0, 78, 0], [74, 0, 78, 0]]); part(X(105.95), X(110.6), ['b', 'G', 'A'], arp=.12, bs=.15, pd=.21, br=1500, mel=[[78, 0, 81, 0], [79, 0, 83, 0], [81, 0, 0, 0]]); add(mus, pad((38, 50, 57, 62, 66, 69, 74), 3.6, 1800), X(109.0), .28)
for i, m in enumerate((62, 66, 69, 74, 78, 81)): add(mus, bell(m, 3), X(109.1) + i * .09, .08, -.4 + i * .16)
# ---- effects ----
def whoosh(d=.8, lo=300, hi=3500): t = tt(d); n = R.normal(0, 1, len(t)); k = np.sin(np.pi * t / d) ** 2; return (band(n, lo, hi) * k + low(n, 500) * k * .6) * .5
def hit(f=48, d=1.3): t = tt(d); return np.sin(6.2832 * (f * t + 7 * (1 - np.exp(-t * 18)))) * np.exp(-t * 3.6) + low(R.normal(0, 1, len(t)), 900) * np.exp(-t * 26) * .8
def snap(): t = tt(.3); return band(R.normal(0, 1, len(t)), 900, 6000) * np.exp(-t * 30)
def pop(m=76): t = tt(.16); return np.sin(6.2832 * hz(m) * t * (1 + .5 * t)) * np.exp(-t * 28)
def clink(m=93): t = tt(.7); return sum(np.sin(6.2832 * hz(m) * r * t) * np.exp(-t * q) for r, q in [(1, 9), (1.51, 12), (2.37, 16)]) * .4
def spark(at, g=.05, n=9):
    for i in range(n): add(fx, bell(86 + [0, 4, 7, 12, 16][i % 5], 1.2), at + i * .05, g * (1 - i / n / 1.4), R.uniform(-.6, .6))
for a in (14.75, 27.75, 36.95, 47.2, 51.55, 64.2, 72.4, 81.6, 86.15, X(86.15), X(91.55), X(94.7), X(101.25), X(105.95)): add(fx, whoosh(.9), a - .1, .3, R.uniform(-.3, .3))
spark(4.85); add(fx, whoosh(1.6, 200, 1800), 9.8, .16); add(fx, snap(), 12.8, .25); add(fx, hit(40, 2), 12.9, .35)
for a in (18.27, 20.41, 22.51): add(fx, hit(), a, .62); add(fx, snap(), a + .02, .3)
add(fx, hit(38, 2.4), 25.2, .4); add(fx, clink(88), 32.9, .3); add(fx, hit(70, .5), 32.9, .2)
for i in range(5): add(fx, clink(88 + i * 2), 34.45 + i * .24, .3, .4)
for i, a in enumerate((40.14, 41.05, 41.92, 43.36, 44.54, 45.32)): add(fx, snap(), a, .2); add(fx, pop(74 + i), a, .22)
spark(48.0, .06, 14)
for a in (53.6, 55.2, 56.7, 58.2): add(fx, pop(81), a, .16)
for i, a in enumerate((59.75, 60.2, 60.65, 61.1)): add(fx, pop(76 + i * 2), a, .28); add(fx, bell(81 + i * 2, 1), a + .08, .07)
add(fx, hit(55, 1.6), 62.05, .5); spark(62.05, .07, 16)
t = tt(17.6); rain = band(R.normal(0, 1, len(t)), 700, 7500) * .5 + low(R.normal(0, 1, len(t)), 350) * .6; lvl = np.interp(t + 64, [64, 64.8, 67.6, 69.2, 69.9, 81.6], [0, .8, .8, 1, .16, .0]); add(fx, rain * lvl, 64, .085)
for i in range(16): add(fx, band(R.normal(0, 1, int(.03 * SR)), 400, 4000) * np.exp(-tt(.03) * 80), 66.95 + i * .031, .5)
add(fx, hit(62, 1.4), 67.45, .75)
for i in range(3): add(fx, pop(64), 68.0 + i * .3, .14)
add(fx, whoosh(1, 200, 2500), 70.9, .22); add(fx, bell(83, 1.5), 71.9, .08)
for q in (72.6, 73.5): u = tt(.42); add(fx, (np.sin(6.2832 * 440 * u) + np.sin(6.2832 * 480 * u)) * np.minimum(1, u * 80) * np.minimum(1, (.42 - u) * 80), q, .05, .4)
for i, a in enumerate((77.1, 77.38, 77.66)): add(fx, pop(76 + i * 2), a, .24)
add(fx, bell(86, 2), 78.85, .08); add(fx, bell(90, 2.4), 80.4, .08); add(fx, bell(86, 2.4), 80.5, .06)
for i in range(22): add(fx, pop(67 + i % 12), 82.0 + i * .075, .09, -.6 + 1.2 * (i % 6) / 5)
for i in range(7): add(fx, bell(78 + i * 2, .9), 84.75 + i * .09, .045)
add(fx, pop(80), 88.35, .25); spark(88.4, .06, 14); add(fx, whoosh(1.4, 200, 2600), 88.3, .2)
add(fx, pop(60), X(87.2), .28); add(fx, hit(80, .6), X(89.42), .6); add(fx, whoosh(.7), X(90.4), .2); add(fx, bell(66, 1.6), X(90.75), .1); add(fx, pop(78), X(92), .2); add(fx, hit(95, .35), X(94), .4); spark(X(94.02), .05)
for i in range(26): add(fx, pop(60 + i % 14), X(97.3) + i * .05, .05, R.uniform(-.7, .7))
spark(X(98.7), .035, 10); spark(X(104.4), .06, 14); spark(X(106.4), .06, 14)
# ---- room, mix ----
ir = R.normal(0, 1, (int(1.9 * SR), 2)) * np.exp(-tt(1.9) * 3.4)[:, None]; ir = np.stack([band(ir[:, c], 250, 6000) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mus, fx = rev(mus, .3), rev(fx, .16); tl = np.arange(N) / SR; mus *= np.interp(tl, [67.35, 67.5, 69.6, 70.2], [1, 0, 0, 1])[:, None]                      # silence after the shutter
_, v = wavfile.read('audio/vo.wav'); vo = np.zeros(N); vo[:min(N, len(v))] = v[:N] / 32768; env = low(np.abs(vo), 5); env = np.clip(env / .04, 0, 1); m = mus / np.abs(mus).max() * .62; m *= (1 - .60 * env)[:, None]; f = np.tanh(fx * .9) * .55 * (1 - .3 * env)[:, None]
vv = np.stack([vo, vo], 1); vr = .985 * vv + .05 * (rev(vv, 1.) - vv); y = 1.35 * vr + m * .78 + f; y *= np.interp(tl, [0, .3, D - .9, D - .05], [0, 1, 1, 0])[:, None]; y = np.tanh(y * .95)
wavfile.write('audio/mix.wav', SR, (y[:int(D * SR)] / np.abs(y).max() * .93 * 32767).astype(np.int16)); r = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9); on = env > .5; print('voice', round(r(1.35 * vv[on]), 1), 'music under voice', round(r(m[on] * .78), 1), 'effects', round(r(f[on]), 1), 'silence after shutter', round(r(y[int(69 * SR):int(69.5 * SR)]), 1))
