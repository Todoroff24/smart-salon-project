from fastapi import Request
from fastapi.responses import RedirectResponse


def require_login(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    return user


def require_admin(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse("/login", status_code=303)

    if user.get("role") != "admin":
        return RedirectResponse("/", status_code=303)

    return user