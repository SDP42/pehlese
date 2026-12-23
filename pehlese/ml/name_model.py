"""Alignment network: compares two names letter by letter as a grid, then a small CNN reads the pattern."""
import re, unicodedata, torch, torch.nn as nn
CH = "abcdefghijklmnopqrstuvwxyz " + "".join(chr(c) for c in range(0x0900, 0x0970))
IX = {c: i+1 for i, c in enumerate(CH)}; VOCAB = len(CH)+1; MAX = 32
def norm(s): return re.sub(r'\s+', ' ', re.sub(r'[^a-z\u0900-\u096f ]', ' ', unicodedata.normalize('NFC', s).lower())).strip()
def one(s): v = [IX[c] for c in norm(s)][:MAX]; return v+[0]*(MAX-len(v))
def encode(a, b): return one(a), one(b)
class NameMatcher(nn.Module):
    def __init__(s, d=64, k=12):
        super().__init__(); s.e = nn.Embedding(VOCAB, d, padding_idx=0)
        s.c = nn.Sequential(nn.Conv1d(d, d, 3, padding=1), nn.GELU(), nn.Conv1d(d, d, 3, padding=1)); s.k = k
        s.q0 = nn.Linear(d, 4*8); s.q1 = nn.Linear(d, k*8)
        L = lambda i, o: [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.GELU(), nn.MaxPool2d(2)]
        s.g = nn.Sequential(*L(k+6, 32), *L(32, 48), *L(48, 96), nn.Flatten())
        s.o = nn.Sequential(nn.Dropout(.2), nn.Linear(96*16, 128), nn.GELU(), nn.Dropout(.2), nn.Linear(128, 1))
    def enc(s, x):
        h = s.e(x); z = h+s.c(h.transpose(1, 2)).transpose(1, 2)
        f = lambda m, t, n: nn.functional.normalize(m(t).view(*t.shape[:2], n, 8), dim=-1)
        return f(s.q0, h, 4), f(s.q1, z, s.k)
    def forward(s, a, b):
        (a0, a1), (b0, b1) = s.enc(a), s.enc(b)
        m = ((a > 0)[:, :, None] & (b > 0)[:, None, :]).float()[:, None]
        eq = (a[:, :, None] == b[:, None, :]).float()[:, None]; sp = ((a == 27)[:, :, None] | (b == 27)[:, None, :]).float()[:, None]
        g = torch.cat([torch.einsum('bikd,bjkd->bkij', a0, b0), torch.einsum('bikd,bjkd->bkij', a1, b1), eq, sp], 1)*m
        return s.o(s.g(g)).squeeze(-1)
