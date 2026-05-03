from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError

from database import get_db

load_dotenv()

# ─────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────
SECRET_KEY = os.getenv("SECRET_KEY")
# Used to sign tokens — must be long, random, and secret
# Generate one with: openssl rand -hex 32

ALGORITHM = "HS256"
# HMAC with SHA-256 — standard JWT signing algorithm

ACCESS_TOKEN_EXPIRE_MINUTES = 30
# Token expires after 30 minutes
# User must log in again after this


# ─────────────────────────────────────────
# Argon2 hasher instance
# ─────────────────────────────────────────
ph = PasswordHasher(
    time_cost=2,        # Number of iterations
    memory_cost=65536,  # 64MB of memory used during hashing
    parallelism=2,      # Number of parallel threads
    hash_len=32,        # Length of the hash
    salt_len=16         # Length of the random salt
)
# These defaults are already secure.
# Higher values = more secure but slower.
# time_cost=2, memory_cost=65536 is the recommended baseline.


def hash_password(password: str) -> str:
    """Hashes a plain text password using Argon2."""
    return ph.hash(password)
    # No character limit unlike bcrypt's 72 byte restriction
    # Automatically generates a unique salt per hash
    # Output looks like:
    # $argon2id$v=19$m=65536,t=2,p=2$randomsalt$hashvalue


def verify_password(plain: str, hashed: str) -> bool:
    """
    Verifies a plain password against a stored Argon2 hash.
    Returns True if match, False if not.
    """
    try:
        ph.verify(hashed, plain)
        return True
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False
# ─────────────────────────────────────────
# Token operations
# ─────────────────────────────────────────
def create_access_token(data: dict) -> str:
    """
    Creates a signed JWT token.
    'data' is what we embed inside the token (username, role).
    """
    payload = data.copy()

    # Set expiry time
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp": expire})

    # Sign and encode the token
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def decode_access_token(token: str) -> dict:
    """
    Decodes and verifies a JWT token.
    Raises HTTPException if token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or has expired. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"}
            # WWW-Authenticate header tells the client what auth method to use
        )


# ─────────────────────────────────────────
# OAuth2 scheme — tells FastAPI where to find the token
# ─────────────────────────────────────────
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
# tokenUrl="/auth/login" → where clients go to get a token
# FastAPI uses this to add a login button to /docs automatically


# ─────────────────────────────────────────
# Current user dependency
# ─────────────────────────────────────────
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Extracts and validates the current user from the JWT token.
    Used as a dependency on any protected route.
    """
    from models import User   # imported here to avoid circular imports

    payload = decode_access_token(token)

    username: str = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=401,
            detail="Invalid token — no user identity found"
        )

    # Verify user still exists in database
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account no longer exists"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated"
        )

    return user


# ─────────────────────────────────────────
# Role-based access dependencies
# ─────────────────────────────────────────
def require_admin(current_user = Depends(get_current_user)):
    """
    Dependency that only allows admin users through.
    Add to any route that should be admin-only.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required for this action"
        )
    return current_user


def require_officer(current_user = Depends(get_current_user)):
    """
    Allows both admins and officers through.
    Students cannot access routes with this dependency.
    """
    if current_user.role not in ["admin", "officer"]:
        raise HTTPException(
            status_code=403,
            detail="Officer or admin access required"
        )
    return current_user