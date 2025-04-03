from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import random
import datetime

app = FastAPI()
templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

# Global variables
active_students = set()
current_code = None
code_generated_time = None
CODE_DURATION = 20  # 20 seconds

@app.get("/lecturer", response_class=HTMLResponse)
async def lecturer_page(request: Request):
    global current_code, code_generated_time
    # Check if code is expired
    if current_code and (datetime.datetime.now() - code_generated_time).seconds > CODE_DURATION:
        current_code = None
        code_generated_time = None

    remaining_time = CODE_DURATION - (datetime.datetime.now() - code_generated_time).seconds if current_code else 0
    remaining_time = max(0, remaining_time)

    return templates.TemplateResponse("lecturer.html", {
        "request": request,
        "student_count": len(active_students),
        "code": current_code if current_code else None,
        "timer": remaining_time
    })

@app.get("/generate-code", response_class=HTMLResponse)
async def generate_code(request: Request):
    global current_code, code_generated_time
    current_code = str(random.randint(100000, 999999))
    code_generated_time = datetime.datetime.now()
    return templates.TemplateResponse("lecturer.html", {
        "request": request,
        "student_count": len(active_students),
        "code": current_code,
        "timer": CODE_DURATION
    })

@app.get("/student-connected/{student_id}")
async def student_connected(student_id: str):
    active_students.add(student_id)
    return {"message": f"Student {student_id} connected."}

@app.get("/student-disconnected/{student_id}")
async def student_disconnected(student_id: str):
    active_students.discard(student_id)
    return {"message": f"Student {student_id} disconnected."}
