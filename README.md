# Job Matcher

Type a job request in plain English. An LLM (NVIDIA NIM, `qwen/qwen4-35b-a3b`)
calls `search_jobs(filters)` via function calling. The filters are validated
with Pydantic (`JobFilters`). Each match is returned with a one-line reason
that uses only that job's own data. It never invents jobs.

## Setup
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    cp .env.example .env   # paste your NVIDIA key (build.nvidia.com)

## Run
    .venv/bin/python nim_agent.py          # demo query
    .venv/bin/python run_evals.py          # all 3 suites, 4 queries in parallel
    .venv/bin/python run_evals.py eval_real

## Real data
Download `postings.csv` from Kaggle (arshkon/linkedin-job-postings) to
`data/raw.csv`, then run `python convert.py` (writes data/jobs_real.json).

## Files
- filters.py: `JobFilters` model
- jobs.py, jobs.json: data and `search_jobs()`
- nim.py: NVIDIA client with retry
- nim_agent.py: function-calling loop and reasons
- convert.py: Kaggle CSV to our schema
- eval.py, eval_real.py, eval_holdout.py: 12 queries each
- argcheck.py: checks the filters the model sent (for 0-job cases)

## Results
12/12 on all three suites in the latest run. Over 3 repeated runs
(36 queries each round) it was about 90% stable: the model sometimes
drops the `skills` filter or puts a skill in `title_keywords`.
Expected ids in eval_real and eval_holdout are computed by code from
hand-written filters, so they test the LLM layer, not the filters.
Free-tier models can return 429/503; re-run if so.
