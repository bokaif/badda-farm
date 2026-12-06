from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from mock_data import DEMO_USERS
from routers import admin, auth, customer, worker

app = FastAPI(title="Badda Farm")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(worker.router)
app.include_router(customer.router)


def _home_for_role(role: str) -> str:
    if role == "Admin":
        return "/admin"
    if role == "Worker":
        return "/worker"
    return "/catalog"


@app.get("/")
def root_redirect(request: Request):
    role = request.cookies.get("bf_preview_role", "Customer")
    return RedirectResponse(url=_home_for_role(role), status_code=303)


@app.get("/switch-role/{role}")
def switch_preview_role(role: str):
    target_role = role if role in DEMO_USERS else "Admin"
    resp = RedirectResponse(url=_home_for_role(target_role), status_code=303)
    resp.set_cookie("bf_preview_role", target_role, httponly=True, samesite="lax")
    return resp
