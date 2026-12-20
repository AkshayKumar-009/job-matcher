import json
import threading
import re
from filters import JobFilters
from convert import SKILLS as VOCAB
from jobs import search_jobs
from nim import chat

SYSTEM = (
    "You are a job matcher. Always call search_jobs. Only mention jobs it returns. "
    "List EVERY returned job, one line each: '[id] Title, Company: reason' using ONLY that job's fields. "
    "If none, reply exactly: No matching jobs."
)
TOOLS = [{"type": "function", "function": {
    "name": "search_jobs",
    "description": "Search jobs. Unset filters are ignored.",
    "parameters": JobFilters.model_json_schema()}}]


_local = threading.local()


def calls() -> list:
    return getattr(_local, "calls", [])


def run_agent(query: str, max_turns: int = 5) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": query}]
    _local.calls = []
    for _ in range(max_turns):
        msg = chat(messages=messages, tools=TOOLS, max_tokens=1500).choices[0].message
        if not msg.tool_calls:
            return msg.content or ""
        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:
            filters = JobFilters.model_validate(json.loads(call.function.arguments))
            if filters.min_stipend is not None and not re.search(r"\d|\bk\b|pay|salary|stipend|earn", query, re.I):
                filters.min_stipend = None
            q = query.lower()
            for kw in list(filters.title_keywords):
                for sk in VOCAB:
                    if re.search(r"\b" + re.escape(sk) + r"\b", kw.lower()):
                        filters.title_keywords.remove(kw)
                        if sk not in [x.lower() for x in filters.skills]:
                            filters.skills.append(sk)
                        break
            if not filters.skills:
                filters.skills = [sk for sk in VOCAB if re.search(r"\b" + re.escape(sk) + r"\b", q)]
            _local.calls.append(filters)
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(search_jobs(filters))})
    return "Stopped: too many tool turns."


if __name__ == "__main__":
    print(run_agent("remote python internship paying at least 20000"))
