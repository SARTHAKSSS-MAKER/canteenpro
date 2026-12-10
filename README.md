# CanteenPro — Smart Canteen Ordering & Management System

A full-stack web application built with **Flask**, **SQLAlchemy**, and **PostgreSQL** to streamline canteen menu browsing, user authentication, order placement, and kitchen/admin order management.

---

## Key Features
- **Secure User Authentication:** Session-based login and role handling with **Flask-Login** and salted password hashing via **Flask-Bcrypt**.
- **Database-Backed Ordering:** Models users, menu items, and order history using **Flask-SQLAlchemy** with **PostgreSQL** (`psycopg2`).
- **CORS-Enabled API & Web Routes:** Configured with **Flask-CORS** to support clean client-server communication.
- **Production-Ready Deployment:** Served via **Gunicorn** WSGI for reliable cloud deployment.

---

## Tech Stack
- **Backend:** Python, Flask, Flask-CORS, Gunicorn
- **Database & ORM:** PostgreSQL (`psycopg2-binary`), Flask-SQLAlchemy
- **Authentication & Security:** Flask-Login, Flask-Bcrypt

---

## Local Setup

### 1. Clone the repository
```bash
git clone [https://github.com/SARTHAKSSS-MAKER/canteenpro.git](https://github.com/SARTHAKSSS-MAKER/canteenpro.git)
cd canteenpro
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables
Create a `.env` file in the project root with your `DATABASE_URL` and `SECRET_KEY`.

### 4. Run the application
```bash
python app.py
```
