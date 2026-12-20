import os
import re
import time
from nim_agent import run_agent

CASES = [
    ("remote python internship paying at least 20000", {1, 5, 9, 15, 18, 20}),
    ("jobs in Delhi", {1, 7, 9, 14, 19, 23, 26}),
    ("remote jobs in Delhi", {1, 9, 14, 23}),
    ("sql jobs paying at least 25000", {9, 18}),
    ("pytorch jobs", {5, 20, 28}),
    ("rust jobs", {12}),
    ("linux jobs that are not remote", {6, 10, 16, 26}),
    ("remote react jobs", {3, 11, 25}),
    ("jobs paying at least 30000", {5, 20, 28}),
    ("python jobs in Pune", {4, 24}),
    ("seo jobs", {14, 23}),
    ("remote underwater basket weaving job", set()),
]


def run_agent_retry(query: str) -> str:
    for attempt in range(4):
        try:
            return run_agent(query)
        except Exception as e:
            if attempt == 3 or not any(c in str(e) for c in ("503", "429")):
                raise
            time.sleep(20)


def got_ids(text: str) -> set[int]:
    return {int(x) for x in re.findall(r"\[(\d+)\]", text)}


def main() -> None:
    score = 0
    errors = 0
    for query, expected in CASES:
        try:
            text = run_agent_retry(query)
            got = got_ids(text)
        except Exception as e:
            print(f"ERROR {query!r}: {e}")
            errors += 1
            continue
        if got == expected:
            score += 1
            print(f"PASS {query}")
        else:
            print(f"FAIL {query}: missing={sorted(expected - got)} extra={sorted(got - expected)}")
            print("   RAW:", text[:200].replace("\n", " | "))
        time.sleep(1)
    print(f"SCORE: {score}/{len(CASES)} (errors={errors})")


if __name__ == "__main__":
    main()
