import json
import os

INTERACTION_FILE = os.path.join(os.path.dirname(__file__), "data", "interactions.json")

with open(INTERACTION_FILE, "r") as f:
    interaction_data = json.load(f)

def check_interactions(drugs):
    interactions = []
    drugs_lower = [d.lower() for d in drugs]

    for i in range(len(drugs_lower)):
        for j in range(i + 1, len(drugs_lower)):
            d1, d2 = drugs_lower[i], drugs_lower[j]
            if d1 in interaction_data and d2 in interaction_data[d1]:
                interactions.append({
                    "drug_1": d1,
                    "drug_2": d2,
                    "warning": interaction_data[d1][d2]
                })
            elif d2 in interaction_data and d1 in interaction_data[d2]:
                interactions.append({
                    "drug_1": d2,
                    "drug_2": d1,
                    "warning": interaction_data[d2][d1]
                })

    return interactions
