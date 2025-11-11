from . import app, db
from flask import jsonify, request, abort
from datetime import datetime
from .models import Product, OrderItem, Category
from .admin_routes import admin_required
import traceback

@app.route('/api/admin/products/<int:product_id>', methods=['PUT'])
@admin_required
def updating_product(product_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({'message': 'Invalid request body'}), 400

        # Modernized SQLAlchemy to avoid LegacyAPIWarning
        product = db.session.get(Product, product_id) or abort(404)

        product.name = data.get('name', product.name)
        if 'price' in data:
            if not isinstance(data['price'], (int, float)) or data['price'] < 0:
                return jsonify({'message': 'Invalid price'}), 400
            product.price = data['price']
        if 'stock' in data:
            if not isinstance(data['stock'], int) or data['stock'] < 0:
                return jsonify({'message': 'Invalid stock'}), 400
            product.stock = data['stock']
        product.description = data.get('description', product.description)
        product.image_url = data.get('image_url', product.image_url)
        product.updated_at = datetime.utcnow()

        db.session.commit()
        return jsonify({'message': 'Product updated successfully', 'product_id': product_id}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error updating product: {str(e)}'}), 500


# Admin route to add new product to the market
@app.route('/api/admin/products', methods=['POST'])
@admin_required
def creating_product():
    try:
        # Force JSON parsing and handle invalid cases explicitly
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({'message': 'Invalid request body'}), 400

        required_fields = ['name', 'price', 'stock', 'description', 'category_id']
        if not all(field in data for field in required_fields):
            return jsonify({'message': 'Missing required fields'}), 400

        if not isinstance(data['price'], (int, float)) or data['price'] < 0:
            return jsonify({'message': 'Invalid price'}), 400
        if not isinstance(data['stock'], int) or data['stock'] < 0:
            return jsonify({'message': 'Invalid stock'}), 400

        # Validate category_id (modernized SQLAlchemy)
        category = db.session.get(Category, data['category_id'])
        if not category:
            return jsonify({'message': 'Invalid category_id'}), 400

        product = Product(
            name=data['name'],
            price=data['price'],
            stock=data['stock'],
            description=data['description'],
            category_id=data['category_id'],
            image_url=data.get('image_url'),
            created_at=datetime.utcnow()
        )
        db.session.add(product)
        db.session.commit()
        return jsonify({'message': 'Product created successfully', 'product_id': product.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating product: {str(e)}'}), 500


# Admin route to get all products
@app.route('/api/admin/products', methods=['GET'])
@admin_required
def get_all_products():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        if page < 1 or per_page < 1:
            return jsonify({'message': 'Invalid pagination parameters'}), 400

        pagination = Product.query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        products = pagination.items

        products_list = [{
            'id': product.id,
            'name': product.name,
            'price': product.price,
            'stock': product.stock,
            'description': product.description,
            'category_id': product.category_id,
            'image_url': product.image_url,
            'created_at': product.created_at.isoformat() if product.created_at else None,
            'updated_at': product.updated_at.isoformat() if product.updated_at else None
        } for product in products]

        return jsonify({
            'products': products_list,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({'message': f'Error fetching products: {str(e)}'}), 500


@app.route('/api/admin/products/<int:product_id>', methods=['DELETE'])
@admin_required
def delete_product(product_id):
    try:
        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        # Check if product has associated orders (optional business logic)
        order_items = OrderItem.query.filter_by(product_id=product_id).first()
        if order_items:
            return jsonify({'message': 'Cannot delete product with existing orders'}), 400

        db.session.delete(product)
        db.session.commit()
        return jsonify({'message': 'Product deleted successfully', 'product_id': product_id}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error deleting product: {str(e)}'}), 500