E-Commerce Platform

A full-stack e-commerce application built with Django REST Framework and PostgreSQL (with a React frontend planned in frontend/).

Project Structure

Hide Code
Download diagram SVG
ASCII
Ecommerce/
├── README.md
├── .gitignore
├── backend/                 # Django REST API & PostgreSQL integration
│   ├── .env.example         # Environment variable template
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/              # Project settings (base, dev, prod) & root URLs
│   └── accounts/            # Custom email-based User model & Admin config
└── frontend/                # React client (upcoming)
Use code with caution.

Tech Stack

• Backend: Python 3.12+, Django, Django REST Framework
• Database: PostgreSQL (psycopg v3)
• Environment Management: python-dotenv

Local Backend Setup (Windows PowerShell)


1. Clone the Repository & Create a Virtual Environment

powershell
git clone <your-repo-url>
cd Ecommerce\backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Use code with caution.

2. Create the PostgreSQL Database

Open SQL Shell (psql) and run:
sql
CREATE DATABASE ecommerce_db;
Use code with caution.

3. Configure Environment Variables

Copy .env.example to .env inside backend/ and fill in your local credentials:
powershell
Copy-Item .env.example .env
Use code with caution.
Generate a fresh Django SECRET_KEY:
powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
Use code with caution.

4. Run Migrations & Create a Superuser

powershell
python manage.py migrate
python manage.py createsuperuser
Use code with caution.

5. Start the Development Server

powershell
python manage.py runserver
Use code with caution.
• Admin Panel: http://127.0.0.1:8000/admin/
• Health Check: http://127.0.0.1:8000/api/health/

Verifying the Health Check

With the server running, test the database connectivity endpoint:
powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/health/
Use code with caution.
Expected response (200 OK):
json
{
  "status": "ok",
  "database": "reachable"
}
Use code with caution.