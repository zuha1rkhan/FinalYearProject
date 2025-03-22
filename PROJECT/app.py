import fastapi
from fastapi import FastAPI, Form, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import datetime

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Temporary in-memory storage (clears after 24 hours)
student_data = {}
last_cleared = datetime.datetime.now()

def clear_old_entries():
    global last_cleared
    now = datetime.datetime.now()
    if (now - last_cleared).total_seconds() > 86400:  # 24 hours
        student_data.clear()
        last_cleared = now

@app.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    clear_old_entries()
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/submit", response_class=HTMLResponse)
async def submit_details(
    request: Request,
    firstname: str = Form(...),
    surname: str = Form(...),
    student_id: str = Form(...)
):
    clear_old_entries()
    if student_id in student_data:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "This student ID has already been logged."
        })
    
    student_data[student_id] = {"firstname": firstname, "surname": surname}
    return RedirectResponse(url="/success", status_code=303)

@app.get("/success", response_class=HTMLResponse)
async def success_page(request: Request):
    return templates.TemplateResponse("success.html", {"request": request})