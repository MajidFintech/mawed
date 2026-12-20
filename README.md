# Mawed: Collections and Cash for Small Businesses

## About (English)

**The problem:** Many small businesses in Saudi Arabia struggle to follow up on unpaid invoices (Visa 2026 report: 30% of the sample).

**What I built:** A daily app that ranks which invoices to collect first and shows expected cash for the next 30 days, with 7-day and 14-day delay scenarios.

**Tools:** JavaScript, local storage, Python, Playwright

**Result:** Works with demo data. Browser tests pass on 4 screen sizes and it rejects overpayments and duplicate invoices. Not yet tested with real customers.

**How to run:** Open `index.html`, or run `python -m http.server 8000`.

> Built with the help of AI tools. I reviewed the code, ran the tests and checked the numbers myself.

---

## Details

### MAWED
Open index.html in a normal browser, or run python -m http.server 8000 and open localhost:8000. Local prototype, no authentication, sync, encryption, bank or tax-invoice integration. Demo data only. Use backups; do not enter sensitive corporate data. Forecast is deterministic and daily net; not a probability model.

Four-agent runner: install openai, set OPENAI_API_KEY and OPENAI_MODEL to your available Responses API model. API fees may apply. Run:
python agents.py --brief "Build an Arabic SME receivables app" --evidence evidence.md --output run01
Four roles are separate model calls; supervisor passes outputs and allows one revision. No automatic execution or production approval. Runner tested with mock calls, not live API.

Test: pip install playwright. python test_app.py (adjust Chromium path if needed). Browser tests use set_content and a mocked localStorage because the environment blocks navigation; persistence on actual browser origin not verified. No real customer tests yet.
