# How we chose PehleSe

## The problem in one line
The person who buys life insurance never uses it. The person who has to use it has often never seen it.

## The evidence

| What we found | Number | Source |
|---|---|---|
| Money unclaimed with insurers in India (life **and** general, includes maturity money) | ₹8,973.89 crore on 28 Feb 2026 | [Outlook Money](https://www.outlookmoney.com/personal-finance/how-to-check-for-unclaimed-insurance-money), quoting the government |
| Individual death claims paid, 2024-25 | 97.82% by number, 96.29% by amount | IRDAI Annual Report 2024-25, Table I.11 |
| Individual death claims repudiated or rejected | 17,333 claims, ₹977 crore | Same table (10,494 + 6,839; 958 + 19) |
| Unfair-practice complaints against life insurers | 23,335 rose to 26,667 | Same report, Table II.16 |
| SBI Life 61st-month persistency, Q2 FY27 | 58.7%, down about 190 bps | [ICICI Direct](https://www.icicidirect.com/research/equity/blog/sbi-life-reported-mixed-performance-in-q2fy27). Another report says 58.01% |
| SBI Life renewal premium, H1 FY27 | ₹28,150 crore | [Earnings call](https://in.investing.com/news/stock-market-news/earnings-call-transcript-sbi-life-posts-strong-h1-2027-growth-as-stock-slips-065-93CH-5657614) |

Real cases that match the five checks:

- **Sold as a deposit.** A West Singhbhum commission ordered SBI Life to refund ₹4 lakh to a family that had gone to the branch for a fixed deposit ([Dec 2025](https://udaipurkiran.com/consumer-panel-orders-sbi-life-to-refund-%E2%82%B94-lakh-in-fd-mis-selling-case/)).
- **Cover lapsed quietly.** A Himachal Pradesh commission ordered ₹49.98 lakh paid after a claim was refused over a ₹2,016 premium ([Aug 2026](https://lawtrend.in/state-consumer-panel-orders-sbi-life-to-pay-rs-49-98-lakh-death-claim-after-rejecting-policy-over-rs-2016-premium-default/)).
- **Illness not declared.** In 2024 IRDAI cautioned SBI Life over 21 claims refused without enough evidence ([report](https://www.insurancemanager.org/sbi-life-insurance-fined-rs-1-crore-for-regulatory-violations-irdai-asks-insurer-to-adhere-to-rules-to-settle-death-claims/)). The ₹1 crore penalty in that order was for outsourcing and web-aggregator breaches, **not** for claims.

We could not find out if either commission order was appealed.

## Ideas we compared

Scores are our own judgement, out of 5.

| Idea | Real evidence | SBI Life need | New | Can be built | Good demo | Total |
|---|---|---|---|---|---|---|
| **PehleSe: yearly practice claim** | 5 | 5 | 5 | 4 | 5 | **24** |
| Right-sale check: stops insurance being sold as a deposit | 5 | 5 | 3 | 4 | 3 | 20 |
| Flexible premium for irregular income | 4 | 4 | 2 | 2 | 4 | 16 |
| Term cover for homemakers | 4 | 3 | 2 | 3 | 3 | 15 |
| First-job cover for young workers | 3 | 3 | 1 | 4 | 3 | 14 |

- **Right-sale check** was the strongest rival, so we built its best part into PehleSe. The first practice happens inside the 30-day free look and asks what was bought.
- **Flexible premium** needs a new product approval, and we did not find solid data linking irregular income to life policy lapses.

## Hard questions, and our answers

**Is it morbid to ask a wife to practise this?** It could feel that way, and it is the biggest risk. The invitation comes in the husband's own voice, and "This is a practice. Ramesh is fine" stays on screen. The pilot must measure how many people refuse.

**Could it put someone in danger?** The cover amount is hidden by default. The server never sends it to the nominee's phone unless the policyholder allows it. A nominee can view and test, but never change anything.

**What if he did not tell her on purpose?** Then nothing happens. The policyholder starts it, not SBI Life.

**Will honest health declarations hurt customers?** They can change the premium. SBI Life would have to promise a fair review instead of automatic cancellation. This needs its underwriting and legal teams.

**Why would SBI Life want more claims?** Paying valid claims is the promise it sells. It also gains policies saved from lapse, fewer disputes, and a verified link to a second family member.

**Has anyone done this?** We found no Indian insurer that lets a nominee test a claim. Japanese insurers such as [MetLife Japan](https://www.metlife.co.jp/customer/procedures/family_registration/) let customers register a relative as a contact, which is close but tests nothing. Our search cannot prove that nobody has tried.

**Is the AI needed?** Only for three jobs: comparing names across spellings and scripts, ranking whom to call first, and understanding spoken answers. Everything else is plain rules.

**Are the AI scores real?** They are real scores on **synthetic** data that we made. They show the method works. They do not predict results on SBI Life customers.

## What we assumed for the pilot
40% of nominees agree, 60% of those finish, 30% of practices find a fault, and each invitation costs ₹60. So 1,00,000 policies give 24,000 practices and 7,200 repairs at ₹833 each. All four inputs are guesses for the pilot to test. You can change them in the control room.

## Check before the detailed round
- Read the original IRDAI circulars: 97/06/2024 clause 41.1 (yearly check of policyholder contact and bank details) and 117/9/2024 (nominee bank details, claim timelines).
- Interview 15 to 20 real nominees. This would strengthen the entry more than any extra feature.
- Get legal advice on nominee consent under the data protection law.
