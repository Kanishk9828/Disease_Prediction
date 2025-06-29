from fastapi import FastAPI, HTTPException
from app.schemas import DiseaseInput, DrugRecommendation
from app.recommender import recommend_drugs

app = FastAPI(title="Drug Recommendation Microservice")

@app.get("/")
def home():
    return {"message": "Drug Recommendation API is live."}

@app.post("/recommend", response_model=DrugRecommendation)
def recommend(input_data: DiseaseInput):
    drugs = recommend_drugs(input_data.disease.strip().lower())

    if not drugs:
        raise HTTPException(status_code=404, detail="Disease not found in drug database.")

    return DrugRecommendation(disease=input_data.disease, drugs=drugs)
