from pydantic import BaseModel, field_validator
from datetime import date
from typing import Optional


class EmployeeCreate(BaseModel):
    last_name: str
    first_name: str
    patronymic: Optional[str] = None
    phone: str
    birth_date: date
    gender: str

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):

        if not v.startswith('+7') or len(v) != 12:
            raise ValueError(
                'Телефон должен начинаться с +7 и содержать 12 символов'
            )

        return v
