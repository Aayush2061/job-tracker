from fastapi import APIRouter, Depends ,HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from fastapi.security import OAuth2PasswordRequestForm
from security import create_access_token, hash_password, verify_password

from dependencies import get_db , get_current_user
from models import User
from schemas import UserCreate, UserOut


router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register", response_model=UserOut , status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == data.email))
    if existing is not None:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(email=data.email, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login")
def login(
    form:OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(User).where(User.email == form.username))
    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user