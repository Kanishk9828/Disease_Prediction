from pymongo import MongoClient
from bson.objectid import ObjectId

# Local MongoDB URI (update if hosted)
MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)

# Database & Collections
db = client["auth_db"]
users_collection = db["users"]

def get_user_by_username(username: str):
    return users_collection.find_one({"username": username})

def create_user(username: str, hashed_pw: str):
    return users_collection.insert_one({"username": username, "password": hashed_pw})

def user_exists(username: str) -> bool:
    return users_collection.find_one({"username": username}) is not None
