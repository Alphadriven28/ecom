from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = 'ecommerce_secret_key_2026'

# ─────────────────────────────────────────────
# Database Configuration
# ─────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'ecommerce_db'
}

# ─────────────────────────────────────────────
# Status Constants
# ─────────────────────────────────────────────
USER_ROLES    = ['customer', 'admin']
USER_STATUSES = ['active', 'inactive', 'banned']

PRODUCT_STATUSES = ['active', 'inactive', 'out_of_stock']

ORDER_STATUSES   = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']

PAYMENT_METHODS  = ['credit_card', 'debit_card', 'upi', 'net_banking', 'cod']
PAYMENT_STATUSES = ['pending', 'completed', 'failed', 'refunded']

# ─────────────────────────────────────────────
# Database Helpers
# ─────────────────────────────────────────────
def get_db():
    """Return a new database connection."""
    return mysql.connector.connect(**DB_CONFIG)


def query_db(query, params=None):
    """Execute a SELECT query and return all rows as dicts."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        results = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
    return results


def execute_db(query, params=None):
    """Execute an INSERT / UPDATE / DELETE and commit."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        conn.commit()
        last_id = cursor.lastrowid
    finally:
        cursor.close()
        conn.close()
    return last_id


# ═════════════════════════════════════════════
#  DASHBOARD
# ═════════════════════════════════════════════
@app.route('/')
def dashboard():
    stats = {
        'total_users':    query_db("SELECT COUNT(*) AS c FROM User")[0]['c'],
        'total_products': query_db("SELECT COUNT(*) AS c FROM Product")[0]['c'],
        'total_orders':   query_db("SELECT COUNT(*) AS c FROM Orders")[0]['c'],
        'total_revenue':  query_db("SELECT COALESCE(SUM(total),0) AS c FROM Orders WHERE status='delivered'")[0]['c'],
        'total_categories': query_db("SELECT COUNT(*) AS c FROM Product_Category")[0]['c'],
        'total_reviews':  query_db("SELECT COUNT(*) AS c FROM Review")[0]['c'],
        'pending_orders': query_db("SELECT COUNT(*) AS c FROM Orders WHERE status='pending'")[0]['c'],
        'pending_payments': query_db("SELECT COUNT(*) AS c FROM Payment WHERE status='pending'")[0]['c'],
    }
    recent_orders = query_db(
        "SELECT o.id, u.name AS user_name, o.total, o.status, o.created_at "
        "FROM Orders o JOIN User u ON o.user_id = u.id "
        "ORDER BY o.created_at DESC LIMIT 5"
    )
    return render_template('dashboard.html', stats=stats, recent_orders=recent_orders)


