from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import User
from schemas import UserRegister
from auth import hash_password, verify_password, create_access_token


def register_user(data: UserRegister, db: Session) -> dict:
    """
    Business rules:
      - Username must be unique
      - Email must be unique
      - Password is hashed before storage
    """
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(
            status_code=409,
            detail=f"Username '{data.username}' is already taken"
        )

    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(
            status_code=409,
            detail=f"Email '{data.email}' is already registered"
        )

    new_user = User(
        username = data.username,
        email    = data.email,
        password = hash_password(data.password),
        role     = "student"
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "Account created successfully",
            "user": {
                "id":       str(new_user.id),
                "username": new_user.username,
                "email":    new_user.email,
                "role":     new_user.role
            }
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Registration failed. Please try again."
        )


def login_user(username: str, password: str, db: Session) -> dict:
    """
    Business rules:
      - Generic error message — never reveal which field was wrong
      - Inactive accounts cannot log in
    """
    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(password, user.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated. Contact admin."
        )

    token = create_access_token(data={
        "sub":  user.username,
        "role": user.role
    })

    return {
        "access_token": token,
        "token_type":   "bearer",
        "expires_in":   1800,
        "role":         user.role
    }