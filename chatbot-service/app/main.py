from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.llm_detector import detect_category_llm
from app.external_api import get_disease_info, get_drug_info, get_symptom_info
from app.utils import extract_entity

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatInput(BaseModel):
    query: str

@app.post("/chat")
async def chat_endpoint(data: ChatInput):
    query = data.query.strip()

    try:
        category = detect_category_llm(query)
        print("🔍 Detected category:", category)
        entity = extract_entity(query, category)

        if category == "disease":
            reply = get_disease_info(entity)
        elif category == "drug":
            reply = get_drug_info(entity)
        elif category == "symptom":
            reply = get_symptom_info(entity)
        else:
            reply = "🤖 I'm here to assist! Try asking about a disease, symptom, or medicine."

        return {"reply": reply}
    except Exception as e:
        print("❌ Chatbot error:", e)
        return {"reply": "❌ Something went wrong. Please try again."}

@app.get("/")
def root():
    return {"message": "✅ AI Health Chatbot is up!"}
