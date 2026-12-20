# Job Matcher

## What is this?

Job Matcher is a small search tool for jobs and internships. Instead of filling in
filters on a website, you just type what you want in plain English:

    > remote python internship paying at least 20000
    [1] Python Developer Intern, Zentrix: Remote, uses Python and SQL, pays 20000.
    [5] Machine Learning Intern, Neuronix: Remote, uses Python and PyTorch, pays 30000.

You get back the matching jobs, each with a one-line reason why it matches.

## The basic idea

A language model (LLM) is good at understanding messy human requests, but it is bad at
being trusted with facts: if you ask it for jobs, it may invent some. So the work is
split into two parts:

1. **The LLM understands.** It reads your request and turns it into structured filters
   such as `skills = python`, `remote = true`, `min_stipend = 20000`.
2. **Plain Python searches.** A normal function, `search_jobs()`, applies those filters
   to a real list of jobs (`jobs.json`) and returns the matches.

The LLM then writes a one-line reason for each job, but it is only allowed to use the
jobs the search returned and the data inside them. It never sees a job that was not
returned, so it has nothing to invent from.

    your request --> LLM --> filters --> search_jobs() --> real jobs --> LLM --> one-line reasons

The filters are checked with Pydantic, so a malformed answer from the model is caught
before it reaches the search. The step-by-step details and file-by-file explanation are
in [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

## Quick start

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    cp .env.example .env              # add NVIDIA_API_KEY (free at build.nvidia.com)
    .venv/bin/python nim_agent.py     # runs a demo query
    .venv/bin/python run_evals.py     # runs all eval suites (about 3 minutes)

Use your own data with `JOBS_FILE=path/to/jobs.json`. Jobs need these fields:
`id, title, company, location, remote, skills, stipend, description`.

## The API

The model is called through NVIDIA's free endpoint (build.nvidia.com). It is
OpenAI-compatible, so the normal `openai` Python package works. Only two things change:

- `base_url = "https://integrate.api.nvidia.com/v1"`
- `api_key` comes from `NVIDIA_API_KEY` in `.env` (never committed)

Each call is `client.chat.completions.create(model, messages, tools, temperature=0)`.
Free-tier limits mean slow replies or 429/503 errors, so `nim.py` retries with backoff.
To use another OpenAI-compatible provider, change the base URL, key and model name in
`nim.py`.

## Real data

`convert.py` maps the Kaggle
[LinkedIn Job Postings](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings)
file to that schema. Save `postings.csv` as `data/raw.csv`, then run
`.venv/bin/python convert.py` to get `data/jobs_real.json` (30 jobs).

## Evaluation

| Suite | Data | Expected results |
|---|---|---|
| `eval.py` | `jobs.json` (30 invented jobs) | ids typed by hand |
| `eval_real.py` | 30 real LinkedIn jobs | computed by code from hand-written filters |
| `eval_holdout.py` | 30 real LinkedIn jobs | same, with messier phrasing |

Latest run: 12/12 on each suite. Repeated three times in a row the pipeline was about
90% stable. Failures were never invented jobs; the model sometimes dropped the
`skills` filter or put a skill into `title_keywords`.

## Limitations

- Only 30 jobs and 36 queries that I wrote or tuned against, so scores are optimistic.
- The model can occasionally drop a filter.
- Skill matching is by exact name; synonyms rely on the schema descriptions.
- Free-tier endpoints can be slow or return 429/503 errors.

Built with Python, Pydantic, the OpenAI SDK (NVIDIA's endpoint is OpenAI-compatible)
and python-dotenv. No agent frameworks.
