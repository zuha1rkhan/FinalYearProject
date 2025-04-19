# lecturer.py
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from database import db
import random, datetime

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

def get_current_lecturer(request: Request):
    user_id = request.cookies.get("user_id")
    if user_id:
        user = db.get_user_by_id(int(user_id))
        if user and user["role"] == "lecturer":
            return user
    return None

@app.get("/login", response_class=HTMLResponse)
async def lecturer_login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "role": "lecturer"})

@app.post("/login", response_class=HTMLResponse)
async def lecturer_login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    user = db.verify_user(username, password, "lecturer")
    if user:
        response = RedirectResponse(url="/lecturer", status_code=303)
        response.set_cookie(key="user_id", value=str(user["user_id"]))
        return response
    else:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials", "role": "lecturer"})

@app.get("/lecturer", response_class=HTMLResponse)
async def lecturer_dashboard(request: Request):
    lecturer = get_current_lecturer(request)
    if not lecturer:
        return RedirectResponse(url="/login")
    active_code = db.get_active_lecture_code()
    attendance_records = []
    if active_code:
        attendance_records = db.get_attendance_records_by_code(active_code["code"])
    return templates.TemplateResponse("lecturer.html", {
        "request": request,
        "lecturer": lecturer,
        "active_code": active_code,
        "attendance_records": attendance_records
    })

@app.post("/generate-code", response_class=HTMLResponse)
async def generate_code(request: Request):
    lecturer = get_current_lecturer(request)
    if not lecturer:
        return RedirectResponse(url="/login")
    code = str(random.randint(100000, 999999))
    db.add_lecture_code(code, lecturer["user_id"], valid_minutes=5)
    return RedirectResponse(url="/lecturer", status_code=303)
