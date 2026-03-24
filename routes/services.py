from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from utils.storage import load_json, save_json

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ---------------- SERVICES PAGE ----------------


@router.get("/services")
def services_page(request: Request):

    services = load_json("services.json")

    return templates.TemplateResponse(
        "services.html",
        {
            "request": request,
            "services": services
        }
    )

@router.get("/admin/services")
def admin_services(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    # ако не е admin → проверяваме permissions
    if user.get("role") != "admin":

        employees = load_json("employees.json")

        employee = next(
            (e for e in employees if e.get("user_email") == user["email"]),
            None
        )

        if not employee or "services" not in employee.get("permissions", []):
            return RedirectResponse("/")

    services = load_json("services.json")
    employees = load_json("employees.json")
    incomes = load_json("finance_income.json")

    stats = {}

    for income in incomes:

        service = income.get("service")
        amount = income.get("amount", 0)

        if service not in stats:
            stats[service] = 0

        stats[service] += amount

    return templates.TemplateResponse(
        "services_admin.html",
        {
            "request": request,
            "services": services,
            "employees": employees,
            "stats": stats
        }
    )


# ---------------- ADD SERVICE ----------------

@router.post("/admin/services/add")
async def add_service(request: Request):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/")

    form = await request.form()

    services = load_json("services.json")

    name = form.get("name")
    price = form.get("price")
    duration = form.get("duration")

    # MULTI SELECT
    employees = form.getlist("employees")

    services.append({

        "name": name,
        "price": float(price),
        "duration": int(duration),
        "employees": employees

    })

    save_json("services.json", services)

    return RedirectResponse("/admin/services", status_code=303)


# ---------------- DELETE SERVICE ----------------

@router.get("/admin/services/delete/{i}")
def delete_service(request: Request, i: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/")

    services = load_json("services.json")

    if 0 <= i < len(services):
        services.pop(i)

    save_json("services.json", services)

    return RedirectResponse("/admin/services")

@router.post("/admin/services/edit/{i}")
async def edit_service(request: Request, i: int):

    form = await request.form()

    services = load_json("services.json")

    services[i]["name"] = form.get("name")
    services[i]["price"] = float(form.get("price"))
    services[i]["duration"] = int(form.get("duration"))

    services[i]["employees"] = form.getlist("employees")

    save_json("services.json", services)

    return RedirectResponse("/admin/services", status_code=303)