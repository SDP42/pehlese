"""A fairer rival for the name model: turn Hindi into Latin letters, undo common spellings, then match word by word."""
import json, re, difflib, numpy as np
from names_data import split, make
from name_model import norm
C = dict(zip('कखगघचछजझटठडढणतथदधनपफबभमयरलवशषसहळ', 'k kh g gh ch chh j jh t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l'.split()))
V = dict(zip('ािीुूृेैोौ', 'a i i u u ri e ai o au'.split())); I = dict(zip('अआइईउऊएऐओऔ', 'a a i i u u e ai o au'.split()))
def latin(s):
    o = ''
    for i, c in enumerate(s):
        n = s[i+1] if i+1 < len(s) else ' '
        if c in C: o += C[c]+('' if n in V or n in '़् ' or i+1 == len(s) else 'a')
        elif c in V: o += V[c]
        elif c in I: o += I[c]
        elif c in 'ंँ': o += 'n'
        elif c not in '़्ः': o += c
    return o
def simple(s):
    s = latin(norm(s))
    for a, b in [('ee', 'i'), ('oo', 'u'), ('ksh', 'x'), ('aa', 'a'), ('w', 'v'), ('sh', 's'), ('th', 't'), ('dh', 'd'), ('ph', 'f'), ('z', 'j'), ('ou', 'au'), ('y', 'i')]: s = s.replace(a, b)
    return re.sub(r'(.)\1', r'\1', s).split()
def sim(a, b):
    A, B = simple(a), simple(b)
    if len(A) > len(B): A, B = B, A
    w = lambda x, y: .9 if min(len(x), len(y)) == 1 and x[0] == y[0] else difflib.SequenceMatcher(None, x, y).ratio()
    return min(max(w(x, y) for y in B) for x in A) if A else 0
def acc(s, y, t): return float(((s >= t) == y).mean())
tr, te = split(); val, test = make(3000, tr, 2), make(4000, te, 3); hard = json.load(open('hard_names.json'))
S = lambda d: (np.array([sim(a, b) for a, b, _ in d]), np.array([y for *_, y in d]) == 1)
sv, yv = S(val); t = max(np.arange(.3, 1, .01), key=lambda t: acc(sv, yv, t)); st, yt = S(test); sh, yh = S(hard)
m = json.load(open('artifacts/names.json')); m.update(baseline='Hindi to Latin, spelling rules, word by word match', baseline_accuracy=acc(st, yt, t), hand_baseline=acc(sh, yh, t)); m.pop('baseline_f1', None)
json.dump(m, open('artifacts/names.json', 'w')); print(round(float(t), 2), {k: m[k] for k in ('accuracy', 'baseline_accuracy', 'hand_accuracy', 'hand_baseline')})
