const $ = (s, r = document) => r.querySelector(s), esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), pct = v => (v < 1 ? Math.min(99, Math.round(v * 100)) : 100) + '%', inr = n => Math.round(n).toLocaleString('en-IN');
const CHECKS = ['understands', 'name', 'bank', 'cover', 'health'];
const solo = location.pathname.startsWith('/p/') ? location.pathname.slice(3) : null;
const A = { lang: 'en', view: 'story', tok: {}, st: {}, ver: 0, rope: null, seen: 0, session: null, playing: false };
const t = () => COPY[A.lang];
const icon = { play: '<svg width="17" height="17" viewBox="0 0 18 18" fill="currentColor"><path d="M5 2.5v13l11-6.5z"/></svg>', mic: '<svg width="19" height="19" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="7" y="2" width="6" height="10" rx="3" fill="currentColor"/><path d="M4 9.5a6 6 0 0012 0M10 15.5V18"/></svg>' };
const wave = `<span class="wv">${[9, 15, 23, 12, 19, 26, 14, 21, 10, 17, 25, 13, 20, 9, 16, 24, 12, 18].map((h, i) => `<i style="height:${h}px;animation-delay:${i * 45}ms"></i>`).join('')}</span>`;
/* ---------- server ---------- */
async function api(path, role, body) {
  const r = await fetch(path, { method: body ? 'POST' : 'GET', headers: { 'X-Token': A.tok[role] || '', ...(body ? { 'Content-Type': 'application/json' } : {}) }, body: body && JSON.stringify(body) });
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : 'That did not work. Please try again.'); return j;
}
let tt; function toast(m) { const e = $('#toast'); e.textContent = m; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 4200); }
async function act(role, action, payload = {}) { try { await api('/api/act', role, { action, payload }); await sync(); return true; } catch (e) { toast(e.message); return false; } }
async function sync() { const roles = solo ? [solo] : ['ramesh', 'sunita', 'ops']; const r = await Promise.all(roles.map(x => api('/api/state', x))); if (r[0].version < A.ver && r[0].version > 1) return; A.ver = r[0].version; roles.forEach((x, i) => A.st[x] = r[i].state); paint(); }
/* ---------- phones ---------- */
const btn = (role, a, label, cls = '', p = {}, dis = false) => `<button class="btn ${cls}" data-role="${role}" data-act="${a}" data-p='${esc(JSON.stringify(p))}' ${dis ? 'disabled' : ''}>${label}</button>`;
const voice = () => `<button class="vn" data-say="1" aria-label="Play voice note"><span class="d">${icon.play}</span>${wave}</button>`;
const DARK = ['silent', 'contacted', 'confirm', 'claim', 'filed'];
function phoneRamesh(s) {
  const c = t(), sb = `<div class="sb"><span>8:40</span><span>4G</span></div>`, R = 'ramesh';
  if (DARK.includes(s.stage)) return `${sb}<div class="bd"><p>${c.off}</p></div>`;
  let b = '', f = '';
  if (s.stage === 'introduce') {
    const tg = (k, T, S) => `<div class="row"><div><b>${T}</b><small>${S}</small></div><button class="tog" role="switch" aria-checked="${s.consent[k]}" aria-label="${T}" data-role="${R}" data-act="set_consent" data-p='${JSON.stringify({ key: k, value: !s.consent[k] })}'></button></div>`;
    b = `<h2>${c.r_h}</h2><div class="pol"><b>₹${inr(s.cover)}</b><div><span>${c.pol}</span><span>${c.since}</span></div><div><span>${c.nominee}</span><span>${c.wife}</span></div></div><div>${tg('amount', c.a_t, c.a_s)}${tg('silence', c.s_t, c.s_s)}</div>` + (s.voice ? voice() : `<button class="vn" data-role="${R}" data-act="record_voice" data-p="{}"><span class="d">${icon.mic}</span><span><b>${c.rec}</b><br><small>${c.rec_s}</small></span></button>`);
    f = btn(R, 'invite', c.invite, '', {}, !s.voice);
  } else if (s.stage === 'repair') {
    const fx = (k, body) => s.fixes[k] ? `<div class="fx done"><h3>${k === 'health' && s.fixes[k] === 'disclosed' ? c.d_health2 : c['d_' + k]}</h3></div>` : `<div class="fx"><h3>${c['f_' + k]}</h3><p>${c['f_' + k + '_s']}</p>${body}</div>`;
    b = `<h2>${c.f_h}</h2>` + ['name', 'bank', 'cover'].map(k => fx(k, btn(R, 'fix', c['f_' + k + '_b'], '', { key: k }))).join('') + fx('health', `<div class="two">${btn(R, 'fix', c.f_no, '', { key: 'health' })}${btn(R, 'fix', c.f_yes, 'alt', { key: 'health', disclose: true })}</div>`);
  } else if (s.stage === 'ready') b = `<div class="big">100</div><h2>${c.ok_h}</h2><p class="s">${c.ok_s}</p>${list(s)}`;
  else b = `<h2>${s.stage === 'invited' ? c.w_h : c.w2_h}</h2><p class="s">${c.w_s}</p>${list(s)}`;
  return `${sb}<div class="bd">${b}</div>${f ? `<div class="ft">${f}</div>` : ''}`;
}
const list = s => `<div>${CHECKS.map(k => `<div class="ck ${s.checks[k]}"><i></i>${t().checks[k]}<em>${t().st[s.checks[k]]}</em></div>`).join('')}</div>`;
function diffName(a, b) { const B = b.split(' '); return a.split(' ').map(w => B.includes(w) ? esc(w) : `<mark>${esc(w)}</mark>`).join(' '); }
function bubble(m, i, s) {
  const c = t(), n = i >= A.seen ? ' new' : '', st = `style="animation-delay:${Math.max(0, i - A.seen) * 380}ms"`;
  if (m.who === 'me') return `<div class="b me${n}" ${st}>${m.key ? c.m[m.key] : esc(m.text)}</div>`;
  if (m.key === 'voice') return `<div class="b w${n}" ${st}>${voice()}<p style="margin-top:7px">${c.m.voice}</p></div>`;
  if (m.key === 'card') return `<div class="b w${n}" ${st}>${c.m.card}<div class="card">${c.card_l}${s.cover ? `<br>${c.card_amt} ₹${inr(s.cover)}` : ''}</div></div>`;
  if (m.key === 'name_result') { const v = m.ai.verdict; return `<div class="b w${n}" ${st}><div class="cmp"><small>${c.on_pol}</small><b>${diffName(m.ai.a, m.ai.b)}</b><small>${c.on_id}</small><b>${diffName(m.ai.b, m.ai.a)}</b></div>${v === 'exact' ? c.n_exact : v === 'same_person' ? c.n_same : c.n_review}</div>`; }
  return `<div class="b${n}" ${st}>${c.m[m.key]}</div>`;
}
const composer = (a, sugg = []) => `${sugg.length ? `<div class="ex" style="margin:0 0 2px">${sugg.map(x => `<button data-fill="${esc(x)}">${esc(x)}</button>`).join('')}</div>` : ''}<form class="in" data-form="${a}"><input name="text" maxlength="200" autocomplete="off" aria-label="${t().type}" placeholder="${t().type}">${window.webkitSpeechRecognition ? `<button type="button" class="mic" data-mic aria-label="${t().speak}">${icon.mic}</button>` : ''}<button aria-label="${t().send}">${icon.play}</button></form>`;
function phoneSunita(s) {
  const c = t(), S = 'sunita', sb = `<div class="sb"><span>11:15</span><span>4G</span></div>`, g = s.stage;
  if (g === 'introduce') return `${sb}<div class="bd"><div class="empty"><h2>${c.none_h}</h2><p class="s">${c.none_s}</p></div></div>`;
  if (g === 'claim') return `${sb}<div class="bd"><h2>${c.cl_h}</h2><p class="s">${c.cl_s}</p><div>${c.cl.map(x => `<div class="tr d"><i></i><b>${x}</b></div>`).join('')}</div><button class="up ${s.certificate ? 'done' : ''}" data-role="${S}" data-act="add_certificate" data-p="{}">${s.certificate ? c.cert_d : c.cert}<small>${s.certificate ? 'certificate.jpg' : c.cert_s}</small></button></div><div class="ft">${btn(S, 'file_claim', c.file, '', {}, !s.certificate)}</div>`;
  if (g === 'filed') return `${sb}<div class="bd"><h2>${c.fi_h}</h2><p class="s">${c.fi_s}</p><div>${c.fi.map((x, i) => `<div class="tr ${i ? '' : 'd'}"><i></i><div><b>${x[0]}</b><small>${x[1]}</small></div></div>`).join('')}</div></div>`;
  const real = ['contacted', 'confirm'].includes(g); let f = '';
  if (g === 'invited') f = btn(S, 'agree', c.m.agree) + btn(S, 'decline', c.not_now, 'alt');
  if (g === 'drill_what') f = ['insurance', 'deposit', 'unsure'].map(k => btn(S, 'what_is_it', c.m['what_' + k], 'alt', { choice: k })).join('');
  if (g === 'drill_whom') f = composer('whom_to_call', A.lang === 'hi' ? ['मुझे नहीं पता', 'मेरे भाई को', 'SBI शाखा'] : ['pata nahi', 'my brother', 'SBI branch']);
  if (g === 'drill_name') f = btn(S, 'check_name', c.compare);
  if (g === 'drill_bank') f = btn(S, 'check_bank', c.penny);
  if (g === 'drill_end') f = btn(S, 'finish', c.done);
  if (g === 'contacted') f = composer('reply', A.lang === 'hi' ? ['वे नहीं रहे', 'दुकान पर हैं', 'मुझे कॉल करें'] : ['woh nahi rahe', 'he is just busy', 'please call me']);
  if (g === 'confirm') f = btn(S, 'confirm_loss', c.yes_loss, '', { value: true }) + btn(S, 'confirm_loss', c.no_loss, 'alt', { value: false });
  return `${sb}<div class="ch"><b>${c.chat}</b><small>${real ? c.chat_s2 : c.chat_s}</small></div>${real || g === 'ready' || g === 'silent' ? '' : `<div class="pr">${c.practice}</div>`}<div class="bd log">${s.chat.map((m, i) => bubble(m, i, s)).join('')}</div>${f ? `<div class="ft">${f}</div>` : ''}`;
}
/* ---------- the middle of the stage ---------- */
const HEAD = { introduce: ['Day 10 of the policy', 'He bought it for her. She has no idea.'], invited: ['Day 10, still inside the 30-day free look', 'A practice, asked for in his own voice'], drill_what: ['The practice begins', 'Does she know what was bought?'], drill_whom: ['Practice, step 2', 'Would she know where to go?'], drill_name: ['Practice, step 3', 'Would her papers match?'], drill_bank: ['Practice, step 4', 'Would the money arrive?'], drill_end: ['Three minutes later', 'Three hidden faults, all found in time'], repair: ['The same evening', 'Every fault is fixed while he is here'], ready: ['Repaired', 'Now the rope holds'], silent: ['Two years later', 'A premium is missed. Ramesh is silent.'], contacted: ['The same day', 'SBI Life calls the family first'], confirm: ['The same day', 'AI listens. A person confirms.'], claim: ['When it is real', 'One document is left'], filed: ['The same evening', 'She has done this before'] };
function aiCard(s) {
  const card = (n, h, p) => `<div class="ai"><b class="n">${n}</b><h3>${h}</h3><p>${p}</p></div>`, g = s.stage, last = [...s.chat].reverse().find(m => m.ai && m.who === 'me')?.ai;
  const mean = { knows: 'she knows where to go', someone: 'she would ask someone else', unsure: 'she does not know', fine: 'Ramesh is fine', loss: 'Ramesh may have died', human: 'she wants a person', unclear: 'not clear, so a person takes over' };
  if (['drill_name'].includes(g) && s.whom) return card(pct(s.whom.confidence), 'Voice model understood her', `“${esc(s.whom.text)}” means ${mean[s.whom.intent]}.`);
  if (['drill_bank', 'drill_end'].includes(g) && s.name) return card(pct(s.name.probability), 'Name model: ' + ({ same_person: 'same person, different spelling', exact: 'exact match', review: 'not sure, send to a person', different: 'looks like a different person' })[s.name.verdict], 'It reads both names letter by letter. Ramesh decides on any change.');
  if (g === 'silent' && s.signal) return card(pct(s.signal.emergency), 'Silence model: possible family emergency', s.signal.reasons.slice(0, 3).map(r => r.text).join('. ') + '.');
  if (g === 'confirm' && last) return card(pct(last.confidence), 'Voice model: ' + mean[last.intent], 'The model never decides this alone. Sunita must confirm.'); return '';
}
function lower(s) {
  const g = s.stage, B = (a, l, c = '') => `<button class="next ${c}" data-role="ops" data-act="${a}" data-p="{}">${l}</button>`;
  if (g === 'ready') return `<div class="score">100<small> of 100 claim-ready</small></div>` + B('time_passes', 'Two years pass');
  if (g === 'silent') return aiCard(s) + (s.consent.silence ? B('contact_nominee', 'Trained person calls Sunita') : '<p class="when">Ramesh did not allow contact with Sunita, so only he gets reminders.</p>');
  if (g === 'filed') return '<button class="next" data-reset>Start again</button>';
  return (mood(g) === 'day' ? `<div class="score">${s.tested ? s.score : '?'}<small> ${s.tested ? 'of 100 claim-ready' : 'claim-ready. Nobody has ever tested it.'}</small></div>` : '') + aiCard(s);
}
const mood = g => g === 'ready' ? 'ready' : ['silent', 'contacted', 'confirm', 'claim'].includes(g) ? 'night' : g === 'filed' ? 'dawn' : 'day';
const bar = () => `<header class="bar"><span class="brand">PehleSe</span><nav class="seg" aria-label="View"><button data-view="story" aria-current="${A.view === 'story'}">Story</button><button data-view="room" aria-current="${A.view === 'room'}">Control room</button></nav><div class="tools"><button data-lang>${A.lang === 'en' ? 'हिन्दी' : 'English'}</button><button data-qr>Use real phones</button><button data-reset>Reset</button><button class="play" data-play>${A.playing ? 'Stop' : 'Play story'}</button></div></header>`;
function shell() {
  A.rope?.stop(); A.rope = null;
  if (solo) { $('#app').innerHTML = `<div class="solo"><div class="phone" id="ph-${solo}"><div class="scr"></div></div></div>`; return; }
  if (A.view === 'room') return room();
  $('#app').innerHTML = `<div class="stage">${bar()}<main class="world"><canvas id="rope" aria-hidden="true"></canvas><section class="phone" id="ph-ramesh" aria-label="Ramesh's phone"><div class="scr"></div></section><section class="mid"><div id="head"></div><div class="low" id="low"></div></section><section class="phone" id="ph-sunita" aria-label="Sunita's phone"><div class="scr"></div></section>${CHECKS.map((k, i) => `<div class="lab" id="lab${i}"></div>`).join('')}<div class="anchor">SBI Life holds the line</div></main><p class="disc">Student concept for IdeationX 3.0, not an SBI Life product. People are fictional. Bank and WhatsApp are simulated.</p></div>`;
  A.rope = new Rope($('#rope'), CHECKS.map((_, i) => $('#lab' + i)), $('.anchor'));
}
const put = (el, html) => { if (el && el._h !== html) { el._h = html; const l = $('.bd', el), y = l?.scrollTop, k = l?.className; el.innerHTML = html; const n = $('.bd', el); if (n?.classList.contains('log')) { n.scrollTop = k === n.className ? y : 0; n.scrollTo({ top: n.scrollHeight, behavior: 'smooth' }); } } };
function paint() {
  document.documentElement.lang = A.lang; const R = A.st.ramesh, S = A.st.sunita, O = A.st.ops;
  if (solo) { put($('.scr'), solo === 'ramesh' ? phoneRamesh(R) : phoneSunita(S)); if (S) A.seen = S.chat.length; return; }
  if (!O) return; document.body.dataset.mood = A.view === 'room' ? 'day' : mood(O.stage); if (A.view === 'room') return audit();
  put($('#ph-ramesh .scr'), phoneRamesh(R)); $('#ph-ramesh').classList.toggle('dead', DARK.includes(O.stage)); put($('#ph-sunita .scr'), phoneSunita(S)); A.seen = S.chat.length;
  const h = HEAD[O.stage]; put($('#head'), `<p class="when">${h[0]}</p><h1>${h[1]}</h1>`); put($('#low'), lower(O));
  CHECKS.forEach((k, i) => { const e = $('#lab' + i); e.className = 'lab ' + O.checks[k]; put(e, `${COPY.en.checks[k]}<small>${COPY.en.st[O.checks[k]]}</small>`); });
  A.rope.set(CHECKS.map(k => O.checks[k]), O.stage === 'filed' ? 'pay' : DARK.includes(O.stage) && O.consent.silence ? 'held' : 'tied');
}
/* ---------- control room ---------- */
const CAUSE = { family_emergency: ['Family emergency', '#C8401F'], money_trouble: ['Money trouble', '#0B5B45'], contact_changed: ['Contact changed', '#5DA98C'], leaving: ['Wants to leave', '#FFC633'] };
const P = { pol: 100000, opt: 40, comp: 60, fault: 30, cost: 60 };
async function room() {
  $('#app').innerHTML = `<div class="room">${bar()}<main class="rm">
  <section class="pn"><h2>Who is silent, and who needs a call first?</h2><p class="s">400 simulated policies with a missed premium and no reply, ranked by the silence model.</p><div id="mix"></div><div id="rows"></div></section>
  <section class="pn" id="why"></section>
  <section class="pn"><h2>Name model</h2><p class="s">Type any two names, in English or Hindi script.</p><div class="tryit"><label>Name on policy<input id="na" value="Sunita R Patil" maxlength="80"></label><label>Name on ID<input id="nb" value="सुनीता पाटिल" maxlength="80"></label></div><div id="nv"></div><div class="ex">${[['Pooja Shah', 'Puja Shah'], ['Anita Sharma', 'Sunita Sharma'], ['Sunita Ramesh Patil', 'Sunita Kishor Patil'], ['Laxmi Nair', 'Lakshmi Nair']].map(x => `<button data-pair="${x.join('|')}">${x.join(' / ')}</button>`).join('')}</div><div class="sc" id="nm"></div></section>
  <section class="pn"><h2>Voice model</h2><p class="s">What did the nominee mean? English, Hinglish or Hindi.</p><div class="tryit" style="grid-template-columns:1fr"><label>Nominee says<input id="iv" value="unka dehant ho gaya" maxlength="200"></label></div><div id="io"></div><div class="ex">${['pata nahi', 'भाई को बोलूँगी', 'he changed his number', 'mujhe call karo'].map(x => `<button data-int="${x}">${x}</button>`).join('')}</div><div class="sc" id="im"></div></section>
  <section class="pn"><h2>Pilot planner</h2><p class="s">These inputs are our assumptions. The pilot has to prove them.</p>${[['pol', 'Policies invited', 10000, 1000000, 10000], ['opt', 'Nominees who agree', 5, 90, 1], ['comp', 'Finish the practice', 10, 95, 1], ['fault', 'Practices that find a fault', 5, 70, 1], ['cost', 'Cost per policy invited', 10, 200, 5]].map(([k, l, a, b, s]) => `<div class="sl"><label for="p_${k}">${l}<output id="o_${k}"></output></label><input type="range" id="p_${k}" min="${a}" max="${b}" step="${s}" value="${P[k]}"></div>`).join('')}<div class="out" id="po"></div></section>
  <section class="pn"><h2>Audit trail</h2><p class="s" id="intact"></p><div id="evs"></div></section>
  <p class="fine">All policies here are simulated. Models are trained on synthetic data, so their scores show the method works, not how it will perform on SBI Life customers.</p></main></div>`;
  plan(); nameTry(); intentTry(); audit();
  try {
    const [q, m] = await Promise.all([api('/api/queue?limit=9', 'ops'), api('/api/metrics', 'ops')]); if (A.view !== 'room') return; A.q = q.rows;
    $('#mix').innerHTML = `<div class="mix">${Object.keys(CAUSE).map(k => `<i style="width:${(q.causes[k] || 0) / q.total * 100}%;background:${CAUSE[k][1]}"></i>`).join('')}</div><div class="leg">${Object.keys(CAUSE).map(k => `<span style="--c:${CAUSE[k][1]}">${CAUSE[k][0]} ${q.causes[k] || 0}</span>`).join('')}</div>`; pick(0);
    $('#nm').innerHTML = `<div><b>${pct(m.names.accuracy)}</b><span>correct on ${inr(m.names.test_pairs)} pairs using names it never saw</span></div><div><b>${pct(m.names.baseline_accuracy)}</b><span>for a strong rule-based method on the same pairs</span></div>`;
    $('#im').innerHTML = `<div><b>${Math.round(m.intent.accuracy * m.intent.test_n)} of ${m.intent.test_n}</b><span>new test phrases understood. A small test, written by us.</span></div><div><b>${pct(m.intent.threshold)}</b><span>minimum confidence. Below it, a person takes over.</span></div>`; A.m = m; pick(0);
  } catch (e) { toast(e.message); }
}
function pick(i) {
  const q = A.q[i]; $('#rows').innerHTML = A.q.map((r, j) => `<button class="q" data-pick="${j}" aria-pressed="${i === j}"><span><b style="text-align:left">${r.policy}</b><small>${r.town}</small></span><span class="t"><i style="width:${r.emergency * 100}%"></i></span><b>${pct(r.emergency)}</b></button>`).join('');
  const mx = Math.max(...q.reasons.map(r => Math.abs(r.push)), .1);
  $('#why').innerHTML = `<h2>${q.policy}, ${q.town}</h2><p class="s">${pct(q.emergency)} chance of a family emergency. What moved the score:</p><div class="why">${q.reasons.map(r => `<div class="wy"><span>${r.text}</span><span class="z"><i style="${r.push > 0 ? 'left:50%' : 'right:50%'};width:${Math.abs(r.push) / mx * 48}%;background:${r.push > 0 ? 'var(--red)' : 'var(--green)'}"></i></span></div>`).join('')}</div><p class="s">Red raises the chance. Green lowers it.</p><div class="why pr4">${Object.keys(CAUSE).map(k => `<div class="wy"><span>${CAUSE[k][0]}</span><span class="pb"><i style="width:${Math.max(1, q.probs[k] * 100)}%;background:${CAUSE[k][1]}"></i><b>${pct(q.probs[k])}</b></span></div>`).join('')}</div><div class="act">${q.action}<small>The model only orders the call list. It never cancels, pays or refuses.</small></div>${A.m ? `<div class="sc"><div><b>${pct(A.m.silence.emergency_found_top10)}</b><span>of emergencies are in the first 10% of calls</span></div><div><b>${pct(A.m.silence.baseline_found_top10)}</b><span>if calls simply go to the most overdue first</span></div></div>` : ''}`;
}
let nd, idb;
function nameTry() { clearTimeout(nd); nd = setTimeout(async () => { const a = $('#na').value, b = $('#nb').value; if (!a.trim() || !b.trim()) return; try { const r = await api('/api/ai/name', 'ops', { a, b }); if ($('#nv')) $('#nv').innerHTML = `<div class="vd ${r.verdict}"><b>${pct(r.probability)}</b><span><strong>${{ exact: 'Exact match', same_person: 'Same person, spelling differs', review: 'Not sure, a person checks', different: 'Different people' }[r.verdict]}</strong><small>Chance that both names are one person. Answered in ${r.ms} ms.</small></span></div>`; } catch (e) { toast(e.message); } }, 160); }
function intentTry() { clearTimeout(idb); idb = setTimeout(async () => { const x = $('#iv').value; if (!x.trim()) return; try { const r = await api('/api/ai/intent', 'ops', { text: x }); if ($('#io')) $('#io').innerHTML = `<div class="vd ${r.intent === 'loss' ? 'different' : r.intent === 'unclear' ? 'review' : ''}"><b>${pct(r.confidence)}</b><span><strong>${{ knows: 'Knows where to go', someone: 'Would ask someone else', unsure: 'Does not know', fine: 'Ramesh is fine', loss: 'He may have died. Ask her to confirm.', human: 'Wants to talk to a person', unclear: 'Not clear. A person takes over.' }[r.intent]}</strong></span></div>`; } catch (e) { toast(e.message); } }, 160); }
function plan() { for (const k in P) $('#o_' + k).textContent = k === 'pol' ? inr(P[k]) : k === 'cost' ? '₹' + P[k] : P[k] + '%'; const d = P.pol * P.opt * P.comp / 1e4, f = d * P.fault / 100, c = P.pol * P.cost; $('#po').innerHTML = [[inr(d), 'nominees who practised'], [inr(f), 'policies repaired'], ['₹' + inr(c / f), 'per repaired policy']].map(x => `<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join(''); }
async function audit() { try { const r = await api('/api/audit', 'ops'); if (!$('#evs')) return; $('#intact').textContent = r.intact ? 'Every step is linked to the one before it. The chain is intact.' : 'Warning: the history has been changed.'; $('#evs').innerHTML = r.events.slice(0, 8).map(e => `<div class="ev"><span>${e.at.slice(11, 16)}</span><b>${esc(e.actor)}</b><span>${esc(e.detail)}</span><code>${e.hash.slice(0, 7)}</code></div>`).join(''); } catch (e) { } }
/* ---------- voice ---------- */
function say(x, el) { try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(x.replace(/[“”]/g, '')); u.lang = A.lang === 'hi' ? 'hi-IN' : 'en-IN'; const v = speechSynthesis.getVoices().find(v => v.lang.replace('_', '-') === u.lang); if (v) u.voice = v; u.rate = .95; el?.classList.add('on'); u.onend = u.onerror = () => el?.classList.remove('on'); speechSynthesis.speak(u); } catch (e) { } }
function listen(b) { const r = new webkitSpeechRecognition(), i = $('input', b.closest('form')); r.lang = A.lang === 'hi' ? 'hi-IN' : 'en-IN'; b.classList.add('on'); i.placeholder = t().listening; r.onresult = e => { i.value = e.results[0][0].transcript; }; r.onend = () => { b.classList.remove('on'); i.placeholder = t().type; }; r.onerror = () => toast('We could not hear that. Please type instead.'); r.start(); }
/* ---------- play the story by itself ---------- */
const STORY = [['ramesh', 'record_voice', {}, 3200], ['ramesh', 'invite', {}, 2200], ['sunita', 'agree', {}, 5200], ['sunita', 'what_is_it', { choice: 'deposit' }, 3600], ['sunita', 'whom_to_call', { text: 'pata nahi' }, 5600], ['sunita', 'check_name', {}, 5200], ['sunita', 'check_bank', {}, 5600], ['sunita', 'finish', {}, 5200], ['ramesh', 'fix', { key: 'name' }, 3600], ['ramesh', 'fix', { key: 'bank' }, 1600], ['ramesh', 'fix', { key: 'cover' }, 1600], ['ramesh', 'fix', { key: 'health' }, 1600], ['ops', 'time_passes', {}, 4600], ['ops', 'contact_nominee', {}, 6200], ['sunita', 'reply', { text: 'woh nahi rahe' }, 5200], ['sunita', 'confirm_loss', { value: true }, 4600], ['sunita', 'add_certificate', {}, 4000], ['sunita', 'file_claim', {}, 2200]];
async function play() { if (A.playing) { A.playing = false; return head(); } A.playing = true; A.view = 'story'; await reset(); head(); for (const [r, a, p, d] of STORY) { await new Promise(z => setTimeout(z, d * (window.SPEED || 1))); if (!A.playing) return; if (!await act(r, a, p)) break; } A.playing = false; head(); }
const head = () => { const b = $('[data-play]'); if (b) b.textContent = A.playing ? 'Stop' : 'Play story'; };
async function reset() { await api('/api/reset', 'ops', {}); A.ver = 0; A.seen = 0; shell(); await sync(); }
/* ---------- events ---------- */
document.addEventListener('click', async e => {
  const q = s => e.target.closest(s); let b;
  if (b = q('[data-act]')) { if (b.disabled) return; if (A.playing && e.isTrusted) { A.playing = false; head(); } b.disabled = true; if (!await act(b.dataset.role, b.dataset.act, JSON.parse(b.dataset.p))) b.disabled = false; return; }
  if (b = q('[data-say]')) return say(t().m.voice, b);
  if (b = q('[data-fill]')) { const f = $('form.in', b.closest('.ft')); f.text.value = b.dataset.fill; return f.requestSubmit(); }
  if (b = q('[data-mic]')) return listen(b);
  if (b = q('[data-view]')) { if (A.playing) A.playing = false; A.view = b.dataset.view; shell(); return paint(); }
  if (q('[data-lang]')) { A.lang = A.lang === 'en' ? 'hi' : 'en'; $('[data-lang]').textContent = A.lang === 'en' ? 'हिन्दी' : 'English'; return paint(); }
  if (q('[data-play]')) return play().catch(x => toast(x.message));
  if (q('[data-reset]')) { A.playing = false; return reset().catch(x => toast(x.message)); }
  if (b = q('[data-pick]')) return pick(+b.dataset.pick);
  if (b = q('[data-pair]')) { [$('#na').value, $('#nb').value] = b.dataset.pair.split('|'); return nameTry(); }
  if (b = q('[data-int]')) { $('#iv').value = b.dataset.int; return intentTry(); }
  if (q('[data-close]')) return $('#dlg').close();
  if (q('[data-qr]')) { const s = A.session; $('#dlg').innerHTML = `<h2>Use two real phones</h2>${s.lan ? `<p>Join the same Wi-Fi and scan. Both phones and this screen stay in sync.</p><div class="qrs">${['ramesh', 'sunita'].map(r => `<div><img src="/api/qr/${r}?t=${A.tok.ops}" alt="QR code for ${r}"><p style="text-align:center;font-weight:700">${r === 'ramesh' ? 'Ramesh' : 'Sunita'}</p></div>`).join('')}</div>` : '<p style="margin:10px 0 18px">Phones are off by default so that only this computer can open the demo. To allow them on your Wi-Fi, stop the server and run <code>./run.sh --lan</code>.</p>'}<button class="btn" data-close>Close</button>`; return $('#dlg').showModal(); }
});
document.addEventListener('submit', e => { const f = e.target.closest('[data-form]'); if (!f) return; e.preventDefault(); const x = f.text.value.trim(); if (x) act('sunita', f.dataset.form, { text: x }); });
document.addEventListener('input', e => { const i = e.target.id; if (i === 'na' || i === 'nb') nameTry(); if (i === 'iv') intentTry(); if (i.startsWith('p_')) { P[i.slice(2)] = +e.target.value; plan(); } });
/* ---------- start ---------- */
(async () => {
  try {
    if (solo) { const k = location.hash.slice(1) || sessionStorage.getItem('k'); if (k) sessionStorage.setItem('k', k); A.tok[solo] = k; } else { A.session = await api('/api/session', ''); A.tok = A.session.tokens; }
    shell(); await sync(); const es = new EventSource('/api/stream?t=' + encodeURIComponent(A.tok[solo || 'ops'])); es.onmessage = e => { if (+e.data !== A.ver) { if (+e.data < A.ver) { A.ver = 0; A.seen = 0; } sync().catch(() => { }); } };
  } catch (e) { $('#app').innerHTML = `<div class="empty" style="padding-top:30vh;color:#fff"><h2>Demo not connected</h2><p>${esc(e.message)}</p></div>`; }
})();
