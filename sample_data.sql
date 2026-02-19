-- Sample / Seed Data for E-Commerce Database
USE ecommerce_db;

-- ============================================================
-- Users
-- ============================================================
INSERT INTO User (name, email, password, phone, role, status) VALUES
('Aarush Kumar',  'aarush@example.com',  'hashed_pw_1', '9876543210', 'admin',    'active'),
('Priya Sharma',  'priya@example.com',   'hashed_pw_2', '9876543211', 'customer', 'active'),
('Rahul Verma',   'rahul@example.com',   'hashed_pw_3', '9876543212', 'customer', 'active'),
('Sneha Patel',   'sneha@example.com',   'hashed_pw_4', '9876543213', 'customer', 'active'),
('Vikram Singh',  'vikram@example.com',   'hashed_pw_5', '9876543214', 'customer', 'inactive');

-- ============================================================
-- Product Categories
-- ============================================================
INSERT INTO Product_Category (name, description) VALUES
('Electronics',   'Smartphones, laptops, gadgets and accessories'),
('Clothing',      'Men and women fashion apparel'),
('Home & Kitchen','Furniture, appliances and home décor'),
('Books',         'Fiction, non-fiction, academic and more'),
('Sports',        'Fitness equipment and outdoor gear');

-- ============================================================
-- Products
-- ============================================================
INSERT INTO Product (name, description, price, stock, category_id, status) VALUES
('iPhone 15 Pro',          'Apple smartphone with A17 Pro chip',      134900.00, 25,  1, 'active'),
('Samsung Galaxy S24',     'Flagship Android phone',                   79999.00, 40,  1, 'active'),
('MacBook Air M3',         '15-inch laptop with M3 chip',            134900.00, 15,  1, 'active'),
('Levi\'s 501 Jeans',      'Classic straight-fit denim jeans',         3499.00, 100, 2, 'active'),
('Nike Air Max 270',       'Comfortable lifestyle sneakers',           12995.00, 60,  5, 'active'),
('The Alchemist',          'Paulo Coelho — bestselling novel',           350.00, 200, 4, 'active'),
('Instant Pot Duo',        '7-in-1 electric pressure cooker',          6499.00, 35,  3, 'active'),
('Yoga Mat Premium',       'Non-slip 6 mm exercise mat',               1299.00, 80,  5, 'active'),
('Cotton Kurta Set',       'Ethnic wear for men',                       1899.00, 70,  2, 'active'),
('Atomic Habits',          'James Clear — self-improvement bestseller',  499.00, 150, 4, 'active');

-- ============================================================
-- Carts
-- ============================================================
INSERT INTO Cart (user_id) VALUES
(2),
(3),
(4);

-- ============================================================
-- Cart Items
-- ============================================================
INSERT INTO Cart_Items (cart_id, product_id, quantity) VALUES
(1, 1, 1),
(1, 6, 2),
(2, 4, 1),
(2, 5, 1),
(3, 7, 1);

-- ============================================================
-- Orders
-- ============================================================
INSERT INTO Orders (user_id, total, status) VALUES
(2, 135600.00, 'delivered'),
(3, 16494.00,  'shipped'),
(4,  6499.00,  'processing'),
(2,   849.00,  'pending'),
(3, 134900.00, 'delivered');

-- ============================================================
-- Order Items
-- ============================================================
INSERT INTO Order_Items (order_id, product_id, quantity, price) VALUES
(1, 1, 1, 134900.00),
(1, 6, 2,    350.00),
(2, 4, 1,   3499.00),
(2, 5, 1,  12995.00),
(3, 7, 1,   6499.00),
(4, 6, 1,    350.00),
(4, 10,1,    499.00),
(5, 3, 1, 134900.00);

-- ============================================================
-- Payments
-- ============================================================
INSERT INTO Payment (order_id, amount, method, status) VALUES
(1, 135600.00, 'credit_card', 'completed'),
(2,  16494.00, 'upi',         'completed'),
(3,   6499.00, 'debit_card',  'completed'),
(4,    849.00, 'upi',         'pending'),
(5, 134900.00, 'net_banking', 'completed');

-- ============================================================
-- Reviews
-- ============================================================
INSERT INTO Review (user_id, product_id, rating, comment) VALUES
(2, 1, 5, 'Absolutely love the iPhone 15 Pro! Camera is phenomenal.'),
(3, 4, 4, 'Great jeans, fit perfectly. Slightly stiff initially.'),
(4, 7, 5, 'Instant Pot is a game changer for weeknight dinners.'),
(2, 6, 5, 'The Alchemist is a must-read. Inspiring story.'),
(3, 3, 4, 'MacBook Air M3 is blazing fast, battery lasts all day.');

-- ============================================================
-- Addresses
-- ============================================================
INSERT INTO Address (user_id, street, city, state, zip_code, country, is_default) VALUES
(2, '42 MG Road',         'Bangalore', 'Karnataka',    '560001', 'India', 1),
(2, '15 Residency Road',  'Bangalore', 'Karnataka',    '560025', 'India', 0),
(3, '88 Park Street',     'Kolkata',   'West Bengal',  '700016', 'India', 1),
(4, '21 FC Road',         'Pune',      'Maharashtra',  '411004', 'India', 1),
(1, '7 Connaught Place',  'New Delhi', 'Delhi',        '110001', 'India', 1);
