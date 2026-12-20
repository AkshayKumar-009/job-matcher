import os
os.environ["JOBS_FILE"] = "data/jobs_real.json"
import time
from agent import run_agent
from eval import got_ids
from filters import JobFilters
from jobs import search_jobs

CASES = [
    ("remote python jobs", JobFilters(skills=["python"], remote=True)),
    ("sql jobs paying at least 8000 a month", JobFilters(skills=["sql"], min_stipend=8000)),
    ("marketing jobs", JobFilters(skills=["marketing"])),
    ("remote jobs", JobFilters(remote=True)),
    ("accounting jobs in New York", JobFilters(skills=["accounting"], location="New York")),
    ("jobs paying at least 12000 a month", JobFilters(min_stipend=12000)),
    ("sales jobs that are not remote", JobFilters(skills=["sales"], remote=False)),
    ("aws or docker jobs", JobFilters(skills=["aws", "docker"])),
    ("project management jobs", JobFilters(skills=["project management"])),
    ("nursing jobs", JobFilters(skills=["nursing"])),
    ("excel jobs in California", JobFilters(skills=["excel"], location="CA")),
    ("remote jobs with leadership skills", JobFilters(skills=["leadership"], remote=True)),
]


def main() -> None:
    score = 0
    for query, filt in CASES:
        expected = {j["id"] for j in search_jobs(filt)}
        try:
            for attempt in range(4):
                try:
                    text = run_agent(query)
                    break
                except Exception as e:
                    if attempt == 3 or not any(c in str(e) for c in ('503', '429')):
                        raise
                    time.sleep(20)
        except Exception as e:
            print(f"ERROR {query!r}: {e}")
            continue
        got = got_ids(text)
        if got == expected:
            score += 1
            print(f"PASS {query} ({len(expected)} jobs)")
        else:
            print(f"FAIL {query}: missing={sorted(expected - got)} extra={sorted(got - expected)}")
            print("   RAW:", text[:200].replace("\n", " | "))
        time.sleep(15)
    print(f"SCORE: {score}/{len(CASES)}")


if __name__ == "__main__":
    main()
