"""Eight-year business case: five years of growth, then three flat years. Every input is an assumption the user can move, except where a source is named."""
import numpy as np
from engines import num
from radar import _P, _y
# key: (label, low, base, high, unit, slider min, slider max, step)
INPUT = dict(
 scale=('Policies on PehleSe by year 5 (lakh)', 12, 25, 40, 'lakh', 2, 60, 1),
 stop=('Policies that stop each year', 7, 10, 13, '%', 3, 25, .5),
 called=('Customers who get a call from a person', 14, 20, 28, '%', 0, 100, 1),
 saved=('Of the people called who would have stopped, share who stay', 6, 15, 26, '%', 0, 50, 1),
 premium=('Average yearly premium', 25000, 35000, 45000, '₹', 5000, 100000, 1000),
 keep=('Value of a kept policy, in % of one premium', 20, 40, 60, '%', 5, 100, 5),
 topup=('Families that add cover after the gap check', .4, 1, 2, '%', 0, 5, .1),
 topprem=('Yearly premium of the added cover', 8000, 12000, 16000, '₹', 2000, 40000, 1000),
 fraud=('Extra fraud found, per 1,000 claims', 3, 8, 16, '', 0, 30, 1),
 claim=('Average fraudulent claim (₹ lakh)', 4, 7, 12, 'lakh', 1, 30, .5),
 digital=('Yearly digital cost per policy', 14, 20, 30, '₹', 5, 100, 1),
 call=('Cost of one call by a trained person', 55, 80, 120, '₹', 20, 300, 5),
 fixed=('Yearly platform and team cost (₹ crore)', 9, 12, 18, 'crore', 2, 50, 1),
 outside=('Policies at other insurers by year 5 (lakh)', 0, 0, 0, 'lakh', 0, 100, 5))
RAMP = np.array([.04, .16, .40, .72, 1., 1., 1., 1.]); Y = len(RAMP); CLAIMS = .003; VNB = .275; DISC = .12; FEE = 40; BUILD = 15      # VNB margin: SBI Life FY26
_hit = np.concatenate([[0], np.cumsum(_y[np.argsort(-_P)]) / _y.sum()])
def reach(pct, ranked=True):
    """Share of future lapses inside the first pct% of calls. Ranked uses the lapse model's own test result; unranked is luck."""
    return float(_hit[int(len(_P) * pct / 100)]) if ranked else pct / 100
def model(v, ranked=True):
    n = v['scale'] * 1e5 * RAMP; kept = n * v['stop'] / 100 * reach(v['called'], ranked) * v['saved'] / 100
    a = kept * v['premium'] * v['keep'] / 100; b = n * v['topup'] / 100 * v['topprem'] * VNB; c = n * CLAIMS * v['fraud'] / 1000 * v['claim'] * 1e5; d = v['outside'] * 1e5 * np.array([0, 0, .3, .65, 1, 1, 1, 1]) * FEE
    cost = n * (v['digital'] + v['call'] * v['called'] / 100) + v['fixed'] * 1e7; cost = cost + np.array([BUILD * 1e7] + [0] * (Y - 1)) + d * .35
    net = a + b + c + d - cost; npv = float((net / (1 + DISC) ** np.arange(1, Y + 1)).sum())
    return dict(n=n, kept=kept, keep=a, topup=b, fraud=c, outside=d, cost=cost, net=net, npv=npv)
def run(p):
    v = {k: float(num(p, k, x[5], x[6], x[2])) for k, x in INPUT.items()}; m = model(v); cr = lambda q: [round(float(z) / 1e7, 2) for z in q]
    first = next((i + 1 for i, z in enumerate(m['net']) if z > 0), None); back = next((i + 1 for i, z in enumerate(np.cumsum(m['net'])) if z > 0), None)
    keys = [k for k in INPUT if k != 'outside']; swing = []
    for k in keys:                                                                                  # same relative range around the user's own value
        _, lo, base, hi, *_ = INPUT[k]; q = [model({**v, k: v[k] * z / base})['npv'] / 1e7 for z in (lo, hi)]; swing.append(dict(key=k, label=INPUT[k][0], low=round(q[0], 1), high=round(q[1], 1)))
    r = np.random.default_rng(1); draw = {k: v[k] * r.triangular(INPUT[k][1], INPUT[k][2], INPUT[k][3], 4000) / INPUT[k][2] for k in keys}
    sims = np.array([model({**{k: draw[k][i] for k in keys}, 'outside': v['outside']})['npv'] for i in range(4000)]) / 1e7; h, e = np.histogram(sims, 24)
    return dict(inputs=v, years=list(range(1, Y + 1)), ranked_npv=round(m['npv'] / 1e7, 1), unranked_npv=round(model(v, False)['npv'] / 1e7, 1), reach=round(reach(v['called']), 3), policies=[int(z) for z in m['n']], kept=[int(z) for z in m['kept']], keep=cr(m['keep']), topup=cr(m['topup']), fraud=cr(m['fraud']), outside=cr(m['outside']), cost=cr(m['cost']), net=cr(m['net']), npv=round(m['npv'] / 1e7, 1),
                profit_year=first, payback_year=back, swing=sorted(swing, key=lambda s: -abs(s['high'] - s['low'])), chance=round(float((sims > 0).mean()), 3), p10=round(float(np.quantile(sims, .1)), 1), p90=round(float(np.quantile(sims, .9)), 1), hist=[h.tolist(), [round(float(z), 1) for z in e]])
def inputs(): return {k: dict(label=x[0], base=x[2], unit=x[4], min=x[5], max=x[6], step=x[7]) for k, x in INPUT.items()}
