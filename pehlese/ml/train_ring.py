"""Train the ring network and compare it with a strong model that sees each claim alone."""
import json, numpy as np, xgboost as xgb, torch
from sklearn.metrics import average_precision_score
from ring_model import RingNet, make, tensors

torch.set_num_threads(3); torch.manual_seed(2)
tr = [make(5000, s) for s in range(100, 106)]; va = make(5000, 200); te = make(12000, 300)
Gt = [(*tensors(x, i), torch.tensor(y, dtype=torch.float32)) for x, i, y, _ in tr]; Gv = tensors(va[0], va[1]); Ge = tensors(te[0], te[1])
net = RingNet(); opt = torch.optim.AdamW(net.parameters(), 4e-3, weight_decay=1e-3); loss = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(8.)); best = 0
for ep in range(45):
    net.train()
    for x, a, y in Gt: opt.zero_grad(); loss(net(x, a), y).backward(); opt.step()
    net.eval()
    with torch.no_grad(): ap = average_precision_score(va[2], net(*Gv).numpy())
    if ap > best: best = ap; keep = {k: v.clone() for k, v in net.state_dict().items()}
net.load_state_dict(keep)
with torch.no_grad(): p = torch.sigmoid(net(*Ge)).numpy(); pv = torch.sigmoid(net(*Gv)).numpy()
alone = xgb.XGBClassifier(n_estimators=250, max_depth=4, learning_rate=.06, n_jobs=3).fit(np.concatenate([t[0] for t in tr]), np.concatenate([t[2] for t in tr])); q = alone.predict_proba(te[0])[:, 1]
both = xgb.XGBClassifier(n_estimators=250, max_depth=4, learning_rate=.06, n_jobs=3).fit(np.concatenate([g[0].numpy() for g in Gt]), np.concatenate([t[2] for t in tr])); q2 = both.predict_proba(Ge[0].numpy())[:, 1]
y = te[2]
def found(s): cut = np.quantile(s[y == 0], .99); return float((s[y == 1] > cut).mean())       # only 1 in 100 honest families is delayed
R = dict(train_claims=30000, test_claims=len(y), fraud_in_test=int(y.sum()), found_at_1pct=found(p), alone_found_at_1pct=found(q), counts_found_at_1pct=found(q2),
         ap=float(average_precision_score(y, p)), alone_ap=float(average_precision_score(y, q)), counts_ap=float(average_precision_score(y, q2)), threshold=float(np.quantile(pv[va[2] == 0], .99)))
print(R); torch.save(net.state_dict(), 'artifacts/ring.pt'); json.dump(R, open('artifacts/ring_metrics.json', 'w'))
