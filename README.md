# PehleSe

One life policy lasts about 25 years and can break in six places. PehleSe (पहले से, "beforehand") watches all six: buy, pay, life changes, silence, claim, and after the money.

Student concept for SBI Life IdeationX 3.0. It is not an SBI Life product. All people, policies, claims and branches are made up.

## Run it

```bash
pip install -r pehlese/requirements.txt
./pehlese/run.sh
```

Open http://localhost:8765. Use `./pehlese/run.sh --lan` to join with two real phones by QR code.

## Four views

| View | What it shows |
|---|---|
| Family | Six stages with 14 tools: cover gap, sales check, policy answers, lapse and offers, cost of leaving, life events, nominees, Section 45, cover finder, claim practice, claim clock, fast lane, scam check, payout plan |
| Claim practice | Two phones in sync. The nominee practises, the policyholder repairs, a real claim follows. English and Hindi |
| Control room | Call list, lapse book, fraud rings, complaint radar, fairness check, model tests, audit trail |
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
- **Assumed:** every business input except the 27.5% new-business margin that SBI Life reported for FY26.

## Tests

```bash
cd pehlese && python -m pytest -q tests
```

See [IDEATION.md](IDEATION.md) for evidence, rejected ideas and hard questions. The slides are in [PehleSe_IdeationX3_Round1.pptx](PehleSe_IdeationX3_Round1.pptx).
