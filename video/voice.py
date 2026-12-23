"""Speaks each line with the Mac's Indian English voice, places it on the timeline and writes the timings every scene uses."""
import json, subprocess, sys, warnings, numpy as np; warnings.filterwarnings('ignore')
from scipy.io import wavfile
from scipy.signal import resample_poly
VOICE, SR = 'Tara (English (India))', 48000
# (scene, words shown, words spoken if different, silence after)
L = [
 (1, 'Ramesh runs a small shop.', None, .35),
 (1, 'Ten days ago, he bought a fifty-lakh life cover', None, .02),
 (1, 'for his wife, Sunita, and their two children.', None, .45),
 (1, 'He did everything right, except one thing.', None, .5),
 (1, 'He never told her.', None, 1.3),
 (2, 'If Ramesh died, that policy could fail her.', None, .45),
 (2, 'Her name doesn’t match her ID.', "Her name doesn't match her I D.", .4),
 (2, 'Her bank account is inactive.', None, .4),
 (2, 'His auto-debit is about to end.', None, .45),
 (2, 'And nobody would know until the day she claims.', None, 1.0),
 (3, 'And Sunita is not alone.', None, .4),
 (3, 'In one year, for every rupee Indian life insurers paid on death,', None, .05),
 (3, 'about five left policies early.', None, .7),
 (3, 'We found six places where a policy can break:', None, .25),
 (3, 'buying, paying, life changes, silence, the claim, and after the money arrives.', 'buying, [[slnc 160]] paying, [[slnc 160]] life changes, [[slnc 160]] silence, [[slnc 160]] the claim, [[slnc 160]] and after the money arrives.', 1.1),
 (4, 'So we built PehleSe. It means “beforehand”.', 'So we built Pehlay Say. [[slnc 250]] It means, beforehand.', .8),
 (4, 'While Ramesh is alive, Sunita practises the claim in three minutes,', None, .05),
 (4, 'on her phone, in her language.', None, .5),
 (4, 'The faults appear.', None, .5),
 (4, 'Ramesh fixes each one with a tap.', None, .6),
 (4, 'The rope holds.', None, 1.6),
 (5, 'Two years later, a premium is missed.', None, .5),
 (5, 'Ramesh is silent.', None, 1.5),
 (5, 'Our AI moves his family up the call list,', 'Our A I moves his family up the call list,', .05),
 (5, 'and, as he had agreed, a trained person calls Sunita.', None, .5),
 (5, 'This time, she knows what to do.', None, .4),
 (5, 'Only one document is left.', None, 1.4),
 (6, 'Our working prototype has twenty-two tools and seven AI models.', 'Our working prototype has twenty two tools, and seven A I models.', .35),
 (6, 'Its digital twin lives the next 25 years of a policy, two thousand times.', 'Its digital twin lives the next twenty five years of a policy, two thousand times.', .4),
 (6, 'It predicts who may stop paying,', None, .05),
 (6, 'flags risky sales talk,', None, .05),
 (6, 'and finds linked fraud.', None, .4),
 (6, 'AI only advises. People decide.', 'A I only advises. [[slnc 150]] People decide.', .4),
 (6, 'We trained it on synthetic data, so our next step is a pilot with SBI Life.', 'We trained it on synthetic data, so our next step is a pilot, with S B I Life.', 1.1),
 (7, 'Ramesh bought a promise.', None, .5),
 (7, 'PehleSe helps it reach Sunita.', 'Pehlay Say helps it reach Sunita.', .9),
 (7, 'Pehle se taiyaar. Hamesha saath.', 'Pehlay say tayyaar. [[slnc 300]] Hamaysha saath.', 3.4)]
# The shots are cut to these times (start, end). The Mac voice varies from take to take, so each line is spoken again until it fits its slot.
FIT = [(1.6,3.291),(3.641,6.779),(6.799,9.117),(9.567,12.307),(12.807,13.974),(15.274,17.823),(18.273,20.015),(20.415,22.114),(22.514,24.223),(24.672,27.273),(28.273,29.929),(30.329,34.155),(34.205,36.298),(36.998,39.872),(40.122,46.816),(47.916,51.058),(51.858,55.733),(55.783,57.275),(57.775,58.766),(59.266,61.484),(62.084,62.992),(64.592,66.644),(67.144,68.367),(69.867,72.394),(72.444,75.886),(76.386,78.455),(78.855,80.559),(81.959,86.024),(0,4.6),(86.374,88.23),(88.28,90.035),(90.085,91.431),(91.831,94.518),(94.918,100.41),(101.51,102.985),(103.485,105.472),(106.372,108.877)]
TWIN, SHIFT, END = 28, 5.0, 112.277
def take(i, spoken):
    f = f'/tmp/pehlese_{i}.wav'; subprocess.run(['say', '-v', VOICE, '-r', '150', '--file-format=WAVE', '--data-format=LEI16@22050', '-o', f, spoken], check=True)
    sr, x = wavfile.read(f); x = x.astype(float) / 32768; loud = np.flatnonzero(np.abs(x) > .008); return resample_poly(x[max(0, loud[0] - 300):loud[-1] + 900], 320, 147)
vo = np.zeros(int((END + SHIFT) * SR) + 1); meta = []
for i, (sc, show, spoken, _) in enumerate(L):
    a, b = FIT[i]; a = 86.374 if i == TWIN else a + (SHIFT if i > TWIN else 0); want = FIT[i][1] - FIT[i][0]; best = None
    for n in range(9):
        x = take(i, spoken or show); d = abs(len(x) / SR - want) / want
        if best is None or d < best[0]: best = (d, x)
        if d < .04: break
    d, x = best; x[:200] *= np.linspace(0, 1, 200); x[-600:] *= np.linspace(1, 0, 600); at = int(a * SR); x = x[:len(vo) - at]; vo[at:at + len(x)] += x * .13 / np.sqrt((x[np.abs(x) > .02] ** 2).mean())
    meta.append(dict(i=i, scene=sc, text=show, start=round(a, 3), end=round(a + len(x) / SR, 3)))
    if d > .04: print('line', i, 'is', round(d * 100), '% off its slot,', round(len(x) / SR, 2), 's')
print('overlaps', [m['i'] for m, n in zip(meta, meta[1:]) if m['end'] > n['start'] + .02])
wavfile.write('audio/vo.wav', SR, (vo / max(1, np.abs(vo).max() / .95) * 32767).astype(np.int16))
json.dump(dict(twin=86.374, shift=SHIFT, duration=round(END + SHIFT, 3), lines=meta), open('audio/timing.json', 'w'), indent=1, ensure_ascii=False)
