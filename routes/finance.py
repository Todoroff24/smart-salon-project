from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import datetime

from utils.storage import load_json, save_json

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ---------------- FINANCE PAGE ----------------

@router.get("/finance")
def finance_page(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    incomes = load_json("finance_income.json")
    expenses = load_json("finance_expenses.json")
    employees = load_json("employees.json")

    employee = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee = e
            break

    # -------- revenue per employee --------

    employee_revenue = {}

    for i in incomes:

        emp = i.get("employee", "Unknown")
        amount = i.get("amount", 0)

        if emp not in employee_revenue:
            employee_revenue[emp] = 0

        employee_revenue[emp] += amount

    # ---------------- ADMIN ----------------

    if user.get("role") == "admin":

        total_income = sum(i.get("amount", 0) for i in incomes)
        total_expenses = sum(e.get("amount", 0) for e in expenses)
        profit = total_income - total_expenses

        return templates.TemplateResponse(
            "finance.html",
            {
                "request": request,
                "incomes": incomes,
                "expenses": expenses,
                "employees": employees,
                "employee_revenue": employee_revenue,
                "total_income": total_income,
                "total_expenses": total_expenses,
                "profit": profit
            }
        )

    # ---------------- STAFF ----------------

    if employee and "finance" in employee.get("permissions", []):

        employee_incomes = [
            i for i in incomes
            if i.get("employee") == employee["name"]
        ]

        total_income = sum(i.get("amount", 0) for i in employee_incomes)

        return templates.TemplateResponse(
            "finance.html",
            {
                "request": request,
                "incomes": employee_incomes,
                "expenses": [],
                "employees": employees,
                "employee_revenue": {employee["name"]: total_income},
                "total_income": total_income,
                "total_expenses": 0,
                "profit": total_income
            }
        )

    return RedirectResponse("/")


# ---------------- ADD INCOME ----------------

@router.post("/finance/add_income")
def add_income(
        request: Request,
        employee: str = Form(...),
        service: str = Form(...),
        amount: float = Form(...)
):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    incomes = load_json("finance_income.json")

    incomes.append({
        "employee": employee,
        "service": service,
        "amount": amount,
        "date": datetime.date.today().isoformat()
    })

    save_json("finance_income.json", incomes)

    return RedirectResponse("/finance", status_code=303)


# ---------------- DELETE INCOME ----------------

@router.get("/finance/delete_income/{i}")
def delete_income(request: Request, i: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/")

    incomes = load_json("finance_income.json")

    if 0 <= i < len(incomes):
        incomes.pop(i)

    save_json("finance_income.json", incomes)

    return RedirectResponse("/finance")


# ---------------- ADD EXPENSE ----------------

@router.post("/finance/add_expense")
def add_expense(
        request: Request,
        title: str = Form(...),
        amount: float = Form(...)
):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/")

    expenses = load_json("finance_expenses.json")

    expenses.append({
        "title": title,
        "amount": amount,
        "date": datetime.date.today().isoformat()
    })

    save_json("finance_expenses.json", expenses)

    return RedirectResponse("/finance", status_code=303)


# ---------------- DELETE EXPENSE ----------------

@router.get("/finance/delete_expense/{i}")
def delete_expense(request: Request, i: int):

    user = request.session.get("user")

    if not user or user.get("role") != "admin":
        return RedirectResponse("/")

    expenses = load_json("finance_expenses.json")

    if 0 <= i < len(expenses):
        expenses.pop(i)

    save_json("finance_expenses.json", expenses)

    return RedirectResponse("/finance")
