"""The online copy: NumPy networks must answer like PyTorch, and visitors must not see each other's rooms."""
import os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'ml'), str(ROOT/'backend')]

def test_numpy_networks_match_pytorch():
    code = f'''
import sys; sys.path.insert(0, {str(ROOT/'ml')!r})
import torch, numpy as np, nets
from name_model import NameMatcher, encode
from ring_model import RingNet, make, tensors
from ring_data import graph
A = nets.A; n = NameMatcher(); n.load_state_dict(torch.load(A/'names.pt', weights_only=True)); n.eval(); r = RingNet(); r.load_state_dict(torch.load(A/'ring.pt', weights_only=True)); r.eval()
P = [('Sunita R Patil', 'सुनीता पाटिल'), ('Anita Sharma', 'Sunita Sharma'), ('Laxmi Nair', 'Lakshmi Nair'), ('a', 'z'), ('Mohammed Iqbal Khan', 'Md Iqbal Khan')]
a, b = zip(*[encode(*p) for p in P]); x, ids, _, _ = make(900, 41); X, adj = tensors(x, ids)
with torch.no_grad(): t, q = torch.sigmoid(n(torch.tensor(a), torch.tensor(b))).numpy(), torch.sigmoid(r(X, adj)).numpy()
print(abs(t - nets.names(a, b)).max(), abs(q - nets.ring(*graph(x, ids))).max())'''
    out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True); assert out.returncode == 0, out.stderr[-600:]
    assert max(map(float, out.stdout.split())) < 1e-4

def test_live_server_needs_no_pytorch_and_keeps_visitors_apart():
    code = f'''
import sys; sys.path.insert(0, {str(ROOT/'backend')!r})
class NoTorch:
    def find_spec(s, name, *a):
        if name.split('.')[0] == 'torch': raise ImportError('no PyTorch on the live server')
sys.meta_path.insert(0, NoTorch())
from fastapi.testclient import TestClient
import app as A
c = TestClient(A.app); H = lambda t: {{'X-Token': t}}
one, two = c.get('/api/session').json()['tokens'], c.get('/api/session').json()['tokens']; assert not set(one.values()) & set(two.values())
assert c.get('/api/session', headers=H(one['ops'])).json()['tokens'] == one
other = c.get('/api/session', headers=H(one['sunita'])).json()['tokens']; assert other['ops'] != one['ops']      # a phone key cannot fetch the staff key
v = c.get('/api/state', headers=H(two['ops'])).json()['version']
assert c.post('/api/act', json=dict(action='record_voice', payload={{}}), headers=H(one['ramesh'])).status_code == 200
assert c.get('/api/state', headers=H(two['ops'])).json()['version'] == v and c.get('/api/state', headers=H(one['ops'])).json()['version'] == v + 1
assert c.get('/api/state', headers=H('made-up')).status_code == 401 and c.get('/api/queue', headers=H(one['sunita'])).status_code == 403
assert c.get('/api/qr/sunita?t=' + one['ops']).status_code == 200 and c.get('/api/radar/rings', headers=H(one['ops'])).status_code == 200
A.MOST = 3
for _ in range(4): c.get('/api/session')
assert len(A.ROOMS) == 3 and len(A.KEYS) == 9 and c.get('/api/state', headers=H(two['ops'])).status_code == 401
print('fine')'''
    out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env={**os.environ, 'PEHLESE_PUBLIC': '1'}); assert out.stdout.strip() == 'fine', out.stderr[-900:]
