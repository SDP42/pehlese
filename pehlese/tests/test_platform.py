import datetime as dt, pytest
from test_pehlese import c, A, ai
import engines as E, radar as R, business as B
H = {'X-Token': A.TOK['ops']}
def tool(name, code=200, **b): r = c.post('/api/tool/' + name, json=b, headers=H); assert r.status_code == code, r.text; return r.json()
def test_only_operations_can_use_tools(): assert c.post('/api/tool/need', json={}, headers={'X-Token': A.TOK['sunita']}).status_code == 403 and c.get('/api/radar/book').status_code == 401
def test_unknown_names(): tool('nothing', 404); assert c.get('/api/radar/nothing', headers=H).status_code == 404
NEED = dict(income=900000, share=70, years=10, real=0, loans=1000000, school=500000, savings=300000, cover=5000000, premium=50000)
def test_need_adds_up(): d = tool('need', **NEED); assert d['total'] == 6300000 + 1500000 and d['gap'] == 2500000 and d['affordable']
def test_need_flags_a_heavy_premium(): assert not tool('need', **{**NEED, 'premium': 120000})['affordable']
def test_need_without_income(): assert tool('need', **{**NEED, 'income': 0})['premium_pct'] is None
@pytest.mark.parametrize('bad', ['9', None, True, -5])
def test_bad_numbers(bad): tool('need', 422, **{**NEED, 'income': bad})
@pytest.mark.parametrize('q,n', [('I missed my premium', '4.'), ('kitne din me claim milega', '13.'), ('cancel karna hai', '11.'), ('can my son be nominee', '10.'), ('agar main cigarette peeta hun', '8.')])
def test_policy_answers(q, n): assert tool('ask', q=q)['title'].startswith(n)
@pytest.mark.parametrize('q', ['what is the weather today', 'who won the match', 'zzzz'])
def test_policy_says_when_it_does_not_know(q): assert not tool('ask', q=q)['found']
def test_surrender_share_matches_published_midpoints(): assert E.surrender_share(1) == .45 and abs(E.surrender_share(5) - .675) < 1e-9
def test_leaving(): d = tool('leaving', premium=50000, year=3); assert d['paid'] == 150000 and abs(d['back'] + d['lost'] - d['paid']) < 1e-6
def test_life_events_do_not_repeat(): d = tool('life', events=['child', 'nominee', 'child']); assert len({t['text'] for t in d['todo']}) == len(d['todo']) and d['extra'] == 2500000
def test_nominee_rules():
    d = tool('nominees', cover=5000000, people=[dict(name='Sunita', age=38, share=60), dict(name='Aarav', age=12, share=50)]); assert not d['ok'] and len(d['problems']) == 2
    d = tool('nominees', cover=5000000, people=[dict(name='Sunita', age=38, share=60), dict(name='Aarav', age=12, share=40, guardian='Sunita')]); assert d['ok'] and d['amounts'][0]['amount'] == 3000000
    tool('nominees', 422, cover=1, people=[]); tool('nominees', 422, cover=1, people=['x'])
def test_section_45_restarts_on_revival():
    assert tool('section45', start='2022-01-10', on='2025-01-10')['protected']; d = tool('section45', start='2020-01-10', revived='2025-01-10', on='2026-01-10'); assert d['restarted'] and not d['protected'] and d['protected_from'] == '2028-01-10'
    assert E.section45(dict(start='2024-02-29', on='2024-03-01'))['protected_from'] == '2027-02-28'; tool('section45', 422, start='2025-01-01', revived='2024-01-01'); tool('section45', 422, start='soon')
