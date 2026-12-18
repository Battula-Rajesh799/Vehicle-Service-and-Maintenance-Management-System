# Vehicle Service and Maintenance Management System

A Django web application for a small automobile workshop. It manages customer profiles, vehicles, service appointments, mechanic assignment, job status, invoices, and a basic operational dashboard.

## Implemented features

- Login-protected staff workspace using Django authentication.
- Dashboard with customer, vehicle, appointment, open-job and paid-invoice summaries.
- Customer create, read, update, delete and search.
- Vehicle create, read, update, delete and search; registration numbers are normalized to uppercase.
- Vehicle-specific service history timeline with appointment statuses and invoice links.
- Service appointment booking with vehicle, service type, mechanic, date/time, odometer and status.
- Appointment search and status filtering.
- Mechanic and service-type setup through Django Admin.
- Invoice creation with parts, labour, tax calculation and payment status.
- Printable invoice detail page.
- Demo-data command and starter tests.
- SQLite for quick local development; optional MySQL configuration.

## Requirements

- Python 3.12 or newer.
- pip.
- Optional: MySQL Server 8.x if you want to use MySQL instead of SQLite.

This project targets Django 6.1 (`Django>=6.1,<6.2`). Django's official compatibility table lists Python 3.12+ for Django 6.1. Check the official Django downloads page before upgrading the dependency pin.

## 1. Open the project

Extract the ZIP file, open the `vehicle_service_manager` folder in VS Code, and open a terminal in that folder.

## 2. Create a virtual environment

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Configure the database

The `.env.example` file is a reference for the variables. Django does not load `.env` files automatically; set the values in your terminal or IDE run configuration as shown below.

### Option A — SQLite (recommended to start)

No database server is needed. The project defaults to SQLite. Skip to step 4.

### Option B — MySQL

1. Create a database in MySQL:

```sql
CREATE DATABASE vehicle_service_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Set environment variables before running Django.

Windows PowerShell:

```powershell
$env:DB_ENGINE="mysql"
$env:DB_NAME="vehicle_service_db"
$env:DB_USER="root"
$env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"
$env:DB_HOST="127.0.0.1"
$env:DB_PORT="3306"
```

macOS / Linux:

```bash
export DB_ENGINE=mysql
export DB_NAME=vehicle_service_db
export DB_USER=root
export DB_PASSWORD='YOUR_MYSQL_PASSWORD'
export DB_HOST=127.0.0.1
export DB_PORT=3306
```

The `mysqlclient` package is used as Django's MySQL driver. On Windows, it may require the appropriate MySQL/MariaDB client development libraries or a compatible wheel. If installation is difficult, start with SQLite and configure MySQL later.

## 4. Create database migrations, tables and an administrator

Run these commands the first time you set up the project. `makemigrations` creates the initial database migration for the workshop models; `migrate` then creates the tables.

```bash
python manage.py makemigrations workshop
python manage.py migrate
python manage.py createsuperuser
```

Enter a username, email (optional), and password when prompted.

## 5. Add starter data (optional)

```bash
python manage.py seed_demo
```

This creates example service types, a mechanic, customer, vehicle, and a future appointment. It is safe to run more than once for the included sample records.

## 6. Start the development server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in with the superuser created earlier.

- Workshop workspace: http://127.0.0.1:8000/
- Django admin setup: http://127.0.0.1:8000/admin/

Use Django Admin to add or update Mechanics and Service Types. Use the main workspace to manage customers, vehicles, appointments and invoices.

## 7. Run tests

```bash
python manage.py test
```

## Suggested project workflow

1. Add service types and mechanics in `/admin/`.
2. Add a customer from Customers.
3. Register the customer's vehicle from Vehicles.
4. Book a service appointment and assign a mechanic.
5. Update the appointment status as work progresses.
6. Create an invoice for the appointment, enter parts and labour charges, and set its payment status.
7. Open the invoice and use Print to save it as a PDF from the browser.

## Important implementation notes

- This is a learning / portfolio starter, not a production-ready workshop accounting product.
- Staff access is protected by Django login. There is no public customer registration workflow.
- Mechanic and service-catalog management are exposed through Django Admin rather than custom pages.
- The invoice computes subtotal, tax and total from the entered parts/labour costs. `PARTIAL` is a status label; this starter does not calculate outstanding balance or store multiple payments.
- Email/SMS notifications, file uploads, recurring service reminders, audit logs, role-based permissions and deployment hardening are possible next improvements.
- Before public deployment, set a strong `SECRET_KEY`, set `DEBUG=False`, configure `ALLOWED_HOSTS`, use HTTPS, and review permissions, backups, and database credentials.

## Suggested GitHub repository description

**Vehicle Service and Maintenance Management System built with Python, Django, MySQL/SQLite, HTML, CSS and JavaScript. Includes customer and vehicle records, appointment scheduling, mechanic assignment, service tracking, invoice generation and an admin dashboard.**
