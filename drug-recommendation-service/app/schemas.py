from pydantic import BaseModel
from typing import List

class DiseaseInput(BaseModel):
    disease: str

class DrugRecommendation(BaseModel):
    disease: str
    drugs: List[str]
