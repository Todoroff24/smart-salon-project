from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from utils.storage import load_json, save_json

router = APIRouter()

templates = Jinja2Templates(directory="templates")


# -----------------------------
# BOOKING PAGE
# -----------------------------

@router.get("/book")
def booking_page(request: Request):

    services = load_json("services.json")
    employees = load_json("employees.json")

    return templates.TemplateResponse(
        "book.html",
        {
            "request": request,
            "services": services,
            "employees": employees
        }
    )


# -----------------------------
# API BOOKINGS (for slots)
# -----------------------------

@router.get("/api/bookings")
def api_bookings(employee: str = ""):

    bookings = load_json("bookings.json")

    events = []

    for b in bookings:

        if employee and b.get("employee") != employee:
            continue

        events.append({

    "title": f"{b['time']} {b['service']} • {b['client']}",
    "start": f"{b['date']}T{b['time']}:00",
    "employee": b["employee"],
    "service": b["service"],
    "client": b["client"]

})

    return JSONResponse(events)


# -----------------------------
# CREATE BOOKING
# -----------------------------

@router.post("/book")
async def create_booking(request: Request):

    form = await request.form()

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    service = form.get("service")
    employee = form.get("employee")
    date = form.get("date")
    time = form.get("time")

    bookings = load_json("bookings.json")

    # check double booking
    for b in bookings:

        if (
            b.get("employee") == employee and
            b.get("date") == date and
            b.get("time") == time
        ):
            return RedirectResponse("/book?error=slot_taken", status_code=303)

    booking = {

        "client": user.get("name"),
        "email": user.get("email"),
        "service": service,
        "employee": employee,
        "date": date,
        "time": time

    }

    bookings.append(booking)

    save_json("bookings.json", bookings)

    # -----------------------------
    # ADD FINANCE
    # -----------------------------

    services = load_json("services.json")

    price = 0

    for s in services:

        if s["name"] == service:
            price = s["price"]

    finance = load_json("finance_income.json")

    finance.append({

    "client": user.get("name"),
    "email": user.get("email"),
    "service": service,
    "employee": employee,
    "date": date,
    "time": time,
    "amount": price

})

    save_json("finance_income.json", finance)

    # -----------------------------
    # ADD LOYALTY POINTS
    # -----------------------------

    users = load_json("users.json")

    for u in users:

        if u["email"] == user["email"]:

            points = u.get("points", 0)

            u["points"] = points + 10

            user["points"] = u["points"]

    save_json("users.json", users)

    return RedirectResponse("/profile", status_code=303)


# -----------------------------
# CANCEL BOOKING
# -----------------------------

@router.post("/cancel-booking")
async def cancel_booking(request: Request):

    form = await request.form()

    date = form.get("date")
    time = form.get("time")

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    email = user.get("email")

    # -----------------------------
    # REMOVE BOOKING
    # -----------------------------

    bookings = load_json("bookings.json")

    new_bookings = [
        b for b in bookings
        if not (
            b.get("email") == email and
            b.get("date") == date and
            b.get("time") == time
        )
    ]

    save_json("bookings.json", new_bookings)

    # -----------------------------
    # REMOVE FINANCE ENTRY
    # -----------------------------

    finance = load_json("finance_income.json")

    new_finance = [
        f for f in finance
        if not (
            f.get("date") == date and
            f.get("time") == time
        )
    ]

    save_json("finance_income.json", new_finance)

    return RedirectResponse("/profile", status_code=303)