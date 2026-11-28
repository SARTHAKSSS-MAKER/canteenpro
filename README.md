# CanteenPro 2.0 — Smart Campus Food Ordering System

A full-stack campus canteen ordering and live kitchen management platform built with **Flask**, **SQLAlchemy**, **Three.js**, and **Vanilla JS**. Designed to eliminate counter queues with real-time order tracking, role-based access control, and an interactive 3D storefront.

> **Live Demo:** [ https://canteenpro-fuo4.onrender.com ](https://canteenpro-fuo4.onrender.com) 
> **Demo Accounts (1-Click Login available on site):**  
> - **Student:** `student@canteenpro.com` / `student123`  
> - **Admin:** `admin@canteenpro.com` / `admin123`

## Key Features
- **Interactive 3D Storefront:** WebGL Three.js animated centerpiece with mouse parallax and 3D perspective tilt dish cards.
- **Live Menu & Slide-Over Tray:** Instant search, category filtering (`Food` / `Beverage`), persistent tray state, and toast notifications.
- **Tamper-Proof Checkout:** Server-side price validation against the database to prevent client-side price manipulation.
- **Live Order Tracking:** 4-stage visual kitchen progress tracker (`Pending` → `Preparing` → `Ready` → `Completed`).
- **Admin Control Hub:** Real-time revenue/order KPIs, live order status updates, instant `In Stock / Sold Out` toggles, and dynamic menu item creation.
- **Cloud-Ready Persistence:** Normalized relational schema (`User`, `MenuItem`, `Order`, `OrderItem`, `SupportTicket`) supporting SQLite locally and PostgreSQL in production via `DATABASE_URL`.

## Tech Stack
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Gunicorn
- **Database:** SQLite (Local Dev) / PostgreSQL (Production)
- **Frontend:** Jinja2, Modern CSS3 (Glassmorphism + 3D Tilt), JavaScript (ES6+), Three.js

## Local Setup
```bash
git clone [https://github.com/SARTHAKSSS-MAKER/canteenpro.git](https://github.com/SARTHAKSSS-MAKER/canteenpro.git)
cd canteenpro
pip install -r requirements.txt
python app.py