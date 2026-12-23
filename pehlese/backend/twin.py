"""Digital twin of one policy. It copies the family's present state, then lives the next 25 years 2,000 times.
The yearly chance of stopping comes from the trained lapse model. Every other rate below is our assumption and is shown to the user."""
import numpy as np
from engines import Bad, num
import radar

N, YEARS, SHOWN = 2000, 25, 84
FAULTS = ('knows', 'name', 'bank', 'debit', 'health')
OUT = ['paid', 'late', 'unknown', 'disputed', 'stopped']           # what would happen if he died in that year
EVENTS = dict(job='Income falls by half', bank='Bank account closed', baby='New baby', ill='Long illness')
ASSUME = dict(revive=.35, heal=.05, uptake=.85, account_dies=.04, details_age=.03, found_anyway=.55, early_dispute=.6, late_dispute=.04, kept_by_offer=.15, debit_ends=.12)
BASE = dict(premium_pct_income=1.6, days_salary_to_due=12, yearly_mode=1, auto_debit=1, bounces=0, balance_months=2, thinks_deposit=0, policy_year=1, app_opens=2, late_before=0, complaint=0, loan_asked=0, income_drop_pct=0, nominee_drilled=0)

def _risk(p, events, on):
    """Model score for each year, with auto-debit working and with it broken."""
    rows = []
    for debit in (1, 0):
        for y in range(1, YEARS + 1):
            hard = max([dict(job=50, ill=35).get(k, 0) for k, at in events if at <= y < at + 2] or [0]); r = dict(BASE, premium_pct_income=p['premium_pct'], policy_year=y, auto_debit=debit, income_drop_pct=hard, balance_months=.5 if hard else 2, nominee_drilled=int(on))
            rows.append(r)
    return np.asarray(radar._score(rows)[0], float).reshape(2, YEARS)

def _live(p, faults, events, on):
    r = np.random.default_rng(2026); U = r.random((8, N, YEARS)); luck = r.random((3, N)); A = ASSUME; risk = _risk(p, events, on)
    bad = {k: np.full(N, bool(faults[k])) for k in FAULTS}; alive = np.ones(N, bool); out = np.zeros((N, YEARS), np.int8)
    for y in range(YEARS):
        now = {k for k, at in events if at == y + 1}
        bad['bank'] |= (U[0, :, y] < A['account_dies']) | ('bank' in now); bad['name'] |= (U[1, :, y] < A['details_age']) | ('baby' in now); bad['debit'] |= (U[2, :, y] < A['debit_ends']) | ('bank' in now)
        if on:                                                       # one practice a year: most families take it, and each fault found is repaired
            did = U[3, :, y] < A['uptake']
            for k in FAULTS: bad[k] &= ~did
        else:
            for k in ('knows', 'name', 'bank', 'debit'): bad[k] &= ~(U[4 if k in ('knows', 'name') else 3, :, y] < A['heal'])
        miss = U[5, :, y] < np.where(bad['debit'], risk[1, y], risk[0, y])
        keep = U[6, :, y] < A['revive'] + (A['kept_by_offer'] if on else 0); alive &= ~(miss & ~keep)
        o = np.where(bad['bank'] | bad['name'], 1, 0); o = np.where(bad['health'] & (luck[0] < (A['early_dispute'] if y < 3 else A['late_dispute'])), 3, o); o = np.where(bad['knows'] & (luck[1] > A['found_anyway']), 2, o); out[:, y] = np.where(alive, o, 4)
    return out, risk

def _sum(out, risk):
    share = np.stack([(out == k).mean(0) for k in range(5)], 1); pick = np.random.default_rng(5).choice(N, SHOWN, replace=False); T = []
    for i in pick:                                                   # one thread ends where the money stops reaching the family for good
        b = out[i] >= 2; good = np.flatnonzero(~b); last = good[-1] + 1 if len(good) else 0
        T.append([int(last) if last < YEARS else -1, int(out[i, last]) if last < YEARS else 0])
    reach = share[:, 0] + share[:, 1]
    return dict(years=[[round(float(v), 4) for v in s] for s in share], reach=[round(float(v), 4) for v in reach], average=round(float(reach.mean()), 4), risk=[round(float(v), 4) for v in risk[0]], threads=T)

def twin(p):
    q = dict(premium_pct=num(p, 'premium_pct', .5, 40, 1.6), cover=num(p, 'cover', 100000, 100000000, 5000000)); f = p.get('faults') or {}; ev = p.get('events') or []
    if not isinstance(f, dict) or any(k not in FAULTS or not isinstance(v, bool) for k, v in f.items()): raise Bad('faults must be yes or no for ' + ', '.join(FAULTS))
    if not isinstance(ev, list) or len(ev) > 8: raise Bad('Use up to 8 events')
    E = []
    for e in ev:
        if not isinstance(e, dict) or e.get('kind') not in EVENTS: raise Bad('Unknown event')
        E.append((e['kind'], int(num(e, 'year', 1, YEARS))))
    faults = {k: f.get(k, False) for k in FAULTS}; a, b = (_sum(*_live(q, faults, E, on)) for on in (False, True))
    return dict(cover=q['cover'], futures=N, outcomes=OUT, off=a, on=b, events=[dict(kind=k, year=y, label=EVENTS[k]) for k, y in E], faults=faults, assume=ASSUME)
