from fastapi import APIRouter, Depends ,HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from dependencies import get_db
from models import User
from schemas import UserCreate, UserOut
from security import hash_password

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



