import os
os.environ["JOBS_FILE"] = "data/jobs_real.json"
import time
from nim_agent import run_agent
from argcheck import args_ok, last_calls
from eval import got_ids
from filters import JobFilters
from jobs import search_jobs

CASES = [
    ("work from home python roles", JobFilters(skills=["python"], remote=True)),
    ("anything in sales, onsite only", JobFilters(skills=["sales"], remote=False)),
    ("I know excel and sql, what's available?", JobFilters(skills=["excel", "sql"])),
    ("high paying jobs, 150k a year or more", JobFilters(min_stipend=12500)),
    ("nurse positions", JobFilters(skills=["nursing"])),
    ("remote marketing or sales", JobFilters(skills=["marketing", "sales"], remote=True)),
    ("jobs in Texas", JobFilters(location="TX")),
    ("roles needing project management", JobFilters(skills=["project management"])),
    ("salesforce or sap jobs", JobFilters(skills=["salesforce", "sap"])),
    ("remote jobs over 10000 a month", JobFilters(remote=True, min_stipend=10000)),
    ("java developer jobs", JobFilters(skills=["java"])),
    ("customer service jobs in California", JobFilters(skills=["customer service"], location="CA")),
]


def ask_retry(query: str) -> str:
    for attempt in range(4):
        try:
            return run_agent(query)
        except Exception as e:
            if attempt == 3 or not any(c in str(e) for c in ("503", "429")):
                raise
            time.sleep(20)


def main() -> None:
    score = 0
    errors = 0
    for query, filt in CASES:
        expected = {j["id"] for j in search_jobs(filt)}
        try:
            text = ask_retry(query)
        except Exception as e:
            print(f"ERROR {query!r}: {e}")
            errors += 1
            continue
        got = got_ids(text)
        args_bad = (not expected) and not args_ok(filt)
        if got == expected and not args_bad:
            score += 1
            print(f"PASS {query} ({len(expected)} jobs)")
        else:
            print(f"FAIL {query}: missing={sorted(expected - got)} extra={sorted(got - expected)}")
            if args_bad:
                print("   ARGS WRONG, model sent:", [c.model_dump(exclude_none=True) for c in last_calls()], "| expected:", filt.model_dump(exclude_none=True, exclude_defaults=True))
            print("   RAW:", text[:200].replace("\n", " | "))
        time.sleep(1)
    print(f"SCORE: {score}/{len(CASES)} (errors={errors})")


if __name__ == "__main__":
    main()
