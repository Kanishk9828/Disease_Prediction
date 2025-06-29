from jose import jwt, JWTError

SECRET_KEY = "myverysecretkey"  # Same as user-auth-service
ALGORITHM = "HS256"

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None
