from flask import Blueprint, request, jsonify, session
from database.db_connection import db
from datetime import datetime, time, timedelta

doctor_bp = Blueprint('doctor', __name__)

# ============================================================
# Helper: Doctor Authentication
# ============================================================
def require_doctor():
    return 'user_id' in session and session.get('role') == 'doctor'

# ============================================================
# Helper: Serialize Appointments
# ============================================================
def serialize_appointments(rows):
    serialized = []
    for r in rows:
        row = dict(r)
        # appointment_date
        if isinstance(row.get('appointment_date'), datetime):
            row['appointment_date'] = row['appointment_date'].strftime('%Y-%m-%d')
        # appointment_time (timedelta or time)
        apt_time = row.get('appointment_time')
        if isinstance(apt_time, timedelta):
            total_seconds = int(apt_time.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            row['appointment_time'] = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        elif isinstance(apt_time, time):
            row['appointment_time'] = apt_time.strftime('%H:%M:%S')
        serialized.append(row)
    return serialized

# ============================================================
# 1. GET LOGGED-IN DOCTOR PROFILE
# ============================================================
@doctor_bp.route('/doctor/profile', methods=['GET'])
def doctor_profile():
    if not require_doctor():
        return jsonify({"error": "Unauthorized"}), 401

    user_id = session['user_id']

    query = """
        SELECT 
            u.id, u.full_name, u.email,
            d.id AS doctor_id, d.specialization, d.license_number,
            d.phone, d.qualification, d.experience_years, d.consultation_fee
        FROM users u
        JOIN doctors d ON u.id = d.user_id
        WHERE u.id = %s
    """
    doctor = db.fetch_one(query, (user_id,))
    return jsonify(doctor), 200

# ============================================================
# 1B. UPDATE DOCTOR PROFILE
# ============================================================
@doctor_bp.route('/doctor/profile', methods=['PUT'])
def update_doctor_profile():
    if not require_doctor():
        return jsonify({"error": "Unauthorized"}), 401

    user_id = session['user_id']
    data = request.get_json()

    # Get doctor_id first
    doc = db.fetch_one("SELECT id FROM doctors WHERE user_id = %s", (user_id,))
    if not doc:
        return jsonify({"error": "Doctor not found"}), 404

    doctor_id = doc["id"]

    # Update doctor table
    update_query = """
        UPDATE doctors 
        SET specialization = %s,
            phone = %s,
            qualification = %s,
            experience_years = %s,
            consultation_fee = %s
        WHERE id = %s
    """
    
    cursor = db.execute_query(update_query, (
        data.get('specialization'),
        data.get('phone'),
        data.get('qualification'),
        data.get('experience_years'),
        data.get('consultation_fee'),
        doctor_id
    ))

    if cursor is None:
        return jsonify({"error": "Failed to update profile"}), 500

    return jsonify({"message": "Profile updated successfully"}), 200

# ============================================================
# 2. GET DOCTOR APPOINTMENTS
# ============================================================
@doctor_bp.route('/doctor/appointments', methods=['GET'])
def doctor_appointments():
    if not require_doctor():
        return jsonify({"error": "Unauthorized"}), 401

    user_id = session['user_id']
    doc = db.fetch_one("SELECT id FROM doctors WHERE user_id = %s", (user_id,))
    if not doc:
        return jsonify({"error": "Doctor not found"}), 404

    doctor_id = doc["id"]

    query = """
        SELECT a.*, 
               u.full_name AS patient_name,
               u.email AS patient_email,
               p.phone AS patient_phone,
               p.blood_group AS patient_blood_group
        FROM appointments a
        JOIN patients p ON p.id = a.patient_id
        JOIN users u ON u.id = p.user_id
        WHERE a.doctor_id = %s
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """
    appointments = db.fetch_all(query, (doctor_id,))
    appointments = serialize_appointments(appointments)
    return jsonify(appointments), 200

# ============================================================
# 3. GET DOCTOR'S PATIENTS
# ============================================================
@doctor_bp.route('/doctor/patients', methods=['GET'])
def doctor_patients():
    if not require_doctor():
        return jsonify({"error": "Unauthorized"}), 401

    user_id = session['user_id']
    doc = db.fetch_one("SELECT id FROM doctors WHERE user_id = %s", (user_id,))
    if not doc:
        return jsonify({"error": "Doctor not found"}), 404

    doctor_id = doc["id"]

    query = """
        SELECT DISTINCT u.full_name, u.email, p.id AS patient_id,
               p.phone, p.blood_group, p.gender
        FROM appointments a
        JOIN patients p ON p.id = a.patient_id
        JOIN users u ON u.id = p.user_id
        WHERE a.doctor_id = %s
        ORDER BY u.full_name
    """
    patients = db.fetch_all(query, (doctor_id,))
    return jsonify(patients), 200

# ============================================================
# 4. GET ALL DOCTORS (public search)
# ============================================================
@doctor_bp.route('/doctors', methods=['GET'])
def get_doctors():
    query = """
        SELECT d.id AS doctor_id, u.full_name, d.specialization,
               d.experience_years, d.consultation_fee, d.qualification
        FROM doctors d
        JOIN users u ON d.user_id = u.id
        ORDER BY u.full_name
    """
    doctors = db.fetch_all(query)
    return jsonify(doctors), 200

# ============================================================
# 5. SEARCH DOCTOR BY SPECIALIZATION
# ============================================================
@doctor_bp.route('/doctor/search', methods=['GET'])
def search_doctor():
    specialization = request.args.get('specialization', '')
    query = """
        SELECT d.id AS doctor_id, u.full_name, d.specialization,
               d.experience_years, d.consultation_fee, d.qualification
        FROM doctors d
        JOIN users u ON d.user_id = u.id
        WHERE d.specialization LIKE %s
        ORDER BY u.full_name
    """
    doctors = db.fetch_all(query, (f"%{specialization}%",))
    return jsonify(doctors), 200