# Badda Farm

Badda Farm is a role-based web application for managing cattle farm operations. It provides dedicated portals for admins, workers, and customers to streamline daily tasks, order management, and farm oversight.

## Features

- **Admin Portal:** Manage cattle, staff, orders, and pricing.
- **Worker Portal:** Record daily logs, manage health records, and oversee sheds.
- **Customer Portal:** Browse available cattle, place orders, and track order status.

## Quickstart

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
uvicorn main:app --reload
```

### 3. Open in browser

Go to: [http://localhost:8000](http://localhost:8000)

- Switch roles via the UI or `/switch-role/{role}` (Admin, Worker, Customer).

## Project Structure

- `main.py` — FastAPI entrypoint, router setup
- `routers/` — Route handlers for each role
- `templates/` — Jinja2 HTML templates (admin, worker, customer)
- `static/` — CSS, JS, and design tokens
