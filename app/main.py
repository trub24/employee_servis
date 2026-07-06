import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import employees
from app.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Employee Directory")

app.include_router(employees.router)

os.makedirs("app/static/uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
