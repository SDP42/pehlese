# PehleSe: from one problem to six

**Version 2, December 2026.** Our first idea, a yearly claim practice, was real but small. This version follows one policy for its whole life and treats six linked problems as one. The first round of notes is kept below.

## The question we asked again
If we solved the claim completely, how much would change? Life insurers paid ₹47,490 crore on death in 2024-25. In the same year ₹2,33,299 crore left through surrender and withdrawal, about five times as much (IRDAI Annual Report 2024-25). Some of that is planned. A lot of damage still happens long before any claim.

## Six stages, six problems

| Stage | Evidence | Link to SBI Life | What we built |
|---|---|---|---|
| Buy | 26,667 unfair-practice complaints in 2024-25, up 14% | Sells mostly through SBI branches | Cover gap, sales-talk check, policy answers |
| Pay | SBI Life month-61 persistency 58.1% in FY26 | Renewal premium ₹58,730 crore in FY26 | Lapse model, ranked offers, cost of leaving |
| Life changes | 10,494 death claims repudiated, ₹958 crore | Disputes and court cases | Life events, nominee shares, Section 45 clock |
| Silence | ₹8,974 crore unclaimed, all insurers | Yearly customer check asked by IRDAI | Claim practice, cover finder, call list |
| Claim | ₹100 crore+ ring across 12 states, says UP Police | New fraud framework since 1 April 2026 | Late-claim interest, fast lane, ring map |
| After | We found no public data on what families do next | Next generation of customers | Scam shield, payout planner |

## What makes it one idea and not six
The stages feed each other. A deposit-style sale raises the lapse score. A lapse and revival restarts the three-year Section 45 clock. The claim practice corrects the name and account that the claim will need. This link between stages is our own reasoning. We have not seen it measured.

## What we learned by building it
1. **Our first business design lost money.** Contacting everyone at ₹60 a policy gave about −₹19 crore over five years. A cheap digital check for all plus calls only for the riskiest 20% gives about ₹11 crore over eight years. The same calls made at random lose ₹33 crore.
2. **The case is not safe.** Only 62% of simulated cases gain. It breaks even when about 13 in 100 of the called customers who would have left stay. That is the pilot's stop rule.
3. **The lapse model was unequal.** It never sees place, yet it found 60% of lapses in villages and 43% in towns. Separate thresholds bring the gap below 1 point, but fewer villagers then get a call.
4. **A graph network earns its place.** It finds 85% of ring claims with 1 in 100 honest claims delayed. Judging claims alone finds 36%. Counting shared links finds 72%, so the fair gain is 13 points.
5. **Do not build another voice bot.** SBI Life already has one coming with Sarvam AI. PehleSe should feed it.

6. **A twin shows what a score cannot.** In our simulation the chance that the money reaches Sunita in year 12 rises from 59% to 94% with PehleSe. That result depends on our assumptions, above all that 85% of families do the yearly practice. A pilot must replace them.

## Hard questions
- **Does an offer cause the customer to stay?** We do not know. The model only shows how the score moves. Half of the pilot must go without PehleSe.
- **Are the model scores real?** They are real tests on synthetic data that we designed. They show the method works, not how it performs on SBI Life customers.
- **Could the lapse score hurt people?** It may only trigger help. It must never change a price, a claim or a cover.
- **What if the policy was wrong from the start?** The tool says so and suggests a fair exit.

## Sources for version 2
- [IRDAI consultation paper on surrender, via Upstox](https://upstox.com/news/personal-finance/insurance/life-insurance-surrender-value-in-2026-how-much-you-get-if-you-exit-early-and-what-irdai-wants-to-change/article-201394/)
- [Surrenders in FY26, BW Businessworld](https://www.businessworld.in/article/life-insurance-policy-surrenders-rise-to-39-of-total-payouts-in-fy26-617807)
- [SBI Life annual report FY26](https://www.sbilife.co.in/web/annual-reports-fy-2025-26) and [FY26 results, ICICI Direct](https://www.icicidirect.com/research/equity/finace/sbi-life-insurance-fy26-results-navigated-well-in-a-challenging-year)
- [IRDAI fraud guidelines 2025](https://taxguru.in/corporate-law/irdai-insurance-fraud-monitoring-framework-guidelines-2025.html)
- [Sambhal fraud ring, The420](https://the420.in/insurance-murder-scam-sambhal-100-crore-12-states-police-ed/) and [The Week](https://www.theweek.in/wire-updates/national/2025/06/05/des37-up-insurance-scam-probe.html)
- [SBI Life and Sarvam AI, Elets BFSI](https://bfsi.eletsonline.com/sarvam-ai-partners-with-sbi-life-to-deploy-multilingual-ai-at-national-scale/)
- [RBI bank rate, December 2026, The Statesman](https://www.thestatesman.com/business/rbi-monetary-policy-december-2026-repo-rate-raised-by-50-bps-to-6-gdp-forecast-upgraded-1503670520.html)
- [EDLI scheme 2026, Upstox](https://upstox.com/learning-center/personal-finance/employees-deposit-linked-insurance-2026-all-you-need-to-know/article-1834/)

---

# Version 1 notes: the claim practice

## How we chose PehleSe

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
