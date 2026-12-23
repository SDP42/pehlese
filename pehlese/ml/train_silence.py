"""Missed premium + no reply: what is going on? Synthetic behaviour, overlapping on purpose."""
import json, numpy as np, pandas as pd, xgboost as xgb
from sklearn.metrics import f1_score, recall_score
C = ['money_trouble', 'contact_changed', 'leaving', 'family_emergency']; PRIOR = [.45, .22, .30, .03]
FEAT = ['days_overdue','reminders_unanswered','days_since_app_open','whatsapp_unread_days','phone_unreachable','debit_failed_no_funds','debit_account_closed','bank_txn_drop_pct','past_late_payments','policy_year','age','asked_surrender_value','nominee_reachable']
def gen(n, seed):
    r = np.random.default_rng(seed); y = r.choice(4, n, p=PRIOR); pick = lambda *v: np.array(v, float)[y]
    b = lambda *v: (r.random(n) < pick(*v)).astype(int); g = lambda m, s: np.clip(r.normal(pick(*m), pick(*s)), 0, None)
    d = dict(days_overdue=g((18,22,26,24),(11,12,14,12)).round(), reminders_unanswered=np.minimum(r.poisson(pick(1.3,3.0,1.8,3.1)), 6),
      days_since_app_open=g((22,42,46,44),(18,26,30,22)).round(), whatsapp_unread_days=g((3,19,6,21),(4,13,8,12)).round(), phone_unreachable=b(.10,.72,.13,.55),
      debit_failed_no_funds=b(.74,.18,.15,.28), debit_account_closed=b(.04,.40,.12,.08), bank_txn_drop_pct=np.clip(r.normal(pick(26,34,10,76), pick(22,30,18,20)), 0, 100).round(),
      past_late_payments=r.poisson(pick(2.4,.9,1.3,.6)), policy_year=r.integers(1, 16, n), age=np.clip(r.normal(pick(39,37,40,52), 10), 21, 75).round(),
      asked_surrender_value=b(.10,.03,.46,.03), nominee_reachable=b(.8,.72,.75,.78))
    return pd.DataFrame(d)[FEAT], y
if __name__ == '__main__':
    X, y = gen(40000, 1); V, yv = gen(8000, 2); T, yt = gen(20000, 3)
    m = xgb.XGBClassifier(n_estimators=500, max_depth=4, learning_rate=.06, subsample=.8, colsample_bytree=.8, early_stopping_rounds=30, eval_metric='mlogloss', n_jobs=4, random_state=1).fit(X, y, eval_set=[(V, yv)], verbose=False)
    P = m.predict_proba(T); e = P[:, 3]; em = yt == 3
    top = lambda s, q: em[np.argsort(-s, kind='stable')[:int(len(s)*q)]].sum()/em.sum()
    rng = np.random.default_rng(0); base = T.days_overdue.values+rng.random(len(T))*.5
    R = dict(train_rows=len(X), test_rows=len(T), emergencies_in_test=int(em.sum()), macro_f1=f1_score(yt, P.argmax(1), average='macro'), emergency_found_top10=top(e, .1), baseline_found_top10=top(base, .1), emergency_found_top5=top(e, .05), emergency_share_top10=float(em[np.argsort(-e)[:2000]].mean()))
    print({k: round(v, 4) if isinstance(v, float) else v for k, v in R.items()}); m.get_booster().save_model('artifacts/silence.json'); json.dump(R, open('artifacts/silence_metrics.json', 'w'))
