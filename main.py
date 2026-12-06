from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from mock_data import DEMO_USERS
from routers import admin, auth

app = FastAPI(title="Badda Farm")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(auth.router)
app.include_router(admin.router)


@app.get("/")
def root_redirect(request: Request):
    return RedirectResponse(url="/admin", status_code=303)


@app.get("/switch-role/{role}")
def switch_preview_role(role: str):
    target_role = role if role in DEMO_USERS else "Admin"
    resp = RedirectResponse(url="/admin", status_code=303)
    resp.set_cookie("bf_preview_role", target_role, httponly=True, samesite="lax")
    return resp
