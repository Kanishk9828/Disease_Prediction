def clean_symptom(symptom: str) -> str:
    return symptom.strip().lower().replace(" ", "_")

def validate_symptoms(input_symptoms, valid_symptoms):
    cleaned = [clean_symptom(s) for s in input_symptoms]
    unknown = [s for s in cleaned if s not in valid_symptoms]
    valid = [s for s in cleaned if s in valid_symptoms]
    return valid, unknown
