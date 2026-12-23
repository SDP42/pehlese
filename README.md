# PehleSe

Team Outliers: Swayam Panchal, Jeevesh Bodhani, Rishit Lahoti, Shreyas Kale

One life policy lasts about 25 years and can break in six places. PehleSe (पहले से, "beforehand") watches all six: buy, pay, life changes, silence, claim, and after the money.

Student concept for SBI Life IdeationX 3.0. It is not an SBI Life product. All people, policies, claims and branches are made up.

**Try it live: https://pehlese.vercel.app** (the free server sleeps, so the first visit can take about a minute)

Watch: [2-minute film](https://drive.google.com/file/d/1rkdANpz3_qdpm2_Bf5SLFEI39x9yRVHE/view?usp=drive_link) | [live walkthrough](https://drive.google.com/file/d/1qXDwNjvP_ftjTajMdvRqpjqernGYBkRu/view?usp=drive_link) | read the [6-page report](https://drive.google.com/file/d/15UKTXJjauHlj_4AJtKz_YrZJ5z0XgeuB/view?usp=drive_link)

## Run it

```bash
pip install -r pehlese/requirements.txt
./pehlese/run.sh
```

Open http://localhost:8765. Use `./pehlese/run.sh --lan` to join with two real phones by QR code.

## Put it online

`render.yaml` runs the server on Render and `pehlese/vercel.json` serves the pages from Vercel, which passes `/api` on to Render. Online, `PEHLESE_PUBLIC=1` gives every visitor a private copy of the demo that is kept only in memory. The two networks are trained in PyTorch and run in NumPy (`ml/nets.py`), so the server needs about 200 MB. After training again, run `ml/export_nets.py`.

## Five views

| View | What it shows |
|---|---|
| Family | Six stages with 14 tools: cover gap, sales check, policy answers, lapse and offers, cost of leaving, life events, nominees, Section 45, cover finder, claim practice, claim clock, fast lane, scam check, payout plan |
| Digital twin | A 3D copy of one policy, linked live to the claim practice. The server lives 25 years 2,000 times, with and without PehleSe. Add life events, break or repair the five checks, and watch the futures change |
| Claim practice | Two phones in sync. The nominee practises, the policyholder repairs, a real claim follows. English and Hindi |
| Control room | Call list, lapse book, fraud rings in 3D, a 3D city of 48 branches, fairness check, model tests, audit trail |
| Business | Eight-year case with moving assumptions, 4,000 simulations and the effect of AI ranking |

## Seven models

| Model | Job | Result on our synthetic test | Compared with |
|---|---|---|---|
| Graph network (PyTorch) | Linked fraud claims | 85% found at 1% honest claims delayed | 36% judging claims alone, 72% counting links |
| Letter network (PyTorch) | Names across scripts | 98% | 93% rule-based |
| XGBoost | Who stops paying | 53% found in 20% of calls | 27% by past late payment |
| XGBoost | Why a customer is silent | 96% of emergencies in 10% of calls | 12% by most overdue |
| Text model | Risky sales talk | 13 of 15 caught, 1 false alarm in 9 | small test we wrote |
| Text model and rules | Scam messages | 9 of 10 by the model, 10 of 10 with rules | small test we wrote |
| Text model | What the nominee means | 30 of 30 | small test we wrote |

## Real and simulated

- **Real:** the server, access rules, hash-linked audit log, trained models, the maths behind every tool, and live sync.
- **Simulated:** all data, the bank ₹1 test, WhatsApp, ID checks, and calls by staff.
- **Digital twin:** the yearly chance of stopping comes from our lapse model. All other yearly rates are assumptions, listed inside the view.
- **Assumed:** every business input except the 27.5% new-business margin that SBI Life reported for FY26.

## Tests

```bash
cd pehlese && python -m pytest -q tests
```

## Film

[PehleSe_IdeationX3_Video.mp4](PehleSe_IdeationX3_Video.mp4) is a two-minute 3D film made in code. The source is in `video/`: `voice.py` speaks the lines (macOS), `sound.py` makes the music and effects, and `render.mjs` draws the frames.

[PehleSe_Live_Walkthrough.mp4](PehleSe_Live_Walkthrough.mp4) clicks through all 33 features on the running prototype, with narration and chapters. The recorder is in `video/walkthrough/`: `chapters.mjs` holds the script and the clicks, `film.sh` films, and `assemble.py` adds the sound.

The 3D views use [three.js](https://threejs.org) under the MIT licence, stored in `pehlese/web/vendor`.

See [IDEATION.md](IDEATION.md) for evidence, rejected ideas and hard questions. The slides are in [PehleSe_IdeationX3_Round1.pptx](PehleSe_IdeationX3_Round1.pptx). The six-page report is in [PDF](PehleSe_Report.pdf) and [Word](PehleSe_Report.docx).
