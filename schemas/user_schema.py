from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class UserCreate(BaseModel):

    name: str = Field(min_length=2, max_length=150)

    email: EmailStr

    phone: Optional[str] = Field(
        default=None,
        max_length=20
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty.")

        return value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return str(value).strip().lower()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if value is None:
            return None

        value = value.strip()

        if value and not value.replace("+", "").isdigit():
            raise ValueError("Enter a valid phone number.")

        return value or None


class UserLogin(BaseModel):

    email: EmailStr

    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return str(value).strip().lower()