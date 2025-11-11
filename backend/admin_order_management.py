from . import app, db
from flask import jsonify, request
from datetime import datetime
from .models import Order
from .admin_routes import admin_required


@app.route('/api/admin/orders/<int:order_id>', methods=['PUT'])
@admin_required
def update_order_status(order_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({'message': 'Invalid request body'}), 400

        status = data.get('status')  # e.g., 'Pending', 'Processing', 'Shipped', 'Delivered'
        valid_statuses = ['Pending', 'Processing', 'Shipped', 'Delivered']

        if not status:
            return jsonify({'message': 'Status is required'}), 400
        if status not in valid_statuses:
            return jsonify({'message': 'Invalid status value'}), 400

        order = Order.query.get_or_404(order_id)
        order.status = status
        order.updated_at = datetime.utcnow()

        db.session.commit()
        return jsonify({
            'message': 'Order updated successfully',
            'order_id': order_id,
            'new_status': status
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error updating order: {str(e)}'}), 500


# Admin route to get all customers order
@app.route('/api/admin/orders', methods=['GET'])
@admin_required
def get_all_orders():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        if page < 1 or per_page < 1:
            return jsonify({'message': 'Invalid pagination parameters'}), 400

        pagination = Order.query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        orders = pagination.items

        orders_list = [{
            'id': order.id,
            'user_id': order.owner,
            'username': order.user.username,
            'user_email': order.user.email,
            'status': order.status,
            'total_amount': order.total_amount,
            'shipping_address': order.shipping_address,
            'payment_ref': order.payment_ref,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat() if order.updated_at else None
        } for order in orders]

        return jsonify({
            'orders': orders_list,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching orders: {str(e)}'}), 500


# Admin route to get detailed order information
@app.route('/api/admin/orders/<int:order_id>', methods=['GET'])
@admin_required
def get_order_details(order_id):
    try:
        order = db.session.get(Order, order_id)
        if not order:
            return jsonify({'message': 'Order not found'}), 404

        order_data = {
            'id': order.id,
            'user_id': order.owner,
            'username': order.user.username,
            'user_email': order.user.email,
            'status': order.status,
            'total_amount': order.total_amount,
            'shipping_address': order.shipping_address,
            'payment_ref': order.payment_ref,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat() if order.updated_at else None,
            'items': [{
                'id': item.id,
                'product_id': item.product_id,
                'product_name': item.product.name,
                'price': item.price,
                'quantity': item.quantity,
                'subtotal': item.price * item.quantity
            } for item in order.order_items]
        }

        return jsonify({'order': order_data}), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching order details: {str(e)}'}), 500