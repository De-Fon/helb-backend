from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
from uuid import UUID

from models import Application
from schemas import ApplicationCreate, ApplicationUpdate, ApplicationStatus


# ─────────────────────────────────────────
# Helper — reused across all service methods
# ─────────────────────────────────────────
def get_application_by_id(application_id: str, db: Session) -> Application:
    """
    Fetches one application by ID.
    Validates UUID format first.
    Raises 404 if not found.
    """
    try:
        UUID(application_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"'{application_id}' is not a valid application ID"
        )

    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail=f"No application found with ID '{application_id}'"
        )
    return application


# ─────────────────────────────────────────
# Serialize — model → dict for JSON response
# ─────────────────────────────────────────
def serialize(application: Application) -> dict:
    return {
        "id":               str(application.id),
        "student_name":     application.student_name,
        "national_id":      application.national_id,
        "course":           application.course,
        "institution":      application.institution,
        "amount_requested": application.amount_requested,
        "status":           application.status,
        "submitted_at":     application.submitted_at.isoformat() if application.submitted_at else None,
        "updated_at":       application.updated_at.isoformat() if application.updated_at else None,
    }


# ─────────────────────────────────────────
# Service 1 — Fetch all applications
# ─────────────────────────────────────────
def fetch_all_applications(
    db: Session,
    status: str = None,
    limit: int = None,
    current_user = None
) -> dict:
    """
    Retrieves applications with optional filtering.
    Students only see their own applications.
    """
    if limit is not None and limit <= 0:
        raise HTTPException(
            status_code=400,
            detail="'limit' must be a positive integer"
        )

    query = db.query(Application)

    # Role-based filtering — students see only their own
    if current_user and current_user.role == "student":
        query = query.filter(Application.national_id == current_user.username)

    if status:
        query = query.filter(Application.status == status)

    if limit:
        query = query.limit(limit)

    applications = query.all()

    return {
        "total": len(applications),
        "filter_applied": status,
        "applications": [serialize(a) for a in applications]
    }


# ─────────────────────────────────────────
# Service 2 — Fetch one application
# ─────────────────────────────────────────
def fetch_application(application_id: str, db: Session) -> dict:
    application = get_application_by_id(application_id, db)
    return {"application": serialize(application)}


# ─────────────────────────────────────────
# Service 3 — Create application
# ─────────────────────────────────────────
def create_application(data: ApplicationCreate, db: Session) -> dict:
    """
    Business rules:
      - Minimum loan amount is KES 5,000
      - No duplicate national IDs
    """
    if data.amount_requested < 5000:
        raise HTTPException(
            status_code=400,
            detail="Minimum loan amount is KES 5,000"
        )

    new_application = Application(
        student_name     = data.student_name,
        national_id      = data.national_id,
        course           = data.course,
        institution      = data.institution,
        amount_requested = data.amount_requested,
        status           = ApplicationStatus.PENDING.value
    )

    try:
        db.add(new_application)
        db.commit()
        db.refresh(new_application)

        return {
            "message": "Application submitted successfully",
            "application": serialize(new_application)
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"An application for national ID '{data.national_id}' already exists"
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to submit application. Please try again."
        )


# ─────────────────────────────────────────
# Service 4 — Update application
# ─────────────────────────────────────────
def update_application(
    application_id: str,
    updates: ApplicationUpdate,
    db: Session
) -> dict:
    """
    Business rules:
      - Cannot update approved or rejected applications
      - Must provide at least one field
    """
    application = get_application_by_id(application_id, db)

    update_data = updates.model_dump(exclude_none=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided. Send at least one field to update."
        )

    if application.status in ["approved", "rejected"]:
        raise HTTPException(
            status_code=403,
            detail=f"Cannot modify a '{application.status}' application"
        )

    try:
        for field, value in update_data.items():
            setattr(application, field, value)

        application.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(application)

        return {
            "message": "Application updated successfully",
            "application": serialize(application)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update application."
        )


# ─────────────────────────────────────────
# Service 5 — Update status
# ─────────────────────────────────────────
def update_application_status(
    application_id: str,
    new_status: str,
    db: Session
) -> dict:
    """
    Business rules:
      - Cannot set the same status twice
      - Cannot change status of approved/rejected applications
    """
    application = get_application_by_id(application_id, db)
    current = application.status

    if current == new_status:
        raise HTTPException(
            status_code=400,
            detail=f"Application is already '{current}'"
        )

    if current in ["approved", "rejected"]:
        raise HTTPException(
            status_code=403,
            detail=f"Cannot change status of a '{current}' application"
        )

    try:
        application.status = new_status
        application.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(application)

        return {
            "message": f"Status updated: '{current}' → '{new_status}'",
            "application": serialize(application)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update status."
        )


# ─────────────────────────────────────────
# Service 6 — Delete application
# ─────────────────────────────────────────
def delete_application(application_id: str, db: Session) -> dict:
    """
    Business rules:
      - Cannot delete approved applications
    """
    application = get_application_by_id(application_id, db)

    if application.status == "approved":
        raise HTTPException(
            status_code=403,
            detail="Approved applications cannot be deleted. Change status first."
        )

    try:
        snapshot = serialize(application)
        db.delete(application)
        db.commit()

        return {
            "message": "Application deleted successfully",
            "deleted_application": snapshot
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete application."
        )