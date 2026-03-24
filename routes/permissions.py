from fastapi.responses import RedirectResponse
from utils.storage import load_json

def require_permission(request, permission):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login")

    if user.get("role") == "admin":
        return None

    employees = load_json("employees.json")

    employee = None

    for e in employees:
        if e.get("user_email") == user["email"]:
            employee = e
            break

    if not employee:
        return RedirectResponse("/")

    permissions = employee.get("permissions", [])

    if permission not in permissions:
        return RedirectResponse("/")

    return None
