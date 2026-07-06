from sqlalchemy import Column, Integer, String, Date, Enum
from app.database import Base
import enum


class Gender(str, enum.Enum):
    MALE = "Муж."
    FEMALE = "Жен."


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    last_name = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    patronymic = Column(String, nullable=True)
    phone = Column(String, nullable=False)
    birth_date = Column(Date, nullable=False)
    gender = Column(Enum(Gender), nullable=False)
    photo_path = Column(String, nullable=True)