import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from db import get_connection
from werkzeug.utils import secure_filename

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True, allow_headers="*")

# Config
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ADMIN_TOKEN = os.getenv('ADMIN_TOKEN', '123456789')


# ----------------------
# Helpers
# ----------------------
def admin_required():
    token = request.headers.get('x-admin-token', '')
    if token != ADMIN_TOKEN:
        return jsonify({'error': 'Unauthorized'}), 401
    return None


# ----------------------
# File serving
# ----------------------
@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ----------------------
# User routes
# ----------------------
@app.get('/api/menu')
def get_menu():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, name, price, stock, image_url FROM items ORDER BY name')
    items = cursor.fetchall()
    cursor.close()
    conn.close()

    for item in items:
        item['imageUrl'] = f"/uploads/{item['image_url']}" if item['image_url'] else None

    return jsonify(items)


@app.route('/api/orders', methods=['POST', 'OPTIONS'])
def create_order():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True}), 200

    data = request.get_json(force=True)
    customer_name = (data or {}).get('customerName', '').strip()
    items = (data or {}).get('items', [])

    if not customer_name or not items:
        return jsonify({'error': 'Invalid payload'}), 400

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        ids = [int(i['itemId']) for i in items]
        quantities = {int(i['itemId']): int(i['quantity']) for i in items}

        # Lock items for update
        format_strings = ','.join(['%s'] * len(ids))
        cursor.execute(f'SELECT id, name, price, stock FROM items WHERE id IN ({format_strings}) FOR UPDATE', ids)
        rows = cursor.fetchall()
        if len(rows) != len(ids):
            return jsonify({'error': 'One or more items not found'}), 404

        # Check stock and calculate total
        total = 0
        for row in rows:
            qty = quantities[row['id']]
            if qty <= 0:
                return jsonify({'error': 'Invalid quantity'}), 400
            if row['stock'] < qty:
                return jsonify({'error': f"Insufficient stock for {row['name']}"}), 409
            total += float(row['price']) * qty

        # Insert order
        cursor.execute('INSERT INTO orders (customer_name, total) VALUES (%s, %s)', (customer_name, total))
        order_id = cursor.lastrowid

        for row in rows:
            qty = quantities[row['id']]
            cursor.execute('INSERT INTO order_items (order_id, item_id, quantity, price_each) VALUES (%s, %s, %s, %s)',
                           (order_id, row['id'], qty, row['price']))
            cursor.execute('UPDATE items SET stock = stock - %s WHERE id = %s', (qty, row['id']))

        conn.commit()
        return jsonify({'orderId': order_id, 'total': total})

    except Exception as e:
        conn.rollback()
        print("Order error:", e)
        return jsonify({'error': 'Failed to place order'}), 500
    finally:
        cursor.close()
        conn.close()


# ----------------------
# Admin authentication
# ----------------------
@app.route('/api/admin/login', methods=['POST', 'OPTIONS'])
def admin_login():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True}), 200

    data = request.get_json(force=True)
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if username == os.getenv("ADMIN_USER", "admin") and password == os.getenv("ADMIN_PASS", "1234"):
        return jsonify({"token": os.getenv("ADMIN_TOKEN", "123456789")})

    return jsonify({"error": "Invalid credentials"}), 401

@app.get('/api/orders')
def list_orders():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, customer_name, total, status, created_at FROM orders ORDER BY id DESC')
    orders = cursor.fetchall()

    order_ids = [o['id'] for o in orders]
    items_by_order = {o['id']: [] for o in orders}

    if order_ids:
        format_strings = ','.join(['%s'] * len(order_ids))
        cursor.execute(f'''
            SELECT oi.order_id, i.name, oi.quantity, oi.price_each
            FROM order_items oi
            JOIN items i ON i.id = oi.item_id
            WHERE oi.order_id IN ({format_strings})
        ''', order_ids)
        for row in cursor.fetchall():
            items_by_order[row['order_id']].append({
                'name': row['name'],
                'quantity': row['quantity'],
                'priceEach': float(row['price_each'])
            })

    cursor.close()
    conn.close()

    response = [
        {
            'id': o['id'],
            'customerName': o['customer_name'],
            'total': float(o['total']),
            'status': o['status'],
            'createdAt': o['created_at'].isoformat(),
            'items': items_by_order[o['id']],
        } for o in orders
    ]
    return jsonify(response)


