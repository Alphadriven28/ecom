-- ============================================================
-- E-Commerce Database Triggers
-- Database: ecommerce_db
-- Total Triggers: 5
-- ============================================================

USE ecommerce_db;

-- Create Audit_Log table if it does not exist
CREATE TABLE IF NOT EXISTS Audit_Log (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    table_name  VARCHAR(50)  NOT NULL,
    record_id   INT          NOT NULL,
    action      VARCHAR(20)  NOT NULL,
    old_values  TEXT,
    new_values  TEXT,
    changed_at  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- ────────────────────────────────────────────────────────────
-- TRIGGER 1: Prevent ordering more than available stock
-- Type   : BEFORE INSERT on Order_Items
-- Purpose: Checks if the requested quantity exceeds the
--          current product stock. If yes, raises an error
--          and blocks the insert.
-- ────────────────────────────────────────────────────────────
DROP TRIGGER IF EXISTS trg_check_stock_before_order;

DELIMITER //
CREATE TRIGGER trg_check_stock_before_order
BEFORE INSERT ON Order_Items
FOR EACH ROW
BEGIN
    DECLARE available_stock INT;

    -- Fetch current stock of the product being ordered
    SELECT stock INTO available_stock
      FROM Product
     WHERE id = NEW.product_id;

    -- Block the insert if quantity exceeds available stock
    IF NEW.quantity > available_stock THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient stock for this product.';
    END IF;
END;
//
DELIMITER ;


-- ────────────────────────────────────────────────────────────
-- TRIGGER 2: Reduce product stock after a new order item
-- Type   : AFTER INSERT on Order_Items
-- Purpose: Subtracts the ordered quantity from the Product
--          table so the stock stays accurate.
-- ────────────────────────────────────────────────────────────
DROP TRIGGER IF EXISTS trg_reduce_stock_after_order;

DELIMITER //
CREATE TRIGGER trg_reduce_stock_after_order
AFTER INSERT ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Product
       SET stock = stock - NEW.quantity
     WHERE id = NEW.product_id;
END;
//
DELIMITER ;


-- ────────────────────────────────────────────────────────────
-- TRIGGER 3: Auto-update product status based on stock level
-- Type   : AFTER UPDATE on Product
-- Purpose: When stock drops to 0 or below, sets status to
--          'out_of_stock'. When stock is replenished, sets
--          status back to 'active'.
-- ────────────────────────────────────────────────────────────
DROP TRIGGER IF EXISTS trg_update_product_status;

DELIMITER //
CREATE TRIGGER trg_update_product_status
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


-- ────────────────────────────────────────────────────────────
-- TRIGGER 4: Recalculate order total after adding an item
-- Type   : AFTER INSERT on Order_Items
-- Purpose: Sums up (price * quantity) for all items in that
--          order and updates the Orders.total column.
-- ────────────────────────────────────────────────────────────
DROP TRIGGER IF EXISTS trg_recalc_order_total;

DELIMITER //
CREATE TRIGGER trg_recalc_order_total
AFTER INSERT ON Order_Items
FOR EACH ROW
BEGIN
    UPDATE Orders
       SET total = (
           SELECT COALESCE(SUM(price * quantity), 0)
             FROM Order_Items
            WHERE order_id = NEW.order_id
       )
     WHERE id = NEW.order_id;
END;
//
DELIMITER ;


-- ────────────────────────────────────────────────────────────
-- TRIGGER 5: Log payment activity to the Audit_Log table
-- Type   : AFTER INSERT on Payment
-- Purpose: Every time a new payment is recorded, a row is
--          inserted into Audit_Log with the payment details
--          for traceability and auditing.
-- ────────────────────────────────────────────────────────────
DROP TRIGGER IF EXISTS trg_payment_audit_log;

DELIMITER //
CREATE TRIGGER trg_payment_audit_log
AFTER INSERT ON Payment
FOR EACH ROW
BEGIN
    INSERT INTO Audit_Log (table_name, record_id, action, old_values, new_values)
    VALUES (
        'Payment',
        NEW.id,
        'INSERT',
        NULL,
        CONCAT('order_id=', NEW.order_id,
               ', amount=', NEW.amount,
               ', method=', NEW.method,
               ', status=', NEW.status)
    );
END;
//
DELIMITER ;
