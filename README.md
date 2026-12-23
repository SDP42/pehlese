# PehleSe (पहले से, "beforehand")

**A yearly practice claim for life insurance.** The nominee practises the claim while the policyholder is alive, so faults are found and fixed in time.

> Student concept for SBI Life IdeationX 3.0. Not an SBI Life product. All people and policies are fictional.

## Run it
```bash
pip install -r pehlese/requirements.txt
./pehlese/run.sh
```
Open http://localhost:8765. Press **Play story** to watch the whole journey, or tap through both phones yourself.

To use two real phones on the same Wi-Fi, run `./pehlese/run.sh --lan` and scan the codes under **Use real phones**. Only do this on a network you trust.

## What is inside
| Part | What it does | Where |
|---|---|---|
| Two-phone story | Both phones stay in sync live, in English and Hindi | `pehlese/web` |
| Rules and API | FastAPI. Each role can only do and see what it is allowed to | `pehlese/backend` |
| Audit trail | SQLite. Each event is linked to the one before, so changes to history show up | `pehlese/backend/store.py` |
| Name model | Deep learning (PyTorch). Compares two names letter by letter, across Hindi and English | `pehlese/ml/name_model.py` |
| Silence model | XGBoost. Ranks missed premiums by how urgently someone should call, with reasons | `pehlese/ml/train_silence.py` |
| Voice model | Reads what the nominee meant in English, Hinglish or Hindi | `pehlese/ml/train_intent.py` |
| Research | Evidence, rival ideas and hard questions | `IDEATION.md` |

## Real and simulated
- **Real:** the rules, permissions, live sync, audit trail and all three trained models.
- **Simulated:** WhatsApp, the ₹1 bank test, the voice note recording, the ID check and the customer data.
- **Synthetic training data:** model scores show that the method works, not how it would perform on real customers.
- Speaking an answer uses the browser's own speech service, which may send audio to the browser maker. Typing does not.

## Test and retrain
```bash
cd pehlese && python -m pytest tests
cd ml && python train_silence.py && python train_intent.py && python train_names.py
```
