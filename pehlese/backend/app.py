"""PehleSe API. Local demo server: simulated bank and WhatsApp, real rules, real models."""
import asyncio, io, json, os, pathlib, secrets, socket, time
from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import FileResponse, Response, StreamingResponse
from pydantic import BaseModel, Field
import ai, journey, engines, radar, business, twin
from store import Store
ROOT = pathlib.Path(__file__).resolve().parent.parent
app = FastAPI(title='PehleSe', version='1.0'); db = Store(os.environ.get('PEHLESE_DB', ROOT/'pehlese.db'))
TOK = {r: secrets.token_urlsafe(18) for r in ('ramesh', 'sunita', 'ops')}; LAN = os.environ.get('PEHLESE_LAN') == '1'
if db.load()[0] is None: db.save(journey.new(), 'system', 'start', 'New journey')
QUEUE = ai.portfolio()
def who(tok):
    for r, t in TOK.items():
        if tok and secrets.compare_digest(tok, t): return r
    raise HTTPException(401, 'Open the demo from the main page')
def ops(tok):
    if who(tok) != 'ops': raise HTTPException(403, 'Operations only')
class Act(BaseModel): action: str = Field(max_length=40); payload: dict = {}
class Names(BaseModel): a: str = Field(min_length=1, max_length=80); b: str = Field(min_length=1, max_length=80)
class Say(BaseModel): text: str = Field(min_length=1, max_length=200)
@app.get('/api/session')
def session(req: Request):
    # role tokens are handed out only to the computer running the demo
    if req.client.host not in ('127.0.0.1', '::1', 'testclient'): raise HTTPException(403, 'Scan the code on the main screen')
    host = req.headers.get('host', '')
    if LAN:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try: s.connect(('10.255.255.255', 1)); host = f'{s.getsockname()[0]}:{req.url.port or 80}'
        except OSError: pass
        finally: s.close()
    return dict(tokens=TOK, lan=LAN, links={r: f'http://{host}/p/{r}#{TOK[r]}' for r in ('ramesh', 'sunita')})
@app.get('/api/state')
def state(x_token: str = Header('')):
    r = who(x_token); s, v = db.load(); return dict(version=v, role=r, state=journey.view(s, r))
@app.post('/api/act')
def act(b: Act, x_token: str = Header('')):
    r = who(x_token)
    with db.lock:
        s, _ = db.load()
        try: n, line = journey.act(s, r, b.action, b.payload, ai)
        except journey.Refused as e: raise HTTPException(e.code, str(e))
        v = db.save(n, r, b.action, line)
    return dict(version=v, role=r, state=journey.view(n, r))
@app.post('/api/reset')
def reset(x_token: str = Header('')):
    ops(x_token); db.clear(); db.save(journey.new(), 'system', 'start', 'New journey'); return dict(ok=True)
@app.get('/api/stream')
async def stream(req: Request, t: str = Query('')):
    who(t)
    async def g():
        last = None; beat = time.time()
        while not await req.is_disconnected():
            e = db.events(1); k = (db.load()[1], e[0]['hash'] if e else '')
            if k != last: last = k; yield f'data: {k[0]}\n\n'
            elif time.time()-beat > 15: beat = time.time(); yield ': beat\n\n'
            await asyncio.sleep(.2)
    return StreamingResponse(g(), media_type='text/event-stream', headers={'Cache-Control': 'no-store'})
@app.get('/api/audit')
def audit(x_token: str = Header('')): ops(x_token); return dict(events=db.events(), intact=db.verify())
@app.get('/api/queue')
def queue(x_token: str = Header(''), limit: int = Query(12, ge=1, le=100)):
    ops(x_token); n = {}
    for q in QUEUE: n[q['cause']] = n.get(q['cause'], 0)+1
    return dict(total=len(QUEUE), causes=n, rows=QUEUE[:limit])
@app.get('/api/metrics')
def metrics(): return ai.METRICS
@app.post('/api/ai/name')
def name(b: Names, x_token: str = Header('')):
    ops(x_token); t = time.perf_counter()
    try: r = ai.match_name(b.a, b.b)
    except ValueError as e: raise HTTPException(422, str(e))
    return dict(**r, ms=round((time.perf_counter()-t)*1000, 1))
@app.post('/api/ai/intent')
def intent(b: Say, x_token: str = Header('')): ops(x_token); return ai.read_intent(b.text)
TOOLS = dict(need=engines.need, ask=engines.ask, leaving=engines.leaving, life=engines.life, nominees=engines.nominees, section45=engines.section45, find=engines.find, clock=engines.claim_clock, payout=engines.payout,
             scam=lambda p: engines.scam(p, ai.SCAM), sale=lambda p: engines.sale(p, ai.SALE), rescue=radar.rescue, business=business.run, twin=twin.twin)
@app.post('/api/tool/{name}')
def tool(name: str, b: dict, x_token: str = Header('')):
    ops(x_token)
    if name not in TOOLS: raise HTTPException(404, 'No such tool')
    try: return TOOLS[name](b)
    except engines.Bad as e: raise HTTPException(422, str(e))
@app.get('/api/radar/{name}')
def radar_view(name: str, fix: bool = False, x_token: str = Header('')):
    ops(x_token)
    if name == 'fairness': return radar.fairness(fix)
    v = dict(book=radar.book, rings=lambda: radar.RINGS, complaints=lambda: radar.COMPLAINTS, inputs=business.inputs)
    if name not in v: raise HTTPException(404, 'No such view')
    return v[name]()
@app.get('/api/qr/{role}')
def qr(role: str, req: Request, t: str = Query('')):
    ops(t); import qrcode, qrcode.image.svg
    if role not in ('ramesh', 'sunita'): raise HTTPException(404)
    o = io.BytesIO(); qrcode.make(session(req)['links'][role], image_factory=qrcode.image.svg.SvgPathImage, border=1).save(o); return Response(o.getvalue(), media_type='image/svg+xml')
@app.get('/')
def home(): return FileResponse(ROOT/'web/index.html')
@app.get('/p/{role}')
def phone(role: str):
    if role not in ('ramesh', 'sunita'): raise HTTPException(404)
    return FileResponse(ROOT/'web/index.html')
@app.get('/web/{f:path}')
def asset(f: str):
    p = (ROOT/'web'/f).resolve()
    if not p.is_relative_to((ROOT/'web').resolve()) or not p.is_file(): raise HTTPException(404)
    return FileResponse(p)
