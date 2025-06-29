from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
from passlib.hash import bcrypt
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.db import get_user_by_username, create_user, user_exists
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends



app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT config
SECRET_KEY = "super-secret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

from jose import jwt, JWTError

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None


# ✅ Define model used for both signup and login
class UserRequest(BaseModel):
    username: str
    password: str

@app.post("/signup")
def signup(payload: UserRequest):
    if user_exists(payload.username):
        raise HTTPException(status_code=400, detail="User already exists")
    hashed_pw = bcrypt.hash(payload.password)
    create_user(payload.username, hashed_pw)
    token = create_token({"sub": payload.username})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    db_user = get_user_by_username(form_data.username)
    if not db_user or not bcrypt.verify(form_data.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({"sub": form_data.username})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/")
def root():
    return {"message": "✅ Mongo-based Auth service is running!"}
