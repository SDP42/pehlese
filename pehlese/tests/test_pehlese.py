import os, sys, pathlib, tempfile, sqlite3, pytest
ROOT = pathlib.Path(__file__).resolve().parent.parent; DB = tempfile.mktemp(suffix='.db'); os.environ['PEHLESE_DB'] = DB
sys.path.insert(0, str(ROOT/'backend'))
from fastapi.testclient import TestClient
import app as A, ai
c = TestClient(A.app)
def go(role, action, code=200, **p):
    r = c.post('/api/act', json=dict(action=action, payload=p), headers={'X-Token': A.TOK[role]}); assert r.status_code == code, (action, r.text); return r.json()
def see(role): return c.get('/api/state', headers={'X-Token': A.TOK[role]}).json()['state']
@pytest.fixture(autouse=True)
def fresh(): assert c.post('/api/reset', headers={'X-Token': A.TOK['ops']}).status_code == 200
def drill(silence=True):
    if not silence: go('ramesh', 'set_consent', key='silence', value=False)
    go('ramesh', 'record_voice'); go('ramesh', 'invite'); go('sunita', 'agree'); go('sunita', 'what_is_it', choice='deposit'); go('sunita', 'whom_to_call', text='pata nahi'); go('sunita', 'check_name'); go('sunita', 'check_bank'); go('sunita', 'finish')
def repair():
    for k in ('name', 'bank', 'cover', 'health'): go('ramesh', 'fix', key=k)
def test_full_story_to_claim():
    drill(); assert see('ops')['score'] == 20
    repair(); assert see('ops')['score'] == 100 and see('ops')['stage'] == 'ready'
    go('ops', 'time_passes'); s = see('ops')['signal']; assert s['cause'] == 'family_emergency' and s['emergency'] > .5
    go('ops', 'contact_nominee'); go('sunita', 'reply', text='woh nahi rahe'); assert see('ops')['stage'] == 'confirm'
    go('sunita', 'confirm_loss', value=True); go('sunita', 'file_claim', 409); go('sunita', 'add_certificate'); go('sunita', 'file_claim'); assert see('ops')['stage'] == 'filed'
    r = c.get('/api/audit', headers={'X-Token': A.TOK['ops']}).json(); assert r['intact'] and len(r['events']) > 15
def test_cover_amount_is_hidden_until_allowed():
    s = see('sunita'); assert s['cover'] is None and 'signal' not in s and 'health' not in s['checks']
    go('ramesh', 'set_consent', key='amount', value=True); assert see('sunita')['cover'] == 5000000
def test_nominee_cannot_change_policy(): drill(); go('sunita', 'fix', 403, key='bank')
def test_no_contact_without_consent(): drill(False); repair(); go('ops', 'time_passes'); go('ops', 'contact_nominee', 403)
def test_steps_cannot_be_skipped(): go('sunita', 'file_claim', 409); go('ramesh', 'invite', 409); go('ops', 'time_passes', 409)
def test_model_alone_never_opens_a_claim():
    drill(); repair(); go('ops', 'time_passes'); go('ops', 'contact_nominee'); go('sunita', 'reply', text='woh nahi rahe'); go('sunita', 'confirm_loss', value=False); assert see('ops')['stage'] == 'contacted'
def test_he_is_fine_returns_to_ready(): drill(); repair(); go('ops', 'time_passes'); go('ops', 'contact_nominee'); go('sunita', 'reply', text='he is just busy'); assert see('ops')['stage'] == 'ready'
def test_decline_stores_nothing(): go('ramesh', 'record_voice'); go('ramesh', 'invite'); go('sunita', 'decline'); assert see('ops')['chat'] == []
def test_bad_input():
    assert c.get('/api/state').status_code == 401; assert c.get('/api/queue', headers={'X-Token': A.TOK['sunita']}).status_code == 403
    assert c.post('/api/ai/name', json=dict(a='123', b='x'), headers={'X-Token': A.TOK['ops']}).status_code == 422
    go('ramesh', 'nonsense', 400); go('ramesh', 'set_consent', 400, key='amount', value='yes'); assert c.get('/web/..%2Fpehlese.db').status_code == 404
def test_tampering_is_detected():
    go('ramesh', 'record_voice'); d = sqlite3.connect(DB); d.execute("UPDATE event SET detail='changed' WHERE id=(SELECT min(id) FROM event)"); d.commit(); d.close(); assert not A.db.verify()
@pytest.mark.parametrize('a,b,same', [('Sunita R Patil', 'Sunita Ramesh Patil', 1), ('Sunita Patil', 'सुनीता पाटिल', 1), ('Pooja Shah', 'Puja Shah', 1), ('Anita Sharma', 'Sunita Sharma', 0), ('Sunita Ramesh Patil', 'Sunita Kishor Patil', 0)])
def test_name_model(a, b, same): assert (ai.match_name(a, b)['probability'] > .5) == bool(same)
def test_name_order_does_not_matter(): assert ai.match_name('Pooja Shah', 'Puja Shah')['probability'] == ai.match_name('Puja Shah', 'Pooja Shah')['probability']
def test_nonsense_goes_to_a_person(): assert ai.read_intent('xqz 994 blorp')['intent'] == 'unclear'
def test_queue_is_ranked(): r = c.get('/api/queue', headers={'X-Token': A.TOK['ops']}).json()['rows']; assert [x['emergency'] for x in r] == sorted((x['emergency'] for x in r), reverse=True)
