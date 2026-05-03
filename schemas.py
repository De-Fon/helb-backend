from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


# ─────────────────────────────────────────
# Enum for valid statuses
# ─────────────────────────────────────────
class ApplicationStatus(str, Enum):
    PENDING      = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED     = "approved"
    REJECTED     = "rejected"

# Why inherit from str AND Enum?
# → str  makes it JSON serializable ("pending" not ApplicationStatus.PENDING)
# → Enum restricts values to only what's defined


# ─────────────────────────────────────────
# Schema 1: Creating an application (POST)
# What the CLIENT sends to us
# ─────────────────────────────────────────
class ApplicationCreate(BaseModel):
    student_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Full legal name of the student",
        examples=["De Fon Kamau"]
    )
    national_id: str = Field(
        ...,
        min_length=7,
        max_length=20,
        description="National ID or passport number",
        examples=["12345678"]
    )
    course: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Current course of study",
        examples=["Bachelor of Science in Computer Science"]
    )
    institution: str = Field(
        ...,
        min_length=2,
        max_length=150,
        description="Name of university or college",
        examples=["University of Nairobi"]
    )
    amount_requested: float = Field(
        ...,
        gt=0,
        le=200000,
        description="Loan amount in KES. Must be between 1 and 200,000.",
        examples=[50000]
    )

    # ── Custom Validators ─────────────────
    @field_validator("student_name")
    @classmethod
    def name_must_be_letters(cls, value):
        # Strip whitespace then check
        cleaned = value.strip()
        if not all(c.isalpha() or c.isspace() for c in cleaned):
            raise ValueError("Name must contain only letters and spaces")
        return cleaned.title()  # "de fon kamau" → "De Fon Kamau"

    @field_validator("national_id")
    @classmethod
    def national_id_must_be_digits(cls, value):
        cleaned = value.strip()
        if not cleaned.isdigit():
            raise ValueError("National ID must contain only digits")
        return cleaned

    @field_validator("amount_requested")
    @classmethod
    def amount_must_be_reasonable(cls, value):
        # Round to 2 decimal places — no one sends KES 50000.123456
        return round(value, 2)


# ─────────────────────────────────────────
# Schema 2: Updating an application (PUT)
# All fields optional — only send what changed
# ─────────────────────────────────────────
class ApplicationUpdate(BaseModel):
    student_name:     Optional[str]   = Field(None, min_length=2, max_length=100)
    course:           Optional[str]   = Field(None, min_length=2, max_length=100)
    institution:      Optional[str]   = Field(None, min_length=2, max_length=150)
    amount_requested: Optional[float] = Field(None, gt=0, le=200000)

    # national_id deliberately excluded — cannot be changed after submission


# ─────────────────────────────────────────
# Schema 3: Status update (PATCH)
# ─────────────────────────────────────────
class StatusUpdate(BaseModel):
    status: ApplicationStatus = Field(
        ...,
        description="New status for the application",
        examples=["approved"]
    )


# ─────────────────────────────────────────
# Schema 4: Full application (what we store + return)
# ─────────────────────────────────────────
class ApplicationResponse(BaseModel):
    id:               str
    student_name:     str
    national_id:      str
    course:           str
    institution:      str
    amount_requested: float
    status:           ApplicationStatus
    submitted_at:     str
    updated_at:       str

# ─────────────────────────────────────────
# User registration
# ─────────────────────────────────────────
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email:    str = Field(..., min_length=6, max_length=150)
    password: str = Field(..., min_length=8, max_length=100)

    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, value):
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Invalid email format")
        return value.lower().strip()

@field_validator("password")
@classmethod
def password_must_be_strong(cls, value):
    if not any(c.isupper() for c in value):
        raise ValueError("Password must contain at least one uppercase letter")
    if not any(c.isdigit() for c in value):
        raise ValueError("Password must contain at least one number")
    return value
    # No length cap needed — Argon2 handles any length
# ─────────────────────────────────────────
# Login
# ─────────────────────────────────────────
class UserLogin(BaseModel):
    username: str
    password: str


# ─────────────────────────────────────────
# Token response
# ─────────────────────────────────────────
class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    expires_in:   int = 1800     # 30 minutes in seconds
    role:         str