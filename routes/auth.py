from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from utils.storage import load_json, save_json
from utils.security import hash_password, verify_password


router = APIRouter()
templates = Jinja2Templates(directory="templates")


# -------------------------
# LOGIN PAGE
# -------------------------

@router.get("/login")
def login_page(request: Request):

    return templates.TemplateResponse(
        "login.html",
        {"request": request}
    )


# -------------------------
# LOGIN USER
# -------------------------

@router.post("/login")
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):

    users = load_json("users.json")
    employees = load_json("employees.json")

    user_found = None

    for user in users:
        if user["email"] == email:
            user_found = user
            break

    if not user_found:
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Невалиден email или парола"
            }
        )

    if not verify_password(password, user_found["password"]):
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Невалиден email или парола"
            }
        )

    # permissions
    permissions = []

    for e in employees:
        if e.get("user_email") == user_found["email"]:
            permissions = e.get("permissions", [])

    # SESSION
    request.session["user"] = {
        "name": user_found["name"],
        "email": user_found["email"],
        "phone": user_found.get("phone"),
        "role": user_found.get("role", "client"),
        "permissions": permissions
    }

    role = user_found.get("role", "client")

    # REDIRECT BASED ON ROLE
    if role == "admin":
        return RedirectResponse("/admin", status_code=303)

    if role in ["manager", "employee"]:
        return RedirectResponse("/staff", status_code=303)

    return RedirectResponse("/profile", status_code=303)


# -------------------------
# REGISTER PAGE
# -------------------------

@router.get("/register")
def register_page(request: Request):

    return templates.TemplateResponse(
        "register.html",
        {"request": request}
    )


# -------------------------
# REGISTER USER
# -------------------------

@router.post("/register")
def register_user(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):

    users = load_json("users.json")

    # CHECK EMAIL
    for u in users:
        if u["email"] == email:

            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "error": "Този email вече е регистриран"
                }
            )

    hashed_password = hash_password(password)

    role = "client"

    # FIRST USER = ADMIN
    if len(users) == 0:
        role = "admin"

    new_user = {
        "name": name,
        "phone": phone,
        "email": email,
        "password": hashed_password,
        "role": role
    }

    users.append(new_user)

    save_json("users.json", users)

    return RedirectResponse("/login", status_code=303)