from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.database import engine
from app import models
from . import auth
from .routers import student, lecturer

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Jinja2 setup
templates = Jinja2Templates(directory="templates")

# Routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(student.router, prefix="/student", tags=["student"])
app.include_router(lecturer.router, prefix="/lecturer", tags=["lecturer"])

@app.get("/")
def read_root():
    return {"message": "Welcome to Student Attendance API"}

@app.get("/student", response_class=HTMLResponse)
def get_student_portal(request: Request):
    # Return the index.html (student login + attendance form)
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/lecturer", response_class=HTMLResponse)
def get_lecturer_portal(request: Request):
    # Return the lecturer.html (lecturer login, generate code, view records)
    return templates.TemplateResponse("lecturer.html", {"request": request})
