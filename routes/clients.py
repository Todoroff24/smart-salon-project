from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from utils.storage import load_json

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/clients")
def clients_page(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    if user.get("role") != "admin":

        employees = load_json("employees.json")

        employee = next(
            (e for e in employees if e.get("user_email") == user["email"]),
            None
        )

        if not employee or "clients" not in employee.get("permissions", []):
            return RedirectResponse("/")

    users = load_json("users.json")
    bookings = load_json("bookings.json")

    clients = []

    for u in users:

        if u.get("role") == "admin":
            continue

        visits = 0

        for b in bookings:

            if b.get("email") == u.get("email"):
                visits += 1

        clients.append({
            "name": u.get("name"),
            "email": u.get("email"),
            "visits": visits
        })

    return templates.TemplateResponse(
        "clients.html",
        {
            "request": request,
            "clients": clients
        }
    )
