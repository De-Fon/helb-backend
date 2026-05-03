from sqlalchemy import Column, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime, timezone
import uuid
import enum 
from database import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    student_name = Column(
        String(100),
        nullable=False
    )

    national_id = Column(
        String(20),
        nullable=False,
        unique=True
    )

    course = Column(
        String(100),
        nullable=False
    )

    institution = Column(
        String(150),
        nullable=False
    )

    amount_requested = Column(
        Float,
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="pending"
    )

    submitted_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    loan_status = Column(
        String(30),
        nullable=True,
        default="not_disbursed"
    )

    loastatus = Column(
        String(30),
        nullable=True,
        default="not_disbursed"
    )

class UserRole(str, enum.Enum):
    ADMIN   = "admin"
    OFFICER = "officer"
    STUDENT = "student"


class User(Base):
    __tablename__ = "users"

    id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    username    = Column(String(50),  nullable=False, unique=True)
    email       = Column(String(150), nullable=False, unique=True)
    password    = Column(String(255), nullable=False)
    # ^^^ stores the bcrypt hash — never plain text

    role        = Column(String(20), nullable=False, default=UserRole.STUDENT)
    is_active   = Column(String,     nullable=False, default=True)
    created_at  = Column(
                    DateTime(timezone=True),
                    default=lambda: datetime.now(timezone.utc)
                )