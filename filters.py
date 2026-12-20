from pydantic import BaseModel, Field
from google.genai import types
from main import client, MODEL


class JobFilters(BaseModel):
    title_keywords: list[str] = Field(default_factory=list, description="ONLY a job role the user names, e.g. analyst. Leave EMPTY for skills, jobs, internship, remote.")
    skills: list[str] = Field(default_factory=list, description="Technologies or skills, e.g. python, linux, react, seo. Lowercase.")
    location: str | None = None
    remote: bool | None = None
    min_stipend: int | None = None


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