# ═════════════════════════════════════════════
#  USERS
# ═════════════════════════════════════════════
@app.route('/users', methods=['GET', 'POST'])
def users():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO User (name, email, password, phone, role, status) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (request.form['name'], request.form['email'],
                 request.form['password'], request.form['phone'],
                 request.form['role'], request.form['status'])
            )
            flash('User created successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('users'))
    rows = query_db("SELECT * FROM User ORDER BY id DESC")
    return render_template('users.html', users=rows, roles=USER_ROLES, statuses=USER_STATUSES)


@app.route('/users/edit/<int:id>', methods=['GET', 'POST'])
def users_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE User SET name=%s, email=%s, password=%s, phone=%s, role=%s, status=%s WHERE id=%s",
                (request.form['name'], request.form['email'],
                 request.form['password'], request.form['phone'],
                 request.form['role'], request.form['status'], id)
            )
            flash('User updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('users'))
    row = query_db("SELECT * FROM User WHERE id=%s", (id,))
    if not row:
        flash('User not found.')
        return redirect(url_for('users'))
    return render_template('users_edit.html', user=row[0], roles=USER_ROLES, statuses=USER_STATUSES)


@app.route('/users/delete/<int:id>', methods=['POST'])
def users_delete(id):
    try:
        execute_db("DELETE FROM User WHERE id=%s", (id,))
        flash('User deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('users'))


# ═════════════════════════════════════════════
#  PRODUCT CATEGORIES
# ═════════════════════════════════════════════
@app.route('/categories', methods=['GET', 'POST'])
def categories():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Product_Category (name, description) VALUES (%s, %s)",
                (request.form['name'], request.form['description'])
            )
            flash('Category created successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('categories'))
    rows = query_db("SELECT * FROM Product_Category ORDER BY id DESC")
    return render_template('categories.html', categories=rows)


@app.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
def categories_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Product_Category SET name=%s, description=%s WHERE id=%s",
                (request.form['name'], request.form['description'], id)
            )
            flash('Category updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('categories'))
    row = query_db("SELECT * FROM Product_Category WHERE id=%s", (id,))
    if not row:
        flash('Category not found.')
        return redirect(url_for('categories'))
    return render_template('categories_edit.html', category=row[0])


@app.route('/categories/delete/<int:id>', methods=['POST'])
def categories_delete(id):
    try:
        execute_db("DELETE FROM Product_Category WHERE id=%s", (id,))
        flash('Category deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('categories'))


# ═════════════════════════════════════════════
#  PRODUCTS
# ═════════════════════════════════════════════
@app.route('/products', methods=['GET', 'POST'])
def products():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Product (name, description, price, stock, category_id, status) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (request.form['name'], request.form['description'],
                 request.form['price'], request.form['stock'],
                 request.form['category_id'], request.form['status'])
            )
            flash('Product created successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('products'))
    rows = query_db(
        "SELECT p.*, c.name AS category_name FROM Product p "
        "LEFT JOIN Product_Category c ON p.category_id = c.id ORDER BY p.id DESC"
    )
    cats = query_db("SELECT * FROM Product_Category ORDER BY name")
    return render_template('products.html', products=rows, categories=cats, statuses=PRODUCT_STATUSES)


@app.route('/products/edit/<int:id>', methods=['GET', 'POST'])
def products_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Product SET name=%s, description=%s, price=%s, stock=%s, "
                "category_id=%s, status=%s WHERE id=%s",
                (request.form['name'], request.form['description'],
                 request.form['price'], request.form['stock'],
                 request.form['category_id'], request.form['status'], id)
            )
            flash('Product updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('products'))
    row = query_db("SELECT * FROM Product WHERE id=%s", (id,))
    if not row:
        flash('Product not found.')
        return redirect(url_for('products'))
    cats = query_db("SELECT * FROM Product_Category ORDER BY name")
    return render_template('products_edit.html', product=row[0], categories=cats, statuses=PRODUCT_STATUSES)


@app.route('/products/delete/<int:id>', methods=['POST'])
def products_delete(id):
    try:
        execute_db("DELETE FROM Product WHERE id=%s", (id,))
        flash('Product deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('products'))


# ═════════════════════════════════════════════
#  CARTS
# ═════════════════════════════════════════════
@app.route('/carts', methods=['GET', 'POST'])
def carts():
    if request.method == 'POST':
        try:
            execute_db("INSERT INTO Cart (user_id) VALUES (%s)", (request.form['user_id'],))
            flash('Cart created successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('carts'))
    rows = query_db(
        "SELECT c.*, u.name AS user_name FROM Cart c "
        "JOIN User u ON c.user_id = u.id ORDER BY c.id DESC"
    )
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    return render_template('carts.html', carts=rows, users=users_list)


@app.route('/carts/edit/<int:id>', methods=['GET', 'POST'])
def carts_edit(id):
    if request.method == 'POST':
        try:
            execute_db("UPDATE Cart SET user_id=%s WHERE id=%s",
                        (request.form['user_id'], id))
            flash('Cart updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('carts'))
    row = query_db("SELECT * FROM Cart WHERE id=%s", (id,))
    if not row:
        flash('Cart not found.')
        return redirect(url_for('carts'))
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    return render_template('carts_edit.html', cart=row[0], users=users_list)


@app.route('/carts/delete/<int:id>', methods=['POST'])
def carts_delete(id):
    try:
        execute_db("DELETE FROM Cart WHERE id=%s", (id,))
        flash('Cart deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('carts'))


# ═════════════════════════════════════════════
#  CART ITEMS
# ═════════════════════════════════════════════
@app.route('/cart_items', methods=['GET', 'POST'])
def cart_items():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Cart_Items (cart_id, product_id, quantity) VALUES (%s, %s, %s)",
                (request.form['cart_id'], request.form['product_id'], request.form['quantity'])
            )
            flash('Cart item added successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('cart_items'))
    rows = query_db(
        "SELECT ci.*, p.name AS product_name, c.id AS cart_ref, u.name AS user_name "
        "FROM Cart_Items ci "
        "JOIN Product p ON ci.product_id = p.id "
        "JOIN Cart c ON ci.cart_id = c.id "
        "JOIN User u ON c.user_id = u.id "
        "ORDER BY ci.id DESC"
    )
    carts_list = query_db(
        "SELECT c.id, u.name AS user_name FROM Cart c JOIN User u ON c.user_id = u.id ORDER BY c.id"
    )
    products_list = query_db("SELECT id, name FROM Product ORDER BY name")
    return render_template('cart_items.html', cart_items=rows, carts=carts_list, products=products_list)


@app.route('/cart_items/edit/<int:id>', methods=['GET', 'POST'])
def cart_items_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Cart_Items SET cart_id=%s, product_id=%s, quantity=%s WHERE id=%s",
                (request.form['cart_id'], request.form['product_id'], request.form['quantity'], id)
            )
            flash('Cart item updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('cart_items'))
    row = query_db("SELECT * FROM Cart_Items WHERE id=%s", (id,))
    if not row:
        flash('Cart item not found.')
        return redirect(url_for('cart_items'))
    carts_list = query_db(
        "SELECT c.id, u.name AS user_name FROM Cart c JOIN User u ON c.user_id = u.id ORDER BY c.id"
    )
    products_list = query_db("SELECT id, name FROM Product ORDER BY name")
    return render_template('cart_items_edit.html', item=row[0], carts=carts_list, products=products_list)


@app.route('/cart_items/delete/<int:id>', methods=['POST'])
def cart_items_delete(id):
    try:
        execute_db("DELETE FROM Cart_Items WHERE id=%s", (id,))
        flash('Cart item deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('cart_items'))


# ═════════════════════════════════════════════
#  ORDERS
# ═════════════════════════════════════════════
@app.route('/orders', methods=['GET', 'POST'])
def orders():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Orders (user_id, total, status) VALUES (%s, %s, %s)",
                (request.form['user_id'], request.form['total'], request.form['status'])
            )
            flash('Order created successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('orders'))
    rows = query_db(
        "SELECT o.*, u.name AS user_name FROM Orders o "
        "JOIN User u ON o.user_id = u.id ORDER BY o.id DESC"
    )
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    return render_template('orders.html', orders=rows, users=users_list, statuses=ORDER_STATUSES)


@app.route('/orders/edit/<int:id>', methods=['GET', 'POST'])
def orders_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Orders SET user_id=%s, total=%s, status=%s WHERE id=%s",
                (request.form['user_id'], request.form['total'], request.form['status'], id)
            )
            flash('Order updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('orders'))
    row = query_db("SELECT * FROM Orders WHERE id=%s", (id,))
    if not row:
        flash('Order not found.')
        return redirect(url_for('orders'))
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    return render_template('orders_edit.html', order=row[0], users=users_list, statuses=ORDER_STATUSES)


@app.route('/orders/delete/<int:id>', methods=['POST'])
def orders_delete(id):
    try:
        execute_db("DELETE FROM Orders WHERE id=%s", (id,))
        flash('Order deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('orders'))


# ═════════════════════════════════════════════
#  ORDER ITEMS
# ═════════════════════════════════════════════
@app.route('/order_items', methods=['GET', 'POST'])
def order_items():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Order_Items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                (request.form['order_id'], request.form['product_id'],
                 request.form['quantity'], request.form['price'])
            )
            flash('Order item added successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('order_items'))
    rows = query_db(
        "SELECT oi.*, p.name AS product_name, o.id AS order_ref "
        "FROM Order_Items oi "
        "JOIN Product p ON oi.product_id = p.id "
        "JOIN Orders o ON oi.order_id = o.id "
        "ORDER BY oi.id DESC"
    )
    orders_list = query_db("SELECT id FROM Orders ORDER BY id")
    products_list = query_db("SELECT id, name FROM Product ORDER BY name")
    return render_template('order_items.html', order_items=rows, orders=orders_list, products=products_list)


@app.route('/order_items/edit/<int:id>', methods=['GET', 'POST'])
def order_items_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Order_Items SET order_id=%s, product_id=%s, quantity=%s, price=%s WHERE id=%s",
                (request.form['order_id'], request.form['product_id'],
                 request.form['quantity'], request.form['price'], id)
            )
            flash('Order item updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('order_items'))
    row = query_db("SELECT * FROM Order_Items WHERE id=%s", (id,))
    if not row:
        flash('Order item not found.')
        return redirect(url_for('order_items'))
    orders_list = query_db("SELECT id FROM Orders ORDER BY id")
    products_list = query_db("SELECT id, name FROM Product ORDER BY name")
    return render_template('order_items_edit.html', item=row[0], orders=orders_list, products=products_list)


@app.route('/order_items/delete/<int:id>', methods=['POST'])
def order_items_delete(id):
    try:
        execute_db("DELETE FROM Order_Items WHERE id=%s", (id,))
        flash('Order item deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('order_items'))


# ═════════════════════════════════════════════
#  PAYMENTS
# ═════════════════════════════════════════════
@app.route('/payments', methods=['GET', 'POST'])
def payments():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Payment (order_id, amount, method, status) VALUES (%s, %s, %s, %s)",
                (request.form['order_id'], request.form['amount'],
                 request.form['method'], request.form['status'])
            )
            flash('Payment recorded successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('payments'))
    rows = query_db(
        "SELECT py.*, o.id AS order_ref FROM Payment py "
        "JOIN Orders o ON py.order_id = o.id ORDER BY py.id DESC"
    )
    orders_list = query_db("SELECT id FROM Orders ORDER BY id")
    return render_template('payments.html', payments=rows, orders=orders_list,
                           methods=PAYMENT_METHODS, statuses=PAYMENT_STATUSES)


@app.route('/payments/edit/<int:id>', methods=['GET', 'POST'])
def payments_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Payment SET order_id=%s, amount=%s, method=%s, status=%s WHERE id=%s",
                (request.form['order_id'], request.form['amount'],
                 request.form['method'], request.form['status'], id)
            )
            flash('Payment updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('payments'))
    row = query_db("SELECT * FROM Payment WHERE id=%s", (id,))
    if not row:
        flash('Payment not found.')
        return redirect(url_for('payments'))
    orders_list = query_db("SELECT id FROM Orders ORDER BY id")
    return render_template('payments_edit.html', payment=row[0], orders=orders_list,
                           methods=PAYMENT_METHODS, statuses=PAYMENT_STATUSES)


@app.route('/payments/delete/<int:id>', methods=['POST'])
def payments_delete(id):
    try:
        execute_db("DELETE FROM Payment WHERE id=%s", (id,))
        flash('Payment deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('payments'))


# ═════════════════════════════════════════════
#  REVIEWS
# ═════════════════════════════════════════════
@app.route('/reviews', methods=['GET', 'POST'])
def reviews():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Review (user_id, product_id, rating, comment) VALUES (%s, %s, %s, %s)",
                (request.form['user_id'], request.form['product_id'],
                 request.form['rating'], request.form['comment'])
            )
            flash('Review added successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('reviews'))
    rows = query_db(
        "SELECT r.*, u.name AS user_name, p.name AS product_name "
        "FROM Review r "
        "JOIN User u ON r.user_id = u.id "
        "JOIN Product p ON r.product_id = p.id "
        "ORDER BY r.id DESC"
    )
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    products_list = query_db("SELECT id, name FROM Product ORDER BY name")
    return render_template('reviews.html', reviews=rows, users=users_list, products=products_list)


@app.route('/reviews/edit/<int:id>', methods=['GET', 'POST'])
def reviews_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Review SET user_id=%s, product_id=%s, rating=%s, comment=%s WHERE id=%s",
                (request.form['user_id'], request.form['product_id'],
                 request.form['rating'], request.form['comment'], id)
            )
            flash('Review updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('reviews'))
    row = query_db("SELECT * FROM Review WHERE id=%s", (id,))
    if not row:
        flash('Review not found.')
        return redirect(url_for('reviews'))
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    products_list = query_db("SELECT id, name FROM Product ORDER BY name")
    return render_template('reviews_edit.html', review=row[0], users=users_list, products=products_list)


@app.route('/reviews/delete/<int:id>', methods=['POST'])
def reviews_delete(id):
    try:
        execute_db("DELETE FROM Review WHERE id=%s", (id,))
        flash('Review deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('reviews'))


# ═════════════════════════════════════════════
#  ADDRESSES
# ═════════════════════════════════════════════
@app.route('/addresses', methods=['GET', 'POST'])
def addresses():
    if request.method == 'POST':
        try:
            execute_db(
                "INSERT INTO Address (user_id, street, city, state, zip_code, country, is_default) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (request.form['user_id'], request.form['street'], request.form['city'],
                 request.form['state'], request.form['zip_code'], request.form['country'],
                 1 if request.form.get('is_default') else 0)
            )
            flash('Address added successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('addresses'))
    rows = query_db(
        "SELECT a.*, u.name AS user_name FROM Address a "
        "JOIN User u ON a.user_id = u.id ORDER BY a.id DESC"
    )
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    return render_template('addresses.html', addresses=rows, users=users_list)


@app.route('/addresses/edit/<int:id>', methods=['GET', 'POST'])
def addresses_edit(id):
    if request.method == 'POST':
        try:
            execute_db(
                "UPDATE Address SET user_id=%s, street=%s, city=%s, state=%s, "
                "zip_code=%s, country=%s, is_default=%s WHERE id=%s",
                (request.form['user_id'], request.form['street'], request.form['city'],
                 request.form['state'], request.form['zip_code'], request.form['country'],
                 1 if request.form.get('is_default') else 0, id)
            )
            flash('Address updated successfully!')
        except Error as e:
            flash(f'Error: {e}')
        return redirect(url_for('addresses'))
    row = query_db("SELECT * FROM Address WHERE id=%s", (id,))
    if not row:
        flash('Address not found.')
        return redirect(url_for('addresses'))
    users_list = query_db("SELECT id, name FROM User ORDER BY name")
    return render_template('addresses_edit.html', address=row[0], users=users_list)


@app.route('/addresses/delete/<int:id>', methods=['POST'])
def addresses_delete(id):
    try:
        execute_db("DELETE FROM Address WHERE id=%s", (id,))
        flash('Address deleted successfully!')
    except Error as e:
        flash(f'Error: {e}')
    return redirect(url_for('addresses'))


# ═════════════════════════════════════════════
#  AUDIT LOG  (reads trigger metadata + log table)
# ═════════════════════════════════════════════
@app.route('/audit_log')
def audit_log():
    triggers = query_db(
        "SELECT TRIGGER_NAME, EVENT_OBJECT_TABLE, EVENT_MANIPULATION, ACTION_TIMING "
        "FROM INFORMATION_SCHEMA.TRIGGERS "
        "WHERE TRIGGER_SCHEMA = 'ecommerce_db' "
        "ORDER BY EVENT_OBJECT_TABLE, EVENT_MANIPULATION"
    )
    logs = query_db("SELECT * FROM Audit_Log ORDER BY changed_at DESC LIMIT 50")
    return render_template('audit_log.html', triggers=triggers, logs=logs)


# ─────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)
