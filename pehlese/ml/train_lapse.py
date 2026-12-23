"""Who will stop paying in the next 90 days? Synthetic customers with a hidden cause the model never sees."""
import json
import numpy as np, pandas as pd, xgboost as xgb
from sklearn.metrics import roc_auc_score

FEAT = ['premium_pct_income', 'days_salary_to_due', 'yearly_mode', 'auto_debit', 'bounces', 'balance_months',
        'thinks_deposit', 'policy_year', 'app_opens', 'late_before', 'complaint', 'loan_asked', 'income_drop_pct', 'nominee_drilled']

def gen(n, seed):
    r = np.random.default_rng(seed)
    b = lambda p: (r.random(n) < p).astype(int)
    group = r.choice(['Metro', 'Town', 'Village'], n, p=[.3, .4, .3])
    woman = b(.34)
    village = group == 'Village'
    d = pd.DataFrame(dict(
        premium_pct_income=np.clip(r.gamma(3.2, 3.0, n) + village * 1.5, 1, 45).round(1),
        days_salary_to_due=r.integers(0, 30, n),
        yearly_mode=b(.55), auto_debit=b(np.where(village, .42, .62)),
        bounces=r.poisson(.45, n), balance_months=np.clip(r.gamma(1.6, 1.3, n), 0, 12).round(1),
        thinks_deposit=b(np.where(village, .24, .15)), policy_year=r.integers(1, 11, n),
        app_opens=r.poisson(np.where(village, 1.2, 3.0)), late_before=r.poisson(.8, n),
        complaint=b(.05), loan_asked=b(.08),
        income_drop_pct=np.where(r.random(n) < .18, r.uniform(10, 80, n), 0).round(), nominee_drilled=b(.25)))
    hidden = r.normal(0, .9, n)                       # family pressures no database records
    z = (-3.7 + .075 * d.premium_pct_income + .035 * d.days_salary_to_due * (1 - .5 * d.auto_debit)
         + .5 * d.yearly_mode * (d.balance_months < 1.5) + .45 * d.bounces - .16 * d.balance_months
         + 1.15 * d.thinks_deposit - .10 * d.policy_year - .06 * d.app_opens + .28 * d.late_before
         + .7 * d.complaint + .8 * d.loan_asked + .026 * d.income_drop_pct - .35 * d.nominee_drilled - .4 * d.auto_debit + hidden)
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return d[FEAT], y, pd.DataFrame(dict(place=group, woman=woman))

if __name__ == '__main__':
    X, y, _ = gen(40000, 11); V, yv, _ = gen(8000, 12); T, yt, _ = gen(20000, 13)
    m = xgb.XGBClassifier(n_estimators=600, max_depth=4, learning_rate=.05, subsample=.8, colsample_bytree=.8,
                          early_stopping_rounds=30, n_jobs=4, random_state=1).fit(X, y, eval_set=[(V, yv)], verbose=False)
    p = m.predict_proba(T)[:, 1]; base = T.late_before + .5 * T.bounces + np.random.default_rng(0).random(len(T)) * .01
    top = lambda s: float(yt[np.argsort(-np.asarray(s))[:len(T) // 5]].sum() / yt.sum())
    bins = pd.cut(p, [0, .1, .2, .3, .5, 1]); cal = pd.DataFrame(dict(b=bins, p=p, y=yt)).groupby('b', observed=True).mean()
    R = dict(train_rows=len(X), test_rows=len(T), lapse_rate=float(yt.mean()), auc=float(roc_auc_score(yt, p)), baseline_auc=float(roc_auc_score(yt, base)),
             found_top20=top(p), baseline_top20=top(base), calibration=[[round(float(a), 3), round(float(b), 3)] for a, b in cal.values])
    print(R); m.get_booster().save_model('artifacts/lapse.json'); json.dump(R, open('artifacts/lapse_metrics.json', 'w'))
