from pydantic import BaseModel
from typing import List

class SymptomInput(BaseModel):
    symptoms: List[str]

class PredictionResult(BaseModel):
    disease: str
    description: str
    precautions: List[str]
    drugs: List[str]  # ✅ Add this!
