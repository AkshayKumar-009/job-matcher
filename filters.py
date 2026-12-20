from pydantic import BaseModel, Field
from google.genai import types
from main import client, MODEL
from convert import SKILLS as VOCAB


class JobFilters(BaseModel):
    title_keywords: list[str] = Field(default_factory=list, description="ONLY a job role the user names, e.g. analyst. Leave EMPTY for skills, jobs, internship, remote, or any skill-like word (sales, nursing, nurse, marketing): use skills for those.")
    skills: list[str] = Field(default_factory=list, description="Skills, lowercase. Prefer these exact names when they fit: " + ", ".join(VOCAB) + ". Map synonyms to these names (nurse -> nursing). Otherwise use the skill as written, e.g. rust, seo.")
    location: str | None = Field(default=None, description="City or 2-letter US state code as in data, e.g. TX, CA, Delhi. Convert full state names to the code.")
    remote: bool | None = None
    min_stipend: int | None = Field(default=None, description="Minimum MONTHLY pay as an integer. If the user gives no period, use the number as is (at least 30000 -> 30000). Convert ONLY when stated: a year -> divide by 12 (150k a year -> 12500); hourly -> x160.")


PROMPT = """Convert the job request into search filters.
Only fill what the user actually states; leave the rest empty/null.
title_keywords: ONLY a job role the user names (e.g. 'analyst', 'designer'). Never put skills, 'jobs', 'internship' or 'remote' there; put skills in skills.
Stipend is an integer amount. Request: {query}"""


def parse_query(query: str) -> JobFilters:
    response = client.models.generate_content(
        model=MODEL,
        contents=PROMPT.format(query=query),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=JobFilters,
        ),
    )
    return JobFilters.model_validate_json(response.text)


if __name__ == "__main__":
    q = "remote python or sql internship paying at least 20000"
    print(parse_query(q))
