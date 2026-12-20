import os
from google.genai import types
from main import client, MODEL
from filters import JobFilters, parse_query
from jobs import search_jobs

SYSTEM = (
    "You are a job matcher. Always call search_jobs to find jobs. "
    "Only mention jobs returned by the tool. Never invent jobs. "
    "List EVERY job the tool returns, never skip or cap the list. "
    "Output one line per job: '[id] Title, Company: reason'. "
    "The reason is one short sentence using ONLY that job's own fields "
    "(skills, location, remote, stipend, description) and the user's request. "
    "If the tool returns no jobs, reply exactly: No matching jobs."
)

search_decl = types.FunctionDeclaration(
    name="search_jobs",
    description="Search jobs. Unset filters are ignored.",
    parameters_json_schema=JobFilters.model_json_schema(),
)
TOOLS = types.Tool(function_declarations=[search_decl])


def run_agent(query: str, max_turns: int = 5) -> str:
    filters = parse_query(query)
    contents = [types.Content(role="user", parts=[types.Part(
        text=f"Request: {query}\nSuggested filters: {filters.model_dump_json()}")])]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM, tools=[TOOLS],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
    for _ in range(max_turns):
        resp = client.models.generate_content(model=MODEL, contents=contents, config=config)
        calls = resp.function_calls
        if not calls:
            return resp.text
        contents.append(resp.candidates[0].content)
        parts = []
        for call in calls:
            if os.getenv("DEBUG"):
                print("   TOOL ARGS:", dict(call.args))
            result = search_jobs(JobFilters.model_validate(call.args))
            parts.append(types.Part.from_function_response(
                name=call.name, response={"jobs": result}))
        contents.append(types.Content(role="user", parts=parts))
    return "Stopped: too many tool turns."


if __name__ == "__main__":
    print(run_agent("remote python internship paying at least 20000"))
