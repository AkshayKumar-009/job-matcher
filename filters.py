from pydantic import BaseModel, Field
from convert import SKILLS as VOCAB


class JobFilters(BaseModel):
    title_keywords: list[str] = Field(default_factory=list, description="ONLY a job role the user names, e.g. analyst. Leave EMPTY for skills, jobs, internship, remote, or any skill-like word (sales, nursing, nurse, marketing): use skills for those.")
    skills: list[str] = Field(default_factory=list, description="Skills, lowercase. Prefer these exact names when they fit: " + ", ".join(VOCAB) + ". Map synonyms to these names (nurse -> nursing). Otherwise use the skill as written, e.g. rust, seo.")
    location: str | None = Field(default=None, description="City or 2-letter US state code as in data, e.g. TX, CA, Delhi. Convert full state names to the code.")
    remote: bool | None = None
    min_stipend: int | None = Field(default=None, description="Minimum MONTHLY pay as an integer. If the user gives no period, use the number as is (at least 30000 -> 30000). Convert ONLY when stated: a year -> divide by 12 (150k a year -> 12500); hourly -> x160.")
