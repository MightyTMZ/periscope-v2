# Periscope

Give it a company's website. It researches the company, tries to disprove its own conclusions, and shows you the few that matter, each traceable to a quote.

## Run it

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
echo 'OPENROUTER_API_KEY=...' > .env
.venv/bin/python -m app.server      # http://127.0.0.1:8000
.venv/bin/python -m pytest          # tests; no network or API key needed
```

Optional settings in `.env`: `PERISCOPE_BUDGET_USD` (default 3, per investigation), `PERISCOPE_THINKER_MODEL`, `PERISCOPE_READER_MODEL`, `PERISCOPE_DB` (database path), `PORT`.

### Where investigations are saved

`periscope.db` is a local SQLite file, created automatically, that keeps your investigations across restarts. Each one is a single JSON document holding its sources, observations, insights, brief and follow-up questions. The file is gitignored, so back it up yourself if you care about it: deleting it erases your past investigations.

## How it works

`app/pipeline.py` is the research loop: read the company, form rival hypotheses, send out researchers, follow gaps and leads, connect, challenge, edit. Its prompts draw on `research_taxonomy.py` and `analysis_taxonomy.py`.

Some rules are enforced in code, not left to a model:

- Periscope fetches each page itself and drops any observation whose quote isn't on the page. Pages it can't open are kept as weak evidence and labelled "Not checked".
- An insight must cite at least one checked observation, and must go through the skeptic, which never sees the original reasoning.
- An inference from a single site can't be rated high confidence.
- Research stops at half the budget so there is money left to analyse. Calls already in flight can overshoot slightly.


## Intellectual Foundation (Expert-Inspired Approach)

The principle that Periscope v2 operates on is drew from, but not reproduced verbatim from, six foundational books: 

- *The Secret Language of Competitive Intelligence: How to See Through and Stay Ahead of Business Disruptions, Distortions, Rumors, and Smoke Screens* — Leonard M. Fuld
- *How to Measure Anything: Finding the Value of Intangibles in Business* — Douglas W. Hubbard
- *Superforecasting: The Art and Science of Prediction* — Philip E. Tetlock and Dan Gardner
- *Competitive Strategy: Techniques for Analyzing Industries and Competitors* — Michael E. Porter
- *The Craft of Research* — Wayne C. Booth, Gregory G. Colomb, Joseph M. Williams, Joseph Bizup, and William T. FitzGerald
- *Peripheral Vision: Detecting the Weak Signals That Will Make or Break Your Company* — George S. Day and Paul J. H. Schoemaker

<p align="center">
  <img width="16%" src="https://github.com/user-attachments/assets/dfe3caaa-a0a8-413f-8f9b-8fae58c2f564" />
  <img width="16%" src="https://github.com/user-attachments/assets/bbb1d57b-22f5-405c-a2fb-f420359deb0c" />
  <img width="16%" src="https://github.com/user-attachments/assets/7c6f38c9-fc59-46c6-8f99-c6df21655bcd" />
  <img width="16%" src="https://github.com/user-attachments/assets/8cfee8c9-5885-4ba0-b5aa-a1f9444a4a9d" />
  <img width="16%" src="https://github.com/user-attachments/assets/dba57e51-7177-42e3-9328-2dc3500fd495" />
  <img width="16%" src="https://github.com/user-attachments/assets/bc0e9a43-3604-4590-a863-40c71dc106c3" />
</p>

Their principles and methodologies are translated into the architecture and decision-making processes of Periscope's multiagent AI system (from how agents investigate leads and evaluate evidence to how they challenge assumptions, recognize weak signals, quantify uncertainty, and ultimately determine what matters)
