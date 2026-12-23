"""The whole project as one small service: accounts, prediction, history, interactions, chatbot and the website.

Local development still uses the separate services. Here Postgres replaces MongoDB and nothing needs Kafka.
"""
import csv
import hashlib
import importlib.util
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
import numpy as np
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from jose import JWTError, jwt
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
DB = os.environ["DATABASE_URL"]
# without its own key, login tokens are signed with one derived from the (secret) database address
SECRET = os.getenv("SECRET_KEY") or hashlib.sha256(f"disease-prediction:{DB}".encode()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


detector = load("detector", "chatbot-service/app/llm_detector.py")
lookup = load("lookup", "chatbot-service/app/external_api.py")
utils = load("utils", "chatbot-service/app/utils.py")
interactions = load("interactions", "drug-interaction-service/app/interaction_checker.py")


def table(path):
    with open(ROOT / path, encoding="utf-8", newline="") as f:
        return {r[0].strip().lower(): [c for c in r[1:] if c.strip()] for r in list(csv.reader(f))[1:] if r}


DATA = "disease-prediction-service/data"
DESCRIPTION = table(f"{DATA}/symptom_Description.csv")
PRECAUTION = table(f"{DATA}/symptom_precaution.csv")
DRUGS = table("drug-recommendation-service/data/drug_recommendations_formatted.csv")
LABELS = json.loads((ROOT / "deploy/labels.json").read_text())
MODEL = np.load(ROOT / "deploy/model.npz")
INDEX = {s: i for i, s in enumerate(LABELS["symptoms"])}


def predict_disease(symptoms):
    x = np.zeros(len(INDEX), "float32")
    x[[INDEX[s] for s in symptoms]] = 1
    for i in range(3):
        x = x @ MODEL[f"w{i}"] + MODEL[f"b{i}"]
        if i < 2:
            x = np.maximum(x, 0)
    return LABELS["diseases"][int(x.argmax())]


def db():
    return psycopg.connect(DB, prepare_threshold=None)  # commits when the with-block ends


def create_tables():
    with db() as con:
        con.execute("select pg_advisory_xact_lock(8001)")  # several copies may start at once
        con.execute("create table if not exists health_users(name text primary key, password bytea not null)")
        con.execute("create table if not exists health_history(id bigserial primary key, name text not null, result text not null)")


create_tables()


class Account(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=72)


class Symptoms(BaseModel):
    symptoms: list[str] = Field(min_length=1, max_length=50)


class Drugs(BaseModel):
    drugs: list[str] = Field(max_length=20)


class Chat(BaseModel):
    query: str = Field(max_length=300)


app = FastAPI(title="Disease Prediction demo")


def token(name):
    exp = datetime.now(timezone.utc) + timedelta(hours=1)
    return {"access_token": jwt.encode({"sub": name, "exp": exp}, SECRET, "HS256"), "token_type": "bearer"}


def user(raw: str = Depends(OAuth2PasswordBearer(tokenUrl="/api/login"))):
    try:
        return jwt.decode(raw, SECRET, algorithms=["HS256"])["sub"]
    except (JWTError, KeyError):
        raise HTTPException(401, "Invalid token")


@app.post("/api/signup")
def signup(a: Account):
    secret = a.password.encode()
    if len(secret) > 72:
        raise HTTPException(422, "Password is too long")
    with db() as con:
        try:
            con.execute("insert into health_users values(%s,%s)", (a.username, bcrypt.hashpw(secret, bcrypt.gensalt())))
        except psycopg.errors.UniqueViolation:
            raise HTTPException(400, "User already exists")
    return token(a.username)


@app.post("/api/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    with db() as con:
        row = con.execute("select password from health_users where name=%s", (form.username,)).fetchone()
    if not row or len(form.password.encode()) > 72 or not bcrypt.checkpw(form.password.encode(), row[0]):
        raise HTTPException(401, "Invalid credentials")
    return token(form.username)


@app.get("/api/symptoms")
def symptoms():
    return {"symptoms": LABELS["symptoms"]}


@app.post("/api/predict")
def predict(body: Symptoms, name: str = Depends(user)):
    if unknown := [s for s in body.symptoms if s not in INDEX]:
        raise HTTPException(422, f"Unknown symptoms: {', '.join(unknown)}")
    disease = predict_disease(body.symptoms)
    key = disease.strip().lower()
    description = (DESCRIPTION.get(key) or ["No description available."])[0]
    precautions = PRECAUTION.get(key, [])
    drugs = DRUGS.get(key) or ["No drug recommendations found."]
    bullets = lambda items: "\n- " + "\n- ".join(items)
    result = f"🧠 Disease: {disease}\n📖 Description: {description}\n\n🩺 Precautions:{bullets(precautions)}\n\n💊 Recommended Drugs:{bullets(drugs)}\n"
    with db() as con:
        con.execute("insert into health_history(name, result) values(%s,%s)", (name, result))
    return {"disease": disease, "description": description, "precautions": precautions, "drugs": drugs, "result": result}


@app.get("/api/my-history")
def my_history(name: str = Depends(user)):
    with db() as con:
        return {"username": name, "history": [r[0] for r in con.execute("select result from health_history where name=%s order by id", (name,))]}


@app.post("/api/check-interactions")
def check(body: Drugs):
    found = interactions.check_interactions(body.drugs)
    return {"interactions_found": len(found), "details": found or "No known harmful interactions"}


@app.post("/api/chat")
def chat(body: Chat):
    query = body.query.strip()
    category = detector.detect_category_llm(query)
    answer = {"disease": lookup.get_disease_info, "drug": lookup.get_drug_info, "symptom": lookup.get_disease_info}.get(category)  # the symptom API needs a paid key
    entity = utils.extract_entity(query, category)
    if category == "symptom":
        entity = next((w for w in ("fever", "cough", "nausea", "headache", "vomiting", "fatigue", "pain") if w[:5] in entity), entity)
    return {"reply": answer(entity) if answer else "🤖 I'm here to assist! Try asking about a disease, symptom, or medicine."}


SITE = ROOT / "frontend/build"
if SITE.is_dir():
    app.mount("/static", StaticFiles(directory=SITE / "static"), name="static")

    @app.get("/{path:path}", include_in_schema=False)
    def website(path: str):
        file = (SITE / path).resolve()
        return FileResponse(file if file.is_file() and file.is_relative_to(SITE) else SITE / "index.html")
