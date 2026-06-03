from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
from config import SECRET_KEY
from database import (
    init_db, create_patient, get_all_patients,
    get_patient_by_id, update_patient, delete_patient, email_exists
)
from validators import validate_patient_form
from ai_service import get_health_prediction

app = Flask(__name__)
app.secret_key = SECRET_KEY


@app.before_request
def setup():
    if not getattr(app, "_db_ready", False):
        init_db()
        app._db_ready = True


@app.route("/")
def index():
    search_query = request.args.get("q", "").strip()
    patients = get_all_patients()

    if search_query:
        q_lower = search_query.lower()
        patients = [
            p for p in patients
            if q_lower in p["full_name"].lower() or q_lower in p["email"].lower()
        ]

    return render_template("index.html", patients=patients, search_query=search_query)


@app.route("/patient/<int:patient_id>")
def view_patient(patient_id):
    patient = get_patient_by_id(patient_id)
    if patient is None:
        flash("Patient record not found.", "danger")
        return redirect(url_for("index"))
    return render_template("view_patient.html", patient=patient)


@app.route("/patient/new", methods=["GET", "POST"])
def add_patient():
    if request.method == "POST":
        errors = validate_patient_form(request.form)

        email = request.form.get("email", "").strip()
        if not errors and email_exists(email):
            errors.append("A patient with this email address already exists.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("add_patient.html", form=request.form, today=date.today().isoformat())

        remarks = get_health_prediction(
            full_name=request.form["full_name"].strip(),
            dob=request.form["dob"].strip(),
            glucose=float(request.form["glucose"]),
            haemoglobin=float(request.form["haemoglobin"]),
            cholesterol=float(request.form["cholesterol"]),
        )

        new_id = create_patient(
            full_name=request.form["full_name"].strip(),
            dob=request.form["dob"].strip(),
            email=email,
            glucose=request.form["glucose"],
            haemoglobin=request.form["haemoglobin"],
            cholesterol=request.form["cholesterol"],
            remarks=remarks,
        )

        flash("Patient record created successfully.", "success")
        return redirect(url_for("view_patient", patient_id=new_id))

    return render_template("add_patient.html", form={}, today=date.today().isoformat())


@app.route("/patient/<int:patient_id>/edit", methods=["GET", "POST"])
def edit_patient(patient_id):
    patient = get_patient_by_id(patient_id)
    if patient is None:
        flash("Patient record not found.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        errors = validate_patient_form(request.form)

        email = request.form.get("email", "").strip()
        if not errors and email_exists(email, exclude_id=patient_id):
            errors.append("Another patient with this email address already exists.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("edit_patient.html", patient=request.form, patient_id=patient_id)

        remarks = get_health_prediction(
            full_name=request.form["full_name"].strip(),
            dob=request.form["dob"].strip(),
            glucose=float(request.form["glucose"]),
            haemoglobin=float(request.form["haemoglobin"]),
            cholesterol=float(request.form["cholesterol"]),
        )

        update_patient(
            patient_id=patient_id,
            full_name=request.form["full_name"].strip(),
            dob=request.form["dob"].strip(),
            email=email,
            glucose=request.form["glucose"],
            haemoglobin=request.form["haemoglobin"],
            cholesterol=request.form["cholesterol"],
            remarks=remarks,
        )

        flash("Patient record updated successfully.", "success")
        return redirect(url_for("view_patient", patient_id=patient_id))

    return render_template("edit_patient.html", patient=patient, patient_id=patient_id)


@app.route("/patient/<int:patient_id>/delete", methods=["POST"])
def delete_patient_route(patient_id):
    patient = get_patient_by_id(patient_id)
    if patient is None:
        flash("Patient record not found.", "danger")
        return redirect(url_for("index"))

    delete_patient(patient_id)
    flash(f"Record for {patient['full_name']} has been deleted.", "warning")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
