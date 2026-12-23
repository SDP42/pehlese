<div align="center">

# PehleSe · पहले से

**One life policy. Twenty-five years. Six places it can break. PehleSe finds the break *beforehand*.**

SBI Life IdeationX 3.0 · Team **Outliers**

Swayam Panchal · Jeevesh Bodhani · Rishit Lahoti · Shreyas Kale

### [▶ Open the live prototype](https://pehlese.vercel.app)

[2-minute film](https://drive.google.com/file/d/1rkdANpz3_qdpm2_Bf5SLFEI39x9yRVHE/view?usp=drive_link) · [Live walkthrough video](https://drive.google.com/file/d/1qXDwNjvP_ftjTajMdvRqpjqernGYBkRu/view?usp=drive_link) · [6-page report](https://drive.google.com/file/d/15UKTXJjauHlj_4AJtKz_YrZJ5z0XgeuB/view?usp=drive_link) · [Two-slide deck](PehleSe_IdeationX3_Round1.pptx)

<a href="https://pehlese.vercel.app"><img src="docs/screenshots/twin-on.jpg" alt="Digital twin of one policy with PehleSe switched on: 94% chance that the money reaches the family in year 12" width="100%"></a>

</div>

> Student concept for SBI Life IdeationX 3.0. It is **not** an SBI Life product. All people, policies, claims and branches are made up, and the models are trained on synthetic data.

## Contents

[All links](#all-links) · [The problem](#the-problem) · [The solution](#the-solution) · [Try it in three minutes](#try-it-in-three-minutes) · [Tour with screenshots](#tour-with-screenshots) · [The seven models](#the-seven-models) · [How it is built](#how-it-is-built) · [Business case](#business-case) · [Safety and fairness](#safety-and-fairness) · [Real, simulated, assumed](#what-is-real-simulated-and-assumed) · [Run it yourself](#run-it-yourself) · [Tests](#tests) · [Folder guide](#folder-guide) · [Sources](#sources)

## All links

| What | Link | Good to know |
|---|---|---|
| Live prototype | https://pehlese.vercel.app | The free server sleeps, so the first visit can take about a minute |
| Same prototype, straight from the server | https://pehlese.onrender.com | Use this if the first link is slow |
| 2-minute film | [Google Drive](https://drive.google.com/file/d/1rkdANpz3_qdpm2_Bf5SLFEI39x9yRVHE/view?usp=drive_link) | 3D story film made in code. Also [in this repository](PehleSe_IdeationX3_Video.mp4) |
| Live walkthrough | [Google Drive](https://drive.google.com/file/d/1qXDwNjvP_ftjTajMdvRqpjqernGYBkRu/view?usp=drive_link) | 13 min 44 s, clicks through all 33 features. Also [in this repository](PehleSe_Live_Walkthrough.mp4) |
| 6-page report | [Google Drive](https://drive.google.com/file/d/15UKTXJjauHlj_4AJtKz_YrZJ5z0XgeuB/view?usp=drive_link) | Also as [PDF](PehleSe_Report.pdf) and [Word](PehleSe_Report.docx) |
| Two-slide deck | [PDF](PehleSe_IdeationX3_Round1.pdf) and [PowerPoint](PehleSe_IdeationX3_Round1.pptx) | Slide 2 has buttons for every link |
| Idea notes | [IDEATION.md](IDEATION.md) | Evidence, rejected ideas and hard questions |
| Deployment guide | [DEPLOY.md](DEPLOY.md) | Render and Vercel, step by step |

## The problem

The person who buys life insurance never uses it. The person who has to use it has often never seen it. In between lie about 25 years in which the policy can quietly fail.

We looked for the places where it fails and found six.

| Stage | What goes wrong | Public number | Why it matters to SBI Life |
|---|---|---|---|
| **1. Buy** | The wrong cover is sold the wrong way | 26,667 unfair-practice complaints against life insurers in 2024-25 | It sells mostly through SBI branches |
| **2. Pay** | Families stop paying and lose cover and money | SBI Life month-61 persistency was 58.1% in FY26 | Renewal premium was ₹58,730 crore in FY26 |
| **3. Life changes** | Life moves on, the policy does not | 10,494 death claims repudiated in 2024-25, ₹958 crore | Old details turn into disputes years later |
| **4. Silence** | Money is waiting, but nobody knows | ₹8,974 crore unclaimed with all Indian insurers, life and general, on 28 Feb 2026 | IRDAI asks for a yearly customer check |
| **5. Claim** | Honest claims and fraud share one queue | One alleged fraud ring: ₹100 crore+ across 12 states, says UP Police | The new fraud framework began on 1 April 2026 |
| **6. After** | The money arrives, then the scam calls start | ₹47,490 crore paid on death in 2024-25. We found no public data on what families do next | The next generation of customers |

**These six are one problem.** A policy sold as a deposit is more likely to lapse. A lapse and revival restarts the three-year Section 45 clock. A wrong name or a dead bank account then blocks the claim. This link between stages is our own reasoning. We have not seen it measured.

## The solution

PehleSe is one platform that watches all six stages. Its heart is a simple new habit: **once a year, the family practises the claim while everyone is alive.** It takes about three minutes and tests five things.

| Check | Question it answers |
|---|---|
| Understands it | Does the nominee know that this is insurance, and whom to contact? |
| Name matches ID | Is the name on the policy the same as on the ID? |
| Bank account works | Does a ₹1 test payment arrive? |
| Cover in force | Is the premium still being paid? |
| Health is declared | Is there anything that could cause a dispute? |

```mermaid
flowchart LR
    B["1 Buy<br/>cover gap, sales check,<br/>policy answers"] --> P["2 Pay<br/>lapse alert, ranked offers,<br/>cost of leaving"]
    P --> C["3 Life changes<br/>events, nominees,<br/>Section 45 clock"]
    C --> S["4 Silence<br/>cover finder,<br/>claim practice"]
    S --> K["5 Claim<br/>claim clock,<br/>fast lane"]
    K --> A["6 After<br/>scam shield,<br/>payout planner"]
    S -. "faults found and repaired every year" .-> P
```

**What is new here?** We found no Indian insurer that lets a nominee test a claim. Some Japanese insurers, such as [MetLife Japan](https://www.metlife.co.jp/customer/procedures/family_registration/), let customers register a relative, which is close but tests nothing. Our search cannot prove that nobody has tried.

## Try it in three minutes

1. Open **[pehlese.vercel.app](https://pehlese.vercel.app)**. You get your own private copy, so you cannot break anyone else's.
2. **Family:** drag *Cover they have today* and watch the gap change.
3. **Digital twin:** switch **PehleSe** on. The chance that the money reaches the family in year 12 moves from 59% to 94%.
4. **Claim practice:** press **Play story** at the top right and watch both phones run the whole story.
5. **Control room:** open **Fraud rings**, turn the 3D picture, and pick a ring.
6. **Business:** move the assumptions and see when the case fails.

## Tour with screenshots

Every picture was taken from the live prototype.

### 1. Family: six stages, fourteen tools

A knot is red while a stage is untested. It turns gold once you use a tool in it.

<img src="docs/screenshots/01-family.jpg" alt="Family view: a rope with six knots, one for each stage" width="100%">

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screenshots/stage-1-buy.jpg" alt="Buy stage"><br><b>Buy.</b> <i>Cover gap</i> adds living costs, loans and education, then subtracts what the family has. <i>Sales check</i> reads what was said at the counter and puts a risky sale on hold. <i>Ask the policy</i> quotes the exact clause and never writes its own answer.</td>
<td width="50%" valign="top"><img src="docs/screenshots/stage-2-pay.jpg" alt="Pay stage"><br><b>Pay.</b> The lapse model gives the chance of stopping in the next 90 days, with reasons. It then tries each offer on the same customer and ranks them. If the policy was wrong from the start, it suggests a fair exit. <i>Cost of leaving</i> shows the loss in rupees.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/stage-3-change.jpg" alt="Life changes stage"><br><b>Life changes.</b> Pick an event such as a home loan and get a to-do list. <i>Nominee shares</i> catches totals that are not 100% and children with no adult named. The <i>Section 45 clock</i> counts the days until the policy can no longer be questioned.</td>
<td valign="top"><img src="docs/screenshots/stage-4-silence.jpg" alt="Silence stage"><br><b>Silence.</b> <i>Cover finder</i> reads bank statement lines and spots forgotten covers, including low-cost government schemes. The text is not saved. From here you open the claim practice.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/stage-5-claim.jpg" alt="Claim stage"><br><b>Claim.</b> <i>Claim clock</i> uses the 15-day limit, or 45 days with an investigation, and works out the interest owed if it is late. <i>Fast lane</i> sorts 900 simulated claims: pay fast, one more paper, or a person checks.</td>
<td valign="top"><img src="docs/screenshots/stage-6-after.jpg" alt="After stage"><br><b>After.</b> <i>Scam shield</i> warns about OTP requests, fees and "money doubling" messages in English and Hinglish. <i>Payout planner</i> shows how long the money lasts with and without a plan.</td>
</tr>
</table>

### 2. Claim practice: two phones in sync

Ramesh bought the policy. Sunita is the nominee. The rope between them holds the five checks. It works in English and Hindi, and on two real phones by QR code.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screenshots/practice-1-start.jpg" alt="Start of the practice"><br><b>1. He has a policy, she has no idea.</b> Ramesh chooses if she may see the amount and if she may be contacted when he goes silent.</td>
<td width="50%" valign="top"><img src="docs/screenshots/practice-2-invite.jpg" alt="Invitation on Sunita's phone"><br><b>2. The invitation comes with his message.</b> "This is a practice. Ramesh is fine" stays on screen. She can say "not now" and nothing is stored.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/practice-3-faults.jpg" alt="Three faults found"><br><b>3. Three hidden faults appear.</b> Her name differs from her ID, the bank account is inactive, and the cover is at risk. The score is 20 out of 100.</td>
<td valign="top"><img src="docs/screenshots/practice-4-ready.jpg" alt="All five checks repaired"><br><b>4. Ramesh repairs each fault with one tap.</b> The family is now 100 out of 100 claim-ready.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/practice-5-silence.jpg" alt="Silence two years later"><br><b>5. Two years later, silence.</b> A premium is missed. The silence model sees a possible family emergency, and a trained person calls Sunita.</td>
<td valign="top"><img src="docs/screenshots/practice-6-claim.jpg" alt="Claim filed the same evening"><br><b>6. The real claim takes one evening.</b> Name and account are already verified. Only the death certificate is needed.</td>
</tr>
</table>

### 3. Digital twin: 2,000 possible futures

The twin is a 3D copy of one policy. The server lives the next 25 years 2,000 times, with and without PehleSe, using the same luck in both. Each thread is one future. A falling thread is a family that never gets the money.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screenshots/twin-off.jpg" alt="Twin without PehleSe, 59%"><br><b>Without PehleSe:</b> 59% chance that the money reaches Sunita if Ramesh dies in year 12.</td>
<td width="50%" valign="top"><img src="docs/screenshots/twin-family.jpg" alt="Close view of the family and five sensors"><br><b>The family up close,</b> with one sensor for each check. The sensors follow the claim practice live: repair a fault on the phone and it changes here.</td>
</tr>
</table>

You can add life events, break or repair each check, change the premium, and play all 25 years. **59% and 94% are simulation results that depend on our assumptions**, above all that 85% of families do the yearly practice. The view lists every assumption.

### 4. Control room: for SBI Life staff

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screenshots/room-calls.jpg" alt="Call list"><br><b>Call first.</b> 400 silent customers, ranked by the chance of a family emergency, with reasons for each score.</td>
<td width="50%" valign="top"><img src="docs/screenshots/room-lapse.jpg" alt="Customers who may stop paying"><br><b>Stopping soon.</b> 6,000 customers scored before a premium is missed, with the offer most likely to help.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/room-rings.jpg" alt="Fraud rings in 3D"><br><b>Fraud rings.</b> Each dot is a claim. Lines mean a shared phone, account, agent, certifier or address. A person checks every ring.</td>
<td valign="top"><img src="docs/screenshots/room-complaints.jpg" alt="3D city of branches"><br><b>Complaints.</b> 48 branches as a city. A tower is tall when complaints are above that branch's own normal level. It found all 3 planted problems, with 1 false alarm.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/room-fair.jpg" alt="Fairness before correction"><br><b>Fairness, before.</b> The model never sees where people live, yet it finds lapses in villages and towns at different rates: a 17-point gap.</td>
<td valign="top"><img src="docs/screenshots/room-fair-on.jpg" alt="Fairness after correction"><br><b>Fairness, after.</b> One switch brings the gap below 1 point with the same number of calls. The cost: fewer villagers get a call.</td>
</tr>
<tr>
<td valign="top"><img src="docs/screenshots/room-models.jpg" alt="Try the models"><br><b>Try the models.</b> Type two names in English or Hindi script, or what a nominee might say, and see the answer.</td>
<td valign="top"><img src="docs/screenshots/room-audit.jpg" alt="Audit trail"><br><b>Audit trail.</b> Every step is linked to the one before it by a SHA-256 hash, so a changed entry breaks the chain.</td>
</tr>
</table>

### 5. Business: a case you can attack

<img src="docs/screenshots/business.jpg" alt="Business view with yearly result, assumptions, sensitivity and 4,000 simulations" width="100%">

## The seven models

All scores are on **synthetic** test data that we made. They show that the method works. They do not predict results on SBI Life customers.

| Model | Job | Result | Compared with |
|---|---|---|---|
| Graph neural network (PyTorch) | Find linked fraud claims | 85% found while delaying 1% of honest claims | 36% judging claims alone, 72% counting links |
| Letter-grid neural network (PyTorch) | Match names across spellings and scripts | 98% correct on 4,000 unseen pairs | 93% rule-based |
| XGBoost | Who may stop paying in 90 days | 53% of lapses found in 20% of calls | 27% by past late payment |
| XGBoost | Why a customer is silent | 96% of emergencies in 10% of calls | 12% by most overdue |
| Text model | Risky sales talk | 13 of 15 caught, 1 false alarm in 9 | Small test we wrote |
| Text model with rules | Scam messages | 9 of 10 by the model, 10 of 10 with rules | Small test we wrote |
| Text model | What the nominee means | 30 of 30 | Small test we wrote |

- **Name model:** it lays two names out as a letter-by-letter grid, and a small CNN reads the pattern. It has 299,857 parameters and was trained on 80,000 pairs.
- **Graph network:** two rounds of message passing, with separate weights for each kind of shared trace. The fair gain is 13 points, because simple link counting already finds 72%.
- **Reasons:** both XGBoost models show what pushed each score up or down.
- **On the server:** the two neural networks are trained in PyTorch but run in plain NumPy ([`ml/nets.py`](pehlese/ml/nets.py)), so the server needs only about 200 MB.

## How it is built

```mermaid
flowchart TB
    subgraph Browser
        UI["Main screen<br/>vanilla JS + three.js"]
        R["Ramesh's phone<br/>/p/ramesh"]
        N["Sunita's phone<br/>/p/sunita"]
    end
    V["Vercel<br/>serves the pages"]
    subgraph Render
        API["FastAPI<br/>access rules, live events"]
        J["Claim practice<br/>state machine"]
        E["22 tools and the twin<br/>rules and maths"]
        M["7 models<br/>NumPy, XGBoost, scikit-learn"]
        DB[("SQLite<br/>hash-linked audit log")]
    end
    UI --> V
    R --> API
    N --> API
    V -- "/api" --> API
    API --> J --> DB
    API --> E --> M
    J --> M
    API -. "live updates (SSE)" .-> UI
```

| Layer | What we used |
|---|---|
| Pages | HTML, CSS and vanilla JavaScript with no build step. 3D with [three.js](https://threejs.org). The practice rope is our own small physics simulation |
| Server | Python 3.12, FastAPI, Server-Sent Events for live sync, SQLite |
| Models | PyTorch, XGBoost, scikit-learn for training. NumPy, XGBoost and scikit-learn on the server |
| Hosting | Render (server, Singapore) and Vercel (pages), both on free plans |

**Privacy online:** each visitor gets a separate copy of the demo that is kept only in memory. It is cleared when the server restarts or sleeps.

<details>
<summary><b>API reference</b></summary>

All calls except `session`, `health` and `metrics` need a role key. The three roles are `ramesh`, `sunita` and `ops`.

| Call | What it does |
|---|---|
| `GET /api/session` | Starts a private demo and returns the role keys |
| `GET /api/health` | Says if the server is awake |
| `GET /api/state` | The practice, filtered by role |
| `POST /api/act` | One step of the practice. The server refuses steps by the wrong person or at the wrong time |
| `POST /api/reset` | Starts the practice again |
| `GET /api/stream` | Live updates |
| `GET /api/audit` | Audit trail, and whether the chain is intact |
| `GET /api/queue` | Ranked call list |
| `GET /api/metrics` | Test results of the models |
| `POST /api/ai/name`, `/api/ai/intent` | Name match, and meaning of a reply |
| `POST /api/tool/{name}` | `need`, `sale`, `ask`, `rescue`, `leaving`, `life`, `nominees`, `section45`, `find`, `clock`, `scam`, `payout`, `twin`, `business` |
| `GET /api/radar/{name}` | `book`, `rings`, `complaints`, `fairness`, `inputs` |
| `GET /api/qr/{role}` | QR code to open a phone view |

</details>

## Business case

Families pay nothing. SBI Life pays for the platform and gains from policies that stay alive, added cover and less fraud.

| Result over eight years | Base case |
|---|---|
| Value at a 12% discount rate | about **₹11 crore** |
| First yearly profit | Year 4 |
| All money recovered | Year 6 |
| Policies kept alive in year 5 | about 18,800 |
| Same calls made at random, without AI ranking | about **−₹33 crore** |
| Simulated cases that end in a gain (4,000 runs) | **62%** |

**The case is not safe, and we say so.** It breaks even when about 13 in 100 of the called customers who would have left decide to stay. That is our stop rule.

| Proposed pilot | What we would do | What we would learn |
|---|---|---|
| Months 0 to 3 | 100 branches and 10,000 families. Interview nominees, agree the legal and consent rules | Do families accept a practice? |
| Months 4 to 12 | 1 lakh policies, half with PehleSe and half without | Does it keep policies alive? |
| Years 2 to 5 | Grow to 25 lakh policies if the pilot works | Does the gain hold at scale? |

## Safety and fairness

- **AI never decides alone.** It ranks, explains and asks. It never pays, refuses or cancels. A person checks every linked claim.
- **The policyholder stays in control.** Ramesh starts the practice. The cover amount is hidden by default, and the server does not send it to Sunita's phone unless he allows it.
- **The nominee can test but not change.** She can stop at any time.
- **Hard news is confirmed.** If a reply sounds like a death, PehleSe asks before it does anything.
- **The lapse score may only trigger help.** It must never change a price, a claim or a cover.
- **Fairness is measured and shown,** with the cost of correcting it.

The biggest open risk is that a practice claim feels morbid. The pilot must count how many people refuse. More hard questions are in [IDEATION.md](IDEATION.md).

## What is real, simulated and assumed

| | |
|---|---|
| **Real** | The server, access rules, audit chain, trained models, live sync, and the maths behind every tool |
| **Simulated** | All customer, claim and branch data, the ₹1 bank test, WhatsApp, ID checks, and calls by staff |
| **Assumed** | Every business input except the 27.5% new-business margin that SBI Life reported for FY26. In the twin, every yearly rate except the chance of stopping, which comes from our lapse model |

## Run it yourself

You need Python 3.12.

```bash
git clone https://github.com/SDP42/pehlese.git
cd pehlese
pip install -r pehlese/requirements.txt
./pehlese/run.sh
```

Open http://localhost:8765.

**With two real phones** on the same Wi-Fi, run `./pehlese/run.sh --lan`, then choose *Use real phones* in the claim practice and scan the codes. On the live site the codes work from any network.

**Put it online:** follow [DEPLOY.md](DEPLOY.md). [`render.yaml`](render.yaml) and [`pehlese/vercel.json`](pehlese/vercel.json) hold the settings.

**Train the models again:** run the `train_*.py` files in `pehlese/ml`, then `export_nets.py` to update the NumPy weights.

## Tests

```bash
cd pehlese
python -m pytest -q tests
```

73 tests pass. They cover the practice rules, access by role, the audit chain, every tool, the models, the twin, and private rooms for online visitors.

## Folder guide

```text
.
├── README.md, IDEATION.md, DEPLOY.md, VIDEO_SCRIPT.md
├── PehleSe_IdeationX3_Round1.pptx / .pdf   two-slide deck
├── PehleSe_Report.pdf / .docx          six-page report
├── PehleSe_IdeationX3_Video.mp4        2-minute film
├── PehleSe_Live_Walkthrough.mp4        every feature, live
├── render.yaml                         server settings for Render
├── docs/screenshots/                   pictures in this file
├── pehlese/
│   ├── backend/                        FastAPI server
│   │   ├── app.py                      calls, roles, private rooms
│   │   ├── journey.py                  claim practice rules
│   │   ├── engines.py                  family tools
│   │   ├── radar.py                    lapse, rings, complaints, fairness
│   │   ├── twin.py, business.py        simulations
│   │   ├── ai.py                       loads the models
│   │   └── store.py                    storage and audit chain
│   ├── ml/                             data makers, training, saved models
│   ├── web/                            pages, rope and 3D scenes
│   ├── tests/
│   └── vercel.json                     page settings for Vercel
└── video/                              source of both videos
    └── walkthrough/                    recorder for the live walkthrough
```

## Sources

- IRDAI Annual Report 2024-25: death claims (Table I.11), complaints (Table II.16) and benefits paid
- [SBI Life annual report FY26](https://www.sbilife.co.in/web/annual-reports-fy-2025-26) and [FY26 results, ICICI Direct](https://www.icicidirect.com/research/equity/finace/sbi-life-insurance-fy26-results-navigated-well-in-a-challenging-year)
- [Unclaimed insurance money, Outlook Money](https://www.outlookmoney.com/personal-finance/how-to-check-for-unclaimed-insurance-money)
- [IRDAI fraud guidelines 2025, TaxGuru](https://taxguru.in/corporate-law/irdai-insurance-fraud-monitoring-framework-guidelines-2025.html)
- [Sambhal fraud ring, The420](https://the420.in/insurance-murder-scam-sambhal-100-crore-12-states-police-ed/)

The full list, with court cases and what we could not confirm, is in [IDEATION.md](IDEATION.md).

## Credits

[three.js](https://threejs.org) is used under the MIT licence and stored in `pehlese/web/vendor`. The film and the walkthrough use computer voices.

Made by **Team Outliers**: Swayam Panchal, Jeevesh Bodhani, Rishit Lahoti and Shreyas Kale.
