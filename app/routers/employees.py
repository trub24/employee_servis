import os
import shutil
from datetime import date, datetime
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    UploadFile,
    File,
    Form,
)
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import Employee
from app.templating import templates


router = APIRouter()


def calculate_age(birthdate):
    today = date.today()
    return today.year - birthdate.year - (
        (today.month, today.day) < (birthdate.month, birthdate.day)
    )


@router.get("/", response_class=HTMLResponse)
async def read_employees(
    request: Request,
    search: Optional[str] = None,
    gender: Optional[str] = None,
    age_from: Optional[int] = None,
    age_to: Optional[int] = None,
    page: int = 1,
    db: Session = Depends(get_db),
):
    query = db.query(Employee)

    if search:
        query = query.filter(
            (Employee.last_name.ilike(f"%{search}%")) |
            (Employee.first_name.ilike(f"%{search}%")) |
            (Employee.phone.ilike(f"%{search}%"))
        )

    if gender:
        query = query.filter(Employee.gender == gender)

    employees = query.all()

    if age_from:
        employees = [
            e for e in employees if calculate_age(e.birth_date) >= age_from
        ]

    if age_to:
        employees = [
            e for e in employees if calculate_age(e.birth_date) <= age_to
        ]

    per_page = 5
    total_pages = (
        len(employees) + per_page - 1
    ) // per_page if employees else 1
    start = (page - 1) * per_page
    end = start + per_page
    paginated_employees = employees[start:end]

    employee_data = []

    for emp in paginated_employees:
        clean_photo = emp.photo_path.replace(
            'app/',
            '',
        ) if emp.photo_path else None

        employee_data.append({
            "id": emp.id,
            "photo_path": clean_photo,
            "last_name": emp.last_name,
            "first_name": emp.first_name,
            "patronymic": emp.patronymic,
            "phone": emp.phone,
            "gender": emp.gender.value,
            "age": calculate_age(emp.birth_date),
        })

    return templates.TemplateResponse("index.html", {
        "request": request,
        "employees": employee_data,
        "page": page,
        "total_pages": total_pages,
        "search": search,
        "gender": gender,
        "age_from": age_from,
        "age_to": age_to,
    })


@router.get("/add", response_class=HTMLResponse)
async def add_employee_form(request: Request):
    return templates.TemplateResponse("create.html", {"request": request})


@router.post("/add")
async def create_employee(
    last_name: str = Form(...),
    first_name: str = Form(...),
    patronymic: Optional[str] = Form(None),
    phone: str = Form(...),
    birth_date: str = Form(...),
    gender: str = Form(...),
    photo: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    try:
        if photo and photo.size > 200 * 1024:
            raise HTTPException(
                status_code=400,
                detail="Размер фото не должен превышать 200 кб",
            )

        file_location = None

        if photo and photo.filename:
            os.makedirs("app/static/uploads", exist_ok=True)
            full_disk_path = f"app/static/uploads/{photo.filename}"

            with open(full_disk_path, "wb") as buffer:
                shutil.copyfileobj(photo.file, buffer)

            file_location = f"static/uploads/{photo.filename}"

        parsed_date = datetime.strptime(birth_date, "%Y-%m-%d").date()

        new_emp = Employee(
            last_name=last_name,
            first_name=first_name,
            patronymic=patronymic,
            phone=phone,
            birth_date=parsed_date,
            gender=gender,
            photo_path=file_location,
        )

        db.add(new_emp)
        db.commit()

        return RedirectResponse(url="/", status_code=303)

    except Exception as e:
        print(f"Ошибка при сохранении: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@router.get("/edit/{emp_id}", response_class=HTMLResponse)
async def edit_employee_form(request: Request, emp_id: int, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()

    if not emp:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")

    formatted_date = emp.birth_date.strftime("%Y-%m-%d")

    return templates.TemplateResponse("edit.html", {
        "request": request,
        "employee": emp,
        "birth_date": formatted_date,
    })


@router.post("/edit/{emp_id}")
async def update_employee(
    emp_id: int,
    last_name: str = Form(...),
    first_name: str = Form(...),
    patronymic: Optional[str] = Form(None),
    phone: str = Form(...),
    birth_date: str = Form(...),
    gender: str = Form(...),
    photo: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    try:
        emp = db.query(Employee).filter(Employee.id == emp_id).first()
        
        if not emp:
            raise HTTPException(status_code=404, detail="Сотрудник не найден")

        emp.last_name = last_name
        emp.first_name = first_name
        emp.patronymic = patronymic
        emp.phone = phone
        emp.birth_date = datetime.strptime(birth_date, "%Y-%m-%d").date()
        emp.gender = gender

        if photo and photo.filename:

            if emp.photo_path:
                old_path = f"app/{emp.photo_path}"

                if os.path.exists(old_path):
                    os.remove(old_path)

            if photo.size > 200 * 1024:
                raise HTTPException(status_code=400, detail="Размер фото не должен превышать 200 кб")

            os.makedirs("app/static/uploads", exist_ok=True)
            full_disk_path = f"app/static/uploads/{photo.filename}"

            with open(full_disk_path, "wb") as buffer:
                shutil.copyfileobj(photo.file, buffer)
            emp.photo_path = f"static/uploads/{photo.filename}"

        db.commit()
        return RedirectResponse(url="/", status_code=303)

    except Exception as e:
        print(f"Ошибка при обновлении: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/delete/{emp_id}")
async def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()

    if not emp:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")

    if emp.photo_path:
        full_path = f"app/{emp.photo_path}"
        if os.path.exists(full_path):
            os.remove(full_path)

    db.delete(emp)
    db.commit()

    return RedirectResponse(url="/", status_code=303)
