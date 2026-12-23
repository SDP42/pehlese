import json, time, torch, difflib, numpy as np
from sklearn.metrics import f1_score, roc_auc_score, accuracy_score
from names_data import split, make
from name_model import *
torch.manual_seed(1); torch.set_num_threads(4)
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
tr, te = split(); train = make(80000, tr, 1); val = make(3000, tr, 2); test = make(4000, te, 3)
def T(d):
    z = [encode(a, b) for a, b, _ in d]
    return torch.tensor([i[0] for i in z]), torch.tensor([i[1] for i in z]), torch.tensor([y for *_, y in d]).float()
X, G, Y = T(train); m = NameMatcher().to(dev); E, B = 9, 256; n = len(X); t0 = time.time()
o = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=.02); s = torch.optim.lr_scheduler.OneCycleLR(o, 3e-3, total_steps=E*(n//B+1))
def pred(d):
    m.eval(); x, g, _ = T(d); r = []
    with torch.no_grad():
        for i in range(0, len(x), 512): r.append(torch.sigmoid(m(x[i:i+512].to(dev), g[i:i+512].to(dev))).cpu())
    return torch.cat(r).numpy()
for e in range(E):
    m.train(); p = torch.randperm(n); L = 0
    for i in range(0, n, B):
        j = p[i:i+B]; l = nn.functional.binary_cross_entropy_with_logits(m(X[j].to(dev), G[j].to(dev)), Y[j].to(dev))
        o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1); o.step(); s.step(); L += l.item()*len(j)
    if 1: print(e+1, round(L/n, 4), 'val acc', round(float(((pred(val) > .5) == np.array([y for *_, y in val])).mean()), 4), f'{time.time()-t0:.0f}s', flush=True)
yt = np.array([y for *_, y in test]); pt = pred(test)
sim = lambda d: np.array([difflib.SequenceMatcher(None, norm(a), norm(b)).ratio() for a, b, _ in d])
sv, yv = sim(val), np.array([y for *_, y in val]); th = max(np.arange(.3, .95, .01), key=lambda t: f1_score(yv, sv > t)); st = sim(test)
hard = json.load(open('hard_names.json')); ph = pred(hard); yh = np.array([y for *_, y in hard]); sh = sim(hard)
R = dict(params=sum(p.numel() for p in m.parameters()), train_pairs=n, test_pairs=len(test), test='names unseen in training',
  accuracy=accuracy_score(yt, pt > .5), f1=f1_score(yt, pt > .5), auc=roc_auc_score(yt, pt),
  baseline_accuracy=accuracy_score(yt, st > th), baseline_f1=f1_score(yt, st > th),
  hand_n=len(hard), hand_accuracy=accuracy_score(yh, ph > .5), hand_baseline=accuracy_score(yh, sh > th), seconds=round(time.time()-t0))
print({k: round(v, 4) if isinstance(v, float) else v for k, v in R.items()})
for (a, b, y), p in zip(hard, ph):
    if (p > .5) != y: print('  MISS', a, '|', b, y, round(float(p), 2))
torch.save({k: v.cpu() for k, v in m.state_dict().items()}, 'artifacts/names.pt'); json.dump(R, open('artifacts/names.json', 'w'))
