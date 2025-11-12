from . import app, db
from flask import request, jsonify
from .models import User, Product
import requests
from flask_jwt_extended import jwt_required, create_access_token, get_jwt_identity
from flask_cors import cross_origin
from datetime import datetime
import traceback
from dotenv import load_dotenv

load_dotenv()


@app.route('/favicon.ico')
def favicon():
    return "", 204


@app.route('/')
@app.route('/home')
def home_page_route():
    return jsonify({'message': 'Welcome To Zebra Store'}), 200


@app.route('/api/products', methods=['GET'])
def get_products():
    try:
        products = Product.query.all()
        products_list = [product.convert_to_dict() for product in products]
        return jsonify(products_list), 200
    except Exception as e:
        print(f"Error retrieving products: {str(e)}")
        return jsonify({'message': f'Error retrieving products: {str(e)}'}), 500


@app.route('/api/register', methods=['POST', 'OPTIONS'])
@cross_origin()
def register():
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response

    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['username', 'email', 'firstname', 'lastname',
                           'address', 'phone', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'Missing required field: {field}'}), 400

        # Check if user exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email already registered'}), 400
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'message': 'Username already taken'}), 400

        # Create new user
        new_user = User(
            username=data['username'],
            email=data['email'].lower(),
            firstname=data['firstname'],
            lastname=data['lastname'],
            address=data['address'],
            phone=data['phone']
        )
        new_user.set_password(data['password'])

        # Add to database
        db.session.add(new_user)
        db.session.commit()

        # Remove sensitive data from logs
        safe_data = data.copy()
        safe_data['password'] = '[REDACTED]'

        return jsonify({'message': 'User registered successfully'}), 201

    except Exception as e:
        db.session.rollback()
        print(f"Registration error: {str(e)}")
        return jsonify({'message': 'Registration failed'}), 500


@app.route('/api/search', methods=['GET'])
def search_products():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'products': []}), 200

        # Search for products with names or descriptions containing the query (case insensitive)
        products = Product.query.filter(
            db.or_(
                Product.name.ilike(f'%{query}%'),
                Product.description.ilike(f'%{query}%')
            )
        ).all()

        products_list = [{
            'id': product.id,
            'name': product.name,
            'price': product.price,
            'description': product.description,
            'stock': product.stock,
            'category_id': product.category_id,
            'image_url': product.image_url if hasattr(product, 'image_url') else None
        } for product in products]

        return jsonify({'products': products_list}), 200

    except Exception as e:
        return jsonify({'message': f'Error searching products: {str(e)}'}), 500


@app.route('/api/login', methods=['POST', 'OPTIONS'])
@cross_origin()
def login():
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response

    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided', 'message': 'No data provided'}), 400

        login_identifier = data.get('username').lower()  # Can be username or email
        password = data.get('password')

        if not login_identifier or not password:
            return jsonify(
                {'error': 'Username/Email and password are required',
                 'message': 'Username/Email and password are required'}), 400

        # Try to find user by username OR email
        user = User.query.filter(
            db.or_(
                User.username == login_identifier,
                User.email == login_identifier
            )
        ).first()


        if not user:
            return jsonify({'error': 'Invalid credentials', 'message': 'Invalid credentials'}), 401

        is_valid = user.check_password_correction(attempted_password=password)

        if not is_valid:
            return jsonify({'error': 'Invalid credentials', 'message': 'Invalid credentials'}), 401

        try:
            token = create_access_token(identity=str(user.id))
        except Exception as e:
            return jsonify({'error': 'Error creating token', 'message': 'Error creating token'}), 500

        response_data = {
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'firstname': user.firstname,
                'lastname': user.lastname
            }
        }
        print("Response prepared successfully")
        return jsonify(response_data), 200

    except Exception as e:
        print(f"Login error: {str(e)}")
        traceback.print_exc()
        return jsonify({'error': str(e), 'message': f'Login failed: {str(e)}'}), 500


@app.route('/logout', methods=['GET'])
@jwt_required()
def logout_page():
    current_user_id = int(get_jwt_identity())  # Get the user ID from the token
    try:
        user = User.query.get_or_404(current_user_id)  # Optional: Verify user exists
        return jsonify({'message': 'You have been logged out successfully'}), 200

    except Exception as e:
        return jsonify({'message': f'Error during logout: {str(e)}'}), 500


@app.route('/profile/<int:user_id>', methods=['PUT'])
@jwt_required()
def profile_page(user_id):
    current_user_id = int(get_jwt_identity())
    if current_user_id != user_id:
        return jsonify({'message': 'Unauthorized access'}), 403
    try:
        user_data = request.get_json()
        user = User.query.get_or_404(user_id)
        user.username = user_data.get('username', user.username)
        user.email = user_data.get('email', user.email)
        user.address = user_data.get('address', user.address)
        user.phone = user_data.get('phone', user.phone)

        if 'password' in user_data:
            user.set_password(user_data['password'])

        user.updated_at = datetime.utcnow()

        db.session.commit()
        return jsonify({
            'message': 'Profile updated successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error updating profile: {str(e)}'}), 500





