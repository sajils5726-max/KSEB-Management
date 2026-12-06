# KSEB Complaint Management System

A full-featured Django + SQLite web application for managing electricity-related
complaints for the Kerala State Electricity Board (KSEB), covering citizen complaint
registration, officer/technician assignment workflows, service requests, emergency
complaints, inventory tracking, notifications, feedback, and analytics.

> ⚠️ This code was written in a sandbox without internet access or Django installed,
> so it has **not** been executed/tested end-to-end. Review it and run the steps below;
> if you hit any errors, they should be quick fixes (missing import, small typo, etc.).

## Features / Modules implemented

- **User Registration & Profile** — citizen signup/login, profile editing, role-based accounts (Citizen, Admin, Officer, Technician)
- **Complaint Management** — register complaints with category, **dynamic sub-category** (auto-filtered by selected category via JS, e.g. Billing Issue → High Bill / Incorrect Bill / etc.), description, attachment, unique Complaint ID, emergency flag
- **Complaint Tracking** — public track-by-ID page + full status timeline (Submitted → Under Review → Assigned → Technician On the Way → In Progress → Resolved → Closed)
- **Admin Module** — manage users, view/filter/search all complaints, assign officers, manage categories, view service requests, analytics
- **Officer Module** — view assigned complaints, assign technicians, update priority/status, view technician workload
- **Technician Module** — view assigned jobs, update progress/status, upload completion proof, mark resolved
- **Notification Module** — in-app notifications on registration, assignment, and status changes
- **Location & Area Management** — Districts and KSEB Service Areas/Sections (via Django admin or shell)
- **Feedback & Rating** — citizens rate resolved complaints 1–5 stars with comments
- **Analytics & Reports** — charts for status breakdown, category breakdown, monthly trend, top areas, avg. resolution time, avg. rating
- **Consumer Service Request Module** — new connection, meter service, name/address change, connection modification
- **Emergency Complaint** — "is_emergency" flag auto-escalates priority to Critical and surfaces banners on admin/officer dashboards
- **Inventory Management Module** — equipment items, stock in/out transactions, low-stock alerts, technician material issuance tied to complaints

## Tech Stack

- Backend: Python / Django
- Database: SQLite (`db.sqlite3`, created automatically)
- Frontend: Django Templates + Bootstrap 5 + Bootstrap Icons + Chart.js (via CDN)

## Setup Instructions

1. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create the database and tables:**
   ```bash
   python manage.py makemigrations accounts locations complaints inventory notifications core
   python manage.py migrate
   ```

4. **Seed demo data** (districts, areas, complaint categories, and demo accounts):
   ```bash
   python manage.py seed_data
   ```
   This creates:
   | Username  | Password    | Role       |
   |-----------|-------------|------------|
   | admin1    | kseb@12345  | Admin (also Django superuser) |
   | officer1  | kseb@12345  | Officer    |
   | tech1     | kseb@12345  | Technician |
   | citizen1  | kseb@12345  | Citizen    |

   You can also create your own superuser instead/in addition:
   ```bash
   python manage.py createsuperuser
   ```

5. **Run the development server:**
   ```bash
   python manage.py runserver
   ```
   Visit http://127.0.0.1:8000/

6. **Django admin** (for managing Districts/Areas/Categories/everything directly):
   http://127.0.0.1:8000/admin/  (login with admin1 or your superuser)

## Typical Walkthrough

1. Log in as `citizen1` → "New Complaint" → submit a complaint (try checking "emergency" to see priority auto-escalate).
2. Log in as `admin1` → "Complaints" → assign the complaint to `officer1`.
3. Log in as `officer1` → "My Complaints" → assign it to `tech1`.
4. Log in as `tech1` → "My Jobs" → update status to In Progress, then Resolved (optionally attach completion proof).
5. Log back in as `citizen1` → open the complaint → submit a 1–5 star feedback rating.
6. Log in as `admin1` → "Analytics" to see the charts update.

Public users (no login) can still use "Track Complaint" to check status by Complaint ID,
and register a new citizen account from the home page.

## Project Structure

```
kseb_cms/
├── manage.py
├── requirements.txt
├── kseb_cms/          # project settings, urls, wsgi/asgi
├── accounts/          # custom User model (roles), registration, profile, staff management
├── locations/         # District & Area (KSEB service section) models
├── complaints/        # Complaint, Category, StatusHistory, Feedback, ServiceRequest
├── inventory/         # EquipmentItem, StockTransaction
├── notifications/     # Notification model + in-app alerts
├── core/              # home page, role-based dashboards, analytics, seed_data command
├── templates/         # all HTML templates (Bootstrap 5 based, KSEB theme)
├── static/            # css/style.css, js/main.js
└── media/             # uploaded complaint attachments, completion proofs, profile photos
```

## Notes & Possible Next Steps

- `DEBUG = True` and a placeholder `SECRET_KEY` are set for local/demo use only —
  change both before any real deployment, and set `ALLOWED_HOSTS` appropriately.
- Email/SMS delivery for notifications is not wired up; notifications are in-app only
  (visible via the bell icon). You could extend `notifications/utils.py::notify()`
  to also send an email using Django's email backend.
- Districts/Areas and Complaint Categories can be managed through Django admin or the
  in-app "Manage Categories" screen (admin role).
- The inventory module currently only tracks stock in/out; if desired, you could later
  auto-deduct materials when a technician marks a job resolved.