def test_statement_finds_covers(): d = tool('find', text='PMJJBY PREMIUM 436\nLIC OF INDIA\nPUBLIC SCHOOL FEES\nEPFO'); assert [h['name'] for h in d['hits']] == ['PMJJBY life cover', 'EDLI cover from EPF', 'LIC policy'] and d['known'] == 900000
def test_claim_clock():
    f = dt.date(2026, 1, 1); assert tool('clock', filed=str(f), paid='2026-01-16', amount=1e6)['late_days'] == 0; d = tool('clock', filed=str(f), paid='2026-02-15', amount=1e6); assert d['late_days'] == 30 and abs(d['interest'] - 1e6 * .0825 * 45 / 365) < 1
    assert tool('clock', filed=str(f), paid='2026-02-15', amount=1e6, investigation=True)['interest'] == 0
def test_payout_plan_lasts_longer(): d = tool('payout', amount=5000000, debt=1800000, spend=38000, own=12000); assert d['planned']['years'] > d['idle']['years'] and d['after_debt'] == 3200000
def test_payout_edges(): assert tool('payout', amount=1000000, debt=0, spend=10000, own=20000)['planned']['years'] == 40; assert tool('payout', amount=0, debt=100000, spend=10000, own=0)['planned']['years'] == 0
@pytest.mark.parametrize('t,v', [('OTP bataiye tabhi paisa aayega', 'scam'), ('install quick support so I can process it', 'scam'), ('verify here http claim-sbi.xyz', 'scam'), ('SBI Life never asks for OTP', 'safe'), ('claim amount will reach your account by friday', 'safe')])
def test_scam(t, v): assert tool('scam', text=t)['verdict'] == v
def test_risky_sale_is_held(): assert tool('sale', text='Loan ke liye yeh policy zaroori hai.')['hold'] and not tool('sale', text='This is life insurance, not an FD.')['hold']
BASE = dict(premium_pct_income=14, days_salary_to_due=24, yearly_mode=1, auto_debit=0, bounces=1, balance_months=1, thinks_deposit=1, policy_year=2, app_opens=1, late_before=1, complaint=0, loan_asked=0, income_drop_pct=30, nominee_drilled=0)
def test_rescue_offers_help_and_are_ranked(): d = tool('rescue', **BASE); L = [o['risk'] for o in d['offers']]; assert L == sorted(L) and all(x < d['risk'] for x in L) and d['together'] < d['risk']
def test_safe_customer_scores_low(): assert tool('rescue', **{**BASE, 'premium_pct_income': 3, 'balance_months': 8, 'bounces': 0, 'auto_debit': 1, 'thinks_deposit': 0, 'income_drop_pct': 0, 'yearly_mode': 0, 'policy_year': 8})['risk'] < d_risk()
def d_risk(): return tool('rescue', **BASE)['risk'] / 4
def test_misfit_policy_gets_a_fair_exit(): assert tool('rescue', **{**BASE, 'policy_year': 1, 'premium_pct_income': 25})['honest_exit']
def test_fair_switch_closes_the_gap(): a, b = R.fairness(), R.fairness(True); assert a['gap'] > .1 and b['gap'] < .02 and abs(a['called'] - b['called']) < .01
def test_rings():
    d = c.get('/api/radar/rings', headers=H).json(); assert d['lanes']['person']['fraud'] / d['lanes']['person']['count'] > .5 and sum(x['count'] for x in d['lanes'].values()) == d['total']; assert max(max(l['a'], l['b']) for l in d['links']) < len(d['nodes'])
def test_complaint_radar_finds_planted_branches(): d = R.COMPLAINTS; assert d['planted_found'] == d['planted'] and d['alerts'] <= 6
def test_business_adds_up():
    d = tool('business'); 
    for i in range(8): assert abs(d['keep'][i] + d['topup'][i] + d['fraud'][i] + d['outside'][i] - d['cost'][i] - d['net'][i]) < .05
    assert d['ranked_npv'] > d['unranked_npv'] and tool('business')['chance'] == d['chance']
def test_business_can_lose_money(): assert tool('business', saved=0)['npv'] < 0
def test_everyone_called_makes_ranking_worthless(): assert abs(B.reach(100) - 1) < 1e-9 and B.reach(0) == 0
