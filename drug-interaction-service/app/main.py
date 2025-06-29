from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.interaction_checker import check_interactions
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # update to frontend URL in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DrugInput(BaseModel):
    drugs: list[str]

@app.post("/check-interactions")
def check(drug_input: DrugInput):
    interactions = check_interactions(drug_input.drugs)
    return {
        "interactions_found": len(interactions),
        "details": interactions or "No known harmful interactions"
    }

@app.get("/")
def root():
    return {"message": "✅ Drug Interaction Service is running!"}
