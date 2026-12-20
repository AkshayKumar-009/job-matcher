# How Job Matcher works

## The idea

The LLM understands and writes. Code searches. The model turns a request into filters,
`search_jobs()` filters the real data, and the model then describes only what came back.
Because the model never sees jobs that were not returned, it has nothing to invent from.

## One query, step by step

1. `run_agent(query)` sends a system prompt, the user query and the `search_jobs`
   tool schema to the model.
2. The model replies with a tool call instead of text, for example
   `{"skills": ["python"], "remote": true, "min_stipend": 20000}`.
3. The arguments are validated with `JobFilters.model_validate(...)` (Pydantic).
4. A guard in `nim_agent.py` sets `min_stipend` to `None` when the query contains no
   number or pay word, because the model sometimes made one up.
5. `search_jobs(filters)` returns the matching jobs from the data file.
6. The jobs go back to the model as a `tool` message.
7. The model answers with one line per job, built only from that job's fields. If the
   list is empty it must reply exactly `No matching jobs.`
8. The loop ends when the model stops calling tools (maximum 5 turns).

## The API in detail

One request to the API contains:

- `model`: which model to run.
- `messages`: the whole conversation so far. The API remembers nothing, so every call
  sends everything again.
- `tools`: the `search_jobs` schema, so the model may ask for it.
- `temperature=0`: the least random answers, which makes evals more repeatable.

Each message has a `role`. After one query the list looks like this:

    system     "You are a job matcher. Always call search_jobs..."
    user       "remote python internship paying at least 20000"
    assistant  tool_calls: search_jobs({"skills": ["python"], "remote": true, ...})
    tool       the matching jobs as JSON (tool_call_id links it to the call above)
    assistant  "[1] Python Developer Intern, Zentrix: Remote, uses Python..."

Things to know:

- The model never runs `search_jobs`. It only asks for it. Our code runs it and sends
  the result back as a `tool` message.
- `tool_calls[i].function.arguments` is a JSON **string**, so the code does `json.loads`
  and then Pydantic validates it.
- The API key is sent in the request header by the SDK. It lives in `.env`, which is in
  `.gitignore`.
- Free-tier errors: 429 (rate limit), 5xx (server) and timeouts are retried up to 5
  times, waiting 5s, 10s, 20s, 40s.

## Files

| File | Role |
|---|---|
| `filters.py` | `JobFilters`: `title_keywords, skills, location, remote, min_stipend`. One model serves as the tool schema the LLM sees and the validator for what it sends back. Field descriptions carry the rules (units, formats). |
| `jobs.py` | `load_jobs()` reads `JOBS_FILE` (default `jobs.json`). `search_jobs()` requires every set filter to match; unset filters are skipped. Skills match if any one overlaps, title keywords are case-insensitive substrings, location is a whole-word match, `min_stipend` is `>=`. |
| `nim.py` | OpenAI SDK pointed at NVIDIA's endpoint. `chat()` uses `temperature=0` and retries 429/5xx/timeouts with exponential backoff. |
| `nim_agent.py` | System prompt, tool schema, the function-calling loop, the `min_stipend` guard, and per-thread recording of the filters the model sent. |
| `convert.py` | Converts the Kaggle CSV to the job schema. Skills come from matching a fixed vocabulary against title and description. `stipend` is yearly normalized salary divided by 12. Sampling uses `random.seed(42)`. |
| `eval.py`, `eval_real.py`, `eval_holdout.py` | 12 queries each. A query passes when the ids in the answer equal the expected ids. |
| `argcheck.py` | For queries with zero expected jobs, checks that the model sent the right filters, since "No matching jobs." can pass by accident. |
| `run_evals.py` | Runs suites one after another and the queries inside a suite 4 at a time. |

## Why it is built this way

- **Descriptions beat prompts for tool arguments.** A rule in the system prompt did not
  change the arguments the model sent; the same rule in a `Field(description=...)` did.
- **Code guards where prompts fail.** Adding "never guess" to the `min_stipend`
  description made the model invent more numbers. A small check in code fixed it.
- **Expected ids come from code.** Hand-typed ids break when the data changes.
- **Repeat runs matter.** One run scored 12/12 while three repeated runs showed about
  90% stability, so a single score says little.
- **Tests can be wrong too.** One case expected `"New York"` while the data uses `NY`;
  the model was right and the test was wrong.

## Known gaps

- Invalid tool arguments raise an exception; there is no graceful retry yet.
- The holdout suite was tuned against, so it is no longer a fresh test.
- Only 30 jobs per dataset, so search quality at scale is untested.
