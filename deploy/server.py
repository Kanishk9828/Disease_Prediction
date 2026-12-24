"""The whole project as one small service: accounts, prediction, history, interactions, chatbot and the website.

Local development still uses the separate services. Here Postgres replaces MongoDB and nothing needs Kafka.
"""
import csv
import hashlib
import importlib.util
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path
from typing import Annotated

import bcrypt
import numpy as np
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from jose import JWTError, jwt
from psycopg.types.json import Jsonb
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
labels = load("labels", "drug-interaction-service/app/fda_labels.py")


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


# the training data has typos in some names
DISPLAY = {
    "(vertigo) Paroymsal  Positional Vertigo": "Paroxysmal positional vertigo", "Dimorphic hemmorhoids(piles)": "Haemorrhoids (piles)",
    "Osteoarthristis": "Osteoarthritis", "Peptic ulcer diseae": "Peptic ulcer disease", "hepatitis A": "Hepatitis A",
}


TYPOS = {
    "cloothing": "clothing", "asprin": "aspirin", "reliver": "reliever", "movment": "movement", "antiboitic": "antibiotic", "alovera": "aloe vera",
    "vegitables": "vegetables", "fiberous": "fibre", "oinments": "ointments", "poloroid": "polarised", "wash hands through": "wash hands thoroughly",
    "dont": "don't", "check in pulse": "check the pulse", "mosquitos": "mosquitoes", "otc": "over-the-counter", "detol": "Dettol", "ppe": "a mask and gloves",
}


def fix_typos(text):
    for wrong, right in TYPOS.items():
        text = re.sub(rf"\b{wrong}\b", right, text)
    return text


def predict_disease(symptoms):
    x = np.zeros(len(INDEX), "float32")
    x[[INDEX[s] for s in symptoms]] = 1
    for i in range(3):
        x = x @ MODEL[f"w{i}"] + MODEL[f"b{i}"]
        if i < 2:
            x = np.maximum(x, 0)
    score = np.exp(x - x.max())
    score /= score.sum()
    return [(LABELS["diseases"][i], float(score[i])) for i in np.argsort(-score)[:3]]


def db():
    return psycopg.connect(DB, prepare_threshold=None)  # commits when the with-block ends


def create_tables():
    with db() as con:
        con.execute("select pg_advisory_xact_lock(8001)")  # several copies may start at once
        con.execute("create table if not exists health_users(name text primary key, password bytea not null)")
        con.execute("create table if not exists health_history(id bigserial primary key, name text not null, result text not null)")
        con.execute("alter table health_history add column if not exists details jsonb, add column if not exists created_at timestamptz")
        con.execute("alter table health_history alter column created_at set default now()")


create_tables()


class Account(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=72)


class Symptoms(BaseModel):
    symptoms: list[str] = Field(min_length=1, max_length=50)


class Drugs(BaseModel):
    drugs: list[Annotated[str, Field(max_length=60)]] = Field(min_length=2, max_length=5)


class Chat(BaseModel):
    query: str = Field(max_length=300)


app = FastAPI(title="Disease Prediction demo")


def token(name):
    exp = datetime.now(timezone.utc) + timedelta(days=7)
    return {"access_token": jwt.encode({"sub": name, "exp": exp}, SECRET, "HS256"), "token_type": "bearer"}


bearer = OAuth2PasswordBearer(tokenUrl="/api/login", auto_error=False)


def user(raw: str | None = Depends(bearer)):
    if not raw:
        raise HTTPException(401, "Not authenticated")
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
def predict(body: Symptoms, raw: str | None = Depends(bearer)):
    name = user(raw) if raw else None  # guests can check symptoms, nothing is saved for them
    if unknown := [s for s in body.symptoms if s not in INDEX]:
        raise HTTPException(422, f"Unknown symptoms: {', '.join(unknown)}")
    ranked = predict_disease(body.symptoms)
    disease = ranked[0][0]
    key = disease.strip().lower()
    description = (DESCRIPTION.get(key) or ["No description available."])[0]
    precautions = [fix_typos(p) for p in PRECAUTION.get(key, [])]
    drugs = DRUGS.get(key) or []
    out = {
        "disease": DISPLAY.get(disease, disease.strip()), "score": round(ranked[0][1], 3), "symptoms": body.symptoms,
        "description": description, "precautions": precautions, "drugs": drugs,
        "others": [{"disease": DISPLAY.get(d, d.strip()), "score": round(p, 3)} for d, p in ranked[1:] if p >= 0.01],
    }
    if name:
        with db() as con:
            con.execute("insert into health_history(name, result, details) values(%s,%s,%s)", (name, out["disease"], Jsonb(out)))
    return {**out, "saved": bool(name)}


@app.get("/api/my-history")
def my_history(name: str = Depends(user)):
    with db() as con:
        rows = con.execute("select id, result, details, created_at from health_history where name=%s order by id desc limit 200", (name,)).fetchall()
    return {"username": name, "history": [{"id": i, "result": r, "details": d, "created_at": t} for i, r, d, t in rows]}


@app.delete("/api/my-history/{item}")
def delete_history(item: int, name: str = Depends(user)):
    with db() as con:
        if not con.execute("delete from health_history where id=%s and name=%s", (item, name)).rowcount:
            raise HTTPException(404, "Not found")
    return {"deleted": item}


@app.post("/api/check-interactions")
def check(body: Drugs):
    drugs = list(dict.fromkeys(d.strip() for d in body.drugs if d.strip()))
    with ThreadPoolExecutor(5) as pool:
        return {"pairs": list(pool.map(lambda p: labels.check_pair(*p), combinations(drugs, 2)))}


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
