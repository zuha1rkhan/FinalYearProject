# Attendance/app/main_lecturer.py
"""
    Main entry point for the Lecturer Portal.
    This file creates a FastAPI app that includes the authentication and lecturer routers,
    and serves HTML pages for lecturers.
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.database import engine
from app import models
from app.routers import lecturer
from app.auth import router as auth_router


# NEW CODE: CORS 20/04/25 NOT NEEDED
# from fastapi.middleware.cors import CORSMiddleware


# Create the database tables if not already created
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app for lecturers
app = FastAPI(
    title="Lecturer Portal",
    description="API and UI for lecturer attendance code generation and record viewing",
    version="1.0.0",
)

# NEW CODE: CORS 20/04/25 NOT NEEDED
# app.add_middleware(
#   CORSMiddleware,
#   allow_origins=["http://127.0.0.1:8000"],
#   allow_credentials=True,
#   allow_methods=["*"],
#   allow_headers=["*"],
# )


@app.get("/ping")
def ping():
    return {"pong": True}

# Set up Jinja2 templates using the correct relative path (one level up from app/)
templates = Jinja2Templates(directory="templates")

# Include authentication and lecturer routers
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(lecturer.router, prefix="/lecturer", tags=["lecturer"])

# A route to serve the lecturer HTML page
@app.get("/lecturer", response_class=HTMLResponse)
def get_lecturer_portal(request: Request):
    return templates.TemplateResponse("lecturer.html", {"request": request})


