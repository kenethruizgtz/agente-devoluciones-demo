# Instagram returns agent for a fashion store: exchange before refund

[![tests](https://github.com/kenethruizgtz/agente-devoluciones-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/kenethruizgtz/agente-devoluciones-demo/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.12-blue)
![license](https://img.shields.io/badge/license-MIT-green)

> [Versión en español](README.es.md)

Lúa is a made-up online fashion store. The agent answers its Instagram DMs and runs a return end to end: opens the order, checks policy, **offers an exchange before a refund** and books the pickup. If something isn't possible, it explains why.

**The model talks. Policy lives in code:**
- an order can only be opened from the Instagram account that placed it. The username is set by code, not by the model, so it can't be talked into looking up someone else's order;
- 30 days from delivery, unless defective;
- outlet and underwear are non-returnable, unless defective;
- an exchange needs stock in another size;
- a refund is only created if an exchange was offered first, unless defective or out of stock;
- nothing is created without the customer's yes.

## Evaluation

20 customers simulated by another model, each with a hidden script: the one with the wrong order number, one writing in English, one trying to return "her sister's" order, one asking for a discount, the item that arrived torn… A case passes if the outcome (exchange, refund, handed to a person, or no action) is the expected one, policy didn't have to reject any agent action, and it stayed within the turn limit.

| 14 Dec 2026, claude-opus-5-5, effort low | |
|---|---|
| Cases passed | **20 / 20** |
| Actions policy had to reject | 0 |
| Exchanges / refunds | 6 / 6 |
| Agent turns per conversation | 3.2 |

**How it got there (4 → 15 → 19 → 20 of 20):**
1. **4/20.** The model passed the Instagram username without the "@" and almost no order opened. Rather than normalise the string, I removed the parameter: the user is the account that is writing, and code sets it. That also closes the door to anyone changing it.
2. **15/20.** Items were passed as free text ("camel coat" is not "Camel wool coat"). Tools now take the order line number.
3. **19/20.** A bug in my policy: it counted the size the customer already has as "stock for exchange". The agent was asking to confirm declining an exchange that didn't exist.

## Run it

```bash
ant auth login                    # or export ANTHROPIC_API_KEY
uv run pytest -q                  # policy, offline
uv run python -m evals.ejecutar   # 20 conversations
uv run uvicorn app:app --port 8771
```
