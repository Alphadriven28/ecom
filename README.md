# ShopAdmin — E-Commerce Management System

## 1. Introduction

ShopAdmin is a full-featured e-commerce management application designed to handle end-to-end operations of an online store. It provides a centralized admin interface for managing users, products, orders, payments, reviews, and more. The system is built with a focus on demonstrating core DBMS concepts including relational schema design, foreign key constraints, cascading operations, CHECK constraints, and database triggers.

## 2. Tech Stack

| Layer       | Technology                              |
|-------------|----------------------------------------|
| Backend     | Flask (Python 3)                        |
| Database    | MySQL 9.6 (InnoDB engine, raw SQL)     |
| Frontend    | Jinja2 templates + HTML + CSS           |
| Connector   | `mysql-connector-python`                |
| Styling     | Custom dark-theme CSS (pure CSS, no frameworks) |

## 3. Project Structure

```
ecom-main/
├── app.py                 # Flask application — all routes and DB logic (~670 lines)
├── schema.sql             # Database schema — 11 tables + 9 triggers
├── sample_data.sql        # Seed data for all tables
├── triggers.sql           # Standalone trigger file (can be applied independently)
├── static/
│   └── style.css          # Premium dark-themed styling (~681 lines)
├── templates/             # 23 Jinja2 templates
│   ├── layout.html        # Base template with sidebar navigation
│   ├── dashboard.html     # Landing page with stats and recent orders
│   ├── audit_log.html     # Trigger metadata and audit trail viewer
│   ├── users.html         # User list + create form
│   ├── users_edit.html    # User edit form
│   ├── categories.html    # Category list + create form
│   ├── categories_edit.html
│   ├── products.html      # Product list + create form
│   ├── products_edit.html
│   ├── carts.html         # Cart list + create form
│   ├── carts_edit.html
│   ├── cart_items.html    # Cart items list + add form
│   ├── cart_items_edit.html
│   ├── orders.html        # Order list + create form
│   ├── orders_edit.html
│   ├── order_items.html   # Order items list + add form
│   ├── order_items_edit.html
│   ├── payments.html      # Payment list + record form
│   ├── payments_edit.html
│   ├── reviews.html       # Review list + add form
│   ├── reviews_edit.html
│   ├── addresses.html     # Address list + add form
│   └── addresses_edit.html
├── .gitignore
└── README.md
```

## 4. Database Schema (11 Tables)

### Entity-Relationship Overview

```
User (1) ──── (N) Cart ──── (N) Cart_Items ──── (1) Product
  │                                                    │
  │ (1:N)                                       (N:1)  │
  ├──── Address                           Product_Category
  ├──── Orders (1) ──── (N) Order_Items ──── (1) Product
  │       │
  │       └──── (1:N) Payment ──→ Audit_Log (via triggers)
  └──── Review ──── Product
```

### Table Descriptions

| #  | Table             | Description                                     | Key Columns                                       |
|----|-------------------|-------------------------------------------------|--------------------------------------------------|
| 1  | User              | Registered users (customers + admins)            | id, name, email, password, phone, role, status   |
| 2  | Product_Category  | Product classification categories                | id, name, description                             |
| 3  | Product           | Items available for purchase                     | id, name, description, price, stock, category_id, status |
| 4  | Cart              | Shopping carts linked to users                   | id, user_id, created_at                           |
| 5  | Cart_Items        | Individual items inside a cart                   | id, cart_id, product_id, quantity                  |
| 6  | Orders            | Placed orders with total and status              | id, user_id, total, status, created_at            |
| 7  | Order_Items       | Line items within an order                       | id, order_id, product_id, quantity, price          |
| 8  | Payment           | Payment records linked to orders                 | id, order_id, amount, method, status, paid_at     |
| 9  | Review            | User reviews and ratings for products            | id, user_id, product_id, rating, comment          |
| 10 | Address           | User shipping/billing addresses                  | id, user_id, street, city, state, zip_code, country, is_default |
| 11 | Audit_Log         | Trigger-generated activity log for payments      | id, table_name, record_id, action, old_values, new_values, changed_at |

## 5. DBMS Concepts Used

### 5.1 Primary Keys
Every table uses `INT AUTO_INCREMENT PRIMARY KEY` for unique row identification.

### 5.2 Foreign Keys
Referential integrity is enforced across all related tables:
- `Product.category_id` → `Product_Category.id`
- `Cart.user_id` → `User.id`
- `Cart_Items.cart_id` → `Cart.id`
- `Cart_Items.product_id` → `Product.id`
- `Orders.user_id` → `User.id`
- `Order_Items.order_id` → `Orders.id`
- `Order_Items.product_id` → `Product.id`
- `Payment.order_id` → `Orders.id`
- `Review.user_id` → `User.id`
- `Review.product_id` → `Product.id`
- `Address.user_id` → `User.id`

### 5.3 Cascading Rules
All foreign keys use `ON UPDATE CASCADE ON DELETE CASCADE`, ensuring that when a parent record is updated or deleted, all dependent child records are automatically updated or removed.

### 5.4 CHECK Constraints
- `Review.rating`: `CHECK (rating BETWEEN 1 AND 5)` — ensures ratings are only between 1 and 5.

