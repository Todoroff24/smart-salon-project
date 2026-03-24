from fastapi import APIRouter, Request, Query
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from utils.storage import load_json

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ===============================
# CALENDAR PAGE
# ===============================

@router.get("/admin_calendar")
def admin_calendar(request: Request, employee: str = Query(None)):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    bookings = load_json("bookings.json")
    employees = load_json("employees.json")

    employee_obj = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee_obj = e
            break

    # -------- ADMIN --------

    if user.get("role") == "admin":

        if employee:
            bookings = [b for b in bookings if b.get("employee") == employee]

        return templates.TemplateResponse(
            "admin_calendar.html",
            {
                "request": request,
                "bookings": bookings,
                "employees": employees,
                "selected_employee": employee
            }
        )

    # -------- STAFF --------

    if employee_obj and "calendar" in employee_obj.get("permissions", []):

        staff_bookings = [
            b for b in bookings
            if b.get("employee") == employee_obj["name"]
        ]

        return templates.TemplateResponse(
            "admin_calendar.html",
            {
                "request": request,
                "bookings": staff_bookings,
                "employees": [],
                "selected_employee": employee_obj["name"]
            }
        )

    return RedirectResponse("/")


# ===============================
# FULLCALENDAR EVENTS API
# ===============================

@router.get("/api/admin-bookings")
def api_admin_bookings(request: Request):

    user = request.session.get("user")

    bookings = load_json("bookings.json")
    employees = load_json("employees.json")
    users = load_json("users.json")

    employee_obj = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee_obj = e
            break

    # ако е служител → вижда само своите часове
    if user.get("role") != "admin" and employee_obj:

        bookings = [
            b for b in bookings
            if b.get("employee") == employee_obj["name"]
        ]

    events = []

    for b in bookings:

        phone = "-"

        # намираме телефона по email
        for u in users:
            if u.get("email") == b.get("email"):
                phone = u.get("phone", "-")
                break

        events.append({

            "title": b.get("service"),

            "start": f"{b.get('date')}T{b.get('time')}",

            "extendedProps": {
                "client": b.get("client"),
                "phone": phone,
                "employee": b.get("employee"),
                "service": b.get("service")
            }

        })

    return events


# ===============================
# EMPLOYEE REVENUE
# ===============================

@router.get("/api/employee-revenue")
def employee_revenue():

    bookings = load_json("bookings.json")

    revenue = {}

    for b in bookings:

        employee = b.get("employee")

        # ако нямаш price в booking → ще е 0
        price = float(b.get("price", 0))

        revenue[employee] = revenue.get(employee, 0) + price

    result = []

    for emp, total in revenue.items():

        result.append({
            "employee": emp,
            "revenue": f"{total:.2f} €"
        })

    return result