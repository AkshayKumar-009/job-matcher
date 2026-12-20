import os


def last_calls():
    """Filters the model sent to search_jobs in the last run."""
    import nim_agent
    return nim_agent.calls()


def _norm(f) -> dict:
    return {
        "skills": {s.lower() for s in f.skills},
        "title_keywords": {s.lower() for s in f.title_keywords},
        "location": (f.location or "").lower() or None,
        "remote": f.remote,
        "min_stipend": f.min_stipend,
    }


def args_ok(expected) -> bool:
    calls = last_calls()
    if calls is None:
        return True
    return any(_norm(c) == _norm(expected) for c in calls)
