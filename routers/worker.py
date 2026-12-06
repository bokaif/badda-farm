from typing import Optional
from urllib.parse import quote_plus

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from mock_data import (
    DAILY_LOGS,
    DEMO_USERS,
    get_cattle_inventory,
    get_feeds,
    get_overview_metrics,
    get_shed_summaries,
    get_worker_health_records,
    get_worker_shed_ids,
    record_worker_daily_log,
    record_worker_health,
)

router = APIRouter(prefix="/worker", tags=["Worker"])
templates = Jinja2Templates(directory="templates")


def _worker_user() -> dict:
    return DEMO_USERS["Worker"]


def _redirect(url: str, toast: str = "") -> RedirectResponse:
    if toast:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}toast={quote_plus(toast)}"
    return RedirectResponse(url=url, status_code=303)


@router.get("")
@router.get("/dashboard")
def worker_dashboard(request: Request, toast: str = ""):
    user = _worker_user()
    shed_ids = get_worker_shed_ids(user["user_id"])
    assigned_cattle = get_cattle_inventory(shed_ids=shed_ids)
    medical_alerts = [c for c in assigned_cattle if c["health_status"] != "Healthy"]
    return templates.TemplateResponse(
        request=request,
        name="worker/dashboard.html",
        context={
            "page_title": "My Sheds",
            "active_nav": "worker-dashboard",
            "user": user,
            "metrics": get_overview_metrics(),
            "sheds": get_shed_summaries(only_ids=shed_ids),
            "cattle": assigned_cattle,
            "medical_alerts": medical_alerts,
            "toast": toast,
            "return_to": "/worker",
        },
    )


@router.get("/daily-logs")
def worker_daily_logs(request: Request, cattle_id: Optional[int] = Query(None), toast: str = ""):
    user = _worker_user()
    shed_ids = get_worker_shed_ids(user["user_id"])
    assigned_cattle = get_cattle_inventory(shed_ids=shed_ids)
    return templates.TemplateResponse(
        request=request,
        name="worker/daily_logs.html",
        context={
            "page_title": "Daily Feed & Weight",
            "active_nav": "worker-daily",
            "user": user,
            "metrics": get_overview_metrics(),
            "cattle": assigned_cattle,
            "selected_cattle_id": cattle_id,
            "feeds": get_feeds(),
            "logs": DAILY_LOGS,
            "toast": toast,
            "return_to": "/worker/daily-logs",
        },
    )


@router.post("/daily-logs")
def worker_submit_daily_log(
    cattle_id: int = Form(...),
    feed_id: int = Form(...),
    quantity: float = Form(...),
    live_weight: float = Form(...),
):
    user = _worker_user()
    _, msg = record_worker_daily_log(
        worker_id=user["user_id"], cattle_id=cattle_id, feed_id=feed_id,
        quantity=quantity, live_weight=live_weight,
    )
    return _redirect("/worker/daily-logs", msg)


@router.get("/health-records")
def worker_health_records(request: Request, toast: str = ""):
    user = _worker_user()
    shed_ids = get_worker_shed_ids(user["user_id"])
    return templates.TemplateResponse(
        request=request,
        name="worker/health_records.html",
        context={
            "page_title": "Health Records",
            "active_nav": "worker-health",
            "user": user,
            "metrics": get_overview_metrics(),
            "cattle": get_cattle_inventory(shed_ids=shed_ids),
            "records": get_worker_health_records(user["user_id"]),
            "toast": toast,
            "return_to": "/worker/health-records",
        },
    )


@router.post("/health-records")
def worker_submit_health(
    cattle_id: int = Form(...),
    record_type: str = Form(...),
    health_status: str = Form(...),
    description: str = Form(...),
    next_checkup: str = Form(""),
    return_to: str = Form("/worker/health-records"),
):
    rec = record_worker_health(
        cattle_id=cattle_id, record_type=record_type,
        health_status=health_status, description=description, next_checkup=next_checkup,
    )
    msg = f"Saved health record #{rec['record_no']} for {rec['tag_number']}" if rec else "Could not save health record"
    return _redirect(return_to, msg)
