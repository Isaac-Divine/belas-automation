import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

_PHONE_FORMATTING = re.compile(r"[\s\-().]")
_PHONE_DIGITS = re.compile(r"\+?\d{7,15}")


class CustomerBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)
    company: str | None = Field(default=None, max_length=255)
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        """Accept 7-15 digits, optional leading +, and common separators (space - . ( ))."""
        if value is None:
            return value
        if not _PHONE_DIGITS.fullmatch(_PHONE_FORMATTING.sub("", value)):
            raise ValueError(
                "phone must contain 7 to 15 digits, optionally starting with +"
            )
        return value


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    """PUT replaces the whole customer, so it has the same required fields as create."""


class CustomerRead(CustomerBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
