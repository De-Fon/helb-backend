from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models import User
from schemas import UserRegister, UserLogin
import services.auth_service as auth_service

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", status_code=201)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    return auth_service.register_user(user_data, db)


@router.post("/login")
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    return auth_service.login_user(credentials.username, credentials.password, db)


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id":         str(current_user.id),
        "username":   current_user.username,
        "email":      current_user.email,
        "role":       current_user.role,
        "is_active":  current_user.is_active,
        "created_at": current_user.created_at.isoformat()
    }