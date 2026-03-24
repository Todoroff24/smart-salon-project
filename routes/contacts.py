from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/contacts", response_class=HTMLResponse)
def contacts(request: Request):

    return templates.TemplateResponse(
        "contacts.html",
        {"request": request}
    )