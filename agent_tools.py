# Tools the AI agent can call. Each one is plain Python.
# user_id always comes from our code, never from the model.

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Application

ALLOWED_STATUSES = {"applied", "interview", "offer", "rejected"}


def count_applications(db: Session, user_id: int, status: str | None = None) -> dict:
    stmt = select(func.count()).select_from(Application).where(Application.user_id == user_id)
    if status is not None:
        if status not in ALLOWED_STATUSES:
            return {"error": f"Invalid status: {status}"}
        stmt = stmt.where(Application.status == status)
    return {"count": db.scalar(stmt)}

def list_applications(db: Session, user_id: int, status: str | None = None) -> dict:
    # Step 1: build the base query, owned by this user only

    stmt = select(Application).where(Application.user_id == user_id)

     # Step 2: add the optional status filter
    if status is not None:
        if status not in ALLOWED_STATUSES:
            return {"error": f"Invalid status: {status}"}
        
        stmt = stmt.where(Application.status == status)

    # Step 3: limit to 10 rows and run the query
    stmt = stmt.order_by(Application.id).limit(10)
    rows = db.scalars(stmt).all()

    # Step 4: turn each row into a small dict
    items = []
    for row in rows:
        items.append({"id":row.id , "company" : row.company, "role":row.role, "status":row.status})

    return {"applications": items}

def update_status(db: Session, user_id: int, application_id: int, status: str) -> dict:
    # Check 1: is the new status allowed?
    if status not in ALLOWED_STATUSES:
        return {"error": f"Invalid status: {status}"}

    # Check 2: find the row, and make sure it exists AND belongs to this user
    item = db.get(Application, application_id)
    if item is None or item.user_id != user_id:
        return {"error": "Application not found"}

    # The change: set it, save it
    item.status = status
    db.commit()
    return {"id": item.id, "company": item.company, "status": item.status}

def create_application(db: Session, user_id: int, company: str, role: str, status: str = "applied") -> dict:
    # Check 1: is the status allowed?
    if status not in ALLOWED_STATUSES:
        return {"error": f"Invalid status: {status}"}

    # Check 2: are company and role usable?
    company = (company or "").strip()[:100]
    role = (role or "").strip()[:100]
    if not company or not role:
        return {"error": "Company and role are required"}

    # Create it, owned by this user
    item = Application(company=company, role=role, status=status, user_id=user_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "company": item.company, "role": item.role, "status": item.status}