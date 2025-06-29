def detect_category_llm(query: str) -> str:
    q = query.lower()

    if any(word in q for word in ["what is", "define", "explain", "infection", "syndrome", "disease", "tuberculosis", "diabetes", "asthma"]):
        return "disease"
    elif any(word in q for word in ["symptom", "pain", "fever", "cough", "nausea", "headache", "vomit", "fatigue"]):
        return "symptom"
    elif any(word in q for word in ["medicine", "drug", "pill", "tablet", "paracetamol", "aspirin", "ibuprofen"]):
        return "drug"
    else:
        return "unknown"
