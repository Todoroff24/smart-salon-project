from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from starlette.middleware.sessions import SessionMiddleware

# utils
from utils.storage import load_json

# routers
from routes.auth import router as auth_router
from routes.booking import router as booking_router
from routes.schedule import router as schedule_router
from routes.finance import router as finance_router
from routes.admin import router as admin_router
from routes.services import router as services_router
from routes.contacts import router as contacts_router
from routes.clients import router as clients_router
from routes.admin_calendar import router as admin_calendar_router
from routes.profile import router as profile_router
from routes.staff import router as staff_router


app = FastAPI()

# SESSION (задължително)
app.add_middleware(
    SessionMiddleware,
    secret_key="CHANGE_THIS_TO_RANDOM_SECRET_12345",
    max_age=3600,
    same_site="lax",
    https_only=False
)

# STATIC FILES
app.mount("/static", StaticFiles(directory="static"), name="static")

# TEMPLATES
templates = Jinja2Templates(directory="templates")

# ROUTERS
app.include_router(auth_router)
app.include_router(booking_router)
app.include_router(schedule_router)
app.include_router(finance_router)
app.include_router(admin_router)
app.include_router(services_router)
app.include_router(contacts_router)
app.include_router(clients_router)
app.include_router(admin_calendar_router)
app.include_router(profile_router)
app.include_router(staff_router)


# ===============================
# HOME PAGE
# ===============================

@app.get("/")
def home(request: Request):

    services = load_json("services.json")

    return templates.TemplateResponse(
        "home.html",
        {
            "request": request,
            "services": services
        }
    )


# ===============================
# LOGOUT
# ===============================

@app.get("/logout")
def logout(request: Request):

    request.session.clear()

    return RedirectResponse("/", status_code=303)


# ===============================
# PROFILE
# ===============================

@app.get("/profile")
def profile_page(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "user": user
        }
    )


# ===============================
# DEBUG ROUTES
# ===============================

@app.get("/debug/routes")
def debug_routes():

    return [r.path for r in app.routes]