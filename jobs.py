import json
import os
import re
from filters import JobFilters


def load_jobs(path: str | None = None) -> list[dict]:
    path = path or os.getenv("JOBS_FILE", "jobs.json")
    with open(path) as f:
        return json.load(f)


def search_jobs(filters: JobFilters) -> list[dict]:
    results = []
    for job in load_jobs():
        title = job["title"].lower()
        job_skills = {s.lower() for s in job["skills"]}
        if filters.title_keywords and not any(k.lower() in title for k in filters.title_keywords):
            continue
        if filters.skills and not job_skills & {s.lower() for s in filters.skills}:
            continue
        if filters.location and not re.search(r"\b" + re.escape(filters.location) + r"\b", job["location"], re.I):
            continue
        if filters.remote is not None and job["remote"] != filters.remote:
            continue
        if filters.min_stipend is not None and job["stipend"] < filters.min_stipend:
            continue
        results.append(job)
    return results


if __name__ == "__main__":
    f = JobFilters(skills=["python"], remote=True, min_stipend=20000)
    for j in search_jobs(f):
        print(j["id"], j["title"], j["stipend"])
