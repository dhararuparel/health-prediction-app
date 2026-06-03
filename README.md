# HealthPredict

A health prediction web application built with **Flask**, **PostgreSQL**, and the **Google Gemini AI** API.

Patients' blood test results (glucose, haemoglobin, cholesterol) are stored, and an AI-generated health risk assessment is automatically produced and saved in the **Remarks** field.

---

## Features

- Full **CRUD** for patient records
- **PostgreSQL** persistent storage
- **AI health assessment** via Google Gemini (called automatically on save/update)
- Colour-coded blood result indicators (normal / borderline / high)
- Search patients by name or email
- Input validation (server-side + client-side)
- Clean, responsive Bootstrap 5 UI

---

## Prerequisites

- Python 3.10+
- PostgreSQL running locally (or remote)
- A Google Gemini API key — get one free at https://aistudio.google.com/app/apikey

---

## Setup

### 1. Clone & install dependencies

```bash
git clone <your-repo-url>
cd health-prediction-app
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
copy .env.example .env
```

Open `.env` and fill in your values:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=health_db
DB_USER=postgres
DB_PASSWORD=your_password
GEMINI_API_KEY=your_gemini_key
SECRET_KEY=some_random_string
```

### 3. Create the PostgreSQL database

```sql
CREATE DATABASE health_db;
```

The application creates the `patients` table automatically on first run.

### 4. Run the application

```bash
python app.py
```

Open your browser at **http://127.0.0.1:5000**

---

## Project Structure

```
health-prediction-app/
├── app.py              # Flask routes
├── database.py         # PostgreSQL CRUD helpers
├── ai_service.py       # Gemini API integration
├── validators.py       # Server-side input validation
├── config.py           # Loads env vars
├── requirements.txt
├── .env.example        # Template — copy to .env, add real keys
├── .gitignore
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_patient.html
│   ├── edit_patient.html
│   └── view_patient.html
└── static/
    ├── css/style.css
    └── js/main.js
```

---

## Important

> This application is for **educational/informational purposes only**.  
> AI-generated remarks are not medical diagnoses and should not replace professional medical advice.

---

## Before pushing to GitHub

Make sure `.env` is listed in `.gitignore` and **never committed**.  
The `.env.example` file (no real credentials) is safe to commit.
