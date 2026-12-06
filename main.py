from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from mock_data import DEMO_USERS, get_cattle_inventory, get_pending_actions, get_shed_summaries

app = FastAPI(title="Badda Farm")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def current_user(request: Request) -> dict:
    role = request.cookies.get("bf_preview_role", "Admin")
    return DEMO_USERS.get(role, DEMO_USERS["Admin"])


@app.get("/")
def home(request: Request):
    user = current_user(request)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "page_title": "Overview",
            "active_nav": "overview",
            "user": user,
            "cattle": get_cattle_inventory(),
            "sheds": get_shed_summaries(),
            "pending_actions": get_pending_actions(),
        },
    )


@app.get("/switch-role/{role}")
def switch_preview_role(role: str):
    target_role = role if role in DEMO_USERS else "Admin"
    resp = RedirectResponse(url="/", status_code=303)
    resp.set_cookie("bf_preview_role", target_role, httponly=True, samesite="lax")
    return resp
