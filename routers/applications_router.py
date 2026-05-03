from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user, require_admin, require_officer
from models import User
from schemas import ApplicationCreate, ApplicationUpdate, StatusUpdate, ApplicationStatus
import services.application_service as app_service

# APIRouter works exactly like the FastAPI app instance
# but for a group of related routes
router = APIRouter(
    prefix="/applications",     # All routes here start with /applications
    tags=["Applications"]       # Groups them in /docs
)


@router.get("")
async def get_all_applications(
    status: ApplicationStatus = None,
    limit: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return app_service.fetch_all_applications(
        db=db,
        status=status.value if status else None,
        limit=limit,
        current_user=current_user
    )


@router.get("/{application_id}")
async def get_application(
    application_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return app_service.fetch_application(application_id, db)


@router.post("", status_code=201)
async def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return app_service.create_application(application, db)


@router.put("/{application_id}")
async def update_application(
    application_id: str,
    updates: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_officer)
):
    return app_service.update_application(application_id, updates, db)


@router.patch("/{application_id}/status")
async def update_status(
    application_id: str,
    body: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_officer)
):
    return app_service.update_application_status(
        application_id,
        body.status.value,
        db
    )


@router.delete("/{application_id}")
async def delete_application(
    application_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    return app_service.delete_application(application_id, db)