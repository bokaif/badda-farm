from typing import List, Optional
from urllib.parse import quote_plus

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from mock_data import (
    CUSTOMERS,
    DEMO_USERS,
    PRICING_RATES,
    add_cattle_record,
    add_feed_type,
    add_shed_record,
    add_worker_account,
    delete_cattle_record,
    get_active_rate,
    get_cattle_inventory,
    get_feeds,
    get_orders,
    get_overview_metrics,
    get_pending_actions,
    get_pnl_metrics,
    get_shed_summaries,
    get_workers_with_sheds,
    log_cattle_weight,
    resolve_order,
    restock_feed,
    update_cattle_record,
    update_customer_account,
    update_pricing_rate,
    update_worker_sheds,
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
        request=request, name="admin/overview.html",
        context={
            "page_title": "Overview", "active_nav": "overview",
            "user": _admin_user(request), "metrics": get_overview_metrics(),
            "cattle": get_cattle_inventory(), "sheds": get_shed_summaries(),
            "pending_actions": get_pending_actions(), "toast": toast, "return_to": "/admin",
        },
    )


@router.get("/cattle-sheds")
def admin_cattle_sheds(request: Request, shed_id: Optional[int] = Query(None), status: str = Query("all"), view: str = Query("cards"), toast: str = ""):
    return templates.TemplateResponse(
        request=request, name="admin/cattle_sheds.html",
        context={
            "page_title": "Cattle & Sheds", "active_nav": "cattle-sheds",
            "user": _admin_user(request), "metrics": get_overview_metrics(),
            "cattle": get_cattle_inventory(shed_id=shed_id, status=status),
            "all_cattle_count": len(get_cattle_inventory()),
            "sheds": get_shed_summaries(), "selected_shed_id": shed_id,
            "selected_status": status, "display_mode": view if view in ("cards", "table") else "cards",
            "toast": toast, "return_to": "/admin/cattle-sheds",
        },
    )


@router.get("/orders-payments")
def admin_orders_payments(request: Request, toast: str = ""):
    return templates.TemplateResponse(
        request=request, name="admin/orders_payments.html",
        context={
            "page_title": "Orders & Payments", "active_nav": "orders-payments",
            "user": _admin_user(request), "metrics": get_overview_metrics(),
            "pnl": get_pnl_metrics(), "orders": get_orders(),
            "sheds": get_shed_summaries(), "toast": toast, "return_to": "/admin/orders-payments",
        },
    )


@router.post("/orders/resolve")
def admin_resolve_order(order_id: int = Form(...), action: str = Form(...)):
    rec = resolve_order(order_id, action)
    if not rec:
        return _redirect("/admin/orders-payments", "Order not found")
    msg = f"Order #{order_id} confirmed · Cattle {rec['tag_number']} sold" if action == "confirm" else f"Order #{order_id} cancelled · Cattle {rec['tag_number']} released"
    return _redirect("/admin/orders-payments", msg)


@router.get("/feed-pricing")
def admin_feed_pricing(request: Request, toast: str = ""):
    return templates.TemplateResponse(
        request=request, name="admin/feed_pricing.html",
        context={
            "page_title": "Feed & Pricing", "active_nav": "feed-pricing",
            "user": _admin_user(request), "metrics": get_overview_metrics(),
            "feeds": get_feeds(), "active_rate": get_active_rate(),
            "rates": PRICING_RATES, "sheds": get_shed_summaries(),
            "toast": toast, "return_to": "/admin/feed-pricing",
        },
    )


@router.post("/feed/add")
def admin_add_feed(feed_name: str = Form(...), stock_qty: float = Form(...), unit: str = Form("kg")):
    rec = add_feed_type(feed_name, stock_qty, unit)
    return _redirect("/admin/feed-pricing", f"Added feed type: {rec['feed_name']}")


@router.post("/feed/restock")
def admin_restock_feed(feed_id: int = Form(...), add_qty: float = Form(...)):
    rec = restock_feed(feed_id, add_qty)
    msg = f"Added +{add_qty:g} {rec['unit']} to {rec['feed_name']}" if rec else "Stock updated"
    return _redirect("/admin/feed-pricing", msg)


