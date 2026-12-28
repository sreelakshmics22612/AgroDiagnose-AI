
from sqlalchemy import (
    Column, Integer, String, Boolean,
    DateTime, CheckConstraint, func
)

from app.database import Base


class User(Base):

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "preferred_language IN ('en', 'ml')",
            name="check_user_language"
        ),
        CheckConstraint(
            "role IN ('farmer', 'admin')",
            name="check_user_role"
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    full_name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    phone_number = Column(
        String(20),
        nullable=True
    )

    district = Column(
        String(100),
        nullable=True
    )

    preferred_language = Column(
        String(10),
        nullable=False,
        server_default="en"
    )

    role = Column(
        String(20),
        nullable=False,
        server_default="farmer"
    )

    is_active = Column(
        Boolean,
        nullable=False,
        server_default="true"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
