# Attendance/app/main_student.py
"""
Main entry point for the Student Portal.
This file creates a FastAPI app that includes the authentication and student routers,
and serves HTML pages (e.g., index.html) for students.
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.database import engine
from app import models
from app.routers import student
from app.auth import router as auth_router

# Create the database tables if not already created
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app for students
app = FastAPI(
    title="Student Portal",
    description="API and UI for student attendance",
    version="1.0.0",
)


templates = Jinja2Templates(directory="templates")

# Include authentication and student routers
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(student.router, prefix="/student", tags=["student"])

# A route to serve the student HTML page
@app.get("/student", response_class=HTMLResponse)
def get_student_portal(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