### 5.5 Default Values
- `User.role` defaults to `'customer'`
- `User.status` defaults to `'active'`
- `Product.stock` defaults to `0`
- `Orders.status` defaults to `'pending'`
- `Payment.method` defaults to `'credit_card'`
- `Address.country` defaults to `'India'`
- Timestamps default to `CURRENT_TIMESTAMP`

### 5.6 Triggers (9 Total)

| #  | Trigger Name                  | Table        | Event   | Purpose                                                        |
|----|-------------------------------|--------------|---------|----------------------------------------------------------------|
| T1 | `trg_order_item_after_insert` | Order_Items  | INSERT  | Auto-decrease Product stock when an order item is added        |
| T2 | `trg_order_item_after_delete` | Order_Items  | DELETE  | Auto-restore Product stock when an order item is removed       |
| T3 | `trg_order_total_after_insert`| Order_Items  | INSERT  | Auto-recalculate Order total when an item is added             |
| T4 | `trg_order_total_after_update`| Order_Items  | UPDATE  | Auto-recalculate Order total when an item is modified          |
| T5 | `trg_order_total_after_delete`| Order_Items  | DELETE  | Auto-recalculate Order total when an item is removed           |
| T6 | `trg_product_stock_status`    | Product      | UPDATE  | Auto-set status to 'out_of_stock' when stock ≤ 0              |
| T7 | `trg_payment_audit_insert`    | Payment      | INSERT  | Log new payment to Audit_Log table                             |
| T8 | `trg_payment_audit_update`    | Payment      | UPDATE  | Log payment modification to Audit_Log table                    |
| T9 | `trg_payment_audit_delete`    | Payment      | DELETE  | Log payment deletion to Audit_Log table                        |

#### Trigger Categories:
1. **Stock Management (T1–T2)**: Automatically adjusts product inventory when order items are inserted or deleted.
2. **Order Total Calculation (T3–T5)**: Ensures the `Orders.total` field is always accurate by recalculating it from `Order_Items` on any change.
3. **Product Status Automation (T6)**: When a product's stock drops to 0, its status is automatically changed to `'out_of_stock'`. When stock is replenished, it reverts to `'active'`.
4. **Payment Audit Trail (T7–T9)**: Every INSERT, UPDATE, and DELETE on the Payment table is logged to the `Audit_Log` table with old and new values for full traceability.

## 6. Features

- **Dashboard** — Overview with summary statistics (total users, products, orders, revenue, pending items) and recent orders table
- **Full CRUD** for 10 entities: Users, Categories, Products, Carts, Cart Items, Orders, Order Items, Payments, Reviews, Addresses
- **Audit Log Page** — Displays all 9 active triggers with metadata and a live payment audit trail
- **Server-side rendering** — No JavaScript frameworks; pure Jinja2 + HTML
- **Premium dark-themed UI** — Responsive sidebar navigation with category-grouped links
- **Flash messaging** — Success and error notifications for all operations
- **Parameterized queries** — All SQL queries use parameterized inputs for SQL injection prevention
- **Quick Actions** — Dashboard shortcuts for common operations (Add User, Add Product, New Order, etc.)

## 7. Sample Data

The `sample_data.sql` file seeds the database with:
- **5 Users** (1 admin + 4 customers)
- **5 Product Categories** (Electronics, Clothing, Home & Kitchen, Books, Sports)
- **10 Products** (iPhone 15 Pro, Samsung Galaxy S24, MacBook Air M3, etc.)
- **3 Carts** with **5 Cart Items**
- **5 Orders** with **8 Order Items**
- **5 Payments** (credit card, UPI, debit card, net banking)
- **5 Reviews** with ratings and comments
- **5 Addresses** across multiple cities

## 8. Entity Routes

| Entity         | List / Create         | Edit                        | Delete                        |
|----------------|-----------------------|-----------------------------|-------------------------------|
| Users          | `/users`              | `/users/edit/<id>`          | `/users/delete/<id>`          |
| Categories     | `/categories`         | `/categories/edit/<id>`     | `/categories/delete/<id>`     |
| Products       | `/products`           | `/products/edit/<id>`       | `/products/delete/<id>`       |
| Carts          | `/carts`              | `/carts/edit/<id>`          | `/carts/delete/<id>`          |
| Cart Items     | `/cart_items`         | `/cart_items/edit/<id>`     | `/cart_items/delete/<id>`     |
| Orders         | `/orders`             | `/orders/edit/<id>`         | `/orders/delete/<id>`         |
| Order Items    | `/order_items`        | `/order_items/edit/<id>`    | `/order_items/delete/<id>`    |
| Payments       | `/payments`           | `/payments/edit/<id>`       | `/payments/delete/<id>`       |
| Reviews        | `/reviews`            | `/reviews/edit/<id>`        | `/reviews/delete/<id>`        |
| Addresses      | `/addresses`          | `/addresses/edit/<id>`      | `/addresses/delete/<id>`      |
| Audit Log      | `/audit_log`          | —                           | —                             |

## 9. Setup Instructions

### Step 1: Install Dependencies
```bash
pip install flask mysql-connector-python
```

### Step 2: Create the Database and Seed Data
```bash
mysql -u root -p < schema.sql
mysql -u root -p < sample_data.sql
```

### Step 3: Configure DB Credentials
Edit the `DB_CONFIG` dictionary in `app.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'database': 'ecommerce_db'
}
```

### Step 4: Run the Application
```bash
python3 app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

## 10. License

For educational purposes.
