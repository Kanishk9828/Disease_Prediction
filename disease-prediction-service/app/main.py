from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import SymptomInput, PredictionResult
from app.model_loader import model, mlb, disease_classes, description_df, precaution_df
from app.kafka_producer import publish_prediction_event
from jose import JWTError, jwt
import numpy as np
import pandas as pd
import json
import os

# ----------------- Config -----------------
SECRET_KEY = "super-secret"
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://localhost:8002/login")

# ----------------- FastAPI App Init -----------------
app = FastAPI()

# ----------------- CORS Middleware (frontend integration) -----------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # <-- ✅ whitelist frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ----------------- Load Drug Dataset -----------------
drug_df = pd.read_csv("../drug-recommendation-service/data/drug_recommendations_formatted.csv")
drug_df["Disease_clean"] = drug_df["Disease"].str.strip().str.lower()

# ----------------- History File -----------------
HISTORY_FILE = "data/user_history.json"
os.makedirs("data", exist_ok=True)
if not os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, "w") as f:
        json.dump({}, f)

def save_user_history(username, record):
    with open(HISTORY_FILE, "r") as f:
        data = json.load(f)
    data.setdefault(username, []).append(record)
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_user_history(username):
    with open(HISTORY_FILE, "r") as f:
        data = json.load(f)
    return data.get(username, [])

# ----------------- JWT Verification -----------------
def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print("🔓 Decoded payload:", payload)  # Debug
        return payload.get("sub")
    except JWTError:
        print("❌ Invalid Token!")  # Debug
        return None

# ----------------- Routes -----------------
@app.get("/")
def root():
    return {"message": "✅ Disease Prediction Service is running!"}

@app.get("/symptoms")
def get_symptoms():
    return {"symptoms": list(mlb.classes_)}

@app.post("/predict", response_model=PredictionResult)
def predict(symptoms: SymptomInput, token: str = Depends(oauth2_scheme)):
    username = verify_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Prediction
    user_input = mlb.transform([symptoms.symptoms])
    prediction = model.predict(user_input, verbose=0)
    disease = disease_classes[np.argmax(prediction)]

    # Info from CSVs
    description = description_df[description_df["Disease"] == disease]["Description"].values[0]
    precautions = precaution_df[precaution_df["Disease"] == disease].iloc[:, 1:].dropna(axis=1).values.flatten().tolist()

    # Kafka Event
    publish_prediction_event(disease, symptoms.symptoms, description, precautions)

    # Drug recommendation
    match = drug_df[drug_df["Disease_clean"] == disease.strip().lower()]
    drugs = match.iloc[0, 1:].dropna().tolist() if not match.empty else ["No drug recommendations found."]

    # Format result for history
    precautions_str = "\n- " + "\n- ".join(precautions)
    drugs_str = "\n- " + "\n- ".join(drugs)
    result_text = f"""🧠 Disease: {disease}
📖 Description: {description}

🩺 Precautions:{precautions_str}

💊 Recommended Drugs:{drugs_str}
"""
    save_user_history(username, result_text)

    # ✅ Final return inside the function
    return {
        "disease": disease,
        "description": description,
        "precautions": precautions,
        "drugs": drugs,
        "result": result_text
    }


@app.get("/my-history")
def my_history(token: str = Depends(oauth2_scheme)):
    username = verify_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {
        "username": username,
        "history": get_user_history(username)
    }
