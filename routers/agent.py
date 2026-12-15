# Routes for the AI agent: chat with an assistant that can read and update your applications.

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from agent import run_agent
from dependencies import get_current_user, get_db
from models import User
from schemas import ChatIn, ChatOut

router = APIRouter(prefix="/agent", tags=["agent"])

@router.post("/chat", response_model=ChatOut)
def chat(
    data:ChatIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    answer = run_agent(db, current_user.id, data.message)
    return {"answer": answer}
