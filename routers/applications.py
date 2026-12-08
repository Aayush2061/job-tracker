# Routes for /applications: list (with filters and pagination),
# create, get by id, update, and delete job applications.

from fastapi import APIRouter, Depends, Query ,HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from dependencies import get_current_user,get_db

from dependencies import get_db
from models import Application,User
from schemas import (
    ApplicationExtracted,
    ApplicationIn,
    ApplicationOut,
    ApplicationUpdate,
    JobInfo,
    JobTextIn,
    Status,
)
from ai import extract_job_info


router = APIRouter(prefix="/applications", tags=["applications"])

@router.get("", response_model=list[ApplicationOut])
def list_applications(
    status: Status | None = None,
    company: str | None = Query(None, min_length=1, max_length=50),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Application).where(Application.user_id == current_user.id)
    if status is not None:
        stmt = stmt.where(Application.status == status.value)
    if company is not None:
        stmt = stmt.where(Application.company.ilike(f"%{company}%"))
    stmt = stmt.order_by(Application.id).limit(limit).offset(offset)
    return db.scalars(stmt).all()

@router.post("", response_model=ApplicationOut, status_code=201)
def create_application(
    data: ApplicationIn,
    db: Session = Depends(get_db),
    current_user:User = Depends(get_current_user),
):
    item = Application(
        company=data.company, 
        role=data.role, 
        status=data.status,
        user_id=current_user.id,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.get("/{app_id}", response_model=ApplicationOut)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user : User = Depends(get_current_user),
):
    item = db.get(Application, app_id)
    if item is None or item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    return item

@router.put("/{app_id}", response_model=ApplicationOut)
def update_application(
    app_id: int, data: ApplicationIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.get(Application, app_id)
    if item is None or item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    item.company = data.company
    item.role = data.role
    item.status = data.status
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{app_id}", response_model=ApplicationOut)
def patch_application(
    app_id: int,
    data: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.get(Application, app_id)
    if item is None or item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in changes.items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{app_id}")
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.get(Application, app_id)
    if item is None or item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(item)
    db.commit()
    return {"message": f"Deleted {item.company}"}

@router.post("/extract" , response_model=JobInfo)
def extract_application(
    data:JobTextIn,
    current_user: User = Depends(get_current_user),
):
    return extract_job_info(data.text)

@router.post("/from-text", response_model=ApplicationExtracted, status_code=201)
def create_from_text(
    data: JobTextIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    info = extract_job_info(data.text)
    item = Application(
        company=info.company[:100],
        role=info.role[:100],
        status="applied",
        user_id=current_user.id,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"application": item, "skills": info.skills, "location": info.location}