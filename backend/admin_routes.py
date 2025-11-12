from . import app, db
from flask import jsonify, request, g
from datetime import timedelta
from .models import User
from functools import wraps
from flask_jwt_extended import get_jwt_identity, create_access_token, verify_jwt_in_request, get_jwt


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            # Verify JWT token is present and valid
            verify_jwt_in_request()

            # Get the JWT claims
            claims = get_jwt()
            current_user_id = get_jwt_identity()

            current_user_id = int(current_user_id)

            # Debug logging

            # Check if is_admin claim exists and is True
            if not claims.get('is_admin'):
                return jsonify({'message': 'Admin access required'}), 403

            # Optionally verify against database
            current_user = User.query.filter_by(id=current_user_id).first()
            if not current_user or not current_user.is_admin:
                return jsonify({'message': 'Admin access required'}), 403

            g.current_user = current_user

        except Exception as e:
            print(f" Token verification failed: {str(e)}")
            return jsonify({'message': 'Invalid or expired token'}), 401

        return f(*args, **kwargs)

    return decorated


@app.route('/api/admin/create-admin', methods=['POST'])
def create_admin():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'message': 'Invalid request body'}), 400

        email = data.get('email')
        password = data.get('password')
        username = data.get('username')

        # Validate required fields
        if not email or not password or not username:
            return jsonify({'message': 'Email, username and password are required'}), 400

        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'message': 'User already exists'}), 400

        # Create new admin user
        admin_user = User(
            username=username,
            email=email.lower(),
            firstname='admin',
            lastname='admin',
            address='admin',
            phone='',
            is_admin=True
        )

        # Use set_password method instead of property setter
        admin_user.set_password(password)

        # Add to session and commit
        db.session.add(admin_user)
        db.session.commit()


        return jsonify({
            'message': 'Admin user created successfully',
            'user': {
                'id': admin_user.id,
                'email': admin_user.email,
                'username': admin_user.username,
                'is_admin': admin_user.is_admin
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating admin: {str(e)}'}), 500


# Admin Login Route
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json()
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password are required', 'message': 'Email and password are required'}), 400

        email = data['email'].lower()
        password = data['password']

        if not email or not password:
            return jsonify({'error': 'Email and password are required', 'message': 'Email and password are required'}), 400
        if '@' not in email:
            return jsonify({'error': 'Invalid email format', 'message': 'Invalid email format'}), 400

        user = User.query.filter_by(email=email).first()

        # Separate checks for better debugging
        if not user:
            return jsonify({'error': 'Invalid email or password', 'message': 'Invalid email or password'}), 401

        if not user.check_password_correction(attempted_password=password):
            return jsonify({'error': 'Invalid email or password', 'message': 'Invalid email or password'}), 401

        if not user.is_admin:
            return jsonify({'error': 'Admin access required', 'message': 'Admin access required'}), 403

        # Create token WITH admin claim
        token = create_access_token(
            identity=str(user.id),
            expires_delta=timedelta(hours=1),
            additional_claims={'is_admin': True}
        )



        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'email': user.email,
                'username': user.username,
                'is_admin': True
            }
        }), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e), 'message': f'Error during login: {str(e)}'}), 500


# Admin Logout Route (Client-side token invalidation)
@app.route('/api/admin/logout', methods=['POST'])
@admin_required
def admin_logout():
    # Since JWT is stateless, logout is handled client-side by discarding the token.
    # This route just confirms the action for the client.
    return jsonify({'message': 'Logged out successfully'}), 200

