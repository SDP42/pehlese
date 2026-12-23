"""The claim drill as a state machine. Pure rules, no web code, so it can be tested alone."""
import copy
class Refused(Exception):
    def __init__(s, msg, code=409): super().__init__(msg); s.code = code
CHECKS = ['understands', 'name', 'bank', 'cover', 'health']; COVER = 5000000
ROLE = dict(set_consent='ramesh', record_voice='ramesh', invite='ramesh', fix='ramesh', agree='sunita', decline='sunita', what_is_it='sunita', whom_to_call='sunita', check_name='sunita', check_bank='sunita', finish='sunita',
            time_passes='ops', contact_nominee='ops', reply='sunita', confirm_loss='sunita', add_certificate='sunita', file_claim='sunita')
# which stage each action is allowed in
AT = dict(set_consent=['introduce'], record_voice=['introduce'], invite=['introduce'], agree=['invited'], decline=['invited'], what_is_it=['drill_what'], whom_to_call=['drill_whom'], check_name=['drill_name'], check_bank=['drill_bank'], finish=['drill_end'],
          fix=['repair'], time_passes=['ready'], contact_nominee=['silent'], reply=['contacted'], confirm_loss=['confirm'], add_certificate=['claim'], file_claim=['claim'])
def new(): return dict(stage='introduce', consent=dict(amount=False, silence=True), voice=False, checks={c: 'untested' for c in CHECKS}, chat=[], policy_name='Sunita R Patil', id_name='Sunita Ramesh Patil', account='2094', name=None, whom=None, thought=None, fixes={}, signal=None, certificate=False, cancelled=False)
def score(s): return 20*sum(v == 'ok' for v in s['checks'].values())
def act(s, role, action, p, ai):
    """Returns (new state, audit line). Raises Refused when a rule is broken."""
    if action not in ROLE: raise Refused('Unknown action', 400)
    if ROLE[action] != role: raise Refused(f'{role} is not allowed to do this', 403)
    if s['stage'] not in AT[action]: raise Refused(f'Not possible at stage {s["stage"]}')
    s = copy.deepcopy(s); c = s['checks']; say = lambda who, key, **k: s['chat'].append(dict(who=who, key=key, **k)); text = str(p.get('text', ''))[:200].strip()
    if action == 'set_consent':
        k = p.get('key')
        if k not in ('amount', 'silence') or not isinstance(p.get('value'), bool): raise Refused('Unknown consent', 400)
        s['consent'][k] = p['value']; return s, f'{k} set to {p["value"]}'
    if action == 'record_voice': s['voice'] = True; return s, 'Voice note saved'
    if action == 'invite':
        if not s['voice']: raise Refused('Record a voice note first')
        s['stage'] = 'invited'; say('bot', 'hello'); say('ramesh', 'voice'); say('bot', 'ask_agree'); return s, 'Nominee invited'
    if action == 'decline': s['stage'] = 'introduce'; s['chat'] = []; return s, 'Nominee said not now, nothing stored'
    if action == 'agree': s['stage'] = 'drill_what'; say('me', 'agree'); say('bot', 'ask_what'); return s, 'Nominee gave consent'
    if action == 'what_is_it':
        t = p.get('choice')
        if t not in ('insurance', 'deposit', 'unsure'): raise Refused('Choose an answer', 400)
        s['thought'] = t; say('me', 'what_'+t); say('bot', 'is_insurance' if t == 'insurance' else 'not_deposit'); say('bot', 'ask_whom'); s['stage'] = 'drill_whom'; return s, f'Nominee believed it was: {t}'
    if action == 'whom_to_call':
        if not text: raise Refused('Say or type an answer', 400)
        r = ai.read_intent(text); s['whom'] = r; c['understands'] = 'ok'; say('me', None, text=text, ai=r); say('bot', 'whom_right' if r['intent'] == 'knows' else 'whom_teach'); say('bot', 'card'); say('bot', 'ask_name'); s['stage'] = 'drill_name'; return s, f'Intent {r["intent"]} at {r["confidence"]:.0%}'
    if action == 'check_name':
        r = ai.match_name(s['policy_name'], s['id_name']); s['name'] = r; c['name'] = 'ok' if r['verdict'] == 'exact' else 'fault'; say('bot', 'name_result', ai=r); say('bot', 'ask_bank'); s['stage'] = 'drill_bank'; return s, f'{r["verdict"]} at {r["probability"]:.0%}'
    if action == 'check_bank':
        ok = s['account'] == '7731'; c['bank'] = 'ok' if ok else 'fault'; c['cover'] = 'fault'; say('bot', 'bank_ok' if ok else 'bank_bad'); s['stage'] = 'drill_end'; return s, 'Test payment returned, account inactive'
    if action == 'finish': s['stage'] = 'repair'; say('bot', 'thanks'); return s, 'Drill finished'
    if action == 'fix':
        k = p.get('key')
        if k not in ('name', 'bank', 'cover', 'health') or k in s['fixes']: raise Refused('Nothing to fix here', 400)
        if k == 'name':
            s['policy_name'] = s['id_name']
        if k == 'bank': s['account'] = '7731'
        s['fixes'][k] = 'disclosed' if k == 'health' and p.get('disclose') is True else 'done'; c[k] = 'ok'
        if score(s) == 100: s['stage'] = 'ready'
        return s, f'{k}: {s["fixes"][k]}'
    if action == 'time_passes': s['signal'] = ai.ramesh_signal(); s['stage'] = 'silent'; return s, f'Silence scored, emergency {s["signal"]["emergency"]:.0%}'
    if action == 'contact_nominee':
        if not s['consent']['silence']: raise Refused('Ramesh did not allow contact with his nominee. Reminders go to him only.', 403)
        s['stage'] = 'contacted'; s['chat'] = []; say('bot', 'silence_hello'); return s, 'Trained caller contacted nominee'
    if action == 'reply':
        if not text: raise Refused('Say or type an answer', 400)
        r = ai.read_intent(text); say('me', None, text=text, ai=r)
        if r['intent'] == 'loss': s['stage'] = 'confirm'; say('bot', 'confirm')        # never act on the model alone
        elif r['intent'] == 'fine': say('bot', 'glad'); s['stage'] = 'ready'; s['signal'] = None
        else: say('bot', 'human')
        return s, f'Intent {r["intent"]} at {r["confidence"]:.0%}'
    if action == 'confirm_loss':
        if p.get('value') is not True: s['stage'] = 'contacted'; say('bot', 'misread'); return s, 'Nominee corrected the reading'
        s['stage'] = 'claim'; return s, 'Nominee confirmed the loss'
    if action == 'add_certificate': s['certificate'] = True; return s, 'Death certificate added'
    if not s['certificate']: raise Refused('The death certificate is needed')
    s['stage'] = 'filed'; return s, 'Claim filed with verified name and account'
def view(s, role):
    """What each person may see. The cover amount never leaves the server for the nominee unless Ramesh allows it."""
    v = copy.deepcopy(s); v['score'] = score(s); v['tested'] = any(x != 'untested' for x in s['checks'].values()); v['cover'] = COVER
    if role == 'sunita':
        if not s['consent']['amount']: v['cover'] = None
        for k in ('signal', 'fixes', 'consent'): v.pop(k)
        v['checks'].pop('health')
    return v
