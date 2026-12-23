"""Company-side engines: who may stop paying, which claims are linked, where complaints rise, and whether the models are fair."""
import json, math
import xgboost as xgb                      # before torch, see ai.py
import numpy as np, pandas as pd, torch
from ai import A, ML
from engines import Bad, num
from train_lapse import FEAT, gen
from ring_model import RingNet, LINKS, make, tensors

_l = xgb.Booster({'nthread': 1}); _l.load_model(A / 'lapse.json')
_r = RingNet(); _r.load_state_dict(torch.load(A / 'ring.pt', weights_only=True)); _r.eval()
RM = json.load(open(A / 'ring_metrics.json')); TOWNS = 'Surat Patna Indore Kochi Jaipur Nagpur Bhopal Ranchi Guntur Kanpur Rajkot Cuttack'.split()

# ---------- lapse ----------
RANGE = dict(premium_pct_income=(0, 60), days_salary_to_due=(0, 31), yearly_mode=(0, 1), auto_debit=(0, 1), bounces=(0, 12), balance_months=(0, 24), thinks_deposit=(0, 1), policy_year=(1, 30),
             app_opens=(0, 60), late_before=(0, 12), complaint=(0, 1), loan_asked=(0, 1), income_drop_pct=(0, 100), nominee_drilled=(0, 1))
WHY = dict(premium_pct_income=lambda v: f'Premium is {v:.0f}% of income', days_salary_to_due=lambda v: f'Due {v:.0f} days after salary', yearly_mode=lambda v: 'One big yearly payment' if v else 'Pays monthly', auto_debit=lambda v: 'Auto-debit is on' if v else 'No auto-debit',
           bounces=lambda v: f'{v:.0f} bounced payments' if v else 'No bounced payments', balance_months=lambda v: f'Savings cover {v:.1f} months', thinks_deposit=lambda v: 'Believes it is a deposit' if v else 'Knows it is insurance', policy_year=lambda v: f'Policy year {v:.0f}', app_opens=lambda v: f'Opened the app {v:.0f} times',
           late_before=lambda v: f'Paid late {v:.0f} times' if v else 'Never paid late', complaint=lambda v: 'Has complained' if v else 'No complaints', loan_asked=lambda v: 'Asked for a loan' if v else 'Never asked for a loan', income_drop_pct=lambda v: f'Income fell {v:.0f}%' if v else 'Income is steady', nominee_drilled=lambda v: 'Nominee has practised' if v else 'Nominee has not practised')
def _score(rows):
    d = xgb.DMatrix(pd.DataFrame(rows)[FEAT].astype(float)); return _l.predict(d), _l.predict(d, pred_contribs=True)[:, :-1]

# each offer: name, what changes, who may get it, what the customer hears
OFFERS = [('Move the due date to just after salary day', dict(days_salary_to_due=2), lambda c: c['days_salary_to_due'] > 5, 'No cost to the customer'),
          ('Switch from yearly to monthly payment', dict(yearly_mode=0), lambda c: c['yearly_mode'] == 1, 'Smaller amounts, same cover'),
          ('Set up auto-debit again', dict(auto_debit=1, bounces=0), lambda c: c['auto_debit'] == 0 or c['bounces'] > 0, 'One approval in the bank app'),
          ('Reduce the cover to a premium they can afford', None, lambda c: c['premium_pct_income'] > 10, 'Lower cover, but it stays alive'),
          ('Explain the policy again and run the claim practice', dict(thinks_deposit=0, nominee_drilled=1), lambda c: c['thinks_deposit'] == 1 or c['nominee_drilled'] == 0, 'Three minutes with the family'),
          ('Offer a policy loan instead of surrender', dict(loan_asked=0), lambda c: c['loan_asked'] == 1 and c['policy_year'] >= 2, 'Only for savings policies with a surrender value')]
