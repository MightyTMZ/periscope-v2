# Periscope

Give it a company's website. It researches the company, tries to disprove its own conclusions, and shows you the few that matter, each traceable to a quote.

## Run it

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
echo 'OPENROUTER_API_KEY=...' > .env
.venv/bin/python -m app.server      # http://127.0.0.1:8000
.venv/bin/python -m pytest          # tests; no network or API key needed
```

Investigations are saved in `periscope.db`. Optional settings in `.env`: `PERISCOPE_BUDGET_USD` (default 3, per investigation), `PERISCOPE_THINKER_MODEL`, `PERISCOPE_READER_MODEL`, `PORT`.

## How it works

`app/pipeline.py` is the research loop: read the company, form rival hypotheses, send out researchers, follow gaps and leads, connect, challenge, edit. Its prompts draw on `research_taxonomy.py` and `analysis_taxonomy.py`.

Some rules are enforced in code, not left to a model:

- Periscope fetches each page itself and drops any observation whose quote isn't on the page. Pages it can't open are kept as weak evidence and labelled "Not checked".
- An insight must cite at least one checked observation, and must go through the skeptic, which never sees the original reasoning.
- An inference from a single site can't be rated high confidence.
- Research stops at half the budget so there is money left to analyse. Calls already in flight can overshoot slightly.
