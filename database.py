import psycopg2
import psycopg2.extras
from config import DB_CONFIG


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id          SERIAL PRIMARY KEY,
            full_name   VARCHAR(150) NOT NULL,
            dob         DATE NOT NULL,
            email       VARCHAR(200) NOT NULL UNIQUE,
            glucose     NUMERIC(6, 2) NOT NULL,
            haemoglobin NUMERIC(5, 2) NOT NULL,
            cholesterol NUMERIC(6, 2) NOT NULL,
            remarks     TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


def create_patient(full_name, dob, email, glucose, haemoglobin, cholesterol, remarks=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO patients (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
        """,
        (full_name, dob, email, float(glucose), float(haemoglobin), float(cholesterol), remarks)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def get_all_patients():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM patients ORDER BY created_at DESC;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_patient_by_id(patient_id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM patients WHERE id = %s;", (patient_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def email_exists(email, exclude_id=None):
    conn = get_connection()
    cur = conn.cursor()
    if exclude_id:
        cur.execute(
            "SELECT id FROM patients WHERE email = %s AND id != %s;",
            (email, exclude_id)
        )
    else:
        cur.execute("SELECT id FROM patients WHERE email = %s;", (email,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row is not None


def update_patient(patient_id, full_name, dob, email, glucose, haemoglobin, cholesterol, remarks=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE patients
        SET full_name   = %s,
            dob         = %s,
            email       = %s,
            glucose     = %s,
            haemoglobin = %s,
            cholesterol = %s,
            remarks     = %s,
            updated_at  = CURRENT_TIMESTAMP
        WHERE id = %s;
        """,
        (full_name, dob, email, float(glucose), float(haemoglobin), float(cholesterol), remarks, patient_id)
    )
    conn.commit()
    cur.close()
    conn.close()


def delete_patient(patient_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM patients WHERE id = %s;", (patient_id,))
    conn.commit()
    cur.close()
    conn.close()
