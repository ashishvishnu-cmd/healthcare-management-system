from flask import Blueprint, request, jsonify
from database.db_connection import db
from datetime import datetime, time, timedelta

appointment_bp = Blueprint('appointment', __name__)

# Helper function to serialize datetime/time/timedelta objects
def serialize_appointments(rows):
    serialized = []
    for r in rows:
        row = dict(r)
        # appointment_date
        if isinstance(row.get('appointment_date'), datetime):
            row['appointment_date'] = row['appointment_date'].strftime('%Y-%m-%d')
        # appointment_time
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

# GET ALL APPOINTMENTS
@appointment_bp.route('/appointments', methods=['GET'])
def get_appointments():
    query = """
        SELECT a.id, a.patient_id, a.doctor_id,
               a.appointment_date, a.appointment_time, a.status,
               u.full_name AS doctor_name, d.specialization
        FROM appointments a
        JOIN doctors d ON d.id = a.doctor_id
        JOIN users u ON u.id = d.user_id
    """
    appointments = db.fetch_all(query)
    appointments = serialize_appointments(appointments)
    return jsonify(appointments), 200

# CREATE APPOINTMENT
@appointment_bp.route('/appointment', methods=['POST'])
def book_appointment():
    data = request.get_json()
    query = """
        INSERT INTO appointments 
        (patient_id, doctor_id, appointment_date, appointment_time, reason)
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor = db.execute_query(query, (
        data['patient_id'],
        data['doctor_id'],
        data['appointment_date'],
        data['appointment_time'],
        data['reason']
    ))
    if cursor is None:
        return jsonify({'error': 'Database error'}), 500

    return jsonify({'message': 'Appointment booked successfully'}), 201

# CANCEL APPOINTMENT
@appointment_bp.route('/appointment/<int:apt_id>/cancel', methods=['PUT'])
def cancel_appointment(apt_id):
    query = "UPDATE appointments SET status=%s WHERE id=%s"
    cursor = db.execute_query(query, ('cancelled', apt_id))
    if cursor is None:
        return jsonify({'error': 'Database error'}), 500
    return jsonify({'message': 'Appointment cancelled successfully'}), 200

# GET SINGLE APPOINTMENT (optional)
@appointment_bp.route('/appointment/<int:apt_id>', methods=['GET'])
def get_single_appointment(apt_id):
    query = """
        SELECT a.id, a.patient_id, a.doctor_id,
               a.appointment_date, a.appointment_time, a.status,
               u.full_name AS doctor_name, d.specialization
        FROM appointments a
        JOIN doctors d ON d.id = a.doctor_id
        JOIN users u ON u.id = d.user_id
        WHERE a.id = %s
    """
    appointment = db.fetch_one(query, (apt_id,))
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404
    appointment = serialize_appointments([appointment])[0]
    return jsonify(appointment), 200

# Mark appointment as completed
@appointment_bp.route('/appointment/<int:apt_id>/complete', methods=['PUT'])
def complete_appointment(apt_id):
    query = "UPDATE appointments SET status=%s WHERE id=%s"
    cursor = db.execute_query(query, ('completed', apt_id))
    if cursor is None:
        return jsonify({'error': 'Database error'}), 500
    return jsonify({'message': 'Appointment marked as completed'}), 200
