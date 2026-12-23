"""Runs the two trained PyTorch networks with NumPy. Same weights and same answers, but far less memory on a small server."""
import pathlib
import numpy as np
from scipy.special import erf
A = pathlib.Path(__file__).resolve().parent / 'artifacts'
W = {k: dict(np.load(A / f'{k}.npz')) for k in ('names', 'ring')}
sigmoid = lambda x: 1 / (1 + np.exp(-x))
relu = lambda x: np.maximum(x, 0)
gelu = lambda x: (x * .5 * (1 + erf(x / np.sqrt(2)))).astype('float32')

def lin(w, k, x): y = x @ w[k + '.weight'].T; return y + w[k + '.bias'] if k + '.bias' in w else y
def conv1(w, k, x):                                      # batch, channel, length; 3 wide, same size
    v = np.lib.stride_tricks.sliding_window_view(np.pad(x, ((0, 0), (0, 0), (1, 1))), 3, axis=2)
    return np.einsum('bilk,oik->bol', v, w[k + '.weight'], optimize=True) + w[k + '.bias'][None, :, None]
def conv2(w, k, x):                                      # batch, channel, height, width; 3 x 3, same size
    v = np.lib.stride_tricks.sliding_window_view(np.pad(x, ((0, 0), (0, 0), (1, 1), (1, 1))), (3, 3), axis=(2, 3))
    return np.einsum('bihwkl,oikl->bohw', v, w[k + '.weight'], optimize=True) + w[k + '.bias'][None, :, None, None]
def norm2(w, k, x): c = lambda n: w[f'{k}.{n}'][None, :, None, None]; return (x - c('running_mean')) / np.sqrt(c('running_var') + 1e-5) * c('weight') + c('bias')
def pool(x): b, c, h, n = x.shape; return x.reshape(b, c, h // 2, 2, n // 2, 2).max((3, 5))

def names(a, b):
    """Chance that each pair of letter codes is one person."""
    w = W['names']; a, b = np.asarray(a), np.asarray(b)
    def enc(x):
        h = w['e.weight'][x]; z = h + conv1(w, 'c.2', gelu(conv1(w, 'c.0', h.transpose(0, 2, 1)))).transpose(0, 2, 1); out = []
        for k, t in (('q0', h), ('q1', z)): v = lin(w, k, t); v = v.reshape(*v.shape[:2], -1, 8); out.append(v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12))
        return out
    (a0, a1), (b0, b1) = enc(a), enc(b); mask = ((a > 0)[:, :, None] & (b > 0)[:, None, :])[:, None].astype('float32')
    eq = (a[:, :, None] == b[:, None, :])[:, None]; sp = ((a == 27)[:, :, None] | (b == 27)[:, None, :])[:, None]
    dot = lambda p, q: np.einsum('bikd,bjkd->bkij', p, q, optimize=True)
    g = np.concatenate([dot(a0, b0), dot(a1, b1), eq, sp], 1).astype('float32') * mask
    for i in (0, 4, 8): g = pool(gelu(norm2(w, f'g.{i + 1}', conv2(w, f'g.{i}', g))))
    return sigmoid(lin(w, 'o.4', gelu(lin(w, 'o.1', g.reshape(len(g), -1))))[:, 0])

def ring(x, adj):
    """Chance that each claim belongs to a fraud ring."""
    w = W['ring']; h = relu(lin(w, 'inp', x))
    for r in range(2):
        agg = np.zeros_like(h)
        for l, (I, J, d) in enumerate(adj): s = np.zeros_like(h); np.add.at(s, I, h[J] * d[:, None]); agg += lin(w, f'msg.{r}.{l}', s)
        h = relu(lin(w, f'upd.{r}', np.concatenate([h, agg], 1))) + h
    return sigmoid(lin(w, 'out.2', relu(lin(w, 'out.0', h)))[:, 0])