@router.post("/pricing/update")
def admin_update_pricing(price_per_kg: float = Form(...)):
    update_pricing_rate(price_per_kg)
    return _redirect("/admin/feed-pricing", f"Updated live-weight rate to ৳{price_per_kg:,.0f}/kg")


@router.get("/staff-customers")
def admin_staff_customers(request: Request, tab: str = Query("workers"), toast: str = ""):
    return templates.TemplateResponse(
        request=request, name="admin/staff_customers.html",
        context={
            "page_title": "Staff & Customers", "active_nav": "staff-customers",
            "user": _admin_user(request), "metrics": get_overview_metrics(),
            "workers": get_workers_with_sheds(), "customers": CUSTOMERS,
            "sheds": get_shed_summaries(), "active_tab": tab if tab in ("workers", "customers") else "workers",
            "toast": toast, "return_to": "/admin/staff-customers",
        },
    )


@router.post("/workers/add")
def admin_add_worker(name: str = Form(...), email: str = Form(...), phone: str = Form(...), shed_ids: List[int] = Form(default=[])):
    rec = add_worker_account(name=name, email=email, phone=phone, shed_ids=shed_ids)
    return _redirect("/admin/staff-customers?tab=workers", f"Created worker account for {rec['name']}")


@router.post("/workers/assign-sheds")
def admin_assign_sheds(worker_id: int = Form(...), shed_ids: List[int] = Form(default=[])):
    rec = update_worker_sheds(worker_id=worker_id, shed_ids=shed_ids)
    msg = f"Updated shed assignments for {rec['name']}" if rec else "Updated assignments"
    return _redirect("/admin/staff-customers?tab=workers", msg)


@router.post("/customers/edit")
def admin_edit_customer(customer_id: int = Form(...), name: str = Form(...), phone: str = Form(...), status: str = Form(...)):
    rec = update_customer_account(customer_id=customer_id, name=name, phone=phone, status=status)
    msg = f"Updated customer {rec['name']}" if rec else "Customer updated"
    return _redirect("/admin/staff-customers?tab=customers", msg)


@router.post("/cattle/add")
def admin_add_cattle(tag_number: str = Form(...), breed: str = Form(...), gender: str = Form("Bull"), date_of_birth: str = Form(...), initial_weight: float = Form(...), shed_id: int = Form(...), seller_name: str = Form(...), purchase_price: float = Form(...), selling_price: Optional[str] = Form(None), return_to: str = Form("/admin")):
    parsed = float(selling_price) if (selling_price and selling_price.strip()) else None
    rec = add_cattle_record(tag_number, breed, gender, date_of_birth, initial_weight, shed_id, seller_name, purchase_price, parsed)
    return _redirect(return_to, f"Added {rec['breed']} ({rec['tag_number']})")


@router.post("/cattle/edit")
def admin_edit_cattle(cattle_id: int = Form(...), tag_number: str = Form(...), breed: str = Form(...), shed_id: int = Form(...), availability_status: str = Form(...), health_status: str = Form(...), selling_price: float = Form(...), return_to: str = Form("/admin")):
    update_cattle_record(cattle_id, tag_number, breed, shed_id, availability_status, health_status, selling_price)
    return _redirect(return_to, f"Updated record for {tag_number.upper()}")


@router.post("/cattle/delete")
def admin_delete_cattle(cattle_id: int = Form(...), return_to: str = Form("/admin")):
    delete_cattle_record(cattle_id)
    return _redirect(return_to, "Cattle record removed")


@router.post("/cattle/weight-log")
def admin_weight_log(cattle_id: int = Form(...), live_weight: float = Form(...), return_to: str = Form("/admin")):
    rec = log_cattle_weight(cattle_id, live_weight)
    return _redirect(return_to, f"Logged {live_weight:g} kg for {rec['tag_number']}" if rec else "Weight logged")


@router.post("/sheds/add")
def admin_add_shed(shed_name: str = Form(...), capacity: int = Form(...), location: str = Form(...), worker_name: str = Form("Fahim Hasan"), return_to: str = Form("/admin/cattle-sheds")):
    rec = add_shed_record(shed_name, capacity, location, worker_name)
    return _redirect(return_to, f"Created {rec['shed_name']}")
