"""Fraud rings leave shared traces: one phone, one account, one certifier. A small graph network reads those links."""
import numpy as np, torch, torch.nn as nn
from ring_data import LINKS, NODE, graph, make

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

def tensors(x, ids):
    X, adj = graph(x, ids); n = len(X)
    return torch.tensor(X), [torch.sparse_coo_tensor(np.vstack([I, J]), torch.tensor(w), (n, n)).coalesce() for I, J, w in adj]
