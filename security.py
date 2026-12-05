# Security helpers: password hashing and verification.

from pwdlib import PasswordHash

from datetime import datetime, timedelta, timezone
import jwt

password_hash = PasswordHash.recommended()

def hash_password(password : str) -> str:
    return password_hash.hash(password)

def verify_password(plain_password:str ,hashed:str) -> bool:
    return password_hash.verify(plain_password,hashed)

SECRET_KEY = "change-me-later"
ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = 30

def create_access_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_MINUTES)
    payload = {"sub": str(user_id), "exp": expires}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])