def rescue(p):
    """Re-scores the same customer after each allowed offer. This ranks offers; only a trial can prove what an offer causes."""
    c = {k: float(num(p, k, *RANGE[k])) for k in FEAT}; rows, names = [c], []
    for name, change, ok, note in OFFERS:
        if ok(c):
            new = dict(c); new.update(change or dict(premium_pct_income=min(c['premium_pct_income'], 8.0))); rows.append(new); names.append((name, note, new))
    P, S = _score(rows); base = float(P[0]); o = np.argsort(-np.abs(S[0]))[:5]
    best = sorted([dict(name=n, note=t, risk=round(float(q), 4), drop=round(base - float(q), 4)) for (n, t, _), q in zip(names, P[1:]) if base - q > .003], key=lambda x: -x['drop'])
    top = [b['name'] for b in best[:2]]; both = dict(c)
    for n, _, new in names:
        if n in top: both.update({k: v for k, v in new.items() if v != c[k]})
    wrong = c['thinks_deposit'] == 1 and c['policy_year'] <= 1 and c['premium_pct_income'] > 15
    return dict(risk=round(base, 4), reasons=[dict(text=WHY[FEAT[j]](c[FEAT[j]]), push=round(float(S[0][j]), 3)) for j in o], offers=best, together=round(float(_score([both])[0][0]), 4) if len(top) > 1 else None,
                honest_exit='This policy may never have suited this family. Offer a fair exit or the free look, not a rescue.' if wrong else None)

_X, _y, _G = gen(6000, 91); _P, _S = _score(_X)
def book():
    o = np.argsort(-_P); band = [('Under 10%', 0, .1), ('10 to 30%', .1, .3), ('Over 30%', .3, 1.01)]; r = np.random.default_rng(3)
    rows = [dict(policy=f'•••• {r.integers(1000, 9999)}', town=str(r.choice(TOWNS)), risk=round(float(_P[i]), 4), profile={k: float(_X.iloc[i][k]) for k in FEAT}) for i in o[:9]]
    return dict(total=len(_P), bands=[dict(name=n, count=int(((_P >= a) & (_P < b)).sum())) for n, a, b in band], rows=rows)

# ---------- fairness ----------
def fairness(fix=False, share=.2):
    """Are lapses found equally often in every group? Optional fix: one threshold per group so that they are."""
    g = _G.place.values; names = ['Metro', 'Town', 'Village']
    if not fix: flag = _P >= np.quantile(_P, 1 - share)
    else:
        lo, hi = 0, 1                                    # find the common recall that uses the same number of calls
        for _ in range(30):
            mid = (lo + hi) / 2; cut = {k: np.quantile(_P[(g == k) & (_y == 1)], 1 - mid) for k in names}; flag = _P >= np.vectorize(cut.get)(g)
            if flag.mean() > share: hi = mid
            else: lo = mid
    def row(n, m): return dict(name=n, people=int(m.sum()), called=round(float(flag[m].mean()), 4), found=round(float(flag[m & (_y == 1)].mean()), 4), right=round(float(_y[m & flag].mean()), 4))
    R = [row(k, g == k) for k in names]; w = _G.woman.values == 1; W = [row('Women', w), row('Men', ~w)]
    return dict(place=R, sex=W, gap=round(max(x['found'] for x in R) - min(x['found'] for x in R), 4), sex_gap=round(abs(W[0]['found'] - W[1]['found']), 4), called=round(float(flag.mean()), 4), fixed=fix)

