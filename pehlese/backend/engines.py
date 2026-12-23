"""Family-side engines: plain rules and maths that can be read, tested and explained. No web code here."""
import datetime as dt, re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_union
from policy_text import CLAUSES

class Bad(ValueError): pass

def num(p, k, lo, hi, default=None):
    v = p.get(k, default)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or not lo <= v <= hi: raise Bad(f'{k} must be between {lo:g} and {hi:g}')
    return v

def day(p, k, default=None):
    v = p.get(k) or default
    if v is None: return None
    try: return dt.date.fromisoformat(v)
    except (TypeError, ValueError): raise Bad(f'{k} must be a date')

def pv(yearly, years, real): return yearly * (years if real == 0 else (1 - (1 + real) ** -years) / real)

# ---------- 1. buy ----------
def need(p):
    """How much cover would keep this family going? Income replacement, debts and school, minus what they already have."""
    income, share = num(p, 'income', 0, 1e9), num(p, 'share', 10, 100) / 100
    years = int(num(p, 'years', 0, 40)); real = num(p, 'real', 0, 8, 2) / 100
    parts = dict(living=pv(income * share, years, real), loans=num(p, 'loans', 0, 1e9), school=num(p, 'school', 0, 1e9))
    have = num(p, 'savings', 0, 1e10) + num(p, 'cover', 0, 1e10); total = sum(parts.values()); gap = max(0, total - have)
    premium = num(p, 'premium', 0, 1e8); pct = premium / income * 100 if income else None
    return dict(parts=parts, total=total, have=have, gap=gap, protected=min(100, have / total * 100) if total else 100,
                years_now=min(years, max(0, have - parts['loans'] - parts['school']) / (income * share)) if income else 0,
                premium_pct=pct, affordable=pct is None or pct <= 10)

_docs = [f'{h} {t} {k}' for h, t, k in CLAUSES]
_vec = make_union(TfidfVectorizer(stop_words=['the', 'a', 'is', 'of', 'to', 'if', 'i', 'my', 'me', 'we', 'you', 'in', 'on', 'and', 'or', 'for', 'be', 'can', 'do', 'what', 'will', 'it', 'kya', 'hai', 'ho', 'ka', 'ki', 'ke', 'se', 'mai', 'main', 'tell', 'are', 'your', 'with', 'by', 'any', 'not'], sublinear_tf=True),
                  TfidfVectorizer(analyzer='char_wb', ngram_range=(4, 6), sublinear_tf=True)).fit(_docs)
_mat = _vec.transform(_docs)
def ask(p):
    """Finds the clause that answers a question and quotes it. It never writes its own answer."""
    q = str(p.get('q', '')).strip()[:200]
    if not q: raise Bad('Type a question')
    s = (_mat @ _vec.transform([q.lower()]).T).toarray().ravel(); i = int(s.argmax())
    if s[i] < .22: return dict(found=False, score=round(float(s[i]), 3))
    j = [k for k in s.argsort()[::-1][1:3] if s[k] > max(.16, .6 * s[i])]
    return dict(found=True, title=CLAUSES[i][0], text=CLAUSES[i][1], score=round(float(s[i]), 3), also=[CLAUSES[k][0] for k in j])

# ---------- 2. pay ----------
# Midpoints of the ranges in IRDAI's 2026 distribution paper for years 1 and 5; the years between and after are our straight-line estimate.
def surrender_share(y): return min(.95, .45 + (.675 - .45) * (y - 1) / 4 if y <= 5 else .675 + .02 * (y - 5))
def leaving(p):
    prem, y = num(p, 'premium', 1, 1e8), int(num(p, 'year', 1, 20)); paid = prem * y; back = paid * surrender_share(y)
    return dict(paid=paid, back=back, lost=paid - back, share=surrender_share(y) * 100, curve=[dict(year=k, paid=prem * k, back=prem * k * surrender_share(k)) for k in range(1, 11)])

# ---------- 3. life changes ----------
EVENTS = dict(
 child=dict(name='A child is born', cover=2500000, do=['Add the child as a nominee and name an adult to receive the money', 'Raise the cover for school and living costs', 'Practise the claim again with the new shares']),
 home=dict(name='A home loan is taken', cover=3500000, do=['Match the cover to the loan so the family keeps the home', 'Check that loan insurance was a choice, not a condition', 'Move the premium date away from the EMI date']),
 job=dict(name='Income drops', cover=0, do=['Switch to monthly payment before the next due date', 'List employer cover that ends with the job', 'Do not surrender until you have seen the cost of leaving']),
 divorce=dict(name='The marriage ends', cover=0, do=['Review the nominee, because it does not change by itself', 'Update the bank account and contact number', 'Check any cover that a court order requires']),
 nominee=dict(name='The nominee has died', cover=0, do=['Name a new nominee today, or the money may go through a legal heir process', 'Test the new nominee account with ₹1', 'Practise the claim with the new nominee']),
 move=dict(name='The family moves abroad or to a new city', cover=0, do=['Update the address and phone number', 'Tell us about a new country or a riskier job', 'Pick a new home branch for the claim']))
