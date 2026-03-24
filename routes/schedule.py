from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

import datetime
import calendar

from utils.storage import load_json, save_json

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ---------- SCHEDULE PAGE ----------

@router.get("/schedule", response_class=HTMLResponse)
def schedule_page(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    employees = load_json("employees.json")
    users = load_json("users.json")

    return templates.TemplateResponse(
        "schedule.html",
        {
            "request": request,
            "employees": employees,
            "users": users,
            "user": user
        }
    )


# ---------- ADD EMPLOYEE ----------

@router.post("/add_employee")
async def add_employee(request: Request):

    form = await request.form()

    user_email = form.get("user_email")
    role = form.get("role")

    users = load_json("users.json")
    employees = load_json("employees.json")

    name = None

    for u in users:
        if u["email"] == user_email:
            name = u["name"]
            break

    if not name:
        return RedirectResponse("/schedule", status_code=303)

    employees.append({
        "name": name,
        "user_email": user_email,
        "role": role,
        "status": "active"
    })

    save_json("employees.json", employees)

    return RedirectResponse("/schedule", status_code=303)



# ---------- DELETE EMPLOYEE ----------

@router.get("/delete_employee/{i}")
def delete_employee(request: Request, i: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/")

    employees = load_json("employees.json")

    if 0 <= i < len(employees):
        employees.pop(i)

    save_json("employees.json", employees)

    return RedirectResponse("/schedule", status_code=303)


# ---------- CHANGE EMPLOYEE STATUS ----------

@router.get("/set_employee_status/{i}/{status}")
def set_employee_status(request: Request, i: int, status: str):

    user = request.session.get("user")

    if not user or user.get("role") not in ["admin", "manager"]:
        return RedirectResponse("/")

    employees = load_json("employees.json")

    if 0 <= i < len(employees):

        employees[i]["status"] = status

        if status == "active":
            employees[i]["active"] = True
        else:
            employees[i]["active"] = False

    save_json("employees.json", employees)

    return RedirectResponse("/schedule", status_code=303)


# ---------- GENERATE SCHEDULE ----------

@router.post("/generate", response_class=HTMLResponse)
def generate(
    request: Request,
    month: int = Form(...),
    year: int = Form(None)
):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    if not year:
        year = datetime.datetime.now().year

    employees = load_json("employees.json")

    # служител вижда само себе си
    employee = next(
        (e for e in employees if e.get("user_email") == user["email"]),
        None
    )

    if employee and "calendar" not in employee.get("permissions", []):
        return RedirectResponse("/")

    if employee:
        employees = [employee]

    active_employees = [e for e in employees if e.get("active")]

    days_count = calendar.monthrange(year, month)[1]

    days = list(range(1, days_count + 1))

    day_names = []

    day_map = {
        0:"Пн",1:"Вт",2:"Ср",3:"Чт",4:"Пт",5:"Сб",6:"Нд"
    }

    for d in days:
        day_names.append(day_map[calendar.weekday(year,month,d)])

    shifts = []

    for emp in active_employees:

        arr=[]
        toggle=True

        for d in days:

            if day_names[d-1] in ["Сб","Нд"]:
                arr.append("П")

            else:

                if toggle:
                    arr.append("С1")
                else:
                    arr.append("С2")

                toggle = not toggle

        shifts.append(arr)

    return templates.TemplateResponse(
        "print_schedule.html",
        {
            "request":request,
            "employees":active_employees,
            "days":days,
            "day_names":day_names,
            "shifts":shifts,
            "month":month,
            "year":year
        }
    )