from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from utils.storage import load_json, save_json

from datetime import date

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ---------------- ADMIN DASHBOARD ----------------

@router.get("/admin")
def admin_dashboard(request: Request, start: str = None, end: str = None):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/login")

    bookings = load_json("bookings.json")
    incomes = load_json("finance_income.json")
    expenses = load_json("finance_expenses.json")
    employees = load_json("employees.json")

    # ---------------- FILTER BOOKINGS ----------------

    if start:
        bookings = [b for b in bookings if b.get("date") >= start]

    if end:
        bookings = [b for b in bookings if b.get("date") <= end]


    # ---------------- STATS ----------------

    income_month = sum(float(i.get("amount", 0)) for i in incomes)
    expense_month = sum(float(e.get("amount", 0)) for e in expenses)

    profit = income_month - expense_month


    # ---------------- TODAY BOOKINGS ----------------

    today = str(date.today())

    today_bookings = [b for b in bookings if b.get("date") == today]

    bookings_today = len(today_bookings)

    next_client = today_bookings[0]["client"] if today_bookings else "Няма"

    revenue_today = 0


    # ---------------- BEST SERVICE ----------------

    service_counter = {}

    for b in bookings:

        service = b.get("service")

        service_counter[service] = service_counter.get(service, 0) + 1

    best_service = max(service_counter, key=service_counter.get) if service_counter else "Няма"


    # ---------------- DAILY REVENUE CHART ----------------

    daily = {}

    for inc in incomes:

        d = inc.get("date")
        amount = float(inc.get("amount", 0))

        daily[d] = daily.get(d, 0) + amount


    daily_chart = {
        "labels": list(daily.keys()),
        "values": list(daily.values())
    }


    # ---------------- SERVICE CHART ----------------

    service_chart = {
        "labels": list(service_counter.keys()),
        "values": list(service_counter.values())
    }


    # ---------------- USER PERMISSIONS ----------------

    employee = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee = e

    permissions = []

    if employee and "permissions" in employee:
        permissions = employee["permissions"]


    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "bookings": bookings,
            "incomes": incomes,
            "expenses": expenses,
            "employees": employees,
            "permissions": permissions,
            "user": user,

            "income_month": f"{income_month:.2f} €",
            "expense_month": f"{expense_month:.2f} €",
            "profit": f"{profit:.2f} €",

            "bookings_today": bookings_today,
            "next_client": next_client,
            "revenue_today": f"{revenue_today:.2f} €",

            "best_service": best_service,

            "daily_chart": daily_chart,
            "service_chart": service_chart,

            "start": start,
            "end": end
        }
    )


# ---------------- USERS PAGE ----------------

@router.get("/admin/users")
def admin_users(request: Request):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/login")

    users = load_json("users.json")
    employees = load_json("employees.json")

    employee_emails = [e.get("user_email") for e in employees]

    return templates.TemplateResponse(
        "admin_users.html",
        {
            "request": request,
            "users": users,
            "employee_emails": employee_emails
        }
    )


# ---------------- ADD USER TO EMPLOYEES ----------------

@router.get("/admin/add_employee/{index}")
def add_employee_from_user(request: Request, index: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/login")

    users = load_json("users.json")
    employees = load_json("employees.json")

    if 0 <= index < len(users):

        u = users[index]

        for e in employees:
            if e.get("user_email") == u["email"]:
                return RedirectResponse("/admin/users")

        employees.append({
            "name": u["name"],
            "role": "Служител",
            "user_email": u["email"],
            "status": "active",
            "active": True,
            "permissions": []
        })

        users[index]["role"] = "employee"

    save_json("users.json", users)
    save_json("employees.json", employees)

    return RedirectResponse("/schedule")


# ---------------- CHANGE ROLE ----------------

@router.get("/admin/change_role/{index}/{role}")
def change_role(request: Request, index: int, role: str):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/login")

    users = load_json("users.json")

    if 0 <= index < len(users):
        users[index]["role"] = role

    save_json("users.json", users)

    return RedirectResponse("/admin/users")


# ---------------- EMPLOYEE PERMISSIONS ----------------

@router.get("/admin/employee_permissions/{i}")
def employee_permissions_page(request: Request, i: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/login")

    employees = load_json("employees.json")

    if i >= len(employees):
        return RedirectResponse("/schedule")

    employee = employees[i]

    if "permissions" not in employee:
        employee["permissions"] = []

    return templates.TemplateResponse(
        "admin_employee_permissions.html",
        {
            "request": request,
            "employee": employee,
            "index": i
        }
    )


# ---------------- SAVE EMPLOYEE PERMISSIONS ----------------

@router.post("/admin/employee_permissions/{i}")
async def save_employee_permissions(request: Request, i: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/login")

    employees = load_json("employees.json")

    if i >= len(employees):
        return RedirectResponse("/schedule")

    form = await request.form()

    permissions = form.getlist("permissions")

    employees[i]["permissions"] = permissions

    save_json("employees.json", employees)

    return RedirectResponse("/schedule", status_code=303)