from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from db import get_current_user
from routers import admin, auth, customer, worker

app = FastAPI(title="Badda Farm")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(worker.router)
app.include_router(customer.router)


def home_for_role(role: str) -> str:
    if role == "Admin":
        return "/admin/cattle-sheds"
    if role == "Worker":
        return "/worker/daily-logs"
    return "/catalog"


@app.get("/")
def root_redirect(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    return RedirectResponse(url=home_for_role(user["role"]), status_code=303)
