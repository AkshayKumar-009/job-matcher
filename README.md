# Job Matcher

Describe the job you want in plain English and get matching jobs back, each with a
one-line reason. An LLM turns the request into structured filters, plain Python does
the searching, and the model may only describe jobs that the search returned, so it
cannot invent listings.

    > remote python internship paying at least 20000
    [1] Python Developer Intern, Zentrix: Remote, uses Python and SQL, pays 20000.
    [5] Machine Learning Intern, Neuronix: Remote, uses Python and PyTorch, pays 30000.

How the pieces fit together, file by file, is in [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

## Quick start

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    cp .env.example .env              # add NVIDIA_API_KEY (free at build.nvidia.com)
    .venv/bin/python nim_agent.py     # runs a demo query
    .venv/bin/python run_evals.py     # runs all eval suites (about 3 minutes)

Use your own data with `JOBS_FILE=path/to/jobs.json`. Jobs need these fields:
`id, title, company, location, remote, skills, stipend, description`.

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
