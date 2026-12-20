import csv
import json
import random
import re

csv.field_size_limit(10_000_000)
SKILLS = ["python", "sql", "java", "javascript", "excel", "aws", "docker", "linux",
          "react", "tableau", "salesforce", "sap", "accounting", "marketing", "sales",
          "customer service", "project management", "nursing", "communication",
          "leadership", "microsoft office", "data analysis", "machine learning"]


def find_skills(text: str) -> list[str]:
    text = text.lower()
    return [s for s in SKILLS if re.search(r"\b" + re.escape(s) + r"\b", text)]


def convert(src="data/raw.csv", dst="data/jobs_real.json", n=30, n_remote=10):
    remote_pool, other_pool, seen = [], [], set()
    with open(src, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            title, company, loc = r["title"].strip(), r["company_name"].strip(), r["location"].strip()
            if not (title and company and loc and r["normalized_salary"]):
                continue
            if r["currency"] != "USD" or (title, company) in seen:
                continue
            skills = find_skills(f"{title} {r['description']} {r['skills_desc']}")
            if not skills:
                continue
            seen.add((title, company))
            job = {"title": title, "company": company, "location": loc,
                   "remote": r["remote_allowed"] == "1.0", "skills": skills,
                   "stipend": int(float(r["normalized_salary"]) / 12),
                   "description": " ".join(r["description"].split())[:300]}
            (remote_pool if job["remote"] else other_pool).append(job)
    random.seed(42)
    pick = random.sample(remote_pool, min(n_remote, len(remote_pool)))
    pick += random.sample(other_pool, n - len(pick))
    for i, job in enumerate(pick, 1):
        job["id"] = i
    with open(dst, "w") as f:
        json.dump(pick, f, indent=1)
    print(f"wrote {len(pick)} jobs ({len(remote_pool)} remote, {len(other_pool)} other candidates)")


if __name__ == "__main__":
    convert()
