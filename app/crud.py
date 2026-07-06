from sqlalchemy.orm import Session
from app import models
from datetime import date


def get_employees(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Employee).offset(skip).limit(limit).all()


def create_employee(db: Session, employee_data):
    db_employee = models.Employee(
        last_name=employee_data.last_name,
        first_name=employee_data.first_name,
        patronymic=employee_data.patronymic,
        phone=employee_data.phone,
        birth_date=employee_data.birth_date,
        gender=employee_data.gender,
        photo_path=employee_data.photo_path,
    )
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)

    return db_employee


def delete_employee(db: Session, emp_id: int):
    emp = db.query(
        models.Employee
    ).filter(
        models.Employee.id == emp_id,
    ).first()

    if emp:
        db.delete(emp)
        db.commit()

    return emp


def calculate_age(birthdate):
    today = date.today()

    return today.year - birthdate.year - (
        (today.month, today.day) < (birthdate.month, birthdate.day)
    )
