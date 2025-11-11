import os
from . import app, db
from flask import request, jsonify
from .models import User, Product, CartItem, Order, OrderItem
import requests
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()



FLUTTERWAVE_SECRET_KEY = os.getenv('FLUTTERWAVE_SECRET_KEY')
FLUTTERWAVE_PUBLIC_KEY = os.getenv('FLUTTERWAVE_PUBLIC_KEY')
FLUTTERWAVE_BASE_URL = os.getenv('FLUTTERWAVE_BASE_URL')


@app.route('/api/cart/add', methods=['POST'])
@jwt_required()
def add_to_cart():
    try:
        try:
            current_user_id = int(get_jwt_identity())
            print(f"Current user ID: {current_user_id}")
            print(f"User ID from token: {current_user_id}")
        except Exception as e:
            print(f"JWT identity error: {str(e)}")
            return jsonify({"message": "Invalid authentication token"}), 401

        # Get and parse request data
        data = request.get_json()
        if not data:
            print("No JSON data in request")
            return jsonify({"message": "Missing request data"}), 400

        print(f"Cart add request: {data}")

        # Check product_id format
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)

        print(f"Product ID: {product_id} (type: {type(product_id)})")
        print(f"Quantity: {quantity} (type: {type(quantity)})")

        # Check if product exists
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        # Check if item already in cart
        cart_item = CartItem.query.filter_by(
            user_id=current_user_id,
            product_id=product_id
        ).first()

        if cart_item:
            # Update quantity if item already exists
            cart_item.quantity += quantity
        else:
            # Create new cart item
            cart_item = CartItem(
                user_id=current_user_id,
                product_id=product_id,
                quantity=quantity
            )
            db.session.add(cart_item)

        db.session.commit()
        return jsonify({'message': 'Item added to cart successfully'}), 200

    except Exception as e:
        db.session.rollback()
        print(f"Cart error: {str(e)}")
        return jsonify({'message': 'Failed to add item to cart'}), 500


@app.route('/api/cart', methods=['GET'])
@jwt_required()
def get_cart():
    try:
        current_user_id = int(get_jwt_identity())
        print(f"Getting cart for user {current_user_id}")

        # Get cart items
        cart_items = CartItem.query.filter_by(user_id=current_user_id).all()
        print(f"Found {len(cart_items)} cart items")

        # Use your existing convert_to_dict method
        items = []
        total = 0.0

        for item in cart_items:
            try:
                item_dict = item.convert_to_dict()
                if item_dict['product']:  # Make sure product exists
                    items.append(item_dict)
                    total += float(item_dict['product']['price']) * item_dict['quantity']
                else:
                    print(f"Warning: Cart item {item.id} has no associated product")
            except Exception as e:
                print(f"Error converting cart item {item.id}: {str(e)}")

        return jsonify({
            'items': items,
            'total': total
        }), 200

    except Exception as e:
        print(f"Error getting cart: {str(e)}")
        return jsonify({'message': f'Failed to get cart items: {str(e)}'}), 500


