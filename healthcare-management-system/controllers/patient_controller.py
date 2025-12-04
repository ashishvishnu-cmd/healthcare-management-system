# controllers/patient_controller.py
from flask import Blueprint, request, jsonify, session
from database.db_connection import db

patient_bp = Blueprint('patient', __name__)

# CREATE patient (vulnerable)
@patient_bp.route('/patient', methods=['POST'])
def create_patient():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        date_of_birth = data.get('date_of_birth', None)
        gender = data.get('gender', '')
        phone = data.get('phone', '')
        address = data.get('address', '')
        blood_group = data.get('blood_group', '')
        medical_history = data.get('medical_history', '')
        allergies = data.get('allergies', '')

        query = f"""
            INSERT INTO patients (user_id, date_of_birth, gender, phone, address, blood_group, medical_history, allergies)
            VALUES ({user_id}, '{date_of_birth}', '{gender}', '{phone}', '{address}', '{blood_group}', '{medical_history}', '{allergies}')
        """
        cursor = db.execute_query(query)
        if cursor is None:
            return jsonify({'error': 'DB error'}), 500
        return jsonify({'message': 'Patient created successfully', 'patient_id': cursor.lastrowid}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# READ all patients (vulnerable: no auth)
@patient_bp.route('/patients', methods=['GET'])
def get_all_patients():
    try:
        query = """
            SELECT u.id AS user_id, u.email, u.full_name,
                   p.id AS patient_id, p.date_of_birth, p.gender, p.phone, p.address,
                   p.blood_group, p.medical_history, p.allergies, p.created_at
            FROM users u
            JOIN patients p ON u.id = p.user_id
            WHERE u.role = 'patient'
        """
        patients = db.fetch_all(query)
        return jsonify(patients), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# READ single patient (vulnerable: no access control)
@patient_bp.route('/patient/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    try:
        query = f"""
            SELECT u.id AS user_id, u.email, u.full_name,
                   p.id AS patient_id, p.date_of_birth, p.gender, p.phone, p.address,
                   p.blood_group, p.medical_history, p.allergies, p.created_at
            FROM users u
            JOIN patients p ON u.id = p.user_id
            WHERE p.id = {patient_id}
        """
        patient = db.fetch_one(query)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        return jsonify(patient), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# UPDATE patient (vulnerable)
@patient_bp.route('/patient/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    try:
        data = request.get_json()
        updates = []
        for key, value in data.items():
            if key not in ['id', 'user_id', 'created_at']:
                updates.append(f"{key} = '{value}'")
        if not updates:
            return jsonify({'error': 'No valid fields to update'}), 400
        update_string = ", ".join(updates)
        query = f"UPDATE patients SET {update_string} WHERE id = {patient_id}"
        cursor = db.execute_query(query)
        if cursor is None:
            return jsonify({'error': 'DB error'}), 500
        # cursor.rowcount might not be available reliably across drivers; just return success
        return jsonify({'message': 'Patient updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# DELETE patient (vulnerable)
@patient_bp.route('/patient/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    try:
        query = f"DELETE FROM patients WHERE id = {patient_id}"
        cursor = db.execute_query(query)
        if cursor is None:
            return jsonify({'error': 'DB error'}), 500
        return jsonify({'message': 'Patient deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# SEARCH patients by name (vulnerable to SQLi)
@patient_bp.route('/patient/search', methods=['GET'])
def search_patients():
    try:
        name = request.args.get('name', '')
        query = f"""
            SELECT u.id AS user_id, u.email, u.full_name,
                   p.id AS patient_id, p.phone, p.blood_group
            FROM patients p
            JOIN users u ON p.user_id = u.id
            WHERE u.full_name LIKE '%{name}%'
        """
        results = db.fetch_all(query)
        return jsonify(results), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# FULL details: appointments, prescriptions, reports
@patient_bp.route('/patient/<int:patient_id>/full', methods=['GET'])
def get_patient_full_details(patient_id):
    try:
        # basic info
        patient_query = f"""
            SELECT u.id AS user_id, u.email, u.full_name,
                   p.id AS patient_id, p.date_of_birth, p.gender, p.phone, p.address,
                   p.blood_group, p.medical_history, p.allergies
            FROM users u
            JOIN patients p ON u.id = p.user_id
            WHERE p.id = {patient_id}
        """
        patient = db.fetch_one(patient_query)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404

        # appointments (join doctor user)
        appointments_query = f"""
            SELECT a.id, a.patient_id, a.doctor_id, a.appointment_date, a.appointment_time, a.status, a.reason, a.notes,
                   u.full_name AS doctor_name, d.specialization
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE a.patient_id = {patient_id}
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
        """
        appointments = db.fetch_all(appointments_query)

        # prescriptions
        prescriptions_query = f"""
            SELECT pr.*, u.full_name AS doctor_name
            FROM prescriptions pr
            JOIN doctors d ON pr.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE pr.patient_id = {patient_id}
            ORDER BY pr.created_at DESC
        """
        prescriptions = db.fetch_all(prescriptions_query)

        # reports
        reports_query = f"""
            SELECT mr.*, u.full_name AS uploaded_by_name
            FROM medical_reports mr
            LEFT JOIN users u ON mr.uploaded_by = u.id
            WHERE mr.patient_id = {patient_id}
            ORDER BY mr.report_date DESC
        """
        reports = db.fetch_all(reports_query)

        result = {
            'patient_info': patient,
            'appointments': appointments,
            'prescriptions': prescriptions,
            'medical_reports': reports
        }
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
