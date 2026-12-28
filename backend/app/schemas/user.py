
from datetime import datetime
from typing import Optional, Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator
)


class UserRegister(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr = Field(max_length=255)

    password: str = Field(
        min_length=8,
        max_length=128
    )

    phone_number: Optional[str] = Field(
        default=None,
        max_length=20
    )

    district: Optional[str] = Field(
        default=None,
        max_length=100
    )

    preferred_language: Literal["en", "ml"] = "en"

    @field_validator("full_name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.lower()


class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.lower()


class UserResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    phone_number: Optional[str]
    district: Optional[str]
    preferred_language: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"

class UserUpdate(BaseModel):

    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    phone_number: Optional[str] = Field(
        default=None,
        max_length=20
    )

    district: Optional[str] = Field(
        default=None,
        max_length=100
    )

    preferred_language: Optional[Literal["en", "ml"]] = None

    @field_validator("full_name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    model_config = ConfigDict(extra="forbid")