@app.route('/api/cart/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_cart_item(product_id):
    try:
        # Get current user's ID from the JWT token
        user_id = get_jwt_identity()

        # Find the cart item
        cart_item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()

        if not cart_item:
            return jsonify({"error": "Item not found in cart"}), 404

        # Delete the cart item
        db.session.delete(cart_item)
        db.session.commit()

        return jsonify({"message": "Item removed from cart successfully"}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting cart item: {str(e)}")
        return jsonify({"error": "Failed to delete item from cart"}), 500


@app.route('/api/cart/<int:product_id>', methods=['DELETE'])
@jwt_required()
def remove_product_from_cart(product_id):
    current_user_id = int(get_jwt_identity())
    try:
        # Find cart item by product_id and user_id
        cart_item = CartItem.query.filter_by(
            user_id=current_user_id,
            product_id=product_id
        ).first_or_404()

        db.session.delete(cart_item)
        db.session.commit()
        return jsonify({'message': 'Item removed from cart'}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error removing item: {str(e)}")
        return jsonify({'message': 'Failed to remove item from cart'}), 500


@app.route('/api/cart/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_cart_item(product_id):
    data = request.get_json()
    quantity = data.get('quantity')

    if quantity is None or not isinstance(quantity, int) or quantity < 1:
        return jsonify({"error": "Invalid quantity"}), 400

    try:
        # Get current user's ID from the JWT token
        user_id = int(get_jwt_identity())

        # Find the cart item
        cart_item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()

        if not cart_item:
            return jsonify({"error": "Item not found in cart"}), 404

        # Update the quantity
        cart_item.quantity = quantity
        db.session.commit()

        return jsonify({"message": "Cart updated successfully", "product_id": product_id, "quantity": quantity}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error updating cart: {str(e)}")
        return jsonify({"error": "Failed to update cart"}), 500


@app.route('/api/cart/reset', methods=['POST'])
@jwt_required()
def reset_cart():
    current_user_id = int(get_jwt_identity())
    try:
        # Delete all cart items for the current user
        CartItem.query.filter_by(user_id=current_user_id).delete()
        db.session.commit()

        # Return empty cart data
        return jsonify({
            'message': 'Cart reset successfully',
            'items': [],
            'count': 0
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error resetting cart: {str(e)}'}), 500


@app.route('/api/orders', methods=['POST'])
@jwt_required()
def create_order_page():
    current_user_id = int(get_jwt_identity())
    try:
        current_user = User.query.get(current_user_id)
        cart_items = CartItem.query.filter_by(user_id=current_user_id).all()
        if not cart_items:
            return jsonify({'message': 'Cart is empty'}), 400

        data = request.get_json()
        if not data:
            return jsonify({'message': 'Invalid request body'}), 400

        if 'shipping_address' not in data:
            return jsonify({'message': 'shipping_address is required'}), 400

        total_cost = sum(item.product.price * item.quantity for item in cart_items)
        delivery_fee = 7000 if cart_items else 0
        total_amount = total_cost + delivery_fee

        cost_breakdown = {
            'Total amount of Items': total_cost,
            'Delivery fee': delivery_fee,
            'Total amount': total_amount
        }

        tx_ref = f"order_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        allowed_origins = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000')
        payment_data = {
            "tx_ref": tx_ref,
            "amount": total_amount,
            "currency": "NGN",
            "redirect_url": f"{allowed_origins}/payment-callback",
            "payment_options": "card,banktransfer",
            "customer": {
                "email": data.get('email', current_user.email),
                "phonenumber": data.get('phone', current_user.phone),
                "name": f"{current_user.firstname} {current_user.lastname}"
            },
            "customizations": {
                "title": "Store Order Payment",
                "description": "Payment for items in cart"
            }
        }

        headers = {
            "Authorization": f"Bearer {FLUTTERWAVE_SECRET_KEY}",
            "Content-Type": "application/json"
        }
        response = requests.post(
            f"{FLUTTERWAVE_BASE_URL}/payments",
            json=payment_data,
            headers=headers
        )

        if response.status_code == 200:
            payment_response = response.json()
            order = Order(
                total_amount=total_amount,
                payment_ref=tx_ref,
                status='Pending',
                shipping_address=data.get('shipping_address', current_user.address),
                owner=current_user_id
            )
            db.session.add(order)
            db.session.commit()

            for cart_item in cart_items:
                order_item = OrderItem(
                    quantity=cart_item.quantity,
                    price=cart_item.product.price,
                    order_id=order.id,
                    product_id=cart_item.product_id
                )
                db.session.add(order_item)
            db.session.commit()

            return jsonify({
                'message': 'Order created',
                'order': {
                    'id': order.id,
                    'total_amount': order.total_amount,
                    'status': order.status,
                    'created_at': order.created_at.isoformat(),
                    'items': [{'id': item.id,
                               'product_id': item.product_id,
                               'price': item.price,
                               'quantity': item.quantity}
                              for item in order.order_items]
                },
                'payment_link': payment_response['data']['link']
            }), 201
        else:
            return jsonify({'error': 'Payment initialization failed'}), response.status_code

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating order: {str(e)}'}), 500


@app.route('/api/orders', methods=['GET'])
@jwt_required()
def get_orders():
    current_user_id = int(get_jwt_identity())
    try:
        orders = Order.query.filter_by(owner=current_user_id).all()
        return jsonify({'orders': [{
            'id': order.id,
            'total_amount': order.total_amount,
            'status': order.status,
            'created_at': order.created_at.isoformat(),
            'items': [{'id': item.id,
                       'product_id': item.product_id,
                       'price': item.price,
                       'quantity': item.quantity} for item in order.order_items]
        } for order in orders]}), 200
    except Exception as e:
        return jsonify({'message': f'Error retrieving orders: {str(e)}'}), 500


# Payment verification endpoint
@app.route('/api/verify-payment', methods=['POST'])
@jwt_required()
def verify_payment():
    try:
        data = request.get_json()
        tx_ref = data.get('tx_ref')
        transaction_id = data.get('transaction_id')

        app.logger.info(f"Verifying payment with tx_ref: {tx_ref}, transaction_id: {transaction_id}")

        if not tx_ref:
            return jsonify({'error': 'Missing tx_ref parameter'}), 400

        # Make request to Flutterwave
        headers = {"Authorization": f"Bearer {FLUTTERWAVE_SECRET_KEY}"}

        # Add error handling and logging for the API call
        try:
            response = requests.get(
                f"{FLUTTERWAVE_BASE_URL}/transactions/verify_by_reference?tx_ref={tx_ref}",
                headers=headers
            )

            app.logger.info(f"Flutterwave response status: {response.status_code}")

            # Check if response is successful
            response_data = response.json()
            app.logger.info(f"Flutterwave response: {response_data}")

            if response.status_code == 200 and response_data.get('status') == 'success':
                # Update order status in database
                order = Order.query.filter_by(payment_ref=tx_ref).first()
                if order:
                    order.status = 'paid'
                    db.session.commit()
                    app.logger.info(f"Order {tx_ref} marked as paid")
                    return jsonify({'status': 'success', 'message': 'Payment verified successfully'})
                else:
                    app.logger.error(f"Order {tx_ref} not found in database")
                    return jsonify({'error': 'Order not found'}), 404
            else:
                app.logger.error(f"Payment verification failed: {response_data}")
                return jsonify({'error': 'Payment verification failed'}), 400

        except requests.RequestException as e:
            app.logger.error(f"Error calling Flutterwave API: {str(e)}")
            return jsonify({'error': f'Error verifying with payment gateway: {str(e)}'}), 500

    except Exception as e:
        app.logger.error(f"Verification error: {str(e)}")
        return jsonify({'error': f'Error verifying payment: {str(e)}'}), 500
