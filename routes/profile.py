from fastapi import APIRouter, UploadFile, File, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
import shutil
import os

from utils.storage import load_json

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ---------------- PROFILE PAGE ----------------

@router.get("/profile")
def profile_page(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    bookings = load_json("bookings.json")
    employees = load_json("employees.json")

    employee = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee = e
            break

    user_bookings = [
        b for b in bookings
        if b.get("email") == user["email"]
    ]

    toast = request.session.pop("toast", None)

    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "user": user,
            "bookings": user_bookings,
            "employee": employee,
            "toast": toast
        }
    )


# ---------------- UPLOAD AVATAR ----------------

@router.post("/upload-avatar")
async def upload_avatar(request: Request, avatar: UploadFile = File(...)):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    email = user["email"]

    os.makedirs("static/avatars", exist_ok=True)

    path = f"static/avatars/{email}.png"

    with open(path, "wb") as buffer:
        shutil.copyfileobj(avatar.file, buffer)

    user["avatar"] = path

    request.session["user"] = user
    request.session["toast"] = "Снимката е обновена успешно"

    return RedirectResponse("/profile", status_code=303)


# ---------------- UPDATE PROFILE ----------------

@router.post("/update-profile")
def update_profile(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...)
):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    user["name"] = name
    user["phone"] = phone

    request.session["user"] = user
    request.session["toast"] = "Профилът е обновен успешно"

    return RedirectResponse("/profile", status_code=303)