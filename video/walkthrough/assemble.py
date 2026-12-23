"""Joins the filmed chapters and lays the voice, click sounds and a very quiet pad under them.   python3 assemble.py takeDir out.mp4"""
import glob, json, os, subprocess, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
D, OUT = sys.argv[1:3]; SR = 48000; J = sorted(f for f in glob.glob(f'{D}/?_*.json')); ch = [json.load(open(f)) for f in J]; total = sum(c['duration'] for c in ch); N = int(total * SR) + SR
vo, ck, starts, t0 = np.zeros(N), np.zeros(N), [], 0; rng = np.random.default_rng(3); n = int(.035 * SR); tick = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 190) + 1.4 * np.sin(6.2832 * 1500 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 150)
ends = []; late = []
for f, c in zip(J, ch):
    starts.append(t0); prev = 0
    for q in c['clips']:
        sr, x = wavfile.read(q['file']); x = x.astype(float) / 32768; x *= .12 / np.sqrt((x[np.abs(x) > .02] ** 2).mean()); x = resample_poly(x, 320, 147); a = int((t0 + q['at']) * SR); vo[a:a + len(x)] += x[:N - a]
        if q['at'] < prev - .03: late.append((f, q['text'][:40]))
        prev = q['at'] + q['dur']
    if prev > c['duration']: late.append((f, 'voice cut at end'))
    for k in c['clicks']: a = int((t0 + k) * SR); ck[a:a + n] += tick[:max(0, N - a)] * .035
    t0 += c['duration']
t = np.arange(N) / SR; pad = np.zeros(N); CH = [(50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 62), (45, 57, 61, 64)]
for i in range(int(total / 8) + 1):
    a, b = int(i * 8 * SR), min(N, int((i * 8 + 10) * SR)); s = np.arange(b - a) / SR; env = np.minimum(1, s / 2) * np.clip((10 - s) / 2, 0, 1); pad[a:b] += sum(np.sin(6.2832 * 440 * 2 ** ((m - 69) / 12) * (1 + e) * s) for m in CH[i % 4] for e in (-.0015, .0015)) * env
pad *= .012 / pad.std() * np.clip(t / 2, 0, 1) * np.clip((total - t) / 3, 0, 1); y = vo + ck + pad; y = np.tanh(y * 1.2) / 1.2; wavfile.write(f'{D}/mix.wav', SR, (y[:int(total * SR)] / np.abs(y).max() * .92 * 32767).astype(np.int16))
open(f'{D}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(f)[:-5]}.mp4'\n" for f in J)); feats = [(s + x[2], x[0], x[1]) for s, c in zip(starts, ch) for x in c['feats']]
with open(f'{D}/meta.txt', 'w') as m:
    m.write(';FFMETADATA1\ntitle=PehleSe: live walkthrough of every feature\nartist=Team Outliers\n')
    for i, (a, k, l) in enumerate(feats): e = feats[i + 1][0] if i + 1 < len(feats) else total; m.write(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(0 if i == 0 else a * 1000)}\nEND={int(e * 1000)}\ntitle={str(k) + '. ' if k else ''}{l}\n")
open(f'{D}/features.txt', 'w').write('\n'.join(f'{int(a // 60)}:{int(a % 60):02d}  {l}' for a, k, l in feats)); print(len(J), 'chapters', round(total / 60, 2), 'min; features', sorted({k for _, k, _ in feats}) == list(range(34)), '; voice problems', late)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{D}/list.txt', '-i', f'{D}/mix.wav', '-i', f'{D}/meta.txt', '-map', '0:v', '-map', '1:a', '-map_metadata', '2', '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'animation', '-crf', '24', '-maxrate', '2500k', '-bufsize', '8M', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT], check=True)
