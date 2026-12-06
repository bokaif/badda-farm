from typing import Optional
from urllib.parse import quote_plus

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from mock_data import (
    DEMO_USERS,
    add_cattle_record,
    add_shed_record,
    delete_cattle_record,
    get_cattle_inventory,
    get_overview_metrics,
    get_pending_actions,
    get_shed_summaries,
    log_cattle_weight,
    update_cattle_record,
)

router = APIRouter(prefix="/admin", tags=["Admin"])
templates = Jinja2Templates(directory="templates")


def _admin_user(request: Request) -> dict:
    role = request.cookies.get("bf_preview_role", "Admin")
    return DEMO_USERS.get(role, DEMO_USERS["Admin"])


def _redirect(url: str, toast: str = "") -> RedirectResponse:
    if toast:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}toast={quote_plus(toast)}"
    return RedirectResponse(url=url, status_code=303)


@router.get("")
@router.get("/overview")
def admin_overview(request: Request, toast: str = ""):
    return templates.TemplateResponse(
        request=request,
        name="admin/overview.html",
        context={
            "page_title": "Overview",
            "active_nav": "overview",
            "user": _admin_user(request),
            "metrics": get_overview_metrics(),
            "cattle": get_cattle_inventory(),
            "sheds": get_shed_summaries(),
            "pending_actions": get_pending_actions(),
            "toast": toast,
            "return_to": "/admin",
        },
    )


@router.get("/cattle-sheds")
def admin_cattle_sheds(
    request: Request,
    shed_id: Optional[int] = Query(None),
    status: str = Query("all"),
    view: str = Query("cards"),
    toast: str = "",
):
    return templates.TemplateResponse(
        request=request,
        name="admin/cattle_sheds.html",
        context={
            "page_title": "Cattle & Sheds",
            "active_nav": "cattle-sheds",
            "user": _admin_user(request),
            "metrics": get_overview_metrics(),
            "cattle": get_cattle_inventory(shed_id=shed_id, status=status),
            "all_cattle_count": len(get_cattle_inventory()),
            "sheds": get_shed_summaries(),
            "selected_shed_id": shed_id,
            "selected_status": status,
            "display_mode": view if view in ("cards", "table") else "cards",
            "toast": toast,
            "return_to": "/admin/cattle-sheds",
        },
    )


@router.post("/cattle/add")
def admin_add_cattle(
    tag_number: str = Form(...),
    breed: str = Form(...),
    gender: str = Form("Bull"),
    date_of_birth: str = Form(...),
    initial_weight: float = Form(...),
    shed_id: int = Form(...),
    seller_name: str = Form(...),
    purchase_price: float = Form(...),
    selling_price: Optional[str] = Form(None),
    return_to: str = Form("/admin"),
):
    parsed_sprice = float(selling_price) if (selling_price and selling_price.strip()) else None
    rec = add_cattle_record(
        tag_number=tag_number, breed=breed, gender=gender, date_of_birth=date_of_birth,
        initial_weight=initial_weight, shed_id=shed_id, seller_name=seller_name,
        purchase_price=purchase_price, selling_price=parsed_sprice,
    )
    return _redirect(return_to, f"Added {rec['breed']} ({rec['tag_number']})")


@router.post("/cattle/edit")
def admin_edit_cattle(
    cattle_id: int = Form(...),
    tag_number: str = Form(...),
    breed: str = Form(...),
    shed_id: int = Form(...),
    availability_status: str = Form(...),
    health_status: str = Form(...),
    selling_price: float = Form(...),
    return_to: str = Form("/admin"),
):
    update_cattle_record(
        cattle_id=cattle_id, tag_number=tag_number, breed=breed, shed_id=shed_id,
        availability_status=availability_status, health_status=health_status,
        selling_price=selling_price,
    )
    return _redirect(return_to, f"Updated record for {tag_number.upper()}")


@router.post("/cattle/delete")
def admin_delete_cattle(cattle_id: int = Form(...), return_to: str = Form("/admin")):
    delete_cattle_record(cattle_id)
    return _redirect(return_to, "Cattle record removed")


@router.post("/cattle/weight-log")
def admin_weight_log(cattle_id: int = Form(...), live_weight: float = Form(...), return_to: str = Form("/admin")):
    rec = log_cattle_weight(cattle_id, live_weight)
    msg = f"Logged {live_weight:g} kg for {rec['tag_number']}" if rec else "Weight logged"
    return _redirect(return_to, msg)


@router.post("/sheds/add")
def admin_add_shed(
    shed_name: str = Form(...),
    capacity: int = Form(...),
    location: str = Form(...),
    worker_name: str = Form("Fahim Hasan"),
    return_to: str = Form("/admin/cattle-sheds"),
):
    rec = add_shed_record(shed_name=shed_name, capacity=capacity, location=location, worker_name=worker_name)
    return _redirect(return_to, f"Created {rec['shed_name']}")
