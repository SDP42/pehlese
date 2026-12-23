"""Loads the three trained models once and answers in plain words."""
import json, sys, pathlib
import xgboost as xgb                       # must load before torch: both ship OpenMP and clash on macOS otherwise
import joblib, numpy as np, pandas as pd, torch
ML = pathlib.Path(__file__).resolve().parent.parent/'ml'; sys.path.insert(0, str(ML))
from name_model import NameMatcher, encode, norm
from train_silence import FEAT, C as CAUSES, gen
torch.set_num_threads(1); A = ML/'artifacts'
_n = NameMatcher(); _n.load_state_dict(torch.load(A/'names.pt', weights_only=True)); _n.eval()
_s = xgb.Booster({'nthread': 1}); _s.load_model(A/'silence.json'); _i = joblib.load(A/'intent.joblib')
SALE, SCAM = joblib.load(A/'sale.joblib'), joblib.load(A/'scam.joblib')
METRICS = {k: json.load(open(A/f)) for k, f in dict(names='names.json', silence='silence_metrics.json', intent='intent.json', lapse='lapse_metrics.json', ring='ring_metrics.json', texts='texts.json').items()}

def match_name(a, b):
    if not norm(a) or not norm(b): raise ValueError('Both names are needed')
    x, g = encode(a, b); y, h = encode(b, a)
    with torch.no_grad(): p = float(torch.sigmoid(_n(torch.tensor([x, y]), torch.tensor([g, h]))).mean())
    same_text = norm(a) == norm(b)
    v = 'exact' if same_text else 'same_person' if p >= .8 else 'different' if p <= .2 else 'review'
    return dict(a=a, b=b, probability=1.0 if same_text else round(min(max(p, .01), .99), 4), verdict=v)

def read_intent(text):
    p = _i.predict_proba([text.strip().lower()])[0]; k = int(p.argmax())
    return dict(text=text, intent=str(_i.classes_[k]) if p[k] >= METRICS['intent']['threshold'] else 'unclear', confidence=round(float(p[k]), 3),
                all={str(c): round(float(q), 3) for c, q in zip(_i.classes_, p)})

SAY = dict(days_overdue=lambda v: f'Premium {v:.0f} days late', reminders_unanswered=lambda v: f'{v:.0f} reminders unanswered', days_since_app_open=lambda v: f'App not opened for {v:.0f} days',
  whatsapp_unread_days=lambda v: f'WhatsApp unread for {v:.0f} days', phone_unreachable=lambda v: 'Phone switched off' if v else 'Phone is reachable',
  debit_failed_no_funds=lambda v: 'Debit failed, low balance' if v else 'No low-balance failure', debit_account_closed=lambda v: 'Bank account closed' if v else 'Bank account still open',
  bank_txn_drop_pct=lambda v: f'Bank activity down {v:.0f}%', past_late_payments=lambda v: f'{v:.0f} late payments before' if v else 'Never paid late before',
  policy_year=lambda v: f'Policy year {v:.0f}', age=lambda v: f'Age {v:.0f}', asked_surrender_value=lambda v: 'Asked for surrender value' if v else 'Never asked to surrender', nominee_reachable=lambda v: 'Nominee reachable' if v else 'Nominee not reachable')
ACTION = dict(money_trouble='Offer a new date or a smaller instalment', contact_changed='Ask the nominee for the new number', leaving='Adviser calls about options', family_emergency='Trained person calls the nominee today')
def silence(df):
    d = xgb.DMatrix(df[FEAT]); p = _s.predict(d); c = _s.predict(d, pred_contribs=True); out = []
    for i in range(len(df)):
        k = int(p[i].argmax()); s = c[i, 3, :-1]; o = np.argsort(-np.abs(s))[:5]        # reasons for or against "emergency"
        out.append(dict(cause=CAUSES[k], probs={n: round(float(q), 4) for n, q in zip(CAUSES, p[i])}, emergency=round(float(p[i, 3]), 4), action=ACTION[CAUSES[k]],
          reasons=[dict(text=SAY[FEAT[j]](float(df.iloc[i][FEAT[j]])), push=round(float(s[j]), 2)) for j in o]))
    return out
RAMESH = dict(days_overdue=21, reminders_unanswered=3, days_since_app_open=34, whatsapp_unread_days=22, phone_unreachable=1, debit_failed_no_funds=0, debit_account_closed=0, bank_txn_drop_pct=88, past_late_payments=0, policy_year=3, age=44, asked_surrender_value=0, nominee_reachable=1)
def ramesh_signal(): return silence(pd.DataFrame([RAMESH]))[0]
TOWNS = 'Surat Patna Indore Kochi Jaipur Nagpur Bhopal Ranchi Guntur Kanpur Rajkot Cuttack Madurai Jodhpur Siliguri Hubli'.split()
def portfolio(n=400):
    X, truth = gen(n, 77); r = np.random.default_rng(5); res = silence(X)
    rows = [dict(policy=f'•••• {r.integers(1000, 9999)}', town=str(r.choice(TOWNS)), **q) for q in res]
    return sorted(rows, key=lambda q: -q['emergency'])
