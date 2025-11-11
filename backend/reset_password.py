from . import app, db
from flask import request, jsonify
from .models import User
from flask_cors import cross_origin
from datetime import datetime, timedelta
import string, random
from .reset_password_utils import send_reset_code_email


def generate_reset_code():
    """Generate a 6-digit numeric code"""
    return ''.join(random.choices(string.digits, k=6))


@app.route('/api/forgot-password', methods=['POST', 'OPTIONS'])
@cross_origin()
def forgot_password():
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response

    try:
        data = request.get_json()
        email = data.get('email')

        if not email:
            return jsonify({'message': 'Email is required'}), 400

        # Check if user exists
        user = User.query.filter_by(email=email).first()

        # Always return success message (security best practice)
        if not user:
            return jsonify({'message': 'If email exists, reset code has been sent'}), 200

        # Generate 6-digit reset code
        reset_code = generate_reset_code()
        user.reset_code = reset_code
        user.reset_code_expiry = datetime.utcnow() + timedelta(hours=1)

        db.session.commit()

        # Send email with reset code
        send_reset_code_email(user.email, reset_code)


        return jsonify({'message': f'Reset code sent to {email}'}), 200

    except Exception as e:
        db.session.rollback()
        print(f"Forgot password error: {str(e)}")
        return jsonify({'message': 'Error processing request'}), 500


@app.route('/api/reset-password', methods=['POST', 'OPTIONS'])
@cross_origin()
def reset_password():
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response

    try:
        data = request.get_json()
        email = data.get('email')
        reset_code = data.get('reset_code')
        new_password = data.get('new_password')

        if not email or not reset_code or not new_password:
            return jsonify({'message': 'All fields are required'}), 400

        # Validate password length
        if len(new_password) < 6:
            return jsonify({'message': 'Password must be at least 6 characters'}), 400

        # Find user by email
        user = User.query.filter_by(email=email).first()

        if not user:
            return jsonify({'message': 'Invalid reset code'}), 400

        # Verify reset code
        if user.reset_code != reset_code:
            return jsonify({'message': 'Invalid reset code'}), 400

        # Check if code expired
        if not user.reset_code_expiry or user.reset_code_expiry < datetime.utcnow():
            return jsonify({'message': 'Reset code has expired'}), 400

        # Update password
        user.set_password(new_password)
        user.reset_code = None
        user.reset_code_expiry = None

        db.session.commit()

        return jsonify({'message': 'Password reset successfully'}), 200

    except Exception as e:
        db.session.rollback()
        print(f"Reset password error: {str(e)}")
        return jsonify({'message': 'Error resetting password'}), 500



