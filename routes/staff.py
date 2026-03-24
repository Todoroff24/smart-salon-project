from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from utils.storage import load_json
import datetime

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/staff")
def staff_dashboard(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    employees = load_json("employees.json")
    bookings = load_json("bookings.json")
    incomes = load_json("finance_income.json")

    employee = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee = e
            break

    if not employee:
        return RedirectResponse("/")

    permissions = employee.get("permissions", [])

    # ако няма никакви права → няма достъп
    if not permissions and user.get("role") != "admin":
        return RedirectResponse("/")

    today = datetime.date.today().isoformat()

    todays_bookings = [
        b for b in bookings
        if b.get("employee") == employee["name"]
        and b.get("date") == today
    ]

    revenue_today = sum(
        i.get("amount", 0)
        for i in incomes
        if i.get("employee") == employee["name"]
        and i.get("date") == today
    )

    return templates.TemplateResponse(
        "staff_dashboard.html",
        {
            "request": request,
            "employee": employee,
            "permissions": permissions,
            "bookings": todays_bookings,
            "revenue_today": revenue_today
        }
    )