# ---------- fraud rings ----------
def _rings():
    x, ids, y, ring = make(900, 41); X, adj = tensors(x, ids)
    with torch.no_grad(): p = torch.sigmoid(_r(X, adj)).numpy()
    thr = RM['threshold']; lane = np.where(p >= thr, 'person', np.where(p >= .3, 'paper', 'fast')); hot = set(np.flatnonzero(p >= thr))
    par = {i: i for i in hot}
    def root(i):
        while par[i] != i: i = par[i]
        return i
    E = []; seen = {}
    for k in LINKS:
        by = {}
        for i in range(len(p)): by.setdefault(int(ids[k][i]), []).append(i)
        for L in by.values():
            if 1 < len(L) <= 40:
                for n, a in enumerate(L):
                    for b in L[n + 1:]: seen.setdefault((a, b), []).append(k)
    for (a, b), ks in seen.items():
        if a in hot and b in hot and (len(ks) > 1 or ks[0] in ('phone', 'account')): par[root(a)] = root(b)
    groups = {}
    for i in hot: groups.setdefault(root(i), []).append(i)
    G = sorted([g for g in groups.values() if len(g) > 2], key=lambda g: -len(g)); gid = {i: n for n, g in enumerate(G) for i in g}
    r = np.random.default_rng(2); show = [i for g in G for i in g]; near = [i for i in range(len(p)) if i not in hot]; show += [int(i) for i in r.choice(near, 90, replace=False)]; S = set(show); pos = {i: n for n, i in enumerate(show)}
    E = [dict(a=pos[a], b=pos[b], kinds=ks) for (a, b), ks in seen.items() if a in S and b in S and (a in gid and gid.get(a) == gid.get(b) or a not in gid and b not in gid)]
    N = [dict(claim=f'C{1000 + i}', score=round(float(min(p[i], .99)), 3), ring=gid.get(i, -1), months=round(float(x[i, 0])), times=round(float(x[i, 1]), 1), age=round(float(x[i, 2])), lane=str(lane[i])) for i in show]
    info = []
    for g in G:
        cnt = {k: max(np.bincount(np.unique(ids[k][g], return_inverse=True)[1])) for k in LINKS}
        info.append(dict(size=len(g), shared=[dict(kind=k, count=int(c)) for k, c in sorted(cnt.items(), key=lambda q: -q[1]) if c > 1], truly=int(y[g].sum())))
    lanes = {k: dict(count=int((lane == k).sum()), fraud=int(y[lane == k].sum())) for k in ('fast', 'paper', 'person')}
    return dict(total=len(p), nodes=N, links=E, rings=info, lanes=lanes, metrics=RM)
RINGS = _rings()

# ---------- complaints ----------
THEMES = ['Sold as a deposit', 'Tied to a loan', 'Premium term hidden', 'Refund delayed', 'Claim papers lost']
def _complaints():
    r = np.random.default_rng(12); n = 48; size = r.integers(300, 2600, n); rate = .0016 * r.gamma(8, 1 / 8, n); C = r.poisson((size * rate)[:, None], (n, 26)); mix = r.multinomial(1, [.22, .15, .23, .25, .15], (n, 26))
    planted = {7: (0, 4.2), 22: (1, 3.6), 35: (2, 4.6)}
    for b, (t, k) in planted.items(): C[b, -4:] = r.poisson(size[b] * rate[b] * k + 2, 4)
    past, now = C[:, :-4].sum(1), C[:, -4:].sum(1); a0 = 6; pool = past.sum() / (size.sum() * 22); exp = (past + a0) / (size * 22 + a0 / pool) * size * 4      # small branches lean on the average
    def tail(k, m): return max(0., 1 - sum(math.exp(-m + j * math.log(m) - math.lgamma(j + 1)) for j in range(k))) if k else 1.
    pv = np.array([tail(int(k), float(m)) for k, m in zip(now, exp)]); o = np.argsort(pv); ok = [i for q, i in enumerate(o) if pv[i] <= .05 * (q + 1) / n]; last = ok[-1] if ok else None
    alert = set(o[:list(o).index(last) + 1]) if last is not None else set()
    rows = [dict(branch=f'{TOWNS[i % 12]} {i + 1:02d}', weeks=C[i].tolist(), now=int(now[i]), expected=round(float(exp[i]), 1), times=round(float(now[i] / exp[i]), 1), alert=i in alert, theme=THEMES[planted[i][0]] if i in planted else THEMES[int(mix[i].sum(0).argmax())]) for i in o[:8]]
    every = [dict(branch=f'{TOWNS[i % 12]} {i + 1:02d}', times=round(float(now[i] / exp[i]), 1), now=int(now[i]), alert=i in alert) for i in range(n)]
    return dict(every=every, branches=n, alerts=len(alert), planted=len(planted), planted_found=len(alert & set(planted)), rows=rows)
COMPLAINTS = _complaints()
