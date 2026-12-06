from urllib.parse import quote_plus
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from mock_data import register_customer_account

router = APIRouter(tags=["Auth"])
templates = Jinja2Templates(directory="templates")


@router.get("/login")
def login_page(request: Request, toast: str = ""):
    return templates.TemplateResponse(request=request, name="auth/login.html", context={"toast": toast})


@router.post("/login")
def login_submit(email: str = Form(...), password: str = Form(...)):
    e = email.strip().lower()
    if "worker" in e:
        role, dest = "Worker", "/worker"
    elif "customer" in e:
        role, dest = "Customer", "/catalog"
    else:
        role, dest = "Admin", "/admin"
    resp = RedirectResponse(url=f"{dest}?toast={quote_plus(f'Signed in as {role}')}", status_code=303)
    resp.set_cookie("bf_preview_role", role, httponly=True, samesite="lax")
    return resp


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="auth/register.html", context={})


@router.post("/register")
def register_submit(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
):
    register_customer_account(name=name, email=email, phone=phone)
    return RedirectResponse(url=f"/login?toast={quote_plus('Account created — please sign in')}", status_code=303)


@router.get("/logout")
def logout():
    resp = RedirectResponse(url="/login?toast=Signed+out", status_code=303)
    resp.delete_cookie("bf_preview_role")
    return resp