def life(p):
    picked = [k for k in EVENTS if k in (p.get('events') or [])]; seen, todo = set(), []
    for k in picked:
        for x in EVENTS[k]['do']:
            if x not in seen: seen.add(x); todo.append(dict(event=EVENTS[k]['name'], text=x))
    return dict(extra=sum(EVENTS[k]['cover'] for k in picked), todo=todo, events={k: v['name'] for k, v in EVENTS.items()})

def nominees(p):
    L = p.get('people'); out = []
    if not isinstance(L, list) or not 1 <= len(L) <= 6 or not all(isinstance(x, dict) for x in L): raise Bad('Add between 1 and 6 nominees')
    total = sum(num(x, 'share', 0, 100) for x in L); cover = num(p, 'cover', 0, 1e10)
    if abs(total - 100) > .01: out.append(f'Shares add up to {total:g}%. They must add up to 100%.')
    for x in L:
        n = str(x.get('name', '')).strip()[:60]
        if not n: out.append('Every nominee needs a name.')
        if num(x, 'age', 0, 110) < 18 and not str(x.get('guardian', '')).strip(): out.append(f'{n or "This nominee"} is under 18. Name an adult to receive the money.')
    return dict(ok=not out, problems=out, amounts=[dict(name=str(x.get('name', ''))[:60], amount=cover * x['share'] / 100) for x in L])

def section45(p):
    """Three years from the latest of issue, risk start, revival or rider. A lapse and revival restarts the clock."""
    start = day(p, 'start'); rev = day(p, 'revived'); on = day(p, 'on', dt.date.today().isoformat())
    if not start: raise Bad('Give the start date')
    if rev and rev < start: raise Bad('Revival cannot be before the start')
    base = max(start, rev) if rev else start
    try: end = base.replace(year=base.year + 3)
    except ValueError: end = base.replace(year=base.year + 3, day=28)
    span = (end - base).days; left = max(0, (end - on).days)
    return dict(protected_from=end.isoformat(), days_left=left, protected=on >= end, progress=round(100 * (1 - left / span), 1) if left < span else 0, restarted=bool(rev))

# ---------- 4. find every cover ----------
FIND = [('PMJJBY life cover', r'pmjjby|jeevan jyoti', 200000, 'Government scheme through the bank. ₹2 lakh for death from any cause.'),
        ('PMSBY accident cover', r'pmsby|suraksha bima', 200000, 'Government scheme through the bank. ₹2 lakh for accidental death only.'),
        ('EDLI cover from EPF', r'\bepf|\bpf\b|provident', 700000, 'Comes free with EPF. Up to ₹7 lakh, based on wages and balance.'),
        ('SBI Life policy', r'sbi ?life', None, 'Ask SBI Life for the policy number and cover.'),
        ('LIC policy', r'\blic\b', None, 'Ask LIC for the policy number and cover.'),
        ('Other life insurer', r'hdfc ?life|icici ?pru|max life|tata aia|bajaj (allianz )?life|kotak life', None, 'Ask the insurer for the policy number and cover.'),
        ('Loan insurance', r'loan ?(protect|insur|suraksha)|credit life|rinn raksha', None, 'May clear the loan. Ask the lender before paying any more EMIs.'),
        ('Employer group cover', r'salary|payroll', None, 'Many employers insure staff. Ask the HR team.'),
        ('Debit card accident cover', r'rupay|visa|debit card (amc|annual)', None, 'Some cards carry accident cover. Ask the bank about the time limit.')]
def find(p):
    lines = [x.strip()[:160] for x in str(p.get('text', '')).splitlines() if x.strip()][:200]
    if not lines: raise Bad('Paste some bank statement lines')
    hits = []
    for name, rx, amt, why in FIND:
        L = [x for x in lines if re.search(rx, x, re.I)]
        if L: hits.append(dict(name=name, line=L[0], amount=amt, why=why))
    return dict(lines=len(lines), hits=hits, known=sum(h['amount'] or 0 for h in hits if 'accident' not in h['name'].lower()))

