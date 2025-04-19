# main.py

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app import models
from app.auth import router as auth_router
from app.routers import student, lecturer

# 1. Create tables
models.Base.metadata.create_all(bind=engine)

# 2. Instantiate FastAPI
app = FastAPI(
    title="Unified Attendance Portal",
    version="1.0.0",
)

# (Optional) If you ever need CORS, you can enable it here:
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# 3. Point Jinja at your templates folder
templates = Jinja2Templates(directory="templates")

# 4. Include your routers
app.include_router(auth_router,   prefix="/auth",    tags=["auth"])
app.include_router(student.router, prefix="/student", tags=["student"])
app.include_router(lecturer.router,prefix="/lecturer",tags=["lecturer"])

# 5. Serve your HTML portals
@app.get("/student", response_class=HTMLResponse)
def student_portal(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/lecturer", response_class=HTMLResponse)
def lecturer_portal(request: Request):
    return templates.TemplateResponse("lecturer.html", {"request": request})
