from urllib.parse import quote

import requests

HEADERS = {"User-Agent": "disease-prediction-demo/1.0"}  # Wikipedia refuses the default one

def get_disease_info(query: str) -> str:
    try:
        title = query.replace("what is", "").strip(" ?.!").capitalize()
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title, safe='')}"
        res = requests.get(url, headers=HEADERS, timeout=8)
        data = res.json()

        if "extract" in data:
            return f"🩺 {title}: {data['extract']}"
        return "❌ No information found for this disease."
    except Exception as e:
        print("Error in get_disease_info:", e)
        return "❌ Error fetching disease info."

def get_drug_info(query: str) -> str:
    try:
        url = f"https://rxnav.nlm.nih.gov/REST/drugs.json?name={quote(query)}"
        res = requests.get(url, headers=HEADERS, timeout=8)
        data = res.json()

        if "drugGroup" in data and data["drugGroup"].get("conceptGroup"):
            return f"💊 Drug found: {query.title()}\n✅ It exists in RxNorm database."
        return "❌ Drug not found in RxNav database."
    except Exception as e:
        print("Error in get_drug_info:", e)
        return f"⚠️ Error fetching drug info: {str(e)}"

def get_symptom_info(symptom: str) -> str:
    try:
        url = f"https://api.api-ninjas.com/v1/symptoms?name={symptom}"
        headers = {"X-Api-Key": "YOUR_API_NINJAS_KEY"}  # Replace with your API key
        res = requests.get(url, headers=headers)
        data = res.json()

        if isinstance(data, list) and data:
            s = data[0]
            return f"""🧠 Symptom: {s.get('name', symptom.title())}
📖 Info: {s.get('description', 'No description available.')}

🔎 Possible Causes: {s.get('possible_causes', 'Unknown')}
🩺 Treatment: {s.get('treatment', 'Consult a doctor.')}
"""
        else:
            return "❌ Symptom not found in API."
    except Exception as e:
        print("Error in get_symptom_info:", e)
        return "❌ Error fetching symptom info."
