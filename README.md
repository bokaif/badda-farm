# Badda Farm

Web application for managing cattle, sheds, workers, feeding, weights, health records, pricing, purchases, sales, and customer reservations using FastAPI and MySQL/MariaDB.

## Setup

### 1. Start MySQL
Open XAMPP Control Panel and start **MySQL**.

### 2. Open a terminal in the project folder
```powershell
cd path\to\badda-farm
```

### 3. Create the database and load seed data
In PowerShell:
```powershell
Get-Content -Raw schema.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root
Get-Content -Raw seed.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root
```

Or in Command Prompt / XAMPP Shell:
```cmd
C:\xampp\mysql\bin\mysql.exe -u root < schema.sql
C:\xampp\mysql\bin\mysql.exe -u root < seed.sql
```

### 4. Install Python packages
```powershell
pip install -r requirements.txt
```

### 5. Run the server
```powershell
python -m uvicorn main:app --reload
```

Open http://localhost:8000 in your browser.

If your MySQL credentials differ from XAMPP defaults (`root` with empty password), set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` as environment variables.

## Demo Accounts

- **Admin:** `admin@farm.com` / `admin123`
- **Worker:** `worker@farm.com` / `worker123`
- **Customer:** `customer@farm.com` / `customer123`

## Project Structure

- `main.py` - FastAPI app entrypoint
- `db.py` - MySQL connection and session helpers
- `schema.sql` - 16-table 3NF database schema
- `seed.sql` - Sample data for all tables
- `routers/` - Route handlers (`auth.py`, `admin.py`, `worker.py`, `customer.py`)
- `templates/` - Jinja2 HTML templates
- `static/` - CSS and JS files