# ----------------------
# Admin routes
# ----------------------
@app.get('/api/admin/items')
def admin_list_items():
    unauthorized = admin_required()
    if unauthorized: return unauthorized

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, name, price, stock, image_url FROM items ORDER BY id DESC')
    items = cursor.fetchall()
    cursor.close()
    conn.close()

    for item in items:
        item['imageUrl'] = f"/uploads/{item['image_url']}" if item['image_url'] else None
    return jsonify(items)


@app.post('/api/admin/items')
def admin_create_item():
    unauthorized = admin_required()
    if unauthorized: return unauthorized

    name = request.form.get('name', '').strip()
    price = request.form.get('price', None)
    stock = request.form.get('stock', 0)
    file = request.files.get('image')

    if not name or price is None:
        return jsonify({'error': 'Missing name or price'}), 400

    image_url = None
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        image_url = filename

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO items (name, price, stock, image_url) VALUES (%s, %s, %s, %s)',
                   (name, price, stock, image_url))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'ok': True})


@app.put('/api/admin/items/<int:item_id>')
def admin_update_item(item_id):
    unauthorized = admin_required()
    if unauthorized: return unauthorized

    name = request.form.get('name', '').strip()
    price = request.form.get('price', None)
    stock = request.form.get('stock', None)
    file = request.files.get('image')

    if not name or price is None or stock is None:
        return jsonify({'error': 'Missing fields'}), 400

    image_url = None
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        image_url = filename

    conn = get_connection()
    cursor = conn.cursor()
    if image_url:
        cursor.execute('UPDATE items SET name=%s, price=%s, stock=%s, image_url=%s WHERE id=%s',
                       (name, price, int(stock), image_url, item_id))
    else:
        cursor.execute('UPDATE items SET name=%s, price=%s, stock=%s WHERE id=%s',
                       (name, price, int(stock), item_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'ok': True})


@app.delete('/api/admin/items/<int:item_id>')
def admin_delete_item(item_id):
    unauthorized = admin_required()
    if unauthorized: return unauthorized

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Prevent deletion if item is part of completed orders
        cursor.execute('''
            SELECT COUNT(*) as count
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE oi.item_id = %s AND o.status = 'completed'
        ''', (item_id,))
        if cursor.fetchone()['count'] > 0:
            return jsonify({'error': 'Cannot delete item linked to completed orders'}), 400

        cursor.execute('DELETE FROM items WHERE id = %s', (item_id,))
        conn.commit()
        return jsonify({'ok': True})
    finally:
        cursor.close()
        conn.close()


@app.get('/api/admin/orders')
def admin_list_orders():
    unauthorized = admin_required()
    if unauthorized: return unauthorized

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, customer_name, total, status, created_at FROM orders ORDER BY id DESC')
    orders = cursor.fetchall()
    order_ids = [o['id'] for o in orders]
    items_by_order = {o['id']: [] for o in orders}

    if order_ids:
        format_strings = ','.join(['%s'] * len(order_ids))
        cursor.execute(f'''
            SELECT oi.order_id, i.name, oi.quantity, oi.price_each
            FROM order_items oi
            JOIN items i ON i.id = oi.item_id
            WHERE oi.order_id IN ({format_strings})
        ''', order_ids)
        for row in cursor.fetchall():
            items_by_order[row['order_id']].append({
                'name': row['name'],
                'quantity': row['quantity'],
                'priceEach': float(row['price_each'])
            })

    cursor.close()
    conn.close()

    response = [
        {
            'id': o['id'],
            'customerName': o['customer_name'],
            'total': float(o['total']),
            'status': o['status'],
            'createdAt': o['created_at'].isoformat(),
            'items': items_by_order[o['id']],
        } for o in orders
    ]
    return jsonify(response)


@app.put('/api/admin/orders/<int:order_id>/status')
def admin_update_order_status(order_id):
    unauthorized = admin_required()
    if unauthorized: return unauthorized

    data = request.get_json(force=True)
    new_status = (data or {}).get('status', '').lower()
    if new_status not in ['pending', 'completed', 'canceled']:
        return jsonify({'error': 'Invalid status'}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE orders SET status=%s WHERE id=%s', (new_status, order_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'ok': True})


# ----------------------
# Run server
# ----------------------
if __name__ == '__main__':
    port = int(os.getenv('FLASK_RUN_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv('FLASK_ENV') == 'development')
