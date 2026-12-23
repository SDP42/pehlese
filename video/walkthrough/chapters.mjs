// The walkthrough: what is said, and what the hand does on the live prototype while it is said.
export const TOTAL = 33;
const card = (k, h, p = '') => `<div><p class="y" style="margin:0 0 14px;font-weight:700">${k}</p><h2>${h}</h2>${p ? `<p>${p}</p>` : ''}</div>`;
const acts = async (K, L) => { for (const [r, a, p] of L) await K.inF((r, a, p) => act(r, a, p), r, a, p || {}); };
const DRILL = [['ramesh', 'record_voice'], ['ramesh', 'invite'], ['sunita', 'agree'], ['sunita', 'what_is_it', { choice: 'deposit' }], ['sunita', 'whom_to_call', { text: 'pata nahi' }], ['sunita', 'check_name'], ['sunita', 'check_bank'], ['sunita', 'finish']];
const REST = [...['name', 'bank', 'cover', 'health'].map(k => ['ramesh', 'fix', { key: k }]), ['ops', 'time_passes'], ['ops', 'contact_nominee'], ['sunita', 'reply', { text: 'woh nahi rahe' }], ['sunita', 'confirm_loss', { value: true }], ['sunita', 'add_certificate'], ['sunita', 'file_claim']];
const view = async (K, v) => { await K.inF(v => document.querySelector(`[data-view="${v}"]`).click(), v); await K.w(900); };
const stage = async (K, s) => { await K.inF(s => document.querySelector(`[data-stage="${s}"]`).click(), s); await K.w(500); };
const tab = async (K, t) => { await K.inF(t => document.querySelector(`[data-tab="${t}"]`).click(), t); await K.w(900); };
const T = t => `[data-tool="${t}"]`, chip = (n) => `[data-chip="${n}"]`;
export const CH = {
  a_intro: { z: 1.25, title: `<div><h1>PehleSe</h1><p>Live walkthrough of every feature</p><p class="team">Team <span class="y">Outliers</span></p><p style="margin-top:8px">Swayam Panchal, Jeevesh Bodhani, Rishit Lahoti, Shreyas Kale</p><small>SBI Life IdeationX 3.0. Student concept, not an SBI Life product. People, customers and claims are simulated.</small></div>`,
    async run(K, S) {
      await S('Hello, we are Team Outliers. This is PehleSe, our idea for SBI Life. It means “beforehand”.', async () => { });
      await S('In this video we open the real prototype and click through every feature, one by one.', async at => { await at(.7); });
      await K.uncard(); await K.feat(0, 'Welcome');
      await S('A life policy can run for twenty-five years. We found six places where it can break before the money reaches the family.', async at => { await at(.45); await K.mark('#line', 0, 3600); });
      await S('Each knot on this rope is one stage: buying, paying, life changes, silence, the claim, and what happens after.', async at => { for (const [i, f] of [[0, .26], [1, .36], [2, .46], [3, .58], [4, .68], [5, .82]]) { await at(f); await K.point('.kn', i); } });
      await S('A red knot is a weak spot. When we use a tool in that stage, the knot tightens and turns gold.', async at => { await at(.1); await K.mark('.kn', 0, 2600); });
      await S('The prototype has five views. Family is for the customer. Digital twin shows the future of one policy.', async at => { await at(.3); await K.point('[data-view="family"]'); await at(.62); await K.point('[data-view="twin"]'); });
      await S('Claim practice is the heart of the idea. Control room is for SBI Life staff, and Business shows the money.', async at => { await K.point('[data-view="story"]'); await at(.45); await K.point('[data-view="room"]'); await at(.78); await K.point('[data-view="business"]'); });
      await S('Nothing here is a fixed picture. Every answer is worked out live by our own server and AI models, trained on synthetic data.', async at => { await at(.5); await K.point('.fh h1'); });
    } },
  b_buy: { z: 1.4, title: card('Stage 1', 'Buying', 'The wrong cover, sold the wrong way'), async run(K, S) {
      await S('Stage one is buying. The left side shows the problem, with a public number, and why it matters to SBI Life.', async at => { await at(.12); await K.uncard(); await K.feat(1, 'Cover gap'); await at(.4); await K.mark('.prob', 0, 3200); });
      await S('First, the cover gap. Ramesh earns ₹9 lakh a year and has a fifty lakh policy. Is that enough?', async at => { await K.point('#income'); await at(.45); await K.point('#cover'); });
      await S('No. After living costs, loans and education, his family would be short by about ₹65 lakh.', async at => { await K.zoom('#r_need', 0, 1.6); await at(.5); await K.mark('#r_need .hero', 0, 2600); });
      await S('If his cover goes up to one and a half crore, the gap closes at once.', async at => { await K.zoom(); await K.slide('#cover', 15000000); await K.mark('#r_need .hero', 0, 1900); });
      await S('But if the yearly premium is too high, it warns us. Above ten percent of income, families struggle to keep paying.', async at => { await K.slide('#nprem', 120000); await at(.4); await K.see('#r_need .bad'); await K.mark('#r_need .bad', 0, 3000); });
      await K.feat(2, 'Sales check');
      await S('Second, the sales check. AI reads what was said at the counter before the policy is issued.', async at => { await K.see(T('sale'), 0, 'start'); await at(.5); await K.point('#saleT'); });
      await S('Here the seller calls insurance an FD, ties it to a loan, and says to hide blood pressure. So the sale is put on hold.', async at => { await K.zoom('#r_sale', 0, 1.45); await at(.12); await K.mark('.said li', 0, 1500); await at(.36); await K.mark('.said li', 1, 1500); await at(.58); await K.mark('.said li', 2, 1500); await at(.84); await K.mark('#r_sale .vd', 0, 1800); });
      await S('An honest sales talk passes.', async at => { await K.zoom(); await K.click(chip('saleT'), 0); await K.mark('#r_sale .vd', 0, 1500); }, { gap: 700 });
      await S('A risky one, like “money doubles in ten years”, is stopped, and the seller is told how to correct it.', async at => { await K.click(chip('saleT'), 1); await at(.5); await K.mark('#r_sale .said', 0, 2600); });
      await K.feat(3, 'Ask the policy');
      await S('Third, ask the policy anything. In Hinglish, we asked if smoking must be declared.', async at => { await K.see(T('ask')); await at(.4); await K.point('#askQ'); });
      await S('It answers with the exact clause from the policy. It does not write its own answer.', async at => { await K.mark('#r_ask', 0, 3200); });
      await S('We can type our own question too: how many days does a claim take?', async at => { await K.type('#askQ', 'kitne din me claim milega', 55); await at(.92); await K.mark('#r_ask', 0, 1600); }, { gap: 900 });
      await S('And if the policy has no answer, it says so and sends the question to a person.', async at => { await K.click(chip('askQ'), 3); await K.mark('#r_ask', 0, 3000); });
      await S('We used the tools, so the Buy knot is now gold.', async at => { await K.top(); await K.mark('.kn', 0, 2000); });
    } },
  c_pay: { z: 1.4, title: card('Stage 2', 'Paying', 'Families stop paying and lose twice'), async before(K) { await K.inF(L => L.forEach(x => F.tested.add(x)), ['buy']); await stage(K, 'pay'); }, async run(K, S) {
      await S('Stage two is paying. Many families stop paying, and then they lose both the cover and part of their money.', async at => { await at(.1); await K.uncard(); await K.feat(4, 'Who may stop paying'); await K.mark('.prob', 0, 2800); });
      await S('This model predicts who may stop paying in the next ninety days. This customer has a sixty-four percent chance.', async at => { await K.see(T('rescue'), 0, 'start'); await at(.7); await K.mark('#r_rescue .hero', 0, 2400); });
      await S('It also gives the reasons. Red bars raise the risk. Here he believes the policy is a deposit, and has no auto-debit.', async at => { await K.zoom('#r_rescue .why', 0, 1.6); await at(.25); await K.mark('#r_rescue .why', 0, 3600); });
      await S('Then it tests every offer on this same customer and puts the best one first. The top two together bring the risk down to twelve percent.', async at => { await K.zoom('#r_rescue .offers', 0, 1.5); await at(.15); await K.mark('#r_rescue .offers', 0, 2600); await at(.62); await K.zoom(); await K.mark('#r_rescue .hero', 0, 2200); });
      await S('Watch what happens when we switch auto-debit on, correct the deposit belief, and move the due date closer to payday.', async at => { await K.slide('#auto_debit', 1, 500); await at(.38); await K.slide('#thinks_deposit', 0, 500); await at(.68); await K.slide('#days_salary_to_due', 3, 900); });
      await S('The risk falls to about twenty-three percent.', async () => { await K.see('#r_rescue .hero'); await K.mark('#r_rescue .hero', 0, 2000); });
      await S('And in one case it does not try to save the policy. A first-year customer who thinks an expensive policy is a deposit should get a fair exit.', async at => { await K.slide('#thinks_deposit', 1, 400); await K.slide('#policy_year', 1, 400); await K.slide('#premium_pct_income', 28, 700); await K.see('#r_rescue .exit'); await K.mark('#r_rescue .exit', 0, 3200); });
      await K.feat(5, 'Cost of leaving');
      await S('Next, the true cost of leaving a savings policy. After three years, he has paid ₹1.5 lakh and would lose about ₹65,000.', async at => { await K.see(T('leaving')); await at(.45); await K.mark('#r_leaving .hero', 0, 3000); });
      await S('Move the year, and the loss is worked out again. The family sees this before they decide.', async at => { await K.slide('#lyear', 7); await K.mark('#r_leaving', 0, 2400); });
    } },
  d_change: { z: 1.4, title: card('Stage 3', 'Life changes', 'Life moves on. The policy does not.'), async before(K) { await K.inF(L => L.forEach(x => F.tested.add(x)), ['buy', 'pay']); await stage(K, 'change'); }, async run(K, S) {
      await S('Stage three is life changes. People marry, move, borrow money and have children, but the policy stays the same.', async at => { await at(.12); await K.uncard(); await K.feat(6, 'Life events'); await K.mark('.prob', 0, 2800); });
      await S('Pick what changed at home. A home loan gives three things to do, and suggests more cover to match the loan.', async at => { await K.point('[data-ev="home"]'); await at(.35); await K.mark('#r_life', 0, 3400); });
      await S('Add a new child, or a drop in income, and the to-do list grows by itself.', async at => { await K.click('[data-ev="child"]'); await at(.45); await K.click('[data-ev="job"]'); await K.mark('#r_life .todo', 0, 2000); }, { gap: 800 });
      await K.feat(7, 'Nominee shares');
      await S('Now the nominees. It finds two mistakes: the shares add up to one hundred and ten percent, and the son is a child with no adult named.', async at => { await K.see(T('nominees')); await at(.3); await K.mark('.probs li', 0, 2200); await at(.66); await K.mark('.probs li', 1, 2400); });
      await S('We correct the share to forty percent and name an adult.', async at => { await K.type('[data-pp="1"][data-k="share"]', '40', 160); await K.type('[data-pp="1"][data-k="guardian"]', 'Sunita Patil', 60); }, { gap: 500 });
      await S('Now it is ready to sign, and it shows how much each person gets. Fixing this today avoids a family dispute later.', async () => { await K.mark('#r_nominees', 0, 3400); });
      await K.feat(8, 'Section 45 clock');
      await S('Next, Section 45. After three years, a claim cannot be questioned over old answers. This clock counts the days left.', async at => { await K.see(T('section45')); await at(.55); await K.mark('#r_section45 .hero', 0, 3000); });
      await S('But if the policy lapsed and was revived last month, the three years start again. That is why stopping a lapse early matters.', async at => { await K.click(chip('s45b'), 1); await at(.35); await K.mark('#r_section45', 0, 3400); });
    } },
  e_silence: { z: 1.4, title: card('Stage 4', 'Silence', 'Money is waiting, but nobody knows'), async before(K) { await K.inF(L => L.forEach(x => F.tested.add(x)), ['buy', 'pay', 'change']); await stage(K, 'silence'); }, async run(K, S) {
      await S('Stage four is silence. Nearly nine thousand crore rupees lies unclaimed with Indian insurers.', async at => { await at(.12); await K.uncard(); await K.feat(9, 'Cover finder'); await K.mark('.prob', 0, 3000); });
      await S('The cover finder reads bank statement lines and spots covers that the family may have forgotten.', async at => { await K.point('#findT'); await at(.5); await K.mark('#findT', 0, 2400); });
      await S('In seven lines it finds six covers, including low-cost government schemes that are easy to miss.', async at => { await K.mark('#r_find .hero', 0, 2000); await at(.45); await K.see('#r_find .hits'); await K.zoom('#r_find .hits', 0, 1.4); await at(1); });
      await S('The text is not saved. And this button opens the claim practice, which we will see soon.', async at => { await K.zoom(); await K.see(T('drill')); await at(.5); await K.mark(T('drill') + ' .btn', 0, 2400); });
    } },
  f_claim: { z: 1.4, title: card('Stages 5 and 6', 'The claim, and after', 'Honest claims and frauds share one queue'), async before(K) { await K.inF(L => L.forEach(x => F.tested.add(x)), ['buy', 'pay', 'change']); await stage(K, 'claim'); }, async run(K, S) {
      await S('Stage five is the claim. An insurer has fifteen days to decide, or forty-five days if it investigates.', async at => { await at(.12); await K.uncard(); await K.feat(10, 'Claim clock'); await at(.5); await K.mark(T('clock') + ' .s', 0, 2600); });
      await S('This claim was filed sixty-two days ago. It is forty-seven days late, and the family is owed about ₹70,000 in interest.', async at => { await K.point('#cdays'); await at(.42); await K.mark('#r_clock .hero', 0, 3600); });
      await S('If there is an investigation, the limit changes, and so does the delay.', async at => { await K.slide('#cinv', 1, 500); await K.mark('#r_clock .hero', 0, 2200); });
      await K.feat(11, 'Fast lane');
      await S('The fast lane separates honest families from linked frauds. Out of nine hundred simulated claims, eight hundred and forty-eight can be paid fast.', async at => { await K.see(T('lane')); await at(.55); await K.mark('.lanes .fast', 0, 3000); });
      await S('Sixteen need one more paper, and thirty-six go to a person. The model never refuses a claim.', async at => { await K.mark('.lanes .paper', 0, 1700); await at(.36); await K.mark('.lanes .person', 0, 2600); });
      await K.feat(12, 'Scam shield');
      await S('Stage six is after the money arrives. That is when scammers start calling.', async at => { await K.top(); await K.click('[data-stage="after"]'); await K.mark('.prob', 0, 2200); });
      await S('Sunita pastes a message. This one asks for a fee before paying her a bonus. The scam shield says: do not reply.', async at => { await K.point('#scamT'); await at(.55); await K.mark('#r_scam .vd', 0, 3000); });
      await S('It also catches a request for an OTP, and a relative who promises to double the money.', async at => { await K.click(chip('scamT'), 0); await at(.5); await K.click(chip('scamT'), 1); await K.mark('#r_scam .vd', 0, 1800); }, { gap: 700 });
      await S('And a genuine message is left alone.', async at => { await K.click(chip('scamT'), 2); await K.mark('#r_scam .vd', 0, 1700); }, { gap: 700 });
      await K.feat(13, 'Payout planner');
      await S('Last, how long will the money last? With a plan, about ten years. Left in a savings account, about eight.', async at => { await K.see(T('payout')); await at(.4); await K.mark('#r_payout .hero', 0, 3400); });
      await S('If monthly spending goes up, she sees at once that the money runs out sooner. This is guidance to discuss, not investment advice.', async at => { await K.slide('#pspend', 60000); await K.mark('#r_payout', 0, 3000); });
    } },
  g_practice: { title: card('The heart of PehleSe', 'Claim practice', 'Two phones, five checks, three minutes'), async before(K) { await view(K, 'story'); }, async run(K, S) {
      await S('Now the heart of PehleSe, the claim practice. Ramesh’s phone is on the left, and Sunita’s is on the right.', async at => { await at(.18); await K.uncard(); await K.feat(14, 'Consent and voice note'); await at(.5); await K.mark('#ph-ramesh', 0, 1700); await at(.8); await K.mark('#ph-sunita', 0, 1700); });
      await S('The rope between them has five checks. None has been tested, and Sunita does not even know about this cover.', async at => { await K.mark('.world .mid', 0, 2400); await at(.6); await K.mark('#ph-sunita .empty', 0, 2400); });
      await S('Ramesh stays in control. He decides if she can see the amount, and if we may contact her when he goes silent.', async at => { await at(.25); await K.click('#ph-ramesh .tog', 0); await at(.65); await K.mark('#ph-ramesh .row', 1, 2500); });
      await S('He adds a voice note, because she will trust his voice more than an SMS. Then he invites her.', async at => { await at(.1); await K.click('[data-act="record_voice"]'); await at(.78); await K.click('[data-act="invite"]'); }, { gap: 900 });
      await S('The invitation reaches her phone at once. She can play his message.', async at => { await at(.6); await K.click('#ph-sunita [data-say]'); }, { gap: 100 });
      await S('Sunita, I bought a life cover for you and the kids. Take three minutes and practise how to use it.', async () => { }, { voice: 'Rishi', rate: 160, show: 'Ramesh: “Sunita, I bought a life cover for you and the kids. Take three minutes and practise how to use it.”' });
      await K.feat(15, 'Guided practice');
      await S('She can say “not now”, and nothing is stored. She agrees, so the practice begins.', async at => { await K.mark('#ph-sunita [data-act="decline"]', 0, 1500); await at(.55); await K.click('#ph-sunita [data-act="agree"]'); }, { gap: 900 });
      await S('First question: what did Ramesh buy? She thinks it is a bank deposit. PehleSe gently corrects her.', async at => { await at(.45); await K.click('#ph-sunita [data-act="what_is_it"]', 1); }, { gap: 1300 });
      await S('Next: whom would she contact? She types “pata nahi”, which means “I don’t know”.', async at => { await at(.3); await K.type('#ph-sunita form.in input', 'pata nahi', 90); await at(.85); await K.click('#ph-sunita form.in button[aria-label="Send"]'); }, { spoken: 'Next: whom would she contact? She types, putta nuhee, which means, I don\'t know.', gap: 1300 });
      await S('The voice model understands Hinglish. It shows how sure it is, and she gets a claim card to keep.', async at => { await K.mark('#low .ai', 0, 2600); await at(.6); await K.mark('#ph-sunita .card', 0, 2200); });
      await K.feat(16, 'Name and bank test');
      await S('Then it compares her name on the policy with her ID. One middle name is different.', async at => { await at(.1); await K.click('#ph-sunita [data-act="check_name"]'); await at(.75); await K.mark('#ph-sunita .cmp', 0, 2000); }, { gap: 900 });
      await S('It is probably the same person, but a real claim could get stuck here.', async () => { await K.mark('#low .ai', 0, 2600); });
      await S('Now a one rupee test to her bank account. It comes back. The account is inactive, so the real payment would fail too.', async at => { await at(.08); await K.click('#ph-sunita [data-act="check_bank"]'); await at(.55); await K.mark('#ph-sunita .log .b:last-child', 0, 2800); }, { gap: 700 });
      await S('Three minutes later, hidden faults are out in the open. She finishes, and Ramesh gets a repair list.', async at => { await at(.5); await K.click('#ph-sunita [data-act="finish"]'); await K.mark('#ph-ramesh', 0, 2000); }, { gap: 700 });
      await K.feat(17, 'One-tap repairs');
      await S('He corrects the name, changes the bank account, renews the auto-debit and declares his health. One tap each.', async at => { for (const [i, f] of [[0, .04], [1, .24], [2, .5], [3, .74]]) { await at(f); await K.click('#ph-ramesh .fx:not(.done) [data-act="fix"]', 0); await K.w(350); } }, { gap: 900 });
      await S('Watch the rope. Every knot holds, and the family is now one hundred out of a hundred, claim-ready.', async at => { await at(.45); await K.mark('.world .mid', 0, 2600); });
      await K.feat(18, 'English and Hindi');
      await S('Both phones also work in Hindi, with one tap.', async at => { await K.click('[data-lang]'); await at(.9); await K.zoom('#ph-sunita', 0, 1.35); await K.w(1300); await K.zoom(); await K.click('[data-lang]'); });
      await K.feat(19, 'Real phones');
      await S('And it can run on two real phones, using QR codes on the same Wi-Fi. This is off by default, for safety.', async at => { await K.click('[data-qr]'); await at(.4); await K.mark('#dlg', 0, 3000); await at(1); await K.click('[data-close]'); });
      await K.feat(20, 'Silence and the real claim');
      await S('Two years pass. A premium is missed, and Ramesh does not reply to three reminders.', async at => { await K.click('[data-act="time_passes"]'); await at(.75); await K.mark('#ph-ramesh', 0, 1700); }, { gap: 700 });
      await S('The silence model sees a possible family emergency and shows its reasons. A trained person then contacts Sunita, because Ramesh allowed it.', async at => { await K.mark('#low .ai', 0, 3000); await at(.72); await K.click('[data-act="contact_nominee"]'); }, { gap: 1200 });
      await S('She replies in her own words: “woh nahi rahe”. He is no more.', async at => { await at(.2); await K.type('#ph-sunita form.in input', 'woh nahi rahe', 80); await at(.95); await K.click('#ph-sunita form.in button[aria-label="Send"]'); }, { spoken: 'She replies in her own words: woh nuhee ruhay. He is no more.', gap: 1200 });
      await S('The AI understands, but it does not act alone. It asks her to confirm.', async at => { await K.mark('#low .ai', 0, 2000); await at(.7); await K.click('#ph-sunita [data-act="confirm_loss"]', 0); }, { gap: 900 });
      await S('Now the practice pays off. The policy, name and bank account are already verified. Only the death certificate is left.', async at => { await K.mark('#ph-sunita .tr', 0, 1200); await at(.75); await K.click('#ph-sunita [data-act="add_certificate"]'); }, { gap: 700 });
      await S('She files the claim. No branch visit is needed, and she can see what happens next.', async at => { await K.click('#ph-sunita [data-act="file_claim"]'); await at(.55); await K.mark('#ph-sunita', 0, 2600); }, { gap: 700 });
    } },
  h_twin: { title: card('Looking ahead', 'Digital twin', 'A living 3D copy of one policy'), async before(K) { await view(K, 'twin'); await K.until(() => TW.s && TW.d); await K.w(2500); }, async run(K, S) {
      await S('This is the digital twin, a living three D copy of one policy.', async at => { await at(.2); await K.uncard(); await K.feat(21, 'Digital twin'); }, { show: 'This is the digital twin, a living 3D copy of one policy.' });
      await S('Our server lives the next twenty-five years two thousand times. Each thread is one possible future. Threads that fall are families who never get the money.', async at => { await at(.3); await K.mark('#tw3', 0, 2800); });
      await S('If Ramesh died in year twelve, there is only a fifty-nine percent chance that the money reaches Sunita.', async at => { await at(.35); await K.mark('.twr', 0, 3000); });
      await S('Now we switch PehleSe on. The chance rises to ninety-four percent, and the falling threads recover.', async at => { await K.click('#pw'); await at(.4); await K.mark('#twn', 0, 2400); }, { gap: 900 });
      await S('These are simulations based on our assumptions. A pilot must test them.', async () => { await K.point('#two'); });
      await S('We can drag through the years, or press play and watch the policy grow older.', async at => { await K.slide('#twy', 4, 900); await at(.6); await K.click('[data-twplay]'); }, { gap: 5200 });
      await S('The camera can move closer, to the family and this year’s futures.', async at => { await K.inF(() => { if (TW.play) document.querySelector('[data-twplay]').click(); }); await K.click('[data-cam="home"]'); await at(.75); await K.w(900); await K.click('[data-cam="end"]'); }, { gap: 1800 });
      await K.feat(22, 'Life events in the twin');
      await S('Next, we make life happen. In year eight, his income falls by half. In year sixteen, there is a long illness.', async at => { await K.click('[data-cam="all"]'); await K.click('#pw'); await K.slide('#twy', 8, 600); await K.click('[data-life="job"]'); await at(.75); await K.slide('#twy', 16, 700); await K.click('[data-life="ill"]'); }, { gap: 1000 });
      await S('The futures are worked out again each time. A higher premium makes them weaker too.', async at => { await K.mark('#tw3', 0, 1800); await at(.45); await K.slide('#twp', 14, 1000); await K.mark('.twr', 0, 1800); }, { gap: 800 });
      await S('We can remove an event as easily as we added it.', async () => { await K.slide('#twp', 1.6, 700); await K.click('[data-unlife]', 0); await K.w(500); await K.click('[data-unlife]', 0); });
      await K.feat(23, 'Break or repair');
      await S('These five switches are the same five checks from the practice. We can repair them by hand and see what each one is worth.', async at => { await K.mark('.twd .evs', 0, 2400); await at(.6); await K.click('#dk0'); await at(.85); await K.click('#dk2'); await acts(K, DRILL); }, { gap: 800 });
      await K.feat(24, 'Live link to the phones');
      await S('And this is what makes it a true twin. It is linked live to both phones. Say Sunita has just finished her practice. We link the twin again, and open the phones.', async at => { await at(.4); await K.see('[data-follow]'); await K.click('[data-follow]'); await at(.8); await K.click('.twx [data-view="story"]'); }, { gap: 600 });
      await S('Ramesh taps his four repairs on the phone.', async () => { for (let i = 0; i < 4; i++) { await K.click('#ph-ramesh .fx:not(.done) [data-act="fix"]', 0); await K.w(250); } }, { gap: 500 });
      await S('Back in the twin, all five checks have turned green without anyone touching it.', async at => { await K.click('[data-view="twin"]'); await at(.45); await K.mark('.twd .evs', 0, 3000); }, { gap: 900 });
      await S('The page also lists how the twin works and every assumption behind it.', async at => { await K.click('.twx summary'); await K.see('#twa'); await at(.4); await K.mark('#twa', 0, 2600); }, { gap: 700 });
    } },
  i_room1: { z: 1.4, title: card('For SBI Life staff', 'Control room', 'Who needs help first this morning?'), async before(K) { await view(K, 'room'); }, async run(K, S) {
      await S('Now the SBI Life side. The control room answers the questions a manager asks every morning.', async at => { await at(.18); await K.uncard(); await K.feat(25, 'Call list'); await at(.6); await K.mark('.tabs', 0, 2200); });
      await S('Four hundred customers have missed a premium and gone silent. Who needs a call first? The model ranks them.', async at => { await at(.5); await K.mark('#rows', 0, 3000); });
      await S('Click any customer to see why. This one’s bank activity fell sharply and messages are unread, so a trained person should call today.', async at => { await K.zoom('#why', 0, 1.35); await at(.3); await K.mark('#why .why', 0, 3200); await at(.8); await K.mark('#why .act', 0, 2000); });
      await S('Another customer has different reasons and a different score.', async () => { await K.zoom(); await K.click('[data-pick="2"]'); await K.mark('#why', 0, 2000); });
      await S('In our test, ninety-six percent of emergencies were in the first tenth of calls. Calling the most overdue first finds only twelve percent.', async at => { await K.see('#why .sc'); await K.mark('#why .sc', 0, 4500); });
      await K.feat(26, 'Stopping soon');
      await S('Next tab: who may stop paying soon. Six thousand customers are scored before they miss a premium.', async at => { await K.top(); await K.click('[data-tab="lapse"]'); await K.w(500); await K.mark('.mix', 0, 2600); });
      await S('Staff can open a customer and see the reasons, and which offer is likely to help most.', async at => { await K.click('[data-pick="1"]'); await K.w(400); await K.mark('#why', 0, 3200); });
      await K.feat(27, 'Fraud rings in 3D');
      await S('Now fraud rings. Each dot is a claim, and a line means two claims share a phone, account, agent, certifier or address.', async at => { await K.click('[data-tab="rings"]'); await at(.35); await K.mark('#net', 0, 3000); });
      await S('Alone, these claims look normal. Together they form a ring. Here, fifteen claims share one agent and one certifier in almost every case.', async at => { await at(.45); await K.mark('#rd', 0, 3800); });
      await S('We can pick another ring, turn the picture around, or switch to a flat view.', async at => { await K.click('[data-ring="1"]'); await at(.42); const r = await K.box('#net'); await K.drag(r.x + r.w * .4, r.y + r.h * .5, r.x + r.w * .7, r.y + r.h * .45); await K.click('[data-flat="1"]'); await K.w(900); await K.click('[data-flat="0"]'); }, { gap: 900 });
      await S('Our graph network finds eighty-five percent of ring claims. Judging each claim alone finds thirty-six percent.', async () => { await K.see('.rm .sc'); await K.mark('.rm .sc', 0, 4000); });
    } },
  j_room2: { z: 1.4, title: card('Control room, continued', 'Complaints, fairness and proof'), async before(K) { await acts(K, [...DRILL, ...REST]); await view(K, 'room'); await tab(K, 'complaints'); await K.w(1500); }, async run(K, S) {
      await S('The complaint radar watches forty-eight branches. Each tower is a branch, and height shows complaints against its own normal level.', async at => { await at(.12); await K.uncard(); await K.feat(28, 'Complaint radar'); await at(.5); await K.mark('#v3c', 0, 3000); });
      await S('Red towers need action. We can turn the city around to look at them.', async () => { const r = await K.box('#v3c'); await K.drag(r.x + r.w * .35, r.y + r.h * .6, r.x + r.w * .68, r.y + r.h * .55, 1800); });
      await S('Below, each branch shows its weekly trend and the main cause, such as insurance sold as a deposit.', async at => { await K.see('.cps'); await at(.4); await K.mark('.cp', 2, 2800); });
      await S('We hid three problem branches in this data. The radar found all three, with one false alarm.', async () => { await K.see('.rm .pn > .s:last-child'); await K.mark('.rm .pn > .s:last-child', 0, 3400); });
      await K.feat(29, 'Fairness check');
      await S('Is the AI fair? This tab checks if every group gets the same chance of help. Villages, towns and metros do not. The gap is seventeen points.', async at => { await K.top(); await K.click('[data-tab="fair"]'); await at(.45); await K.mark('.fr2', 0, 2600); await at(.8); await K.mark('.rm .hero', 0, 2200); });
      await S('One switch gives every place an equal chance, and the gap falls to about zero. It also states the cost of that choice.', async at => { await K.click('[data-fair]'); await K.w(400); await K.mark('.rm .hero', 0, 2600); }, { gap: 800 });
      await K.feat(30, 'Try the models');
      await S('Here anyone can test the models. Type a name in English and in Hindi, and it still sees one person.', async at => { await K.click('[data-tab="models"]'); await at(.35); await K.mark('.tryit', 0, 2200); await at(.7); await K.mark('#nv', 0, 2200); });
      await S('But Anita Sharma and Sunita Sharma are different people, although the names look alike.', async () => { await K.click('[data-pair]', 1); await K.w(500); await K.mark('#nv', 0, 3000); });
      await S('The voice model reads English, Hinglish and Hindi. If it is not sure, a person takes over.', async at => { await K.click('[data-int]', 0); await at(.35); await K.click('[data-int]', 1); await at(.68); await K.mark('#io', 0, 2200); });
      await S('This table lists all seven models, how each was tested, and what we compared it with.', async () => { await K.see('.rm .tbl', 0, 'center'); await K.mark('.rm .tbl', 0, 3600); });
      await K.feat(31, 'Audit trail');
      await S('Last, the audit trail. Every step of the claim practice is recorded and linked to the one before it, so later changes can be detected.', async at => { await K.top(); await K.click('[data-tab="audit"]'); await at(.4); await K.mark('#evs', 0, 3600); });
    } },
  k_business: { z: 1.25, title: card('The money', 'Business model', 'Can PehleSe pay for itself?'), async before(K) { await view(K, 'business'); await K.w(900); }, async run(K, S) {
      await S('Can this pay for itself? In our base case it is worth ₹11 crore over eight years, and all money is recovered in year six.', async at => { await at(.12); await K.uncard(); await K.feat(32, 'Business model'); await at(.4); await K.mark('#bv', 0, 3800); });
      await S('This chart shows money in and out each year. Most of the gain comes from policies that stay alive.', async at => { await at(.1); await K.mark('#bc', 0, 3600); });
      await S('Every assumption can be moved. If fewer customers stay after a call, the value turns negative, and the page shows it honestly.', async at => { await K.slide('#b_saved', 8, 1000); await at(.55); await K.mark('#bv', 0, 2800); }, { gap: 700 });
      await S('More options are inside, and one button returns to the base case.', async () => { await K.click('.biz summary'); await K.w(700); await K.see('[data-bzreset]'); await K.click('[data-bzreset]'); }, { gap: 600 });
      await S('Next, what matters most, and how sure we are. In four thousand runs, sixty-two percent end with a gain.', async at => { await K.see('#bt'); await K.mark('#bt', 0, 1900); await at(.5); await K.mark('#bh', 0, 3000); });
      await S('Families never pay for PehleSe. SBI Life pays for the platform, and other insurers could license it later.', async () => { await K.see('.biz .tbl'); await K.mark('.biz .tbl', 0, 3400); });
      await K.feat(33, 'Play story');
      await S('One more thing. This button plays the whole claim story by itself, which is useful for a live demo.', async at => { await K.top(); await K.click('[data-play]'); }, { gap: 6500 });
      await K.feat(0, 'Thank you');
      await S('That is PehleSe: twenty-two tools, seven AI models and a digital twin, all working together.', async at => { await at(.1); await K.card(`<div><h1>PehleSe</h1><p class="y" style="font-weight:700">Six weak places. One rope that holds.</p><p class="team">Team <span class="y">Outliers</span></p><p style="margin-top:8px">Swayam Panchal, Jeevesh Bodhani, Rishit Lahoti, Shreyas Kale</p><small>Student concept for IdeationX 3.0, not an SBI Life product. All results come from synthetic data and our own assumptions.</small></div>`); });
      await S('The AI only advises. People decide. Our next step is a pilot with SBI Life. Thank you for watching.', async () => { }, { gap: 1800 });
    } } };
