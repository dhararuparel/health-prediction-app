import re
from datetime import date, datetime

EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+\-]+@[a-zA-Z0-9\-]+\.[a-zA-Z0-9\-.]+$")


def validate_patient_form(form):
    errors = []

    full_name = form.get("full_name", "").strip()
    if not full_name:
        errors.append("Full name is required.")
    elif len(full_name) < 2:
        errors.append("Full name must be at least 2 characters.")

    dob_str = form.get("dob", "").strip()
    if not dob_str:
        errors.append("Date of birth is required.")
    else:
        try:
            dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
            if dob >= date.today():
                errors.append("Date of birth cannot be today or a future date.")
        except ValueError:
            errors.append("Date of birth must be in YYYY-MM-DD format.")

    email = form.get("email", "").strip()
    if not email:
        errors.append("Email address is required.")
    elif not EMAIL_RE.match(email):
        errors.append("Please enter a valid email address.")

    blood_fields = {
        "glucose":     (0, 1000, "Glucose"),
        "haemoglobin": (0, 25,   "Haemoglobin"),
        "cholesterol": (0, 1000, "Cholesterol"),
    }
    for field, (low, high, label) in blood_fields.items():
        raw = form.get(field, "").strip()
        if not raw:
            errors.append(f"{label} value is required.")
        else:
            try:
                val = float(raw)
                if val < low or val > high:
                    errors.append(f"{label} must be between {low} and {high}.")
            except ValueError:
                errors.append(f"{label} must be a numeric value.")

    return errors
