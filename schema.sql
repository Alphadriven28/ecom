-- E-Commerce Database Schema
-- Engine: InnoDB | All PKs: AUTO_INCREMENT | FK rules: ON UPDATE CASCADE ON DELETE CASCADE

DROP DATABASE IF EXISTS ecommerce_db;
CREATE DATABASE ecommerce_db;
USE ecommerce_db;

-- ============================================================
-- 1. User
-- ============================================================
CREATE TABLE User (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100)  NOT NULL,
    email       VARCHAR(150)  NOT NULL UNIQUE,
    password    VARCHAR(255)  NOT NULL,
    phone       VARCHAR(20),
    role        VARCHAR(20)   NOT NULL DEFAULT 'customer',
    status      VARCHAR(20)   NOT NULL DEFAULT 'active',
    created_at  TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- 2. Product Category
-- ============================================================
CREATE TABLE Product_Category (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    description TEXT
) ENGINE=InnoDB;

-- ============================================================
-- 3. Product
-- ============================================================
CREATE TABLE Product (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(150)   NOT NULL,
    description  TEXT,
    price        DECIMAL(10, 2) NOT NULL,
    stock        INT            NOT NULL DEFAULT 0,
    category_id  INT,
    status       VARCHAR(20)    NOT NULL DEFAULT 'active',
    created_at   TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES Product_Category(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 4. Cart
-- ============================================================
CREATE TABLE Cart (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES User(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 5. Cart Items
-- ============================================================
CREATE TABLE Cart_Items (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    cart_id    INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT NOT NULL DEFAULT 1,
    FOREIGN KEY (cart_id)    REFERENCES Cart(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES Product(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 6. Orders
-- ============================================================
CREATE TABLE Orders (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT            NOT NULL,
    total      DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    status     VARCHAR(20)    NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES User(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 7. Order Items
-- ============================================================
CREATE TABLE Order_Items (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    order_id   INT            NOT NULL,
    product_id INT            NOT NULL,
    quantity   INT            NOT NULL DEFAULT 1,
    price      DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES Orders(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES Product(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 8. Payment
-- ============================================================
CREATE TABLE Payment (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    order_id  INT            NOT NULL,
    amount    DECIMAL(10, 2) NOT NULL,
    method    VARCHAR(30)    NOT NULL DEFAULT 'credit_card',
    status    VARCHAR(20)    NOT NULL DEFAULT 'pending',
    paid_at   TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES Orders(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 9. Review
-- ============================================================
CREATE TABLE Review (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    product_id INT NOT NULL,
    rating     INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment    TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES User(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES Product(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 10. Address
-- ============================================================
CREATE TABLE Address (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT          NOT NULL,
    street     VARCHAR(255) NOT NULL,
    city       VARCHAR(100) NOT NULL,
    state      VARCHAR(100) NOT NULL,
    zip_code   VARCHAR(20)  NOT NULL,
    country    VARCHAR(100) NOT NULL DEFAULT 'India',
    is_default TINYINT(1)   NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES User(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- 11. Audit Log (for Trigger-based logging)
-- ============================================================
CREATE TABLE Audit_Log (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    table_name  VARCHAR(50)  NOT NULL,
    record_id   INT          NOT NULL,
    action      VARCHAR(20)  NOT NULL,
    old_values  TEXT,
    new_values  TEXT,
    changed_at  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- ============================================================
-- TRIGGERS
-- ============================================================

-- T1: Auto-decrease Product stock after Order Item INSERT
DELIMITER //
CREATE TRIGGER trg_order_item_after_insert
AFTER INSERT ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Product
       SET stock = stock - NEW.quantity
     WHERE id = NEW.product_id;
END;
//
DELIMITER ;

-- T2: Auto-restore Product stock after Order Item DELETE
DELIMITER //
CREATE TRIGGER trg_order_item_after_delete
AFTER DELETE ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Product
       SET stock = stock + OLD.quantity
     WHERE id = OLD.product_id;
END;
//
DELIMITER ;

-- T3: Auto-recalculate Order total after Order Item INSERT
DELIMITER //
CREATE TRIGGER trg_order_total_after_insert
AFTER INSERT ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Orders
       SET total = (SELECT COALESCE(SUM(price * quantity), 0)
                      FROM Order_Items
                     WHERE order_id = NEW.order_id)
     WHERE id = NEW.order_id;
END;
//
DELIMITER ;

-- T4: Auto-recalculate Order total after Order Item UPDATE
DELIMITER //
CREATE TRIGGER trg_order_total_after_update
AFTER UPDATE ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Orders
       SET total = (SELECT COALESCE(SUM(price * quantity), 0)
                      FROM Order_Items
                     WHERE order_id = NEW.order_id)
     WHERE id = NEW.order_id;
END;
//
DELIMITER ;

-- T5: Auto-recalculate Order total after Order Item DELETE
DELIMITER //
CREATE TRIGGER trg_order_total_after_delete
AFTER DELETE ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Orders
       SET total = (SELECT COALESCE(SUM(price * quantity), 0)
                      FROM Order_Items
                     WHERE order_id = OLD.order_id)
     WHERE id = OLD.order_id;
END;
//
DELIMITER ;

-- T6: Auto-set Product status to 'out_of_stock' when stock hits 0
DELIMITER //
CREATE TRIGGER trg_product_stock_status
BEFORE UPDATE ON Product
FOR EACH ROW
BEGIN
    IF NEW.stock <= 0 THEN
        SET NEW.status = 'out_of_stock';
    ELSEIF OLD.stock <= 0 AND NEW.stock > 0 THEN
        SET NEW.status = 'active';
    END IF;
END;
//
DELIMITER ;

-- T7: Audit log for Payment INSERT
DELIMITER //
CREATE TRIGGER trg_payment_audit_insert
AFTER INSERT ON Payment
FOR EACH ROW
BEGIN
    INSERT INTO Audit_Log (table_name, record_id, action, old_values, new_values)
    VALUES (
        'Payment',
        NEW.id,
        'INSERT',
        NULL,
        CONCAT('order_id=', NEW.order_id, ', amount=', NEW.amount,
               ', method=', NEW.method, ', status=', NEW.status)
    );
END;
//
DELIMITER ;

-- T8: Audit log for Payment UPDATE
DELIMITER //
CREATE TRIGGER trg_payment_audit_update
AFTER UPDATE ON Payment
FOR EACH ROW
BEGIN
    INSERT INTO Audit_Log (table_name, record_id, action, old_values, new_values)
    VALUES (
        'Payment',
        NEW.id,
        'UPDATE',
        CONCAT('order_id=', OLD.order_id, ', amount=', OLD.amount,
               ', method=', OLD.method, ', status=', OLD.status),
        CONCAT('order_id=', NEW.order_id, ', amount=', NEW.amount,
               ', method=', NEW.method, ', status=', NEW.status)
    );
END;
//
DELIMITER ;

-- T9: Audit log for Payment DELETE
DELIMITER //
CREATE TRIGGER trg_payment_audit_delete
AFTER DELETE ON Payment
FOR EACH ROW
BEGIN
    INSERT INTO Audit_Log (table_name, record_id, action, old_values, new_values)
    VALUES (
        'Payment',
        OLD.id,
        'DELETE',
        CONCAT('order_id=', OLD.order_id, ', amount=', OLD.amount,
               ', method=', OLD.method, ', status=', OLD.status),
        NULL
    );
END;
//
DELIMITER ;
