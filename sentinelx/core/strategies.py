def select_model(query: str):
    q = query.lower()

    if "code" in q or "python" in q:
        return "gpt-4"

    if len(query) < 40:
        return "mistral-local"

    return "gpt-3.5"
