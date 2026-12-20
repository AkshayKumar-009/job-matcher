import importlib
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from argcheck import args_ok
from eval import got_ids
from jobs import search_jobs
from nim_agent import run_agent

SUITES = {"eval": "jobs.json", "eval_real": "data/jobs_real.json", "eval_holdout": "data/jobs_real.json"}


def run_case(query, expected, filt):
    try:
        got = got_ids(run_agent(query))
    except Exception as e:
        return f"ERROR {query!r}: {str(e)[:80]}", False, True
    bad_args = filt is not None and not expected and not args_ok(filt)
    if got == expected and not bad_args:
        return f"PASS {query}", True, False
    return f"FAIL {query}: missing={sorted(expected - got)} extra={sorted(got - expected)}{' ARGS WRONG' if bad_args else ''}", False, False


def main() -> None:
    names = sys.argv[1:] or list(SUITES)
    for name in names:
        cases = importlib.import_module(name).CASES
        os.environ["JOBS_FILE"] = SUITES[name]
        jobs = []
        for q, x in cases:
            filt = None if isinstance(x, set) else x
            jobs.append((q, x if filt is None else {j["id"] for j in search_jobs(filt)}, filt))
        t0 = time.time()
        with ThreadPoolExecutor(4) as ex:
            results = list(ex.map(lambda a: run_case(*a), jobs))
        for line, _, _ in results:
            if not line.startswith("PASS"):
                print(line)
        score, errors = sum(r[1] for r in results), sum(r[2] for r in results)
        print(f"{name}: SCORE {score}/{len(cases)} (errors={errors}) in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
