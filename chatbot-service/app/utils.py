def extract_entity(query: str, category: str) -> str:
    """
    Extracts the main keyword from query based on detected category.
    For now, just returns cleaned query (this can be improved later).
    """
    return query.lower().replace("what is", "").replace("define", "").strip()
