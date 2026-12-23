import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).parents[1] / d) for d in ('backend', 'ml')]
import pytest, twin
from engines import Bad
ALL = {k: True for k in twin.FAULTS}; NONE = {k: False for k in twin.FAULTS}
def go(f=NONE, ev=(), **k): return twin.twin(dict(faults=f, events=[dict(kind=a, year=y) for a, y in ev], **k))
def test_shares_add_up_and_repeat():
    a = go(ALL); assert a == go(ALL)
    for side in ('off', 'on'):
        assert len(a[side]['years']) == 25 and all(abs(sum(y) - 1) < 1e-3 for y in a[side]['years']) and len(a[side]['threads']) == twin.SHOWN
def test_repairs_help_and_faults_hurt():
    a, b = go(ALL), go(NONE); assert a['on']['average'] > a['off']['average'] + .2 and b['off']['average'] > a['off']['average']
def test_stopped_only_grows():
    y = go(ALL)['off']['years']; assert all(q[4] >= p[4] for p, q in zip(y, y[1:]))
def test_events_act_from_their_year():
    a, b = go(), go(ev=[('job', 8)]); assert a['off']['years'][:7] == b['off']['years'][:7] and b['off']['years'][9][4] > a['off']['years'][9][4]
    c = go(ev=[('bank', 5)]); assert c['off']['years'][4][1] > a['off']['years'][4][1] + .5
def test_costly_premium_stops_more(): assert go(premium_pct=20)['off']['years'][-1][4] > go()['off']['years'][-1][4]
def test_threads_match_outcome():
    a = go(ALL); assert all(-1 <= y < 25 and ((y == -1) == (k == 0)) for y, k in a['off']['threads'])
@pytest.mark.parametrize('bad', [dict(faults=dict(knows='yes')), dict(faults=dict(x=True)), dict(events=[dict(kind='war', year=2)]), dict(events=[dict(kind='job', year=40)]), dict(premium_pct=90), dict(events=[dict(kind='job', year=2)] * 9)])
def test_bad_input(bad):
    with pytest.raises(Bad): twin.twin(bad)