# ---------- 5. claim ----------
def claim_clock(p):
    filed, inv = day(p, 'filed'), p.get('investigation') is True; paid = day(p, 'paid', dt.date.today().isoformat()); amt = num(p, 'amount', 1, 1e10); bank = num(p, 'bank_rate', 0, 20, 6.25)
    if not filed: raise Bad('Give the filing date')
    if paid < filed: raise Bad('Payment cannot be before filing')
    due = filed + dt.timedelta(days=45 if inv else 15); late = max(0, (paid - due).days)
    # interest runs from the date of filing once the insurer has missed its deadline
    days = (paid - filed).days if late else 0
    return dict(due=due.isoformat(), late_days=late, rate=bank + 2, interest=amt * (bank + 2) / 100 * days / 365, used=(paid - filed).days, limit=45 if inv else 15)

# ---------- 6. after the money ----------
def payout(p):
    """Year-by-year balance for the same family under two habits. An illustration, not investment advice."""
    amt, debt, spend, own = num(p, 'amount', 0, 1e10), num(p, 'debt', 0, 1e10), num(p, 'spend', 0, 1e7) * 12, num(p, 'own', 0, 1e7) * 12
    infl, ret, rate = num(p, 'inflation', 0, 15, 5) / 100, num(p, 'ret', 0, 15, 6.5) / 100, num(p, 'debt_rate', 0, 40, 11) / 100
    def run(planned):
        b, d = (max(0, amt - debt), max(0, debt - amt)) if planned else (amt, debt); L = [round(b)]; last = None
        for y in range(40):
            out = max(0, spend - own) * (1 + infl) ** y; emi = 0
            if d > 0: emi = min(d * (1 + rate), debt * rate / (1 - (1 + rate) ** -10) if rate else debt / 10); d = max(0, d * (1 + rate) - emi)
            b = (b - out - emi) * (1 + (ret if planned else .025))
            if b <= 0: last = y; L.append(0); break
            L.append(round(b))
        return dict(years=last if last is not None else 40, curve=L)
    return dict(planned=run(True), idle=run(False), after_debt=max(0, amt - debt), emergency=min(max(0, amt - debt), spend))

HARD = [('Asks for an OTP, PIN or card details', r'\b(otp|o\.t\.p|upi pin|atm pin|cvv|card number)\b|ओटीपी|code (batao|bataiye)|jo (code|number) aaya'), ('Asks for money before paying you', r'(processing|file|clearance|registration|stamp|release|service)\s*(fee|charge|duty)|\bgst\b|commission|pehle .*(jama|bhej|tax)|फीस'),
        ('Wants control of your phone', r'any ?desk|team ?viewer|quick ?support|screen ?shar'), ('Sends an unknown link', r'https?|www\.|bit\.?ly|\.xyz|link (khol|par)|click (this|here|the) ?link?'), ('Wants a blank signature', r'(blank|empty|khali).{0,15}(che(que|ck)|paper|form|sign)|sign.{0,12}(blank|empty)'), ('Promises to grow the money', r'double|guaranteed .*(month|percent)|दोगुना')]
WARN = re.compile(r"(never|not|don'?t|do not|no|mat|nahi|kisi ko|koi)\b", re.I)
def scam(p, model):
    t = str(p.get('text', '')).strip()[:400]
    if not t: raise Bad('Paste the message')
    prob = float(model.predict_proba([t.lower()])[0][list(model.classes_).index('scam')]); why = [n for n, rx in HARD if re.search(rx, t, re.I)]
    advice = bool(why) and bool(WARN.search(t)) and prob < .35                   # "never share your OTP" is a warning, not a scam
    v = 'safe' if advice else 'scam' if why or prob >= .6 else 'unsure' if prob >= .3 else 'safe'
    return dict(verdict=v, probability=round(prob, 3), why=[] if advice else why)

RISK = dict(deposit=('Sold as a deposit', 'Say clearly that this is insurance and not an FD.'), guarantee=('Promises a sure profit', 'Show the benefit illustration instead.'), forced=('Tied to a loan', 'Insurance must be a free choice. Confirm the loan does not depend on it.'),
            term_hidden=('Hides how long to pay', 'State the years of premium and the cost of stopping early.'), health_hidden=('Hides an illness', 'Record the illness. Hiding it can sink the claim.'))
def sale(p, model):
    L = [x.strip() for x in re.split(r'[\n।.!?]+', str(p.get('text', ''))[:3000]) if len(x.strip()) > 3][:40]
    if not L: raise Bad('Paste or type what was said')
    P = model.predict_proba([x.lower() for x in L]); C = list(model.classes_); out = []
    for x, q in zip(L, P):
        k = int(q.argmax()); lab = C[k] if q[k] >= .45 else 'fine'
        out.append(dict(text=x, label=lab, confidence=round(float(q[k]), 3), title=RISK[lab][0] if lab in RISK else None, fix=RISK[lab][1] if lab in RISK else None))
    kinds = {o['label'] for o in out} - {'fine'}
    return dict(lines=out, risks=len(kinds), hold=bool(kinds))
