"""Fraud rings leave shared traces: one phone, one account, one certifier. A small graph network reads those links."""
import numpy as np, torch, torch.nn as nn

LINKS = ['phone', 'account', 'agent', 'certifier', 'address']
NODE = ['months_to_claim', 'cover_to_income', 'age', 'cert_delay_days', 'recent_nominee_change', 'paid_cash']

class RingNet(nn.Module):
    """Two rounds of message passing, with separate weights for each kind of shared trace."""
    def __init__(s, h=32):
        super().__init__()
        s.inp = nn.Linear(len(NODE) + len(LINKS), h)
        s.msg = nn.ModuleList([nn.ModuleList([nn.Linear(h, h, bias=False) for _ in LINKS]) for _ in range(2)])
        s.upd = nn.ModuleList([nn.Linear(2 * h, h) for _ in range(2)])
        s.out = nn.Sequential(nn.Linear(h, 16), nn.ReLU(), nn.Linear(16, 1))
    def forward(s, x, adj):
        h = torch.relu(s.inp(x))
        for m, u in zip(s.msg, s.upd):
            agg = sum(l(torch.sparse.mm(a, h)) for l, a in zip(m, adj))
            h = torch.relu(u(torch.cat([h, agg], 1))) + h
        return s.out(h).squeeze(1)

def make(n, seed, ring_share=.03):
    """Honest claims also share agents, certifiers and family phones, so a shared trace alone proves nothing."""
    r = np.random.default_rng(seed); y = np.zeros(n, int); ring = np.full(n, -1)
    x = np.c_[np.clip(r.gamma(2.2, 26, n), 1, 300), np.clip(r.gamma(3, 2.6, n), .5, 40), np.clip(r.normal(56, 13, n), 20, 85),
              np.clip(r.gamma(1.5, 9, n), 0, 120), r.random(n) < .07, r.random(n) < .22].astype(float)
    ids = dict(phone=np.arange(n), account=np.arange(n), agent=r.integers(0, max(n // 14, 1), n), certifier=r.integers(0, max(n // 11, 1), n), address=np.arange(n))
    for k, share in (('phone', .06), ('account', .03), ('address', .08)):            # relatives and neighbours
        for i in r.choice(n, int(n * share), replace=False): ids[k][i] = ids[k][r.integers(0, n)]
    left = int(n * ring_share); g = 0; free = list(r.permutation(n))
    while left > 2:
        size = min(int(r.integers(4, 11)), left); who = [free.pop() for _ in range(size)]; left -= size
        y[who] = 1; ring[who] = g; g += 1
        a, c = r.integers(0, max(n // 14, 1)), r.integers(0, max(n // 11, 1))
        for i in who:
            if r.random() < .7: ids['agent'][i] = a
            if r.random() < .7: ids['certifier'][i] = c
            if r.random() < .5: ids['phone'][i] = ids['phone'][who[r.integers(0, size)]]
            if r.random() < .45: ids['account'][i] = ids['account'][who[r.integers(0, size)]]
            if r.random() < .55: x[i, 0] = r.uniform(2, 26)                          # many look ordinary on their own
            if r.random() < .45: x[i, 1] = r.uniform(12, 34)
            if r.random() < .35: x[i, 4] = 1
    return x, ids, y, ring

def tensors(x, ids):
    n = len(x); adj = []; deg = []
    for k in LINKS:
        v = ids[k]; order = np.argsort(v, kind='stable'); groups = np.split(order, np.flatnonzero(np.diff(v[order])) + 1)
        I, J = [], []
        for q in groups:
            if len(q) > 1:
                a, b = np.meshgrid(q, q); keep = a != b; I.append(a[keep]); J.append(b[keep])
        I = np.concatenate(I) if I else np.zeros(0, int); J = np.concatenate(J) if J else np.zeros(0, int)
        d = np.bincount(I, minlength=n); deg.append(np.log1p(d))
        adj.append(torch.sparse_coo_tensor(np.vstack([I, J]), torch.tensor(1 / np.maximum(d[I], 1), dtype=torch.float32), (n, n)).coalesce())
    z = x / np.array([60, 10, 60, 20, 1, 1]) - np.array([1, .8, 1, .7, 0, 0])
    return torch.tensor(np.c_[z, np.array(deg).T], dtype=torch.float32), adj
