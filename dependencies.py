# Shared dependencies used with Depends(): get_db gives each request
# its own database session. get_current_user will be added here later.

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import SessionLocal
from models import User
from security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")

def get_db():  #get_db() is a dependency. Each request gets its own fresh session, and the session is closed afterwards, even if an error happens.
    db = SessionLocal()
    try:
        yield db #yield db hands the session to the route. Everything after yield (the finally block) runs after the response is done. This is why you don't call db.close() inside every route.
    finally:
        db.close()


def get_current_user(
    token:str = Depends(oauth2_scheme),
    db:Session = Depends(get_db),
)->User:
    error = HTTPException(status_code=401, detail="Invalid or expired token")
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError:
        raise error
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise error
    return user
