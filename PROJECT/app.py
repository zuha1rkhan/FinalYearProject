# app.py
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from database import db
import datetime

app = FastAPI()
templates = Jinja2Templates(directory="templates")

def get_current_user(request: Request):
    user_id = request.cookies.get("user_id")
    if user_id:
        return db.get_user_by_id(int(user_id))
    return None

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    user = get_current_user(request)
    if user and user["role"] == "student":
        return RedirectResponse(url="/attendance")
    return RedirectResponse(url="/login")

@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "role": "student"})

@app.post("/login", response_class=HTMLResponse)
async def login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    user = db.verify_user(username, password, "student")
    if user:
        response = RedirectResponse(url="/attendance", status_code=303)
        response.set_cookie(key="user_id", value=str(user["user_id"]))
        print("COOKIE SET!!!")
        return response
    else:
        print("INVALID COOKIE!")
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials", "role": "student"})

@app.get("/attendance", response_class=HTMLResponse)
async def attendance_form(request: Request):
    user = get_current_user(request)
    if not user or user["role"] != "student":
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("attendance.html", {"request": request, "username": user["username"]})

@app.post("/submit-attendance", response_class=HTMLResponse)
async def submit_attendance(request: Request, code: str = Form(...)):
    user = get_current_user(request)
    if not user or user["role"] != "student":
        return RedirectResponse(url="/login")
    active_code = db.get_active_lecture_code()
    if active_code and active_code["code"] == code:
        expires_at = datetime.datetime.fromisoformat(active_code["expires_at"])
        if datetime.datetime.now() <= expires_at:
            db.add_attendance(user["user_id"], code)
            return templates.TemplateResponse("success.html", {"request": request, "message": "Attendance recorded."})
    return templates.TemplateResponse("attendance.html", {"request": request, "error": "Invalid or expired attendance code.", "username": user["username"]})
