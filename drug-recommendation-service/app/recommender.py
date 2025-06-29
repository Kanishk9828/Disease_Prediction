import pandas as pd

# Load the preprocessed disease–drug mapping
drug_df = pd.read_csv("data/drug_recommendations_formatted.csv")

def recommend_drugs(disease: str):
    match = drug_df[drug_df["Disease"].str.lower() == disease.lower()]
    
    if match.empty:
        return None

    # Return non-null drugs for the matched disease
    return match.iloc[0, 1:].dropna().tolist()
